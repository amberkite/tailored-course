#!/usr/bin/env python3
"""Render a course written in Markdown to an A4 PDF with Typst, one pagination per section.

The Typst engine of render_pdf.py: same source format, same options, same exit codes; no browser.
Typst lays out the page, numbers the pages per section, writes the bookmarks, the internal links
and a tagged PDF in one pass (not PDF/UA-1: see compile_pdf).

Self-contained script: standard library and the `typst` Python package (bindings of the Typst
compiler, pinned in requirements.txt: one wheel per system, no binary to install apart), plus
`layout.py`, `skins.py` and `render_pdf.py` (source reader, labels) from the same skill. It imports
nothing from any other skill or project. PyMuPDF is used by the autotest only.

Usage:
    python3 render_typst.py <source.md> <output.pdf> [--skin <name>] [--profile <name>]
        [--support paper|tablet] [--size 12|13|14] [--density airy|standard|compact]
        [--writing small|normal|large] [--offline-assets <folder>]
    python3 render_typst.py --autotest

Same options as render_pdf.py (see its help). --offline-assets is accepted and ignored: Typst
needs no CDN. A skin needs its Typst template, ../skins/<name>.typ; only `basic` has one yet
(the others: phase 2). A skin without template is a usage error (exit 2) that names the
Chromium engine as the way out (`render_pdf.py --engine chromium`).

Offline by construction: Markdown goes through the Typst package cmarker, LaTeX through mitex;
both ship in ../assets/typst-packages/ (with their licences) and are loaded from there, never from
packages.typst.org. The text font (Atkinson Hyperlegible) ships in ../assets/fonts/; the maths
font (New Computer Modern Math) is embedded in Typst. System fonts are ignored, so the PDF is the
same on macOS, Linux and Windows.

Page attribution: a page belongs to the section that runs at its top (in compact density a
section that starts in the middle of a page leaves that page to the one before).

Exit codes: 0 success, 1 rendering or check failure (LaTeX error, missing image, internal link
without target, failed autotest), 2 usage error (bad arguments, unreadable or empty source,
skin without Typst template, `typst` package missing).
"""
import json
import os
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import layout  # noqa: E402  (support, size, density, writing, profiles)
import render_pdf  # noqa: E402  (read_course, load_labels, list_spacing, the test courses)
import skins  # noqa: E402  (skin names and tokens)

SKILL = HERE.parent
SKINS_DIR = SKILL / "skins"
FONTS_DIR = SKILL / "assets" / "fonts"
PACKAGES_DIR = SKILL / "assets" / "typst-packages"
# Pinned: the same compiler (0.14.2) as typst.ts 0.7.0, the engine of the future artifact.
TYPST_PY = "0.14.9"
TYPST_VERSION = "0.14.2"
PACKAGES = {"cmarker": "0.1.8", "mitex": "0.2.8"}
PREAMBLE = ('#import "@preview/cmarker:{cmarker}"\n#import "@preview/mitex:{mitex}": mitex\n'
            .format(**PACKAGES))

QUESTION = re.compile(r"^###\s+(Question|Exercice|Exercise|Quiz|Q\d)", re.I)
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
SUBQ = re.compile(r"^\s*[-*+]\s+\*\*\([a-z0-9]{1,2}\)", re.I)
FIGURE = re.compile(r"^!\[([^\]]*)\]\(([^)]+)\)[ \t]*$")
ZONE = re.compile(r"^\s*<!--\s*zone:\s*(\d+)\s*-->\s*$")
PAGEBREAK = re.compile(r"^\s*<!--\s*(?:pagebreak|saut)\s*-->\s*$")
CALLOUT = re.compile(r"^> \[!(\w+)\] ?(.*)")


def latex_problems(md_text):
    """Formulas that KaTeX would refuse and mitex silently accepts: unbalanced braces,
    \\left without \\right, \\begin without its \\end. render_pdf.py stops on them (exit 1)."""
    bad = []
    for m in re.finditer(r"\$\$(.+?)\$\$|\$([^$\n]+?)\$", md_text, flags=re.S):
        f = m.group(1) or m.group(2)
        g = re.sub(r"\\[{}]", "", f)
        depth = 0
        for c in g:
            depth += (c == "{") - (c == "}")
            if depth < 0:
                break
        envs = re.findall(r"\\(begin|end)\{([^}]*)\}", f)
        stack, env_ok = [], True
        for kind, name in envs:
            if kind == "begin":
                stack.append(name)
            elif not stack or stack.pop() != name:
                env_ok = False
        if depth != 0 or len(re.findall(r"\\left\b", f)) != len(re.findall(r"\\right\b", f)) \
                or stack or not env_ok:
            bad.append(f.strip())
    return bad


