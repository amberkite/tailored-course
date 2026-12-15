#!/usr/bin/env python3
"""Render a course written in Markdown to an A4 PDF with Typst, one pagination per section.

The Typst engine of render_pdf.py: same source format, same options, same exit codes; no browser.
Typst lays out the page, numbers the pages per section, writes the bookmarks, the internal links
and a PDF/UA-1 file (tagged, checked by the compiler) in one pass.

Self-contained script: standard library and the `typst` Python package (bindings of the Typst
compiler, pinned in requirements.txt: one wheel per system, no binary to install apart), plus
`layout.py`, `skins.py`, `autolinks.py` and `render_pdf.py` (source reader, labels, automatic links)
from the same skill. It imports
nothing from any other skill or project. PyMuPDF is used by the autotest only.

Usage:
    python3 render_typst.py <source.md> <output.pdf> [--skin <name>] [--profile <name>]
        [--support paper|tablet] [--size 10|10.5|12|13|14] [--density airy|standard|compact|dense]
        [--writing small|normal|large] [--offline-assets <folder>] [--defaults]
    python3 render_typst.py --autotest
    python3 render_typst.py --parity      (Typst against Chromium, every skin; needs Playwright)

Same options as render_pdf.py (see its help), the same refusal of a source that names neither
`skin:` nor `profile:` (exit 2, unless --defaults). --offline-assets is accepted and ignored: Typst
needs no CDN. Every skin has its Typst template, ../skins/<name>.typ (its theme), completed by
../skins/_common.typ (the functions shared by every skin). A skin without template would be a
usage error (exit 2) that names the Chromium engine as the way out (`render_pdf.py --engine chromium`).

Offline by construction: Markdown goes through the Typst package cmarker, LaTeX through mitex;
both ship in ../assets/typst-packages/ (with their licences) and are loaded from there, never from
packages.typst.org. The text fonts (TeX Gyre Heros, Atkinson Hyperlegible) and the symbols of the
box titles (Noto Emoji, monochrome) ship in ../assets/fonts/ (SOURCES.txt); the maths font (New
Computer Modern Math) is embedded in Typst. System fonts are ignored, so the PDF is the same on
macOS, Linux and Windows. A LaTeX macro that mitex does not know stops with exit 1 (mitex would
print it as plain text).

Page attribution: a page belongs to the section that runs at its top (in compact density a
section that starts in the middle of a page leaves that page to the one before).

Exit codes: 0 success, 1 rendering or check failure (LaTeX error, missing image, internal link
without target, unknown LaTeX macro, malformed `links` pair or unknown target, failed autotest),
2 usage error (bad arguments, unreadable or empty source, skin without Typst template, `typst`
package missing, bad `autolinks:` value).
"""
import html
import json
import os
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import autolinks  # noqa: E402  (the anchor marker, slug and plain shared with the automatic links)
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
PACKAGES = {"cmarker": "0.1.8", "mitex": "0.2.8", "droplet": "0.3.1"}
MITEX_SPEC = PACKAGES_DIR / "preview" / "mitex" / PACKAGES["mitex"] / "specs" / "latex" / "standard.typ"
MITEX_BUILTIN = {"left", "right", "begin", "end"}  # parsed by mitex itself, not in its spec
FONTS = {"TeX Gyre Heros": "texgyreheros-regular.otf", "TeX Gyre Termes": "texgyretermes-regular.otf",
         "Atkinson Hyperlegible": "AtkinsonHyperlegible-Regular.ttf",
         "Noto Emoji": "NotoEmoji.ttf"}
TYPST_FONTS = ("NewCMMath", "DejaVuSansMono")  # embedded in Typst: formulas, code
PREAMBLE = ('#import "@preview/cmarker:{cmarker}"\n#import "@preview/mitex:{mitex}": mitex\n'
            '#import "@preview/droplet:{droplet}": dropcap\n'.format(**PACKAGES))

QUESTION = re.compile(r"^###\s+(Question|Exercice|Exercise|Quiz|Q\d)", re.I)
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
SUBQ = re.compile(r"^\s*[-*+]\s+\*\*\([a-z0-9]{1,2}\)", re.I)
LABEL_AT = re.compile(r"^(?:>\s?)*(?:<!--.*?-->)?\*\*([^*\n]+)\*\*")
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


def mitex_commands():
    """The LaTeX commands and environments mitex knows: the keys of its standard spec."""
    text = MITEX_SPEC.read_text(encoding="utf-8")
    body = text[text.index(") = process-spec(("):text.index("// export:")]
    return set(re.findall(r'(?m)^  "?([A-Za-z@][A-Za-z@*]*)"?\s*:', body)) | MITEX_BUILTIN


# LaTeX that KaTeX reads and mitex 0.2.8 does not, rewritten to an equivalent that mitex reads:
# \overparen{AB} (an arc, French geometry) and alignat (aligned with a column count).
_REWRITES = (
    (re.compile(r"\\overparen\b"), r"\\overset{\\frown}"),
    (re.compile(r"\\begin\{alignat\*?\}\{\d+\}"), r"\\begin{aligned}"),
    (re.compile(r"\\end\{alignat\*?\}"), r"\\end{aligned}"),
)


def rewrite_latex(md_text):
    """The course text with the formulas that mitex cannot read rewritten (_REWRITES); the rest unchanged."""
    def one(m):
        f = m.group(0)
        for rx, to in _REWRITES:
            f = rx.sub(to, f)
        return f
    return re.sub(r"\$\$(.+?)\$\$|\$([^$\n]+?)\$", one, md_text, flags=re.S)