class UsageError(Exception):
    """A skin without Typst template, or the typst package missing."""


def template(skin):
    path = SKINS_DIR / f"{skin}.typ"
    if not path.is_file():
        have = ", ".join(sorted(p.stem for p in SKINS_DIR.glob("*.typ")))
        raise UsageError(f"skin '{skin}' has no Typst template yet (skins with one: {have}); "
                         "use the Chromium engine: render_pdf.py --engine chromium")
    return path.read_text(encoding="utf-8")


def compiler():
    try:
        import typst
    except ImportError:
        raise UsageError("the Python package `typst` is missing: pip install -r requirements.txt "
                         f"(typst=={TYPST_PY})")
    return typst


# ---- Typst literals -------------------------------------------------------------------------------

def tstr(s):
    s = str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\r", "").replace("\n", "\\n").replace("\t", "\\t")
    return f'"{s}"'


def tval(v):
    if v is None:
        return "none"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return repr(round(v, 4))
    if isinstance(v, str):
        return tstr(v)
    if isinstance(v, dict):
        return "(" + ", ".join(f"{k}: {tval(x)}" for k, x in v.items()) + ")" if v else "(:)"
    if isinstance(v, (list, tuple)):
        return "(" + "".join(tval(x) + ", " for x in v) + ")"
    raise TypeError(type(v))


# ---- Markdown of a section -> nodes ---------------------------------------------------------------

def slug(text):
    """The anchor of a heading, as render_pdf.py's page computes it (accents dropped)."""
    import unicodedata
    t = unicodedata.normalize("NFD", text.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"^-|-$", "", re.sub(r"[^a-z0-9]+", "-", t))


def plain(md_text):
    """Heading text as the browser shows it: no emphasis marks, no link targets."""
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", md_text)
    return re.sub(r"[*_`]", "", t)


class Builder:
    """Turns the Markdown of the sections into Typst code; collects the files it refers to."""

    def __init__(self, base, labels, lay):
        self.base, self.labels, self.lay = base, labels, lay
        self.files, self.anchors = [], set()
        self.wide = True  # tables of the running text overflow into the margins (not on the cheat sheet)

    def path(self, rel):
        p = (self.base / rel).resolve()
        self.files.append(p)
        return p

    def inline(self, text):
        text = re.sub(r"_{4,}", "<!--raw-typst #blank()-->", text)
        text = re.sub(r"<!--\s*(?:rating|note)\s*-->", "<!--raw-typst #ratings()-->", text)
        text = re.sub(r"</?b>", "**", text)
        text = re.sub(r"</?i>", "*", text)
        out = []
        for line in text.split("\n"):
            m = HEADING.match(line)
            if m and len(m.group(1)) >= 2:
                s = slug(plain(m.group(2)))
                if s and s not in self.anchors:
                    self.anchors.add(s)
                    out.append(f'<!--raw-typst #anchor("{s}")-->')
            out.append(line)
        return "\n".join(out)

    def segment(self, lines, questions=True):
        """[(kind, ...)]: md, zone, callout, figure, pagebreak, qblock."""
        nodes, buf, i = [], [], 0

        def flush():
            if any(x.strip() for x in buf):
                nodes.append(("md", list(buf)))
            buf.clear()
        while i < len(lines):
            line = lines[i]
            m = CALLOUT.match(line)
            if m:
                flush()
                kind = render_pdf.CALLOUT_ALIASES.get(m.group(1), m.group(1))
                title = m.group(2).strip() or self.labels.get("callouts", {}).get(kind, "")
                body = []
                i += 1
                while i < len(lines) and lines[i].startswith(">"):
                    body.append(re.sub(r"^ ", "", lines[i][1:]))
                    i += 1
                nodes.append(("callout", kind, title, self.segment(body, questions)))
                continue
            if questions and QUESTION.match(line):
                flush()
                group = [line]
                i += 1
                while i < len(lines) and not re.match(r"^#{1,3}\s", lines[i]) and not PAGEBREAK.match(lines[i]):
                    group.append(lines[i])
                    i += 1
                nodes.append(("qblock", self.segment(group, questions=False)))
                continue
            m = ZONE.match(line)
            if m:
                flush()
                nodes.append(("zone", layout.zone_mm(m.group(1), self.lay)))
            elif PAGEBREAK.match(line):
                flush()
                nodes.append(("pagebreak",))
            elif FIGURE.match(line):
                flush()
                m = FIGURE.match(line)
                nodes.append(("figure", m.group(1), self.path(m.group(2))))
            else:
                buf.append(line)
            i += 1
        flush()
        return keep_zones(nodes)

    def emit(self, nodes, top=True):
        out = []
        for node in nodes:
            kind = node[0]
            if kind == "md":
                text = "\n".join(render_pdf.list_spacing(node[1]))
                code = f"md({tstr(self.inline(text))})"
                if any(SUBQ.match(x) for x in node[1]):
                    code = f"subq({code})"
                out.append(f"wide({code})" if top and self.wide else code)
            elif kind == "zone":
                out.append(f"zone({node[1]})")
            elif kind == "callout":
                out.append(f"callout({tstr(node[1])}, {tstr(node[2])}, {{ {self.emit(node[3], False)} }})")
            elif kind == "figure":
                out.append(f"fig({tstr(node[2].as_posix())}, {tstr(node[1])})")
            elif kind == "pagebreak":
                if top:  # a page break inside a box or a kept group cannot be honoured
                    out.append("pagebreak(weak: true)")
            elif kind == "qblock":
                out.append(f"qblock({{ {self.emit(node[1], False)} }})")
            elif kind == "keep":
                out.append(f"keep({{ {self.emit(node[1], False)} }})")
        return "\n".join(out) if out else "[]"