def unknown_macros(md_text, known=None):
    """LaTeX commands or environments of the formulas that mitex does not know (sorted)."""
    known = known or mitex_commands()
    out = set()
    for m in re.finditer(r"\$\$(.+?)\$\$|\$([^$\n]+?)\$", md_text, flags=re.S):
        f = m.group(1) or m.group(2)
        out |= {"\\" + c for c in re.findall(r"\\([A-Za-z]+)", f) if c not in known}
        out |= {"{" + e + "}" for e in re.findall(r"\\begin\{([^}]*)\}", f) if e not in known}
    return sorted(out)


class UsageError(Exception):
    """A skin without Typst template, or the typst package missing."""


def template(skin):
    path = SKINS_DIR / f"{skin}.typ"
    if skin.startswith("_") or not path.is_file():
        have = ", ".join(sorted(p.stem for p in SKINS_DIR.glob("*.typ") if not p.stem.startswith("_")))
        raise UsageError(f"skin '{skin}' has no Typst template yet (skins with one: {have}); "
                         "use the Chromium engine: render_pdf.py --engine chromium")
    tokens = SKINS_DIR / "tokens" / f"{skin}.typ"  # `tok`, generated from tokens/<skin>.json (tools/tokens)
    if not tokens.is_file():
        raise UsageError(f"skin '{skin}' has no generated tokens (skins/tokens/{skin}.typ); run the build of tools/tokens")
    return "\n".join(f.read_text(encoding="utf-8") for f in (tokens, path, SKINS_DIR / "_common.typ"))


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

# The anchor of a heading (as render_pdf.py's page computes it) and its text as the browser shows it:
# one definition, in autolinks.py, which links to the same anchors.
slug, plain = autolinks.slug, autolinks.plain


INLINE_MATH = re.compile(r"(?<![\\$])\$(?!\$)([^$\n]+?)\$(?!\$)")
DISPLAY_MATH = re.compile(r"\$\$(.+?)\$\$", re.S)
MATHY = re.compile(r"[=+\-^_\\<>]")
DECIMAL = re.compile(r"(?<=\d)(?:\{,\}|\\text\{,\}|,\\!)(?=\d)")
DEC = "\\mathord{,}"
BARE_DECIMAL = re.compile(r"(?<=\d),(?=\d)")


def tidy_math(text, lang="en"):
    """Inline formulas as Typst reads them (first real test, 2026-12-13):
    - a space after the opening or before the closing `$` (`$a = $ ____`) left the formula as raw text:
      it is removed when the formula holds an operator or a backslash (so "$5 and $6" stays text);
    - a decimal comma written `{,}`, `\\text{,}` or `,\\!` came out "2, 5" or over the 5: it becomes
      `\\mathord{,}` (a comma with no space, as KaTeX prints `{,}`);
      in French, a bare `2,5` too (French writes coordinates with ";")."""
    def one(m):
        inner = m.group(1)
        if inner != inner.strip() and not MATHY.search(inner):
            return m.group(0)
        inner = DECIMAL.sub(lambda _m: DEC, inner.strip())
        if lang.startswith("fr"):
            inner = BARE_DECIMAL.sub(lambda _m: DEC, inner)
        return f"${inner}$"

    def display(m):
        inner = DECIMAL.sub(lambda _m: DEC, m.group(1))
        return "$$" + (BARE_DECIMAL.sub(lambda _m: DEC, inner) if lang.startswith("fr") else inner) + "$$"
    text = autolinks.sub_outside_code(DISPLAY_MATH, display, text)
    return autolinks.sub_outside_code(INLINE_MATH, one, text)