def keep_zones(nodes):
    """An answer zone stays on the page of what comes just before it (render_pdf.py's `keep`)."""
    out = []
    for node in nodes:
        if node[0] != "zone" or not out or out[-1][0] in ("zone", "keep", "pagebreak"):
            out.append(node)
            continue
        prev = out.pop()
        if prev[0] == "md":
            lines = list(prev[1])
            while lines and not lines[-1].strip():
                lines.pop()
            cut = max((k for k, x in enumerate(lines) if not x.strip()), default=-1)
            head, tail = lines[:cut + 1], lines[cut + 1:]
            if any(x.strip() for x in head):
                out.append(("md", head))
            prev = ("md", tail)
        out.append(("keep", [prev, node]))
    return out


# ---- the document ---------------------------------------------------------------------------------

DEFAULT_SPACING = {"lh": 1.45, "par": 0.25, "li": 0.25, "box": 0.625, "head": 1.125}  # basic.css in em
CAP_HEIGHT = 0.7  # Typst measures the leading from the cap height: leading = line height - this


def settings(lay, skin):
    """The numbers of the page, from layout.py and the skin's stylesheet (one source)."""
    f = layout._skin_facts(skin)
    s, src = lay["settings"], lay["source"]
    support = s["support"]
    w, h = layout.PAGE[support]
    top, side, bottom = layout.TABLET_MARGINS if support == "tablet" else f["margins"]
    if src["density"] == "default":
        lh, par, li, box, head = (DEFAULT_SPACING[k] for k in ("lh", "par", "li", "box", "head"))
    else:
        lh = layout.LINE_HEIGHT[s["density"]]
        par, li, box, head = layout.SPACING[s["density"]]
    size = layout.text_size(lay)
    col, _ = layout.column_mm(lay)
    t = skins.tokens(skin)
    return {
        "page": {"width": w, "height": h, "top": top, "side": side, "bottom": bottom + 4, "fill": t["page-bg"]},
        "size": size, "ratio": size / f["size"], "leading": round(lh - CAP_HEIGHT, 3),
        "gap": {"par": par, "li": li, "box": box, "head": head},
        "col": col, "compact": s["density"] == "compact" and src["density"] != "default",
        "pitch": layout.RULING[s["writing"]] if src["writing"] != "default" else layout.LEGACY_RULING,
        "foot": {"accent": t["footer-accent"], "text": t["footer-text"], "rule": t["footer-rule"],
                 "size": float(t["footer-size"]), "inset": layout.footer_inset(lay) / 72 * 25.4},
    }


def source(meta, sections, base, labels, lay, skin):
    """(Typst source of the whole course, files it refers to)."""
    b = Builder(base, labels, lay)
    cfg = settings(lay, skin)
    hero = b.path(meta["hero"]) if meta.get("hero") else None
    cheat = meta.get("cheat")
    text_x = max(cfg["page"]["side"], round((cfg["page"]["width"] - cfg["col"]) / 2, 2))
    body = []
    side = cfg["page"]["side"]
    current = side
    for n, (title, function, content) in enumerate(sections):
        is_cheat = cheat == str(n)
        after_cheat = cheat is not None and cheat == str(n - 1)
        newpage = (not cfg["compact"]) or n == 0 or is_cheat or after_cheat or bool(render_pdf.BREAK_KEPT.search(title))
        want = side if is_cheat else text_x
        if want != current:
            body.append(f"#set page(margin: (x: {want}mm))")
            current = want
        nodes = b.segment(content.splitlines())
        b.wide = not is_cheat
        if is_cheat:  # two columns, one block per page break
            parts, cur = [], []
            for node in nodes + [("pagebreak",)]:
                if node[0] == "pagebreak":
                    parts.append(f"{{\n{b.emit(cur)}\n}}")
                    cur = []
                else:
                    cur.append(node)
            code = "(" + "".join(x + ", " for x in parts) + ")"
        else:
            code = f"{{\n{b.emit(nodes)}\n}}"
        body.append(f"#section({n}, {tstr(title)}, {tstr(function)}, newpage: {tval(newpage)}, "
                    f"cheat: {tval(is_cheat)}, {code})")
    files = list(b.files)
    roots = [base.resolve()] + [p.parent for p in files]
    root = pathlib.Path(os.path.commonpath([str(r) for r in roots]))

    def rel(p):
        return "/" + p.relative_to(root).as_posix()
    code = "\n".join(body)
    for p in files:  # absolute paths were written while segmenting; make them root-relative
        code = code.replace(tstr(p.as_posix()), tstr(rel(p)))
    cfg.update(
        text_x=text_x,
        labels={"contents": labels["contents"], "section": labels["section"], "page": labels["page"],
                "back": labels["back_to_contents"], "ratings": labels["ratings"]},
        meta={"title": meta.get("title", ""), "subtitle": meta.get("subtitle", ""),
              "kicker": meta.get("kicker", ""), "reader": re.sub(r"</?b>", "**", meta.get("for", "")),
              "footer": meta.get("footer", ""), "lang": meta.get("lang", "en"),
              "hero": rel(hero) if hero else None},
        toc=[{"n": n, "title": t, "function": f} for n, (t, f, _) in enumerate(sections)],
        cheat=int(cheat) if cheat and cheat.isdigit() else -1,
    )
    doc = (PREAMBLE + f"#let cfg = {tval(cfg)}\n" + template(skin) + "\n#show: course\n"
           f"#set page(margin: (x: {side}mm))\n#cover()\n" + code + "\n#report()\n")
    return doc, root


def compile_pdf(doc, root, pdf_path):
    """Compile to a tagged PDF. Returns (error message or '', report dict).

    Not PDF/UA-1: Typst 0.14 refuses a link inside a page artifact, and the footer, an artifact,
    carries the link back to the contents (measured 2026-12-12: "PDF artifacts may not contain
    links"). The PDF stays tagged (structure tree, MarkInfo), with the LaTeX source as the alt
    text of every formula and the caption as the alt text of every figure."""
    typst = compiler()
    kw = dict(root=str(root), font_paths=[str(FONTS_DIR)], ignore_system_fonts=True,
              package_path=str(PACKAGES_DIR))
    data = doc.encode("utf-8")
    try:
        typst.compile(data, output=str(pdf_path), **kw)
        report = json.loads(typst.query(data, "<tc-report>", field="value", one=True, **kw))
    except typst.TypstError as e:
        hints = "; ".join(getattr(e, "hints", []) or [])
        return f"FAILED: {e}" + (f" ({hints})" if hints else ""), {}
    return "", report