class Builder:
    """Turns the Markdown of the sections into Typst code; collects the files it refers to."""

    def __init__(self, base, labels, lay, dropcap=False):
        self.base, self.labels, self.lay = base, labels, lay
        self.dropcap = dropcap  # the skin sets a dropped capital on the first paragraph of each section
        self.files, self.anchors = [], set()
        self.wide = True  # tables of the running text overflow into the margins (not on the cheat sheet)
        self.level = 1  # structural level of the last heading of the section (PDF/UA: no level skipped)

    def path(self, rel):
        p = (self.base / rel).resolve()
        self.files.append(p)
        return p

    def inline(self, text):
        text = tidy_math(text, getattr(self, "lang", "en"))
        text = re.sub(r"_{4,}", "<tcblank>", text)
        def ctx(m):  # what a screen reader says with the boxes: the table cell, else the item label
            return html.escape((m.group(1) or "").strip(" |"), quote=True)
        text = re.sub(r"<!--\s*(?:rating|note):\s*short\s*(\|[^>]*?)?-->", lambda m: f'<tcratingsshort ctx="{ctx(m)}">', text)
        text = re.sub(r"<!--\s*yesno\s*(\|[^>]*?)?-->", lambda m: f'<tcyesno ctx="{ctx(m)}">', text)
        text = "\n".join(re.sub(r"<!--\s*(?:rating|note)\s*-->", lambda m, l=line: '<tcratings ctx="{}">'.format(
            html.escape(re.sub(r"[*_`]", "", (LABEL_AT.match(l) or [None, ""])[1]).strip(" .:"), quote=True)), line)
            for line in text.split("\n"))
        text = re.sub(r"</?b>", "**", text)
        text = re.sub(r"</?i>", "*", text)
        text = autolinks.sub_outside_code(autolinks.ANCHOR, self.hand_anchor, text)
        out = []
        for line in text.split("\n"):
            m = HEADING.match(line)
            if m and len(m.group(1)) >= 2:
                s = slug(plain(m.group(2)))
                # Markers travel as custom HTML tags that skins/_common.typ maps to Typst functions
                # (cmarker `html:`); raw Typst from the course is refused (`raw-typst: false`). A blank
                # line follows, or the HTML block would swallow the heading.
                marks = ""
                if s and s not in self.anchors:
                    self.anchors.add(s)
                    marks += f'<tcanchor name="{s}">'
                # The tag level never skips one (PDF/UA-1); the look keeps the level of the source.
                seen = len(m.group(1))
                self.level = min(seen, self.level + 1)
                out += [marks + f'<tclook level="{seen}">', ""]
                line = "#" * self.level + line[len(m.group(1)):]
            out.append(line)
        return "\n".join(out)

    def hand_anchor(self, m):
        """`<!-- anchor: name -->` (a bold label's anchor, autolinks.py) as the anchor tag; once per name."""
        if m.group(1) in self.anchors:
            return ""
        self.anchors.add(m.group(1))
        return f'<tcanchor name="{m.group(1)}">'

    def segment(self, lines, questions=True):
        """[(kind, ...)]: md, zone, callout, figure, pagebreak, qblock."""
        nodes, buf, i = [], [], 0
        lines = split_zones(lines)

        def flush():
            if any(x.strip() for x in buf):
                nodes.append(("md", list(buf)))
            buf.clear()
        while i < len(lines):
            line = lines[i]
            h, lab = HEADING.match(line), LABEL_AT.match(line)
            if h or lab:  # what a screen reader says with the next answer zone
                self.ctx = re.sub(r"\[([^\]]*)\]\([^)]*\)|[*_`]", r"\1", (h.group(2) if h else lab.group(1))).strip(" .:")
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
                nodes.append(("zone", layout.zone_mm(m.group(1), self.lay), getattr(self, "ctx", "")))
            elif PAGEBREAK.match(line):
                flush()
                nodes.append(("pagebreak",))
            elif FIGURE.match(line):
                flush()
                m = FIGURE.match(line)
                nodes.append(("figure", m.group(1), self.path(m.group(2)), False))
            elif render_pdf.WIDE_FIGURE.match(line) and i + 1 < len(lines) and FIGURE.match(lines[i + 1]):
                flush()  # `<!-- figure: wide -->` just before a figure: it takes the full text width
                m = FIGURE.match(lines[i + 1])
                nodes.append(("figure", m.group(1), self.path(m.group(2)), True))
                i += 1
            else:
                buf.append(line)
            i += 1
        flush()
        return keep_zones(nodes)

    PLAIN = re.compile(r"^[A-Za-zÀ-ÖØ-öø-ÿ]{2}")

    def lead(self, nodes):
        """The nodes of a section with its first paragraph of plain running text (no heading, list,
        quote, table, label, formula or marker) cut out as ("lead", lines), for a dropped capital."""
        if not self.dropcap:
            return nodes
        for i, node in enumerate(nodes):
            if node[0] != "md":
                continue
            lines = node[1]
            for k, line in enumerate(lines):
                if (k == 0 or not lines[k - 1].strip()) and self.PLAIN.match(line):
                    e = k
                    while e < len(lines) and lines[e].strip():
                        e += 1
                    before, par, after = lines[:k], lines[k:e], lines[e:]
                    parts = ([("md", before)] if any(x.strip() for x in before) else []) + [("lead", par)]
                    parts += [("md", after)] if any(x.strip() for x in after) else []
                    return list(nodes[:i]) + parts + list(nodes[i + 1:])
        return nodes

    def emit(self, nodes, top=True, first=False):
        out = []
        if first:
            nodes = self.lead(nodes)
        for node in nodes:
            kind = node[0]
            if kind == "lead":
                code = f"lead(md({tstr(self.inline(chr(10).join(node[1])))}))"
                out.append(f"wide({code})" if top and self.wide else code)
            elif kind == "md" and LABEL_ONLY.match(node[1][0] if node[1] else "") and any(x.strip() for x in node[1][1:]):
                # a label alone on its line ("**Exercise 2.**" then its list) never ends a page:
                # it is sticky, kept with what follows (first real test: a label alone at the foot of a page)
                head = f"block(sticky: true, md({tstr(self.inline(node[1][0]))}))"
                out.append(f"wide({head})" if top and self.wide else head)
                out.append(self.emit([("md", node[1][1:])], top))
            elif kind == "md":
                text = "\n".join(render_pdf.list_spacing(node[1]))
                code = f"md({tstr(self.inline(text))})"
                if any(SUBQ.match(x) for x in node[1]):
                    code = f"subq({code})"
                out.append(f"wide({code})" if top and self.wide else code)
            elif kind == "zone":
                out.append(f"zone({node[1]}, ctx: {tstr(node[2] if len(node) > 2 else '')})")
            elif kind == "callout":
                title = node[2]
                # a formula in a box title is read as Markdown with its maths, not printed as LaTeX
                head = f"md({tstr(self.inline(title))})" if "$" in title else tstr(title)
                out.append(f"callout({tstr(node[1])}, {head}, {{ {self.emit(node[3], False)} }})")
            elif kind == "figure":
                wide = ", wide: true" if node[3] else ""
                out.append(f"fig({tstr(node[2].as_posix())}, {tstr(node[1])}{wide})")
            elif kind == "pagebreak":
                if top:  # a page break inside a box or a kept group cannot be honoured
                    out.append("pagebreak(weak: true)")
            elif kind == "qblock":
                out.append(f"qblock({{ {self.emit(node[1], False)} }})")
            elif kind == "keep":
                out.append(f"keep({{ {self.emit(node[1], False)} }})")
        return "\n".join(out) if out else "[]"


LABEL_ONLY = re.compile(r"^\s*\*\*[^*\n]{1,60}\*\*\s*$")
INLINE_ZONE = re.compile(r"<!--\s*zone:\s*\d+\s*-->")


def split_zones(lines):
    """A zone marker at the end of a line of text (`... de botte. <!-- zone: 2 -->`) gets a line of its
    own, as render_pdf.py draws it: after the text, at full width."""
    out = []
    for line in lines:
        m = INLINE_ZONE.search(line)
        if m and line.strip() != m.group(0):
            prefix = re.match(r"^(>\s?)*", line).group(0)
            before, after = line[:m.start()].rstrip(), line[m.end():].strip()
            out += [before, prefix + m.group(0).strip()] + ([prefix + after] if after else [])
            continue
        out.append(line)
    return out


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

# Default density: line height and the space between blocks (em) of each stylesheet (p, li,
# .callout and h2 margins, px converted at the skin's body size; collapsed margins as in CSS).
DEFAULT_SPACING = {
    "basic": {"lh": 1.45, "par": 0.25, "li": 0.25, "box": 0.625, "head": 1.125},
    "clean": {"lh": 1.47, "par": 0.31, "li": 0.31, "box": 0.625, "head": 1.25},
    "encre": {"lh": 1.3, "par": 0.19, "li": 0.19, "box": 0.5, "head": 0.875},
    "lisible": {"lh": 1.5, "par": 0.58, "li": 0.35, "box": 0.69, "head": 1.27},
}
# A line box as in CSS: `line-height` em tall, the baseline placed as for a font whose ascent and
# descent sum to 1 em (Helvetica: 0.77 + 0.23); the half-leading goes above and below. Typst then
# needs no leading: every line, heading or table cell is as tall as in the browser.
ASCENT = 0.77


def hex_colour(css):
    """A CSS colour of the skin tokens as #rrggbb (Typst's rgb() reads hex only)."""
    css = css.strip()
    m = re.fullmatch(r"rgb\(\s*([\d.]+%?)[\s,]+([\d.]+%?)[\s,]+([\d.]+%?)\s*\)", css)
    if not m:
        return css
    def byte(v):
        return round(float(v[:-1]) * 2.55) if v.endswith("%") else round(float(v))
    return "#" + "".join(f"{byte(v):02x}" for v in m.groups())


def settings(lay, skin):
    """The numbers of the page, from layout.py and the skin's stylesheet (one source)."""
    f = layout._skin_facts(skin)
    s, src = lay["settings"], lay["source"]
    support = s["support"]
    w, h = layout.PAGE[support]
    top, side, bottom = layout.margins(lay)
    if src["density"] == "default":
        sp = DEFAULT_SPACING.get(skin, DEFAULT_SPACING["basic"])
        lh, par, li, box, head = (sp[k] for k in ("lh", "par", "li", "box", "head"))
    else:
        lh = layout.LINE_HEIGHT[s["density"]]
        par, li, box, head = layout.SPACING[s["density"]]
    size = layout.text_size(lay)
    col, _ = layout.column_mm(lay)
    t = skins.tokens(skin)
    return {
        "page": {"width": w, "height": h, "top": top, "side": side, "bottom": bottom + 4, "fill": t["page-bg"]},
        "size": size, "ratio": size / f["size"], "line": {"top": round(ASCENT + (lh - 1) / 2, 3), "bottom": round(1 - ASCENT + (lh - 1) / 2, 3)},
        "gap": {"par": par, "li": li, "box": box, "head": head},
        "col": col, "compact": layout.chained(lay), "figwide": round(layout.body_mm(lay) * layout.WIDE_FIGURE_HEIGHT, 2),
        "pitch": layout.RULING[s["writing"]] if src["writing"] != "default" else layout.LEGACY_RULING,
        "foot": {"accent": hex_colour(t["footer-accent"]), "text": hex_colour(t["footer-text"]),
                 "rule": hex_colour(t["footer-rule"]),
                 "size": float(t["footer-size"]), "inset": layout.footer_inset(lay) / 72 * 25.4},
    }


def skin_has_dropcap(skin):
    """True when the skin's theme sets `dropcap:` (a dropped capital opens each section)."""
    p = SKINS_DIR / f"{skin}.typ"
    return p.is_file() and re.search(r"^\s*dropcap:", p.read_text(encoding="utf-8"), re.M) is not None


def source(meta, sections, base, labels, lay, skin):
    """(Typst source of the whole course, files it refers to)."""
    b = Builder(base, labels, lay, dropcap=skin_has_dropcap(skin))
    b.lang = meta.get("lang", "en")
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
        b.level = 1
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
            code = f"{{\n{b.emit(nodes, first=True)}\n}}"
        body.append(f"#section({n}, {tstr(title)}, {tstr(function)}, newpage: {tval(newpage)}, "
                    f"cheat: {tval(is_cheat)}, {code})")
    files = list(b.files)
    roots = [base.resolve()] + [p.parent for p in files]
    try:
        root = pathlib.Path(os.path.commonpath([str(r) for r in roots]))
    except ValueError:  # Windows: a figure on another drive than the course
        raise UsageError("the course and its figures are on different drives; "
                         "move the figures next to the course") from None

    def rel(p):
        return "/" + p.relative_to(root).as_posix()
    code = "\n".join(body)
    for p in files:  # absolute paths were written while segmenting; make them root-relative
        code = code.replace(tstr(p.as_posix()), tstr(rel(p)))
    own, own_size = render_pdf.footer_fit(meta, skin, lay, labels, cfg["foot"]["size"])
    cfg["foot"].update(own=own_size, chain=[n for n, _ in render_pdf.footer_chain(skin)])
    cfg.update(
        text_x=text_x,
        labels={"contents": labels["contents"], "section": labels["section"], "page": labels["page"],
                "ratings": labels["ratings"], "ratings_short": labels.get("ratings_short", {}),
                "yesno": labels.get("yesno", {})},
        meta={"title": meta.get("title", ""), "subtitle": meta.get("subtitle", ""),
              "kicker": meta.get("kicker", ""), "reader": re.sub(r"</?b>", "**", meta.get("for", "")),
              "footer": own, "lang": meta.get("lang", "en"),
              "hero": rel(hero) if hero else None},
        toc=[{"n": n, "title": t, "function": f} for n, (t, f, _) in enumerate(sections)],
        cheat=int(cheat) if cheat and cheat.isdigit() else -1,
    )
    doc = (PREAMBLE + f"#let cfg = {tval(cfg)}\n" + template(skin) + "\n#show: course\n"
           f"#set page(margin: (x: {side}mm))\n#cover()\n" + code + "\n#report()\n")
    return doc, root