def render(md_path, pdf_path, skin=None, options=None, browser=None):
    """Render md_path to pdf_path. Returns (exit code, info dict), like render_pdf.render.
    browser: ignored (the signature of render_pdf.render)."""
    md_path, pdf_path = pathlib.Path(md_path), pathlib.Path(pdf_path)
    if not md_path.is_file():
        print(f"error: source not found: {md_path}")
        return 2, {}
    try:
        meta, sections = render_pdf.read_course(md_path)
    except (OSError, UnicodeDecodeError) as e:
        print(f"error: cannot read {md_path}: {e}")
        return 2, {}
    if not sections:
        print("error: no section found (a section starts with a line `# Title`)")
        return 2, {}
    try:
        lay = layout.resolve(meta, dict(options or {}, skin=skin))
        skin = lay["skin"]
        template(skin)
        compiler()
    except (layout.LayoutError, skins.SkinError, UsageError) as e:
        print(f"error: {e}")
        return 2, {}
    labels = render_pdf.load_labels(meta.get("lang", "en"))
    wrong = [f for _, _, c in sections for f in latex_problems(c)]
    if wrong:
        print(f"FAILED: {len(wrong)} formula(s) in error: {wrong}")
        return 1, {}
    missing = []
    doc, root = source(meta, sections, md_path.resolve().parent, labels, lay, skin)
    for m in re.finditer(r'(?:fig|image)\("(/[^"]+)"', doc):
        if not (root / m.group(1)[1:]).is_file():
            missing.append(m.group(1))
    if missing:
        print(f"FAILED: missing images: {missing}")
        return 1, {}
    problem, report = compile_pdf(doc, root, pdf_path)
    if problem:
        print(problem)
        return 1, {}
    pages = report["pages"]
    per = [(-1, labels["contents"], pages.count(-1))] + [
        (n, sections[n][0], pages.count(n)) for n in range(len(sections))]
    info = {"pages": len(pages), "sections": len(sections), "internal_links": report["links"],
            "per_section": per, "skin": skin, "engine": "typst",
            "layout": dict(lay["settings"], profile=lay["profile"])}
    print(f"written: {pdf_path.name} - {len(pages)} pages, {len(sections)} sections, "
          f"{report['links']} internal links (Typst {TYPST_VERSION})")
    for n, t, c in per:
        print(f"  {'S' + str(n) if n >= 0 else '--'} {t}: {c} page(s)")
    return 0, info


# ---- checks ---------------------------------------------------------------------------------------

def pdf_facts(pdf_path):
    """What the autotest reads back from a PDF (PyMuPDF)."""
    import fitz
    with fitz.open(pdf_path) as doc:
        texts = [p.get_text() for p in doc]
        fonts = {f[3]: f[1] for p in doc for f in p.get_fonts()}  # name: extension ('' = not embedded)
        links = [l for p in doc for l in p.get_links()]
        facts = {"texts": texts, "toc": doc.get_toc(), "fonts": fonts, "links": links,
                 "size_mm": (doc[0].rect.width / 72 * 25.4, doc[0].rect.height / 72 * 25.4),
                 "metadata": doc.metadata or {}, "xmp": doc.get_xml_metadata() or "",
                 "left_mm": min(b[0] for b in doc[0].get_text("blocks")) / 72 * 25.4}
    facts["tagged"] = render_pdf.is_tagged(pdf_path)
    return facts


def page_of(texts, word):
    return next((i for i, t in enumerate(texts) if word in t), -1)