def footer_fit(text, skin, lay, labels, size):
    """(text, size) of the course's footer text: render_pdf.fit_footer, with the widths Typst measures
    in the footer's font chain (one query). Both engines call it, so both print the same text at the
    same size."""
    typst = compiler()
    E = render_pdf.ELLIPSIS
    right = f"{labels['section']} 99 - {labels['page']} 99/99"
    probes = list(dict.fromkeys([text, right, labels["back_to_contents"]]
                                + [text[:k].rstrip() + E for k in range(len(text) + 1)]))
    chain = [n for n, _ in render_pdf.footer_chain(skin)]
    doc = (f"#set text(font: {tval(chain)}, fallback: false, size: 10pt, tracking: 0pt, spacing: 100%)\n"
           f"#let probes = {tval(probes)}\n"
           "#context [#metadata(probes.map(t => measure(text(t)).width.pt())) <w>]\n")
    widths = json.loads(typst.query(doc.encode("utf-8"), "<w>", field="value", one=True,
                                    font_paths=[str(FONTS_DIR)], ignore_system_fonts=True))
    at10 = dict(zip(probes, widths))

    def width(t, s):
        return at10[t] * s / 10
    return render_pdf.fit_footer(text, render_pdf.footer_room(lay, labels, size, width), size, width)


def compile_pdf(doc, root, pdf_path):
    """Compile to a PDF/UA-1 file. Returns (error message or '', report dict).

    Typst checks the standard while it writes and refuses what breaks it (a link in a page
    artifact, a figure without alt text...): the footer carries no link, the bookmarks and the
    contents lead to the sections. Every formula has its LaTeX source as alt text, every figure
    its caption."""
    typst = compiler()
    kw = dict(root=str(root), font_paths=[str(FONTS_DIR)], ignore_system_fonts=True,
              package_path=str(PACKAGES_DIR))
    data = doc.encode("utf-8")
    try:
        typst.compile(data, output=str(pdf_path), pdf_standards=["ua-1"], **kw)
        report = json.loads(typst.query(data, "<tc-report>", field="value", one=True, **kw))
        report["boxes"] = json.loads(typst.query(data, "<tc-box>", field="value", **kw))
        report["zones"] = json.loads(typst.query(data, "<tc-zone>", field="value", **kw))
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
    code, sections = render_pdf.link_course(meta, sections)
    if code:
        return code, {}
    try:
        lay = layout.resolve(meta, dict(options or {}, skin=skin))
        skin = lay["skin"]
        template(skin)
        compiler()
    except (layout.LayoutError, skins.SkinError, UsageError) as e:
        print(f"error: {e}")
        return 2, {}
    if not meta.get("title", "").strip():  # PDF/UA-1 needs a document title: the first section, else the file name
        meta["title"] = plain(sections[0][0]).strip() or md_path.stem
    labels = render_pdf.load_labels(meta.get("lang", "en"))
    sections = [(t, k, rewrite_latex(c)) for t, k, c in sections]
    wrong = [f for _, _, c in sections for f in latex_problems(c)]
    if wrong:
        print(f"FAILED: {len(wrong)} formula(s) in error: {wrong}")
        return 1, {}
    unknown = sorted({u for _, _, c in sections for u in unknown_macros(c)})
    if unknown:
        print(f"FAILED: LaTeX macro(s) unknown to mitex, the Typst LaTeX reader: {', '.join(unknown)} "
              "(rewrite the formula with supported commands, or render with --engine chromium)")
        return 1, {}
    missing = []
    try:
        doc, root = source(meta, sections, md_path.resolve().parent, labels, lay, skin)
    except UsageError as e:
        print(f"FAILED: {e}")
        return 1, {}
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
    boxes, zones = report.get("boxes", []), report.get("zones", [])
    try:  # boxes to tick and zones to type in, as form fields; open on the bookmarks (pdf_fields.py)
        import pdf_fields
        pdf_fields.add_fields(pdf_path, boxes, pdf_path, meta.get("lang", "en"), zones=zones)
    except ImportError:
        print("advice: the Python package `pypdf` is missing (pip install -r requirements.txt): "
              "the boxes and zones are drawn, not to fill on the screen; the render goes on")
    pages = report["pages"]
    per = [(-1, labels["contents"], pages.count(-1))] + [
        (n, sections[n][0], pages.count(n)) for n in range(len(sections))]
    info = {"pages": len(pages), "sections": len(sections), "internal_links": report["links"], "boxes": len(boxes), "zones": len(zones),
            "per_section": per, "skin": skin, "engine": "typst",
            "layout": dict(lay["settings"], profile=lay["profile"]), "advice": list(lay["notes"])}
    print(f"written: {pdf_path.name} - {len(pages)} pages, {len(sections)} sections, "
          f"{report['links']} internal links (Typst {TYPST_VERSION})")
    for n, t, c in per:
        print(f"  {'S' + str(n) if n >= 0 else '--'} {t}: {c} page(s)")
    for line in lay["notes"]:  # also in the output, next to the stderr line from layout.resolve()
        print(line)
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


SKIN_FONT = {"basic": "TeXGyreHeros", "clean": "TeXGyreHeros", "encre": "TeXGyreHeros",
             "lisible": "AtkinsonHyperlegible"}
ALLOWED_FONTS = ("TeXGyreHeros", "TeXGyreTermes", "AtkinsonHyperlegible", "NotoEmoji") + TYPST_FONTS


def is_pdf_ua(facts):
    """The PDF declares PDF/UA-1 (XMP pdfuaid:part 1) and is tagged."""
    return facts["tagged"] and re.search(r"pdfuaid:part(?:>|=\")\s*1", facts["xmp"]) is not None


def contract(name, pdf, info, labels, words=(), skin="basic"):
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
    if not is_pdf_ua(f):
        bad.append(f"{name}: not PDF/UA-1 (tagged {f['tagged']}, no pdfuaid in the XMP)")
    if [t[1] for t in f["toc"] if t[0] == 1] != [labels["contents"]] + [f"{n}. {t}" for n, t, _ in info["per_section"] if n >= 0]:
        bad.append(f"{name}: bookmarks {[t[1] for t in f['toc']]}")
    names = [k.split("+")[-1] for k in f["fonts"]]
    unembedded = [k for k, ext in f["fonts"].items() if ext in ("", "n/a")]
    stray = [k for k in names if not k.startswith(ALLOWED_FONTS)]
    if unembedded or stray or not any(k.startswith(SKIN_FONT.get(skin, "")) for k in names):
        bad.append(f"{name}: fonts not embedded {unembedded}, outside the shipped set {stray} "
                   f"(a glyph the skin's fonts lack falls back to them), or {SKIN_FONT.get(skin)} missing")
    if "@@" in full or "**" in full or "raw-typst" in full or "<!--" in full or "<tc" in full:
        bad.append(f"{name}: raw marker left in the text")
    if re.search(r"(?m)^\s*[-*] ", full):  # not "+": the text of an SVG figure may start with it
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
    lab = render_pdf.load_labels("fr")
    boxed = render_pdf.fill_boxes([("S", "", "| Question | Ma note avant | J'ai progressé ? | Notion |\n|---|---|---|---|\n"
                                         "| Q1 | | | x |\n| Q2 | <!-- rating --> | non | |\n\nSuite")], lab)
    want = ("| Q1 | <!-- rating: short | Q1 · Ma note avant --> | <!-- yesno | Q1 · J'ai progressé ? --> | x |\n"
            "| Q2 | <!-- rating: short | Q2 · Ma note avant --> | non |  |\n\n"
            f"*{lab['boxes']['legend']}*\n\nSuite")
    if want not in boxed[0][2] or render_pdf.fill_boxes(boxed, lab) != boxed:
        bad.append(f"boxes in tables: {boxed[0][2]!r}")
    # formulas Typst misread on the first real test: a space inside the dollars, decimal commas
    for src, lang, want in (("$a = $ ____", "en", "$a =$ ____"), ("costs $5 and $6", "en", "costs $5 and $6"),
                            ("$2{,}5$ $2\\text{,}5$ $2,\\!5$", "en", "$2\\mathord{,}5$ $2\\mathord{,}5$ $2\\mathord{,}5$"),
                            ("$(2,5)$", "en", "$(2,5)$"), ("$2,5$", "fr", "$2\\mathord{,}5$"),
                            ("$$x = 1{,}5$$", "en", "$$x = 1\\mathord{,}5$$"), ("`$a = $`", "en", "`$a = $`")):
        if tidy_math(src, lang) != want:
            bad.append(f"tidy_math({src!r}, {lang}) = {tidy_math(src, lang)!r}, want {want!r}")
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
    for file in list(FONTS.values()) + ["OFL.txt", "GUST-FONT-LICENSE.txt", "OFL-NotoEmoji.txt", "SOURCES.txt"]:
        if not (FONTS_DIR / file).is_file():
            bad.append(f"font file {file} missing from {FONTS_DIR}")
    for name in sorted(skins.available()):
        if not (SKINS_DIR / f"{name}.typ").is_file():
            bad.append(f"skin {name}: no Typst template skins/{name}.typ")
    # mitex: every macro of the shipped examples is known; an unknown one is caught.
    known = mitex_commands()
    if len(known) < 500 or not {"frac", "dfrac", "sqrt", "pmatrix", "left"} <= known:
        bad.append(f"mitex command list unreadable ({len(known)} commands)")
    rw = rewrite_latex(r"arc $\overparen{AB}$ and $$\begin{alignat}{2} x &= 1 \\ y &= 2 \end{alignat}$$ but \overparen outside")
    if unknown_macros(rw, known) or "\\overparen outside" not in rw or "{aligned}" not in rw:
        bad.append(f"rewrite_latex: {rw!r} still has macros unknown to mitex {unknown_macros(rw, known)}")
    if unknown_macros(r"$\frac{a}{b} + \foo{x}$ and $$\begin{weird}x\end{weird}$$", known) != ["\\foo", "{weird}"]:
        bad.append("unknown_macros: \\foo and {weird} not reported")
    for ex in sorted(SKILL.glob("examples/*/Components/*.md")):
        u = unknown_macros(ex.read_text(encoding="utf-8"), known)
        if u:
            bad.append(f"{ex.parent.parent.name}/{ex.name}: macros unknown to mitex {u}")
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
        # The skins course in every skin: every feature, the measure, the cheat sheet, the box symbols.
        src = d / "skins.md"
        src.write_text(render_pdf.SKINS_COURSE, encoding="utf-8")
        for name in sorted(skins.available()):
            with contextlib.redirect_stdout(io.StringIO()):
                code, info = render(src, d / "skins.pdf", name)
            if code != 0:
                bad.append(f"skins course, {name}: render failed with code {code}")
                continue
            b, f = contract(f"skins course, {name}", d / "skins.pdf", info, render_pdf.load_labels("en"),
                            ("Question 1", "(a) Compute", "Pitfall", "For the person helping", "Again", "Cheat"), name)
            bad += b
            if name != "encre" and not any(k.split("+")[-1].startswith("NotoEmoji") for k in f["fonts"]):
                bad.append(f"skins course, {name}: the box symbols (Noto Emoji) are missing")
            problem = render_pdf.measure_problem(d / "skins.pdf",
                                                 layout.resolve({}, {"skin": name}, quiet=True), f"skins course, {name}")
            if problem:
                bad.append(problem)
        # The automatic links: their count and targets, `autolinks: no`; the arrows in every skin's font.
        bad += render_pdf.autolinks_checks(render, d, "typst")
        bad += render_pdf.print_checks(render, d, "typst")[0]
        (d / "autolinks.md").write_text(render_pdf.AUTOLINKS_COURSE, encoding="utf-8")
        for name in sorted(skins.available()):
            with contextlib.redirect_stdout(io.StringIO()):
                code, info = render(d / "autolinks.md", d / "autolinks.pdf", name)
            if code != 0:
                bad.append(f"autolinks course, {name}: render failed with code {code}")
                continue
            al = render_pdf.load_labels("en")["autolinks"]
            bad += contract(f"autolinks course, {name}", d / "autolinks.pdf", info, render_pdf.load_labels("en"),
                            (al["to_answer"], al["to_statement"]), name)[0]
        # Usage errors: a missing template points to Chromium, an unknown skin, an unknown macro; a broken link.
        try:
            template("_common")
            bad.append("_common is not a skin, yet it was taken as one")
        except UsageError as e:
            if "chromium" not in str(e):
                bad.append("a skin without template must point to the Chromium engine")
        with contextlib.redirect_stdout(io.StringIO()):
            code, _ = render(src, d / "x.pdf", "nope")
        if code != 2:
            bad.append(f"unknown skin: exit {code}, want 2")
        cases = (("(#s1)", "(#nowhere)", "an internal link without target"),
                 ("$a^2 + b^2 = c^2$", "$\\frac{a$", "a LaTeX error"),
                 ("$a^2 + b^2 = c^2$", "$\\foo{a}$", "a macro unknown to mitex"))
        for old, new, what in cases:
            wrong = d / "wrong.md"
            wrong.write_text(render_pdf.COURSES["en"].replace(old, new), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                code, _ = render(wrong, d / "wrong.pdf")
            if code != 1:
                bad.append(f"{what} gave exit {code}, want 1")
            if what.startswith("a macro") and "\\foo" not in out.getvalue():
                bad.append("an unknown macro must be named in the message")
        # A course may not run Typst code: raw-typst comments are dropped, never executed.
        for payload in ('<!--raw-typst #panic("INJECTED") -->', "<!--raw-typst #while true {} -->"):
            wrong = d / "inject.md"
            wrong.write_text(render_pdf.COURSES["en"].replace("(#s1)", "(#s1) " + payload, 1), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                code, _ = render(wrong, d / "inject.pdf")
            if code != 0 or "INJECTED" in out.getvalue():
                bad.append(f"injection {payload!r}: exit {code}, want 0 with the comment dropped")
        # No `title:` falls back to the first section; a UTF-8 BOM is read as such.
        head, sep, rest = render_pdf.COURSES["en"].partition("\n---\n")
        notitle = "\n".join(l for l in head.splitlines() if not l.startswith("title:")) + sep + rest
        for what, text in (("no title", notitle), ("a UTF-8 BOM", "\ufeff" + render_pdf.COURSES["en"])):
            wrong = d / "edge.md"
            wrong.write_text(text, encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                code, info = render(wrong, d / "edge.pdf")
            if code != 0:
                bad.append(f"{what}: exit {code}, want 0 ({out.getvalue().strip()[-120:]})")
                continue
            title = pdf_facts(d / "edge.pdf")["metadata"].get("title", "")
            want = render_pdf.read_course(wrong)[1][0][0] if what == "no title" else \
                render_pdf.read_course(d / "en.md")[0]["title"]
            if title != want:
                bad.append(f"{what}: PDF title {title!r}, want {want!r}")
        # The layout grid of every skin: support x size x density.
        for name in sorted(skins.available()):
            pages = {}
            for sup, size, den in itertools.product(layout.AXES["support"], layout.AXES["size"], layout.AXES["density"]):
                tag = f"{name}/{sup}/{size}/{den}"
                pdf = d / "grid.pdf"
                opts = {"support": sup, "size": size, "density": den}
                with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
                    code, info = render(src, pdf, name, opts)
                if name == "lisible" and float(size) < layout.READABLE_FLOOR:  # advice, never a refusal
                    if code != 0 or "print.md §3" not in out.getvalue() or "advice:" not in err.getvalue() \
                            or not info.get("advice"):
                        bad.append(f"layout {tag}: exit {code}, want 0 with the advice (under 12 pt with lisible)")
                        continue
                if code != 0:
                    bad.append(f"layout {tag}: render failed with code {code}")
                    continue
                pages[(sup, size, den)] = info["pages"]
                problem = render_pdf.measure_problem(pdf,
                                                     layout.resolve({}, dict(opts, skin=name), quiet=True), f"layout {tag}")
                if problem:
                    bad.append(problem)
                if size == "10.5" and den == "compact" and render_pdf.body_size(pdf) != 10.5:
                    bad.append(f"layout {tag}: running text at {render_pdf.body_size(pdf)} pt, want 10.5")
                if sup == "tablet" and size == "12" and den == "standard":
                    f = pdf_facts(pdf)
                    w, h = f["size_mm"]
                    if abs(w - 180) > 1 or abs(h - 240) > 1:
                        bad.append(f"layout {tag}: tablet page {w:.0f} x {h:.0f} mm, want 180 x 240")
                    if f["left_mm"] > 12:
                        bad.append(f"layout {tag}: the cover starts {f['left_mm']:.0f} mm from the edge")
            airy, compact = pages.get(("paper", "12", "airy")), pages.get(("paper", "12", "compact"))
            if airy and compact and not compact < airy:
                bad.append(f"layout {name}: compact ({compact} pages) not shorter than airy ({airy})")
            dense = pages.get(("paper", "12", "dense"))
            if dense and compact and dense > compact:
                bad.append(f"layout {name}: dense ({dense} pages) longer than compact ({compact})")
            eco = pages.get(("paper", "10.5", "compact"))
            if eco and compact and eco > compact:
                bad.append(f"layout {name}: 10.5 pt compact ({eco} pages) longer than 12 pt compact ({compact})")
        # The public examples, in their own skin.
        for example in sorted(SKILL.glob("examples/*/Components/course.md")):
            tag = f"example {example.parent.parent.name}"
            with contextlib.redirect_stdout(io.StringIO()):
                code, info = render(example, d / "ex.pdf")
            if code != 0:
                bad.append(f"{tag}: render failed with code {code}")
                continue
            lang = render_pdf.read_course(example)[0].get("lang", "en")
            b, _ = contract(tag, d / "ex.pdf", info, render_pdf.load_labels(lang), (), info["skin"])
            bad += b
            problem = render_pdf.measure_problem(d / "ex.pdf",
                                                 layout.resolve(render_pdf.read_course(example)[0], {}, quiet=True), tag)
            if problem:
                bad.append(problem)
        # The default profile eco against the default before 0.10.0, on the two examples.
        eco_bad, eco_rows = render_pdf.eco_checks(render, d, "typst")
        bad += eco_bad
        print("\n".join(eco_rows))
        shutil.rmtree(d / "figures", ignore_errors=True)
    bad += render_pdf.guard_checks("typst")
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print(f"autotest: ok (Typst {TYPST_VERSION}, cmarker {PACKAGES['cmarker']}, mitex {PACKAGES['mitex']}, "
          f"skins {', '.join(sorted(skins.available()))})")
    return 0


PARITY_TOLERANCE = 0.10  # pages, Typst against Chromium


def parity():
    """Typst against Chromium, every skin, on the skins course and the public examples: pages within
    10 %, the line length of the layout in both (render_pdf.measure_problem), the footers, internal links and bookmarks of the
    contract, PDF/UA-1 for Typst. Prints a table (pages, size, seconds); needs Playwright and Chromium."""
    import contextlib
    import io
    import time
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("PARITY FAILED: Playwright is missing (the Chromium engine is the reference)")
        return 1
    bad, rows = [], []
    with tempfile.TemporaryDirectory() as d, sync_playwright() as p:
        d = pathlib.Path(d)
        browser = render_pdf.launch_browser(p)
        skins_md = d / "skins.md"
        skins_md.write_text(render_pdf.SKINS_COURSE, encoding="utf-8")
        courses = [("skins", skins_md)] + [(x.parent.parent.name, x)
                                           for x in sorted(SKILL.glob("examples/*/Components/course.md"))]
        # The mock exams (a few pages): reported, not gated, as one page is already 15 % of them.
        courses += [(x.parent.parent.name + "/" + x.stem.replace("mock-exam", "mock"), x)
                    for x in sorted(SKILL.glob("examples/*/Components/mock-exam*.md"))]
        for name in sorted(skins.available()):
            for tag, src in courses:
                facts = {}
                for engine in ("chromium", "typst"):
                    pdf = d / f"{engine}.pdf"
                    t0 = time.perf_counter()
                    with contextlib.redirect_stdout(io.StringIO()):
                        if engine == "typst":
                            code, info = render(src, pdf, name)
                        else:
                            code, info = render_pdf.render(src, pdf, name, None, browser)
                    secs = time.perf_counter() - t0
                    if code != 0:
                        bad.append(f"{name}/{tag}/{engine}: render failed with code {code}")
                        break
                    facts[engine] = (info["pages"], pdf.stat().st_size, secs, render_pdf.line_measure(pdf))
                    problem = render_pdf.measure_problem(pdf, layout.resolve(render_pdf.read_course(src)[0],
                                                                             {"skin": name}, quiet=True), f"{name}/{tag}/{engine}")
                    if problem:
                        bad.append(problem)
                    if engine == "typst":
                        lang = render_pdf.read_course(src)[0].get("lang", "en")
                        bad += contract(f"{name}/{tag}", pdf, info, render_pdf.load_labels(lang), (), name)[0]
                if len(facts) < 2:
                    continue
                (cp, cs, ct, cm), (tp, ts, tt, tm) = facts["chromium"], facts["typst"]
                rows.append(f"{name:8} {tag:26} pages {cp:3} -> {tp:3} ({(tp - cp) / cp:+.0%})  "
                            f"{cs / 1024:6.0f} -> {ts / 1024:5.0f} KB  {ct:5.1f} -> {tt:4.1f} s  "
                            f"{cm:4.1f} / {tm:4.1f} car.")
                if "/mock" not in tag and abs(tp - cp) > PARITY_TOLERANCE * cp + 1e-9:
                    bad.append(f"{name}/{tag}: {tp} pages with Typst, {cp} with Chromium (beyond 10 %)")
        browser.close()
    print("skin     course                     Chromium -> Typst: pages, size, time; characters per line")
    print("\n".join(rows))
    if bad:
        print("PARITY FAILED:\n  " + "\n  ".join(bad))
        return 1
    print(f"parity: ok ({len(rows)} pairs, pages within {PARITY_TOLERANCE:.0%}, PDF/UA-1)")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    defaults, args = render_pdf.pop_defaults_arg(sys.argv[1:])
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
    if args == ["--parity"]:
        return parity()
    if len(args) != 2 or args[0].startswith("-"):
        print(__doc__)
        return 2
    refused = render_pdf.choice_guard(args[0], skin, options, defaults)
    if refused:
        return refused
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