def contract(name, pdf, info, labels, words=()):
    """The parity contract of render_pdf.py, read back from a PDF made by Typst."""
    bad = []
    f = pdf_facts(pdf)
    full = "\n".join(f["texts"])
    if len(f["texts"]) != info["pages"]:
        bad.append(f"{name}: {len(f['texts'])} pages in the PDF, {info['pages']} reported")
    for n, _, count in info["per_section"]:
        for j in range(count):
            want = (f"{labels['section']} {n} - {labels['page']} {j + 1}/{count}" if n >= 0
                    else f"{labels['page']} {j + 1}/{count}")
            if want not in full:
                bad.append(f"{name}: footer missing: {want}")
    if info["internal_links"] <= 0 or not any(l.get("kind") in (1, 4) for l in f["links"]):
        bad.append(f"{name}: no internal link")
    if labels["back_to_contents"] not in full:
        bad.append(f"{name}: contents link label missing")
    if not f["tagged"]:
        bad.append(f"{name}: PDF not tagged")
    if [t[1] for t in f["toc"] if t[0] == 1] != [labels["contents"]] + [f"{n}. {t}" for n, t, _ in info["per_section"] if n >= 0]:
        bad.append(f"{name}: bookmarks {[t[1] for t in f['toc']]}")
    unembedded = [k for k, ext in f["fonts"].items() if ext in ("", "n/a")]
    if unembedded or not any("Atkinson" in k for k in f["fonts"]):
        bad.append(f"{name}: fonts not embedded or Atkinson missing: {list(f['fonts'])}")
    if "@@" in full or "**" in full or "raw-typst" in full:
        bad.append(f"{name}: raw marker left in the text")
    if re.search(r"(?m)^\s*[-*+] ", full):
        bad.append(f"{name}: raw list marker '- ' in the text")
    for w in words:
        if w not in full:
            bad.append(f"{name}: text lost: {w}")
    md = f["metadata"]
    if any("Chrome" in (md.get(k) or "") for k in ("creator", "producer")) or md.get("author"):
        bad.append(f"{name}: identity left in the PDF metadata: {md}")
    return bad, f


def autotest():
    import contextlib
    import io
    import itertools
    import shutil
    bad = []
    try:
        typst = compiler()
    except UsageError as e:
        print(f"AUTOTEST FAILED:\n  {e}")
        return 1
    v = json.loads(typst.query(b'#metadata(str(sys.version)) <v>', "<v>", field="value", one=True))
    if v != TYPST_VERSION:
        bad.append(f"Typst {v} found, {TYPST_VERSION} pinned (pip install typst=={TYPST_PY})")
    for name, version in PACKAGES.items():
        d = PACKAGES_DIR / "preview" / name / version
        if not (d / "typst.toml").is_file() or not (d / "LICENSE").is_file():
            bad.append(f"package {name} {version} or its licence missing from {PACKAGES_DIR}")
    for font in ("Regular", "Bold", "Italic", "BoldItalic"):
        if not (FONTS_DIR / f"AtkinsonHyperlegible-{font}.ttf").is_file():
            bad.append(f"font AtkinsonHyperlegible-{font}.ttf missing")
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "figures").mkdir()
        (d / "figures" / "square.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40"><rect width="40" height="40" fill="#4e79a7"/></svg>',
            encoding="utf-8")
        words = {"lists": ("alpha", "beta", "gamma", "delta", "numbered", "one", "step", "straight after a figure",
                           "straight after a page break", "Right after the box"),
                 "figure_para": ("Bold paragraph straight after the figure", "list item one", "list item two"),
                 "question": ("Question 9", "Le cas", "donnée deux", "(a) Classe", "(b) Nomme", "Question 10")}
        for lang, text in render_pdf.COURSES.items():
            src, pdf = d / f"{lang}.md", d / f"{lang}.pdf"
            src.write_text(text, encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                code, info = render(src, pdf)
            if code != 0:
                bad.append(f"{lang}: render failed with code {code}")
                continue
            b, f = contract(lang, pdf, info, render_pdf.load_labels(lang), words.get(lang, ()))
            bad += b
            if lang == "question":  # a question, its case and its first zone never split
                q, a = page_of(f["texts"], "Question 9"), page_of(f["texts"], "(a) Classe")
                if q != a:
                    bad.append(f"question: title on page {q + 1}, sub-question (a) on page {a + 1}")
        # The skins course: every feature, the measure, the cheat sheet.
        src = d / "skins.md"
        src.write_text(render_pdf.SKINS_COURSE, encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            code, info = render(src, d / "skins.pdf", "basic")
        if code != 0:
            bad.append(f"skins course: render failed with code {code}")
        else:
            b, _ = contract("skins course", d / "skins.pdf", info, render_pdf.load_labels("en"),
                            ("Question 1", "(a) Compute", "Pitfall", "For the person helping", "Again", "Cheat"))
            bad += b
            measure = render_pdf.line_measure(d / "skins.pdf")
            if not 45 <= measure <= 70:
                bad.append(f"skins course: {measure:.0f} characters per line, outside 45-70")
        # Usage errors: a skin without template, an unknown skin, an invalid setting; a broken link.
        for skin_name, want in (("clean", 2), ("nope", 2)):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                code, _ = render(src, d / "x.pdf", skin_name)
            if code != want:
                bad.append(f"skin {skin_name}: exit {code}, want {want}")
            if skin_name == "clean" and "chromium" not in out.getvalue():
                bad.append("a skin without template must point to the Chromium engine")
        broken = d / "broken.md"
        broken.write_text(render_pdf.COURSES["en"].replace("(#s1)", "(#nowhere)"), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            code, _ = render(broken, d / "broken.pdf")
        if code != 1:
            bad.append(f"an internal link without target gave exit {code}, want 1")
        latex = d / "latex.md"
        latex.write_text(render_pdf.COURSES["en"].replace("$a^2 + b^2 = c^2$", "$\\frac{a$"), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            code, _ = render(latex, d / "latex.pdf")
        if code != 1:
            bad.append(f"a LaTeX error gave exit {code}, want 1")
        # The layout grid of the basic skin.
        pages = {}
        for sup, size, den in itertools.product(layout.AXES["support"], layout.AXES["size"], layout.AXES["density"]):
            tag = f"basic/{sup}/{size}/{den}"
            pdf = d / "grid.pdf"
            with contextlib.redirect_stdout(io.StringIO()):
                code, info = render(src, pdf, "basic", {"support": sup, "size": size, "density": den})
            if code != 0:
                bad.append(f"layout {tag}: render failed with code {code}")
                continue
            pages[(sup, size, den)] = info["pages"]
            measure = render_pdf.line_measure(pdf)
            if not 45 <= measure <= 70:
                bad.append(f"layout {tag}: {measure:.0f} characters per line, outside 45-70")
            if sup == "tablet" and size == "12" and den == "standard":
                f = pdf_facts(pdf)
                w, h = f["size_mm"]
                if abs(w - 180) > 1 or abs(h - 240) > 1:
                    bad.append(f"layout {tag}: tablet page {w:.0f} x {h:.0f} mm, want 180 x 240")
                if f["left_mm"] > 12:
                    bad.append(f"layout {tag}: the cover starts {f['left_mm']:.0f} mm from the edge")
        airy, compact = pages.get(("paper", "12", "airy")), pages.get(("paper", "12", "compact"))
        if airy and compact and not compact < airy:
            bad.append(f"layout: compact ({compact} pages) not shorter than airy ({airy})")
        # The public example, in the basic skin.
        example = SKILL / "examples" / "ddd-en" / "Components" / "course.md"
        if example.is_file():
            with contextlib.redirect_stdout(io.StringIO()):
                code, info = render(example, d / "ddd.pdf", "basic")
            if code != 0:
                bad.append(f"example ddd-en: render failed with code {code}")
            else:
                b, _ = contract("example ddd-en", d / "ddd.pdf", info, render_pdf.load_labels("en"))
                bad += b
                measure = render_pdf.line_measure(d / "ddd.pdf")
                if not 45 <= measure <= 70:
                    bad.append(f"example ddd-en: {measure:.0f} characters per line, outside 45-70")
        shutil.rmtree(d / "figures", ignore_errors=True)
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print(f"autotest: ok (Typst {TYPST_VERSION}, cmarker {PACKAGES['cmarker']}, mitex {PACKAGES['mitex']})")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    try:
        args = drop_offline(args)
        skin, args = skins.pop_skin_arg(args)
        if skin:
            skins.resolve(skin)
        options, args = layout.pop_layout_args(args)
    except (skins.SkinError, layout.LayoutError, UsageError) as e:
        print(f"error: {e}")
        return 2
    if args == ["--autotest"]:
        return autotest()
    if len(args) != 2 or args[0].startswith("-"):
        print(__doc__)
        return 2
    return render(args[0], args[1], skin, options)[0]


def drop_offline(argv):
    """--offline-assets <folder> means nothing to Typst: accepted for the same interface, ignored."""
    out, i = [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--offline-assets":
            if i + 1 >= len(argv):
                raise UsageError("--offline-assets needs a folder")
            i += 2
            continue
        if a.startswith("--offline-assets="):
            i += 1
            continue
        out.append(a)
        i += 1
    return out


if __name__ == "__main__":
    sys.exit(main())
