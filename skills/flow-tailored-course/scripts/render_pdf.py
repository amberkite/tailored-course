#!/usr/bin/env python3
"""Render a course written in Markdown to an A4 PDF, one pagination per section.

Self-contained script: standard library, Playwright and PyMuPDF only, plus `cdn_assets.py`
(KaTeX and marked, pinned), `skins.py` (the stylesheets of ../skins/) and `layout.py` (support, size,
density, writing, profiles) and `autolinks.py` (the automatic links) from the same skill.
It imports nothing from any other skill or project.

Usage:
    python3 render_pdf.py <source.md> <output.pdf> [--skin <name>] [--profile <name>]
        [--support paper|tablet] [--size 10|10.5|12|13|14] [--density airy|standard|compact|dense]
        [--writing small|normal|large] [--offline-assets <folder>] [--engine chromium|typst]
        [--defaults]
    python3 render_pdf.py --autotest

The style and the layout are the user's choice (intake F4 and F5): a source whose header has neither
`skin:` nor `profile:`, rendered without --skin or --profile, is refused (exit 2, in both engines)
with the message "ask the user the style (intake F4) and the layout (F5), then write `skin:` and
`profile:` in the header". --defaults renders it anyway with the defaults (the profile eco, skin
basic) and says so on the output.

--engine picks the layout engine: typst (default since 0.7.0; render_typst.py, Typst through the
`typst` Python package, no browser, a PDF/UA-1 file) or chromium (the fallback: this script,
Playwright and PyMuPDF). Every skin has a Typst template; `render_typst.py --parity` compares the
two engines skin by skin. `--autotest` without `--engine` tests this script (Chromium);
`--engine typst --autotest` tests render_typst.py.

--skin <name> picks the look: basic (default), clean, lisible, encre (one file per skin in
../skins/; `python3 skins.py --list`). It wins over the `skin:` key of the header. An unknown
skin is a usage error (exit 2) that lists the available skins.

--profile and the four settings set the layout (see layout.py): eco (the default since 0.10.0:
basic, A4, 10.5 pt, full width between margins of 14 mm, compact), struggling-child, pupil,
adult-paper, adult-tablet, quick-review set everything, skin included. Priority, axis by axis:
option > header key > profile > default; a course that names no profile gets eco, except with the
`lisible` skin, where an axis nothing sets keeps the skin's own value. A size under 12 pt with the
`lisible` skin or the struggling-child profile is advised against, never refused: the render goes on
(exit 0) with an `advice:` line on stderr and in the output. An invalid value is a usage
error (exit 2) that lists the admitted values.

--offline-assets <folder> (or the environment variable FLOW_TAILORED_COURSE_ASSETS) loads local
copies of KaTeX and marked instead of the CDN; see cdn_assets.py for the folder and its checks.
The fonts of a skin (Atkinson Hyperlegible for `lisible`) ship in ../assets/fonts/ and are always
embedded: they never need the network.

Source format:
    A header of `key: value` lines up to the first `---` line, then one section per `# ` title.
    Header keys: title, subtitle, kicker, for, footer (a text shown at the left of the footer of
    every page, cover included, in the shipped fonts, set smaller down to 7 pt then cut with an
    ellipsis, as in Typst: footer_fit; without it, the section number and title stand there), hero,
    lang (fr|en, default en),
    cheat (index of the section laid out in two columns), skin (see --skin), profile, support,
    size, density, writing (see --profile), autolinks (`no` turns the automatic links off).
    The first italic line of a section is its function (shown under the title).

Markers:
    > [!type] Title      callout (tip, question, info, warning, danger, abstract, example,
                         quote, feynman, companion); an empty title falls back to the default
                         title of templates/<lang>.json
    <!-- zone: N -->     N ruled lines to write on
    <!-- rating -->      the four Anki ratings, as boxes to tick
    <!-- pagebreak -->   page break
    <!-- anchor: name -->   an anchor (`#name`) where it stands, e.g. in front of a bold label
    <!-- links: term = target ; ... -->
                         key terms linked to a heading or an item (autolinks.py; alias `liens`)
    ____                 blank to fill in
    ![caption](figures/x.svg)   figure with caption
    <!-- figure: wide -->  on the line just before a figure (any case): that figure takes the
                         full width of the text column (the others keep the skin's width)
    French aliases from the prototype are accepted: `note` (rating), `saut` (pagebreak),
    `parent` (companion).

Automatic links (autolinks.py, both engines): the statement and the answer of an exercise or a
quiz question are linked both ways, a mention such as "exercise 3" or "Q2" links to the item, key
terms link to where they are explained. `autolinks: no` in the header turns this off.

Rendering: marked + KaTeX in Chrome through Playwright, on your machine (the page is a local file;
the only network use is the one-time fetch of the two libraries from the CDN, with an integrity
hash: an altered script is refused, so the learner header in the page never reaches a third party) (falls back to the Chromium that
Playwright ships), then PyMuPDF adds the footer "Section N · Title - page i/Y" on every page, a link
back to the contents, the bookmarks, and keeps the PDF tagged.

Requirements: python3, playwright (with Chrome or `playwright install chromium`), PyMuPDF (fitz),
network access to cdn.jsdelivr.net for marked and KaTeX, unless --offline-assets is given.

Exit codes: 0 success, 1 rendering or check failure (KaTeX error, missing image, internal link
without target, section not found, malformed `links` pair or unknown target, failed autotest),
2 usage error (bad arguments, unreadable or empty source, missing template, bad `autolinks:` value).
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import autolinks  # noqa: E402  (statement and answer, mentions, key terms: the links both engines get)
import cdn_assets  # noqa: E402  (pinned KaTeX and marked, integrity hashes, offline copies)
import layout  # noqa: E402  (support, size, density, writing, profiles)
import skins  # noqa: E402  (the stylesheets of ../skins/, footer colours, embedded fonts)

TEMPLATES = HERE.parent / "templates"

# The look of the page lives in ../skins/<name>.css (see skins.py); `basic` is the default.
# How much fits on a page (support, size, density, writing) lives in layout.py.

CALLOUT_ALIASES = {"parent": "companion"}


def load_labels(lang):
    """Return the `render` labels of templates/<lang>.json (English when the language is unknown)."""
    path = TEMPLATES / f"{lang}.json"
    if not path.is_file():
        path = TEMPLATES / "en.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))["render"]
    except (OSError, ValueError, KeyError) as e:
        raise SystemExit(f"error: cannot read the labels in {path}: {e}")


def read_course(md_path):
    text = pathlib.Path(md_path).read_text(encoding="utf-8-sig")
    head, _, body = text.partition("\n---\n")
    meta = {k.strip(): v.strip() for k, v in (l.split(":", 1) for l in head.splitlines() if ":" in l)}
    sections = []
    for block in re.split(r"(?m)^# ", body)[1:]:
        title, _, content = block.partition("\n")
        function = ""
        m = re.match(r"\s*\*([^*\n]+)\*\s*\n", content)
        if m:
            function, content = m.group(1), content[m.end():]
        sections.append((title.strip(), function, content))
    return meta, sections


CHOICE_MISSING = ("error: {name} names no style and no layout: its header has neither `skin:` nor `profile:`, "
                  "and no --skin or --profile was given: ask the user the style (intake F4) and the layout (F5), "
                  "then write `skin:` and `profile:` in the header (references/intake.md, step 0 of SKILL.md). "
                  "To render with the defaults anyway (profile eco, skin basic), add --defaults.")


def pop_defaults_arg(argv):
    """Remove `--defaults`; return (given, rest)."""
    return "--defaults" in argv, [a for a in argv if a != "--defaults"]


def choice_guard(src, skin, options, defaults):
    """The style and the layout are the user's choice (intake F4, F5). Returns None when the render may
    go on, else 2 with the message printed: neither `skin:` nor `profile:` in the header of `src`, no
    --skin and no --profile. With --defaults the render goes on and one `defaults:` line on stdout names
    what was used. Both engines call it from their command line (render() itself never refuses: the
    autotests and the layout explorer call it directly)."""
    if skin or (options or {}).get("profile"):
        return None
    try:
        meta, _ = read_course(src)
    except (OSError, UnicodeDecodeError, ValueError):
        return None  # the render reports an unreadable source
    if meta.get("skin", "").strip() or meta.get("profile", "").strip():
        return None
    if not defaults:
        print(CHOICE_MISSING.format(name=pathlib.Path(src).name))
        return 2
    try:
        lay = layout.resolve(meta, options, quiet=True)
        used = f"profile {lay['profile'] or 'none'}, skin {lay['skin']}, " + ", ".join(
            f"{a} {lay['settings'][a]}" for a in layout.AXES)
    except (layout.LayoutError, skins.SkinError):
        used = "the defaults"
    print(f"defaults: {pathlib.Path(src).name} names no skin and no profile; rendered with {used} (--defaults). "
          "Next time ask the user the style (intake F4) and the layout (F5), then write `skin:` and `profile:` in the header.")
    return None


RATING_SHORT = "<!-- rating: short -->"
YESNO = "<!-- yesno -->"


def _cells(row):
    """The cells of a Markdown table row (no outer pipes); None when the line is no table row."""
    r = row.strip()
    if not r.startswith("|"):
        return None
    return [c.strip() for c in r.strip("|").split("|")]


def fill_boxes(sections, labels):
    """Every self-assessment gets boxes to tick, tables included (the rule of the course). In a table:
    a `<!-- rating -->` becomes the short form `<!-- rating: short -->` (four small boxes with an
    initial), an empty cell under a header holding a word of `boxes.rating_words` ("note", "rating")
    gets it too, an empty cell under a header ending with "?" gets `<!-- yesno -->`; a table with short
    boxes is followed by the legend of the initials (`boxes.legend`). Idempotent; code untouched."""
    box = labels.get("boxes", {})
    words = [w.lower() for w in box.get("rating_words", [])]
    legend = f"*{box['legend']}*" if box.get("legend") else None
    out = []
    for title, function, content in sections:
        lines, code = content.split("\n"), autolinks.line_states(content.split("\n"))
        new, i = [], 0
        while i < len(lines):
            head = _cells(lines[i]) if not code[i] else None
            sep = _cells(lines[i + 1]) if head and i + 1 < len(lines) else None
            if not (head and sep and all(re.fullmatch(r":?-{3,}:?", c) for c in sep)):
                new.append(lines[i])
                i += 1
                continue
            kinds = [RATING_SHORT if any(w in h.lower() for w in words) else YESNO if h.endswith("?") else None
                     for h in head]
            new += lines[i:i + 2]
            i += 2
            short = False
            while i < len(lines) and _cells(lines[i]) is not None and not code[i]:
                cells = _cells(lines[i])
                first = re.sub(r"[|*_`\[\]]|\(#[^)]*\)|<!--.*?-->", "", cells[0]).strip() if cells else ""

                def where(k):  # said by a screen reader with the box: "Q1 · My rating before"
                    h = head[k] if k < len(head) else ""
                    return " · ".join(x for x in (first, h) if x).replace("-->", "")
                cells = [re.sub(r"<!--\s*(?:rating|note)\s*-->", RATING_SHORT, c) for c in cells]
                cells = [kinds[k] if not c and k < len(kinds) and kinds[k] else c for k, c in enumerate(cells)]
                cells = [c.replace(RATING_SHORT, f"<!-- rating: short | {where(k)} -->").replace(
                    YESNO, f"<!-- yesno | {where(k)} -->") if c in (RATING_SHORT, YESNO) else c
                    for k, c in enumerate(cells)]
                short = short or any("<!-- rating: short" in c for c in cells)
                new.append("| " + " | ".join(cells) + " |")
                i += 1
            if short and legend:
                j = i
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j >= len(lines) or lines[j].strip() != legend:
                    new += ["", legend]
        out.append((title, function, "\n".join(new)))
    return out


def link_course(meta, sections):
    """(exit code, sections) after the automatic links of autolinks.py; the same sections when the
    header says `autolinks: no`. The `note:` lines (an item written twice, an answer without statement,
    no answer key, an anchor name written twice) go to stderr. The code is 1 on a malformed `links` pair or an unknown target, 2 on
    a bad `autolinks:` value; the message is printed. Called by both engines right after read_course."""
    notes = []
    try:
        sections = autolinks.apply(meta, sections, load_labels(meta.get("lang", "en")).get("autolinks"),
                                   BREAK_KEPT, notes)
        for note in notes + autolinks.anchor_notes(sections):  # never an error: the render goes on
            print(note, file=sys.stderr)
        return 0, fill_boxes(sections, load_labels(meta.get("lang", "en")))
    except autolinks.AutolinkUsageError as e:
        print(f"error: {e}")
        return 2, sections
    except autolinks.AutolinkError as e:
        print(f"FAILED: {e}")
        return 1, sections


LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\S")


def list_spacing(lines):
    """Insert the blank line Markdown needs before a list that follows a paragraph.

    Without it, marked folds the list into the paragraph and prints raw markers
    (found by an independent review on 2026-12-12)."""
    out = []
    for line in lines:
        if LIST_ITEM.match(line) and out and out[-1].strip() and not LIST_ITEM.match(out[-1]) \
                and not out[-1].startswith((" ", "\t", "|", "<")):
            out.append("")
        out.append(line)
    return out


def prepare(md, base, labels, lay=None, anchors=None):
    """Turn the course markers into HTML; protect the maths from marked. anchors: the names of the
    `<!-- anchor: name -->` already placed in the page (the first one of a name wins, as in Typst)."""
    maths = []

    def keep(m):
        maths.append((m.group(1) or m.group(2), bool(m.group(1))))
        return f"@@M{len(maths) - 1}@@"
    md = re.sub(r"\$\$(.+?)\$\$|\$([^$\n]+?)\$", keep, md, flags=re.S)
    out, lines, i = [], md.splitlines(), 0
    while i < len(lines):
        m = re.match(r"> \[!(\w+)\] ?(.*)", lines[i])
        if not m:
            out.append(lines[i]); i += 1; continue
        kind = CALLOUT_ALIASES.get(m.group(1), m.group(1))
        title = m.group(2).strip() or labels.get("callouts", {}).get(kind, "")
        body = []
        i += 1
        while i < len(lines) and lines[i].startswith(">"):
            body.append(re.sub(r"^ ", "", lines[i][1:])); i += 1
        out += [f'<div class="callout {kind}"><div class="ct">{title}</div>', "", *body, "", "</div>", ""]
    md = "\n".join(list_spacing(out))
    md = re.sub(r"<!-- zone: (\d+) -->", lambda m: f'\n\n<div class="zone" style="height:{layout.zone_mm(m.group(1), lay)}mm"></div>\n\n', md)
    md = re.sub(r"_{4,}", '<span class="blank"></span>', md)
    r = labels["ratings"]
    chips = (f'<span class="ratings"><span class="chip r">☐ {r["again"]}</span><span class="chip o">☐ {r["hard"]}</span>'
             f'<span class="chip g">☐ {r["good"]}</span><span class="chip b">☐ {r["easy"]}</span></span>')
    rs, yn = labels.get("ratings_short", {}), labels.get("yesno", {})
    short = (f'<span class="ratings short"><span class="chip r">☐ {rs.get("again", "")}</span><span class="chip o">☐ {rs.get("hard", "")}</span>'
             f'<span class="chip g">☐ {rs.get("good", "")}</span><span class="chip b">☐ {rs.get("easy", "")}</span></span>')
    md = re.sub(r"<!--\s*(?:rating|note):\s*short\s*(?:\|[^>]*?)?-->", lambda m: short, md)
    md = re.sub(r"<!--\s*yesno\s*(?:\|[^>]*?)?-->", lambda m: f'<span class="yesno">☐ {yn.get("yes", "")} ☐ {yn.get("no", "")}</span>', md)
    md = re.sub(r"<!--\s*(?:rating|note)\s*-->", lambda m: chips, md)
    md = re.sub(r"<!--\s*(?:pagebreak|saut)\s*-->", '\n\n<div class="pagebreak"></div>\n\n', md)
    anchors = set() if anchors is None else anchors

    def anchor(m):  # a bold label's anchor; inside code the marker stays text
        if m.group(1) in anchors:
            return ""
        anchors.add(m.group(1))
        return f'<span id="{m.group(1)}"></span>'
    md = autolinks.sub_outside_code(autolinks.ANCHOR, anchor, md)
    # [ \t]*, not \s*: \s* ate the blank line after a figure, so the next paragraph fell
    # into the figure's HTML block and printed raw ** (independent review, 2026-12-12).
    md = re.sub(r"(?m)^(" + WIDE_FIGURE.pattern + r"[ \t]*\n)?!\[([^\]]*)\]\(([^)]+)\)[ \t]*$",
                lambda m: figure_html(m.group(2), (base / m.group(3)).resolve().as_uri(), bool(m.group(1)), lay), md, flags=re.I)
    return md, maths


# `<!-- figure: wide -->` on the line just before a figure: that figure takes the full text width.
WIDE_FIGURE = re.compile(r"^[ \t]*<!--\s*figure:\s*wide\s*-->", re.I)


def figure_html(caption, uri, wide=False, lay=None):
    """A figure and its caption; a wide one fills the text column, at most 85 % of the page body high
    (scaled as a whole, never stretched)."""
    if not wide:
        return f'\n<figure><img alt="{caption}" src="{uri}"><figcaption>{caption}</figcaption></figure>\n'
    high = layout.body_mm(lay or layout.resolve({}, {})) * layout.WIDE_FIGURE_HEIGHT
    style = (f"width: 100%; max-width: 100%; max-height: {high:.1f}mm; object-fit: contain;"
             " box-sizing: border-box; padding: 0")  # no skin padding: the image is the column wide, as in Typst
    return (f'\n<figure class="wide"><img alt="{caption}" src="{uri}" style="{style}">'
            f'<figcaption>{caption}</figcaption></figure>\n')


BREAK_KEPT = re.compile(r"corrig|correctif|answer key|answers|solutions", re.I)


def page_html(meta, sections, base, labels, skin=None, lay=None):
    """The HTML page of the course. lay: a layout from layout.resolve() (None: the skin alone)."""
    if lay is None:
        lay = layout.resolve({}, {"skin": skin} if skin else {})
    chunks, maths, anchors = [], [], set()
    toc = "".join(f'<li><span class="n">{n}</span><a href="#s{n}">{t}</a><span class="f">{f}</span></li>'
                  for n, (t, f, _) in enumerate(sections))
    hero = f'<img class="hero" src="{(base / meta["hero"]).resolve().as_uri()}">' if meta.get("hero") else ""
    cover = (f'<div class="cover">{hero}<div class="kicker">{meta.get("kicker", "")}</div>'
             f'<h1 class="title">{meta.get("title", "")}</h1><div class="sub">{meta.get("subtitle", "")}</div>'
             + (f'<div class="for">{meta["for"]}</div>' if meta.get("for") else "")
             + f'<div class="toc" id="toc"><div class="t">{labels["contents"]}</div><ol>{toc}</ol></div></div>')
    for n, (title, function, content) in enumerate(sections):
        md, m = prepare(content, base, labels, lay, anchors)
        shift = len(maths)
        md = re.sub(r"@@M(\d+)@@", lambda x: f"@@M{int(x.group(1)) + shift}@@", md)
        maths += m
        cheat = meta.get("cheat") == str(n)
        # in compact density the sections follow each other; these keep their page break
        brk = " brk brk-after" if cheat else (" brk" if BREAK_KEPT.search(title) else "")
        chunks.append({"n": n, "title": title, "function": function, "md": md,
                       "cls": "cheat" if cheat else "", "brk": brk})
    data = json.dumps({"S": chunks, "M": maths, "label": labels["section"]}).replace("</", "<\\/")
    return f"""<!doctype html><html lang="{meta.get("lang", "en")}"><head><meta charset="utf-8"><title>{meta.get("title", "")}</title>
{cdn_assets.katex_tags()}
{cdn_assets.tag("marked.js")}
<style>{layout.stylesheet(lay)}</style></head><body>{cover}<div id="c"></div>
<script>
const D = {data}, S = D.S, M = D.M;
window.err = 0;
const k = h => h.replace(/@@M(\\d+)@@/g, (_, n) => {{ try {{ return katex.renderToString(M[n][0], {{displayMode: M[n][1], throwOnError: true}}); }} catch (e) {{ window.err++; return '<b style="color:red">' + M[n][0] + '</b>'; }} }});
document.getElementById("c").innerHTML = S.map(s => `<section class="sec${{s.brk}}" id="s${{s.n}}"><div class="marker">@@SEC${{s.n}}@@</div><div class="num">${{D.label}} ${{s.n}}</div><h1>${{s.title}}</h1>` +
  (s.function ? `<p class="function">${{s.function}}</p>` : "") + `<div class="${{s.cls}}">${{k(marked.parse(s.md))}}</div></section>`).join("");
const slug = t => t.toLowerCase().normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
document.querySelectorAll("h2,h3").forEach(h => {{ if (!h.id) h.id = slug(h.textContent); }});
document.querySelectorAll("h3").forEach(h => {{ if (/^(Question|Exercice|Exercise|Quiz)\\b/i.test(h.textContent)) h.classList.add("qh"); }});
document.querySelectorAll("ul > li").forEach(li => {{ const b = li.firstElementChild; if (b && b.tagName === "STRONG" && /^\\([a-z0-9]{{1,2}}\\)/i.test(b.textContent)) li.parentElement.classList.add("subq"); }});
document.querySelectorAll(".zone").forEach(z => {{ const p = z.previousElementSibling; if (!p || p.classList.contains("keep") || p.classList.contains("zone")) return; const k = document.createElement("div"); k.className = "keep"; z.parentNode.insertBefore(k, p); k.appendChild(p); k.appendChild(z); }});
document.querySelectorAll("h3").forEach(h => {{ if (!/^(Question|Exercice|Exercise|Quiz|Q\\d)/i.test(h.textContent.trim())) return; const b = document.createElement("div"); b.className = "qblock"; h.parentNode.insertBefore(b, h); b.appendChild(h); let n = b.nextSibling; while (n && !(n.nodeType === 1 && /^(H1|H2|H3|SECTION)$/.test(n.tagName)) && !(n.nodeType === 1 && n.classList.contains("pagebreak"))) {{ const x = n.nextSibling; b.appendChild(n); n = x; }} }});
window.broken = [...document.querySelectorAll('a[href^="#"]')].filter(a => !document.getElementById(decodeURIComponent(a.hash.slice(1)))).map(a => a.hash);
Promise.all([...document.images].map(i => i.decode().catch(() => null))).then(() => {{
  window.images = [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src);
  window.ready = true;
}});
</script></body></html>"""


def launch_browser(p):
    """Chrome first, then the Chromium bundled with Playwright."""
    try:
        return p.chromium.launch(channel="chrome")
    except Exception as e:  # Chrome not installed or not launchable
        print(f"note: Chrome unavailable ({str(e).splitlines()[0][:80]}), using Playwright's Chromium")
        return p.chromium.launch()


def render(md_path, pdf_path, skin=None, options=None, browser=None):
    """Render md_path to pdf_path. Returns (exit code, info dict).

    skin: name of a skin of ../skins/; None takes `skin:` from the header, else the profile's, else
    `basic`. options: the layout chosen on the command line (profile, support, size, density,
    writing), which wins over the header. browser: a Playwright browser to reuse (one is launched
    otherwise)."""
    md_path, pdf_path = pathlib.Path(md_path), pathlib.Path(pdf_path)
    if not md_path.is_file():
        print(f"error: source not found: {md_path}")
        return 2, {}
    try:
        meta, sections = read_course(md_path)
    except (OSError, UnicodeDecodeError) as e:
        print(f"error: cannot read {md_path}: {e}")
        return 2, {}
    if not sections:
        print("error: no section found (a section starts with a line `# Title`)")
        return 2, {}
    code, sections = link_course(meta, sections)
    if code:
        return code, {}
    try:
        lay = layout.resolve(meta, dict(options or {}, skin=skin))
    except (layout.LayoutError, skins.SkinError) as e:
        print(f"error: {e}")
        return 2, {}
    skin = lay["skin"]
    labels = load_labels(meta.get("lang", "en"))
    tmp = pathlib.Path(tempfile.mkdtemp())
    try:
        (tmp / "c.html").write_text(page_html(meta, sections, md_path.resolve().parent, labels, skin, lay),
                                    encoding="utf-8")
        raw = tmp / "raw.pdf"
        if browser is not None:
            problem = print_page(browser, tmp / "c.html", raw)
        else:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                own = launch_browser(p)
                try:
                    problem = print_page(own, tmp / "c.html", raw)
                finally:
                    own.close()
        if problem:
            print(problem)
            return 1, {}
        code, info = finish(raw, pdf_path, meta, sections, labels, skin, lay)
        if code == 0:
            info["skin"] = skin
            info["layout"] = dict(lay["settings"], profile=lay["profile"])
            info["advice"] = list(lay["notes"])
            for line in lay["notes"]:  # also in the output, next to the stderr line from layout.resolve()
                print(line)
        return code, info
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def print_page(browser, html_path, raw):
    """Print the HTML page to raw (PDF); return an error message, or '' when all is well."""
    for attempt in (1, 2):
        pg = browser.new_page()
        logs = []
        pg.on("console", lambda m: logs.append(f"{m.type}: {m.text}"))
        pg.on("pageerror", lambda e: logs.append(f"pageerror: {e}"))
        try:
            pg.goto(html_path.as_uri(), wait_until="networkidle")
            pg.wait_for_function("window.ready === true", timeout=60000)
            break
        except Exception as e:  # a shared CI runner (Windows, 2026-12-12) once never finished the layout
            pg.close()
            if attempt == 2:
                return f"FAILED: the page never finished its layout ({type(e).__name__}); console: {logs[-5:]}"
    try:
        err, broken, images = pg.evaluate("window.err"), pg.evaluate("window.broken"), pg.evaluate("window.images")
        if err or broken or images:
            return f"FAILED: {err} formula(s) in error; internal links without target: {broken}; missing images: {images}"
        pg.pdf(path=str(raw), format="A4", print_background=True, prefer_css_page_size=True, tagged=True, outline=True)
        return ""
    finally:
        pg.close()


# ---- the course's footer text: one font chain, one fit, for both engines -------------------------

FONTS_DIR = HERE.parent / "assets" / "fonts"
# The fonts the footer text may use, all shipped in ../assets/fonts: the skin's text font first, then
# the others, for the characters it lacks (TeX Gyre Heros has the arrows Atkinson Hyperlegible lacks).
FOOTER_FONTS = {"TeX Gyre Heros": "texgyreheros-regular.otf",
                "Atkinson Hyperlegible": "AtkinsonHyperlegible-Regular.ttf", "Noto Emoji": "NotoEmoji.ttf"}
SKIN_TEXT_FONT = {"lisible": "Atkinson Hyperlegible"}  # every other skin: TeX Gyre Heros
FOOTER_FLOOR = 7.0  # pt: under it, the footer text is cut with an ellipsis instead of set smaller
ELLIPSIS = "\u2026"


def footer_chain(skin):
    """[(family, font file)] of the footer text, the skin's own font first."""
    first = SKIN_TEXT_FONT.get(skin, "TeX Gyre Heros")
    names = [first] + [n for n in FOOTER_FONTS if n != first]
    return [(n, FONTS_DIR / FOOTER_FONTS[n]) for n in names]


_CMAPS = {}


def font_codepoints(path):
    """The characters a TrueType or OpenType font file maps (its `cmap`, formats 4 and 12)."""
    import struct
    path = pathlib.Path(path)
    if path in _CMAPS:
        return _CMAPS[path]
    data = path.read_bytes()
    tables = {data[12 + 16 * i:16 + 16 * i]: struct.unpack(">II", data[20 + 16 * i:28 + 16 * i])
              for i in range(struct.unpack(">H", data[4:6])[0])}
    base = tables[b"cmap"][0]
    out = set()
    for i in range(struct.unpack(">H", data[base + 2:base + 4])[0]):
        plat, enc, off = struct.unpack(">HHI", data[base + 4 + 8 * i:base + 12 + 8 * i])
        if plat not in (0, 3):
            continue
        t = base + off
        fmt = struct.unpack(">H", data[t:t + 2])[0]
        if fmt == 4:
            n = struct.unpack(">H", data[t + 6:t + 8])[0] // 2
            ends = struct.unpack(f">{n}H", data[t + 14:t + 14 + 2 * n])
            starts = struct.unpack(f">{n}H", data[t + 16 + 2 * n:t + 16 + 4 * n])
            deltas = struct.unpack(f">{n}h", data[t + 16 + 4 * n:t + 16 + 6 * n])
            ro = t + 16 + 6 * n
            offs = struct.unpack(f">{n}H", data[ro:ro + 2 * n])
            for k in range(n):
                for c in range(starts[k], ends[k] + 1):
                    if c == 0xFFFF:
                        continue
                    if offs[k] == 0:
                        g = (c + deltas[k]) & 0xFFFF
                    else:
                        at = ro + 2 * k + offs[k] + 2 * (c - starts[k])
                        g = struct.unpack(">H", data[at:at + 2])[0]
                        g = (g + deltas[k]) & 0xFFFF if g else 0
                    if g:
                        out.add(c)
        elif fmt == 12:
            for k in range(struct.unpack(">I", data[t + 12:t + 16])[0]):
                a, b, g = struct.unpack(">III", data[t + 16 + 12 * k:t + 28 + 12 * k])
                out.update(c for j, c in enumerate(range(a, b + 1)) if g + j)
    _CMAPS[path] = out
    return out


def footer_text(meta, skin):
    """(the footer text, [characters no shipped font has]): those print as `?` in both engines, so
    both draw the same glyphs (a `note:` line names them)."""
    text = re.sub(r"\s+", " ", meta.get("footer", "")).strip()
    chain = [font_codepoints(f) for _, f in footer_chain(skin)]
    missing = sorted({c for c in text if c != " " and not any(ord(c) in cps for cps in chain)})
    if missing:
        text = "".join("?" if c in missing else c for c in text)
    return text, missing


def footer_runs(text, skin):
    """[(font file, run)]: each character in the first font of the chain that has it."""
    chain = footer_chain(skin)
    runs = []
    for ch in text:
        f = next((f for _, f in chain if ord(ch) in font_codepoints(f) or ch == " "), chain[0][1])
        if runs and runs[-1][0] == f:
            runs[-1][1] += ch
        else:
            runs.append([f, ch])
    return [tuple(r) for r in runs]


def footer_room(lay, labels, size, width_fn):
    """Room (pt) left to the footer text: the footer's span, less the page label (at its widest,
    `Section 99 - page 99/99`) and the link back to the contents, with 15 % to spare, and the gaps."""
    w = layout.PAGE[lay["settings"]["support"]][0] / 25.4 * 72
    span = w - 2 * layout.footer_inset(lay)
    right = f"{labels['section']} 99 - {labels['page']} 99/99"
    return span - 1.15 * (width_fn(right, size) + width_fn(labels["back_to_contents"], size)) - 28


def fit_footer(text, room, size, width_fn):
    """(text, size): the whole text at the footer size when it fits; else set smaller, down to
    FOOTER_FLOOR; under it, cut at a character with an ellipsis. Pure function of width_fn."""
    w = width_fn(text, size)
    if not text or w <= room:
        return text, round(size, 2)
    smaller = size * room / w
    if smaller >= FOOTER_FLOOR:
        return text, round(smaller, 2)
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if width_fn(text[:mid].rstrip() + ELLIPSIS, FOOTER_FLOOR) <= room:
            lo = mid
        else:
            hi = mid - 1
    return text[:lo].rstrip() + ELLIPSIS, FOOTER_FLOOR


def fitz_width(skin):
    """A width function (text, size) -> pt over the footer chain, with PyMuPDF."""
    import fitz
    fonts = {}

    def width(text, size):
        total = 0.0
        for f, run in footer_runs(text, skin):
            fonts.setdefault(f, fitz.Font(fontfile=str(f)))
            total += fonts[f].text_length(run, fontsize=size)
        return total
    return width


def footer_fit(meta, skin, lay, labels, size):
    """(text, size) of the course's footer text, the same in both engines: measured by Typst when the
    package is there (the engine of the PDF by default), else by PyMuPDF with the same fonts."""
    text, missing = footer_text(meta, skin)
    if missing:
        print(f"note: the footer text holds characters no shipped font has, printed as '?': {' '.join(missing)}",
              file=sys.stderr)
    if not text:
        return "", size
    try:
        import render_typst
        return render_typst.footer_fit(text, skin, lay, labels, size)
    except Exception:  # no typst package: PyMuPDF measures the same fonts
        width = fitz_width(skin)
        return fit_footer(text, footer_room(lay, labels, size, width), size, width)


def finish(raw, pdf_path, meta, sections, labels, skin=None, lay=None):
    import fitz
    doc = fitz.open(raw)
    start = {}
    for i, page in enumerate(doc):
        for n in range(len(sections)):
            if n not in start and page.search_for(f"@@SEC{n}@@"):
                start[n] = i
    missing = sorted(set(range(len(sections))) - set(start))
    if missing:
        print(f"FAILED: sections not found in the PDF: {missing}")
        return 1, {}
    bounds = [(-1, labels["contents"], 0, start[0])] + [
        (n, sections[n][0], start[n], start.get(n + 1, len(doc))) for n in range(len(sections))]
    toc = [[1, labels["contents"], 1]] + [[1, f"{n}. {t}", a + 1] for n, t, a, _ in bounds if n >= 0]
    foot = skins.footer(skin)
    blue, grey, rule, fs = foot["accent"], foot["text"], foot["rule"], foot["size"]
    word, page_word = labels["section"], labels["page"]
    if lay is None:
        lay = layout.resolve({}, {"skin": skin} if skin else {}, quiet=True)
    own, own_size = footer_fit(meta, skin, lay, labels, fs)  # the footer text and its size, fitted once
    runs = footer_runs(own, skin)
    run_fonts = {f: (f"tcf{i}", fitz.Font(fontfile=str(f))) for i, f in enumerate(dict.fromkeys(f for f, _ in runs))}
    for n, title, a, b in bounds:
        for j, i in enumerate(range(a, b)):
            page = doc[i]
            # every marker of the page: in compact density several sections may start on one page
            for r in (r for m in range(len(sections)) for r in page.search_for(f"@@SEC{m}@@")):
                page.add_redact_annot(r, fill=False)  # no white patch on a tinted page
            links = page.get_links()
            page.apply_redactions(images=0, graphics=0)
            if len(page.get_links()) < len(links):  # redaction drops links: put them back
                for l in page.get_links():
                    page.delete_link(l)
                for l in links:
                    page.insert_link(l)
            w, h = page.rect.width, page.rect.height
            x0 = layout.footer_inset(lay)
            if foot["page"] != (1.0, 1.0, 1.0):  # tinted sheet: fill the margins too, under the content
                page.draw_rect(page.rect, color=None, fill=foot["page"], overlay=False)
            # The course's own footer text, when given, stands at the left of every page; else the
            # section number and title (the contents page keeps the empty text).
            text = own
            left = text if (text or n < 0) else f"{word} {n} · {title}"
            right = f"{word} {n} - {page_word} {j + 1}/{b - a}" if n >= 0 else f"{page_word} {j + 1}/{b - a}"
            page.draw_line((x0, h - 40), (w - x0, h - 38), color=rule, width=0.5)
            tw = fitz.get_text_length(right, fontname="helv", fontsize=fs)
            page.insert_text((w - x0 - tw, h - 26), right, fontsize=fs, fontname="helv", color=blue)
            end = w - x0 - tw  # where the text at the left must stop
            if n >= 0:
                back = labels["back_to_contents"]
                bw = fitz.get_text_length(back, fontname="helv", fontsize=fs)
                # with a footer text, the link sits just left of the page number, leaving the room to it
                x = (end - 14 - bw) if text else (w / 2 - bw / 2 + 25)
                end = x
                page.insert_text((x, h - 26), back, fontsize=fs, fontname="helv", color=blue)
                page.insert_link({"kind": fitz.LINK_GOTO, "page": 0, "from": fitz.Rect(x - 2, h - 35, x + bw + 2, h - 22)})
            if text:  # in the shipped fonts, as Typst draws it, fitted by footer_fit
                x = x0
                for f, run in runs:
                    name, font = run_fonts[f]
                    page.insert_text((x, h - 27), run, fontsize=own_size, fontname=name, fontfile=str(f), color=grey)
                    x += font.text_length(run, fontsize=own_size)
            else:
                page.insert_text((x0, h - 27), left, fontsize=fs, fontname="helv", color=grey)
    doc.set_toc(toc)
    # Neutral, reproducible metadata: no browser build, no operating system, no creation time.
    doc.set_metadata({"title": meta.get("title", ""), "author": "", "subject": "", "keywords": "",
                      "creator": "flow-tailored-course", "producer": "flow-tailored-course",
                      "creationDate": "", "modDate": ""})
    doc.save(pdf_path, garbage=3, deflate=True)
    internal = sum(1 for p in doc for l in p.get_links() if l["kind"] != fitz.LINK_URI)
    info = {"pages": len(doc), "sections": len(sections), "internal_links": internal,
            "per_section": [(n, t, b - a) for n, t, a, b in bounds]}
    print(f"written: {pathlib.Path(pdf_path).name} - {len(doc)} pages, {len(sections)} sections, {internal} internal links")
    for n, t, a, b in bounds:
        print(f"  {'S' + str(n) if n >= 0 else '--'} {t}: {b - a} page(s)")
    doc.close()  # Windows: an open PDF cannot be overwritten or deleted (CI, 2026-12-12)
    return 0, info


def line_measure(pdf_path):
    """Mean number of characters of the full lines of running text (references/print.md §4).

    Running text = the most frequent font size; a full line reaches at least 85 % of the widest
    line at that size, the 90th percentile width (the last line of a paragraph is shorter and left out)."""
    import collections
    import fitz
    lines, sizes = [], collections.Counter()
    with fitz.open(pdf_path) as doc:
        blocks = [b for page in doc for b in page.get_text("dict")["blocks"]]
    for block in blocks:
        for line in block.get("lines", []):
            if not line["spans"]:
                continue
            text = "".join(s["text"] for s in line["spans"])
            # the size of the line is that of most of its characters (a formula is set a touch larger)
            weight = collections.Counter()
            for s in line["spans"]:
                weight[round(s["size"], 1)] += len(s["text"])
            size = weight.most_common(1)[0][0]
            sizes[size] += len(text)
            lines.append((size, len(text), line["bbox"][2] - line["bbox"][0]))
    if not sizes:
        return 0.0
    body = sizes.most_common(1)[0][0]
    at_size = [x for x in lines if x[0] == body]
    widths = sorted(x[2] for x in at_size)
    widest = widths[int(0.9 * (len(widths) - 1))]  # 90th percentile: one wide stray line does not decide
    full = [n for _, n, w in at_size if 0.85 * widest < w <= 1.02 * widest]
    return sum(full) / len(full) if full else 0.0


def body_size(pdf_path):
    """The point size of the running text: the size of most characters of the PDF."""
    import collections
    import fitz
    sizes = collections.Counter()
    with fitz.open(pdf_path) as doc:
        for page in doc:
            for block in page.get_text("dict")["blocks"]:
                for line in block.get("lines", []):
                    for span in line["spans"]:
                        sizes[round(span["size"], 1)] += len(span["text"])
    return sizes.most_common(1)[0][0] if sizes else 0.0


def widest_line(pdf_path, size):
    """(width in mm, characters) of the widest line of text set at `size` pt (within 0.3 pt)."""
    import fitz
    best = (0.0, 0)
    with fitz.open(pdf_path) as doc:
        for page in doc:
            for block in page.get_text("dict")["blocks"]:
                for line in block.get("lines", []):
                    spans = line["spans"]
                    if spans and all(abs(sp["size"] - size) <= 0.3 for sp in spans if sp["text"].strip()):
                        w = (line["bbox"][2] - line["bbox"][0]) / 72 * 25.4
                        best = max(best, (round(w, 1), len("".join(sp["text"] for sp in spans))))
    return best


def measure_problem(pdf_path, lay, tag):
    """The line length a layout promises: 45 to 70 characters per line where the measure applies
    (12 to 14 pt, references/print.md §4); at full width (10 and 10.5 pt, eco) the running text
    reaches across the page body: its widest line spans 90 % of the column at least and holds more
    than 70 characters. None when it holds, else the problem."""
    if layout.full_width(lay):
        col = layout.column_mm(lay)[0]
        width, chars = widest_line(pdf_path, layout.text_size(lay))
        if width >= 0.9 * col and chars > 70:
            return None
        return f"{tag}: widest line {width} mm, {chars} characters at full width (column {col} mm)"
    measure = line_measure(pdf_path)
    return None if 45 <= measure <= 70 else f"{tag}: {measure:.0f} characters per line, outside 45-70"


SKILL_DIR = HERE.parent
ECO_EXAMPLES = ("ddd-en", "fractions-fr")


def eco_checks(render_fn, d, engine):
    """The default profile eco against the default before 0.10.0 (the skin's own values, `_base: skin`)
    on the two public examples, each in its own skin: fewer pages, running text at 10.5 pt, full width.
    Returns (problems, report lines). Skipped, with a line, when the examples are absent (release zip)."""
    import contextlib
    import io
    bad, rows = [], []
    for name in ECO_EXAMPLES:
        src = SKILL_DIR / "examples" / name / "Components" / "course.md"
        if not src.is_file():
            rows.append(f"eco, {engine}: {name} absent (release zip), not measured")
            continue
        pages, size = {}, {}
        for tag, opts in (("before", {"_base": "skin"}), ("eco", {})):
            pdf = d / f"eco-{tag}.pdf"
            with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
                code, info = render_fn(src, pdf, None, opts)
            if code != 0:
                bad.append(f"eco, {engine}, {name}, {tag}: render failed with code {code} ({out.getvalue().strip()[-160:]})")
                break
            pages[tag], size[tag] = info["pages"], body_size(pdf)
            if tag == "eco":
                lay = layout.resolve(read_course(src)[0], {}, quiet=True)
                if lay["profile"] != "eco" or info.get("layout", {}).get("size") != "10.5":
                    bad.append(f"eco, {engine}, {name}: rendered with {info.get('layout')}, want the profile eco")
                problem = measure_problem(pdf, lay, f"eco, {engine}, {name}")
                if problem:
                    bad.append(problem)
        if len(pages) < 2:
            continue
        rows.append(f"eco, {engine}: {name} {pages['before']} pages at {size['before']:g} pt before 0.10.0, "
                    f"{pages['eco']} pages at {size['eco']:g} pt with eco ({(pages['eco'] - pages['before']) / pages['before']:+.0%})")
        if not pages["eco"] < pages["before"]:
            bad.append(f"eco, {engine}, {name}: {pages['eco']} pages with eco, not fewer than {pages['before']} before")
        if size["eco"] != 10.5:
            bad.append(f"eco, {engine}, {name}: running text at {size['eco']} pt, want 10.5")
    return bad, rows


def guard_checks(engine):
    """The command line refuses a source with neither `skin:` nor `profile:` (exit 2, the F4 and F5
    message), takes it with --skin, --profile or --defaults (which says what it used)."""
    import subprocess as sp
    bad = []
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        src = t / "bare.md"
        src.write_text("title: Bare\nlang: en\n---\n# One\n*Function*\n\nSome text.\n", encoding="utf-8")
        run = lambda *extra: sp.run([sys.executable, str(HERE / "render_pdf.py"), str(src), str(t / "bare.pdf"),
                                     "--engine", engine, *extra], capture_output=True, text=True, encoding="utf-8")
        r = run()
        want = "ask the user the style (intake F4) and the layout (F5), then write `skin:` and `profile:` in the header"
        if r.returncode != 2 or want not in r.stdout:
            bad.append(f"guard, {engine}: a header without skin nor profile gave exit {r.returncode}, want 2 with {want!r}")
        for extra in (("--defaults",), ("--skin", "basic"), ("--profile", "eco")):
            r = run(*extra)
            if r.returncode != 0:
                bad.append(f"guard, {engine}: {' '.join(extra)} gave exit {r.returncode} ({r.stdout.strip()[-160:]})")
            elif extra == ("--defaults",) and "defaults: bare.md names no skin and no profile; rendered with profile eco" not in r.stdout:
                bad.append(f"guard, {engine}: --defaults must say what it used ({r.stdout.strip()[:160]})")
        src.write_text("title: Bare\nlang: en\nprofile: eco\n---\n# One\n*Function*\n\nSome text.\n", encoding="utf-8")
        if run().returncode != 0:
            bad.append(f"guard, {engine}: a header with `profile:` was refused")
    return bad


def is_tagged(pdf_path):
    """True when the PDF declares itself tagged (pdfinfo, else the catalog's MarkInfo)."""
    if shutil.which("pdfinfo"):
        out = subprocess.run(["pdfinfo", str(pdf_path)], capture_output=True, text=True).stdout
        m = re.search(r"(?m)^Tagged:\s*(\w+)", out)
        if m:
            return m.group(1).lower() == "yes"
    import fitz
    with fitz.open(pdf_path) as doc:
        return "true" in doc.xref_get_key(doc.pdf_catalog(), "MarkInfo")[1].lower()


COURSES = {
    "fr": """title: Cours minimal
subtitle: Test de rendu
lang: fr
footer: Cours minimal
---
# Premiere section
*Fonction de la section*

## Un titre
Du texte avec une formule $a^2 + b^2 = c^2$ et un trou ____ a remplir. Voir la [section 1](#s1).

> [!tip]
> Un conseil.

<!-- rating -->

<!-- zone: 3 -->

# Seconde section
*Autre fonction*

Retour a la [section 0](#s0).

<!-- saut -->

Suite de la seconde section.
""",
    "en": """title: Minimal course
subtitle: Render test
lang: en
footer: Minimal course
---
# First section
*Function of the section*

## A heading
Text with a formula $a^2 + b^2 = c^2$ and a ____ to fill in. See [section 1](#s1).

> [!companion]
> A note for the helper.

<!-- rating -->

<!-- zone: 3 -->

# Second section
*Another function*

Back to [section 0](#s0).

<!-- pagebreak -->

More of the second section.
""",
    # Lists that Markdown folds into the paragraph unless list_spacing adds the blank line
    # (review of 2026-12-12): a list right after a paragraph, and a list with a nested list inside a box.
    "lists": """title: Listes
lang: en
footer: Listes
---
# Lists
*Function*

Intro line just before the list:
- first **bold** item
- second item
1. numbered **one**
2. numbered two

> [!tip]
> Sentence before the list in the box:
> - outer **alpha**
>   - inner **beta**
>   - inner gamma
> - outer delta
>
> 1. step **one**
> 2. step two

Right after the box, a paragraph with **bold**.

![A square](figures/square.svg)
- list straight after a figure, **bold**
- second

<!-- pagebreak -->
- list straight after a page break, **bold**
""",
    # Bug of 2026-12-12: the figure regex swallowed the blank line, so a bold paragraph and a list
    # right after a figure fell into the figure's HTML block and printed raw ** and "- ".
    # Question format of 2026-12-12: a ### title, a case box, then sub-questions as a list, each with its own zone.
    "question": """title: Question
lang: en
footer: Question
---
# Les questions
*Fonction*

### Question 9 - Le mot hébergement (8 points)

> [!example] Le cas
> Une phrase courte du cas.
>
> - donnée un ;
> - donnée deux.

Consigne en une ligne.

- **(a) Classe** deux activités (3 points)
<!-- zone: 4 -->
- **(b) Nomme** la solution (2 points)
<!-- zone: 3 -->

### Question 10 - Suite (4 points)
- **(a) Dis** pourquoi (4 points)
<!-- zone: 3 -->

# Fin
*Fonction*

Texte de fin.
""",
    "figure_para": """title: Figure
lang: en
footer: Figure
---
# Figure
*Function*

![A square](figures/square.svg)
**Bold paragraph straight after the figure.**
- list item **one**
- list item two
""",
}


# The automatic links (autolinks.py): its test course, without the inline image it keeps for its own test.
AUTOLINKS_COURSE = autolinks.EN.replace(" and ![Q3 image](figures/x.svg)", "")
AUTOLINKS_LINKS = 31  # links in the text of AUTOLINKS_COURSE: 24 made by autolinks.py (2 of them links back), 7 written by hand
AUTOLINKS_HAND = 7  # the hand links alone (`autolinks: no`)


ANCHORS_COURSE = """title: Anchors
lang: en
---
# Anchors
*Function*

See [the first place](#dup).

<!-- pagebreak -->

First <!-- anchor: dup -->place.

<!-- pagebreak -->

Second <!-- anchor: dup -->place.

```
<!-- anchor: fenced -->
```

And `<!-- anchor: inline -->` in code.
"""


def text_links(pdf_path):
    """[(page, target page)] of the internal links of the text: neither the contents page nor the
    footer's link back to it."""
    import fitz
    with fitz.open(pdf_path) as doc:
        return [(i, l.get("page", -1)) for i, p in enumerate(doc) if i > 0 for l in p.get_links()
                if l["kind"] != fitz.LINK_URI and l.get("page", -1) != 0], len(doc)


def autolinks_checks(render_fn, d, engine):
    """Both engines: AUTOLINKS_COURSE has its AUTOLINKS_LINKS links, each landing on a page of the
    text; with `autolinks: no`, only the link written by hand is left."""
    import contextlib
    import io
    bad = []
    for head, want in (("", AUTOLINKS_LINKS), ("autolinks: no\n", AUTOLINKS_HAND)):
        src, pdf = d / "autolinks.md", d / "autolinks.pdf"
        src.write_text(AUTOLINKS_COURSE.replace("lang: en\n", "lang: en\n" + head, 1), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code, _ = render_fn(src, pdf)
        tag = f"{engine}, autolinks{': no' if head else ''}"
        if code != 0:
            bad.append(f"{tag}: render failed with code {code} ({out.getvalue().strip()[-160:]})")
            continue
        links, pages = text_links(pdf)
        if len(links) != want or any(not 0 < target < pages for _, target in links):
            bad.append(f"{tag}: {len(links)} links in the text, want {want}, each with a target page: {links}")
    # Anchor markers inside code print as text; of two anchors with one name the first wins, with a note.
    src, pdf = d / "anchors.md", d / "anchors.pdf"
    src.write_text(ANCHORS_COURSE, encoding="utf-8")
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
        code, _ = render_fn(src, pdf)
    if code != 0:
        bad.append(f"{engine}, anchors: render failed with code {code}")
    else:
        import fitz
        with fitz.open(pdf) as doc:
            texts = [p.get_text() for p in doc]
        first = next((i for i, t in enumerate(texts) if "First place" in t), -1)
        links, _ = text_links(pdf)
        full = "\n".join(texts)
        if links != [(1, first)]:
            bad.append(f"{engine}, anchors: the link to a doubled anchor goes to {links}, want [(1, {first})]")
        if "<!-- anchor: fenced -->" not in full or "<!-- anchor: inline -->" not in full:
            bad.append(f"{engine}, anchors: a marker inside code did not print as text")
        if "anchor 'dup' is written 2 times" not in err.getvalue():
            bad.append(f"{engine}, anchors: no note for the doubled anchor ({err.getvalue().strip()})")
    src = d / "autolinks.md"
    src.write_text(AUTOLINKS_COURSE.replace("rise = Exercise 1", "rise = Exercise 9"), encoding="utf-8")
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code, _ = render_fn(src, d / "autolinks.pdf")
    if code != 1 or "rise = Exercise 9" not in out.getvalue():
        bad.append(f"{engine}: an unknown key-term target gave exit {code} without naming the pair")
    return bad


# The print options: a footer text on every page, a wide figure (both engines, print_checks).
PRINT_COURSE = """title: Print options
lang: en
footer: FOOTER_TEXT
---
# First section
*Function of the section*

A figure at the skin's width:

![A square](figures/square.svg)

<!-- pagebreak -->

The same figure across the text column (the marker in any case):

<!-- figure: Wide -->
![A wide square](figures/square.svg)

<!-- figure: wide -->
A marker that no figure follows changes nothing.

# Second section
*Another function*

Back to [section 0](#s0).
"""
PRINT_FOOTER = "Course footer on every page"
SQUARE = (0x4E / 255, 0x79 / 255, 0xA7 / 255)  # the fill of figures/square.svg


def square_widths(pdf_path):
    """{page: [width in mm of each drawn square]}: the figures of PRINT_COURSE, read back as vector shapes."""
    import fitz
    out = {}
    with fitz.open(pdf_path) as doc:
        for i, page in enumerate(doc):
            for dr in page.get_drawings():
                if dr.get("fill") and all(abs(a - b) < 0.02 for a, b in zip(dr["fill"], SQUARE)):
                    out.setdefault(i, []).append(round(dr["rect"].width / 72 * 25.4, 1))
    return out


def footer_line(pdf_path, page=0):
    """(text, size) of the left part of the footer of a page: the spans of its bottom band that
    start in the left half."""
    import fitz
    with fitz.open(pdf_path) as doc:
        pg = doc[page]
        h, w = pg.rect.height, pg.rect.width
        spans = [sp for b in pg.get_text("dict")["blocks"] for ln in b.get("lines", []) for sp in ln["spans"]
                 if sp["bbox"][1] > h - 45 and sp["bbox"][0] < w / 2 and sp["text"].strip()]
    spans.sort(key=lambda sp: sp["bbox"][0])
    return "".join(sp["text"] for sp in spans).strip(), round(max((sp["size"] for sp in spans), default=0), 1)


# A footer text with letters, dashes and arrows beyond Latin-1, and a check mark no shipped font has.
FOOTER_GLYPHS = "\u0141\u00f3d\u017a \u2013 \u0153 \u2192 \u2713"
FOOTER_400 = ("A long footer text of four hundred characters, much longer than any footer should be, "
              "to check that it is set smaller down to seven points, then cut with an ellipsis. ") * 3
FOOTER_400 = (FOOTER_400 + "x" * 400)[:400]


def print_cases():
    """(tag, footer text or None, layout options, expected left footer text or None)."""
    medium = PRINT_FOOTER + ", with a tail of words that makes it smaller than nine points"
    return (("footer", PRINT_FOOTER, {}, PRINT_FOOTER),
            ("glyphs", FOOTER_GLYPHS, {}, FOOTER_GLYPHS[:-1] + "?"),
            ("medium footer", medium, {}, medium),
            ("400 characters, paper", FOOTER_400, {}, None),
            ("400 characters, tablet", FOOTER_400, {"support": "tablet"}, None),
            ("no footer", None, {}, None))


def print_checks(render_fn, d, engine):
    """Both engines: the `footer:` text on every page, on one line, in the shipped fonts (a character
    none has prints as `?`), set smaller when too long, cut with an ellipsis under 7 pt; none without
    the key, the section title back in its place. A figure after `<!-- figure: wide -->` (any case)
    fills the text column, the other keeps the skin's width, also in lisible on a tablet page. dense
    with lisible prints one `advice:` and renders. Returns (problems, {tag: (footer text, size)})."""
    import contextlib
    import io
    import fitz
    bad, seen = [], {}
    (d / "figures").mkdir(exist_ok=True)
    (d / "figures" / "square.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40"><rect width="40" height="40" fill="#4e79a7"/></svg>',
        encoding="utf-8")
    labels = load_labels("en")
    for tag, footer, opts, want in print_cases():
        opts = dict({"density": "standard"}, **opts)  # one section per page: every page label is there
        text = PRINT_COURSE.replace("FOOTER_TEXT", footer) if footer else PRINT_COURSE.replace("footer: FOOTER_TEXT\n", "")
        src, pdf = d / "print.md", d / "print.pdf"
        src.write_text(text, encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
            code, info = render_fn(src, pdf, None, opts)
        tag = f"{engine}, {tag}"
        if code != 0:
            bad.append(f"{tag}: render failed with code {code} ({out.getvalue().strip()[-160:]})")
            continue
        with fitz.open(pdf) as doc:
            n_pages = len(doc)
            full = "\n".join(pg.get_text() for pg in doc)
        lines = [footer_line(pdf, i) for i in range(n_pages)]
        seen[tag.split(", ", 1)[1]] = lines[0]
        if footer:
            got = {t for t, _ in lines}
            if len(got) != 1 or len({sz for _, sz in lines}) != 1:
                bad.append(f"{tag}: the footer text differs from page to page: {sorted(got)}")
            left, size = lines[0]
            if want is not None and left != want:
                bad.append(f"{tag}: footer text {left!r}, want {want!r}")
            if footer == FOOTER_400 and not (left.endswith(ELLIPSIS) and size == FOOTER_FLOOR and len(left) < 400):
                bad.append(f"{tag}: a 400-character footer must be cut with an ellipsis at {FOOTER_FLOOR} pt, got {size} pt {left[-20:]!r}")
            if tag.endswith("medium footer") and not FOOTER_FLOOR <= size < 9:
                bad.append(f"{tag}: a footer a bit too long must be set smaller (7 to 9 pt), got {size} pt")
            if footer == FOOTER_GLYPHS and "\u2713" not in err.getvalue():
                bad.append(f"{tag}: no note naming the character no shipped font has")
        else:
            if any(PRINT_FOOTER in t for t, _ in lines):
                bad.append(f"{tag}: a footer text the course has not")
        for n, title, count in info["per_section"]:
            if n >= 0 and f"{labels['section']} {n} - {labels['page']} 1/{count}" not in full:
                bad.append(f"{tag}: the page label of section {n} is missing")
            if n >= 0 and not footer and f"{labels['section']} {n} · {title}" not in full:
                bad.append(f"{tag}: without footer text, the section title left the footer")
        if "figure: wide" in full.lower():
            bad.append(f"{tag}: the wide marker printed as text")
        if tag.endswith(", footer"):
            squares = square_widths(pdf)
            col = layout.column_mm(layout.resolve({}, opts))[0]
            normal, wide = squares.get(1, [0])[0], max(squares.get(2, [0]))
            if not (0.97 * col <= wide <= 1.01 * col) or not normal < 0.5 * wide:
                bad.append(f"{tag}: wide figure {wide} mm (text column {col} mm), normal one {normal} mm ({squares})")
    # lisible on a tablet page, 14 pt, dense: the wide figure within 2 mm of the column; one note for dense
    src, pdf = d / "print.md", d / "print.pdf"
    src.write_text(PRINT_COURSE.replace("FOOTER_TEXT", PRINT_FOOTER), encoding="utf-8")
    opts = {"support": "tablet", "size": "14", "density": "dense"}
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
        code, _ = render_fn(src, pdf, "lisible", opts)
    notes = [x for x in err.getvalue().splitlines() if x.startswith("advice: density dense")]
    if code != 0 or len(notes) != 1 or "lisible" not in notes[0]:
        bad.append(f"{engine}, lisible dense: exit {code}, want 0 with one note naming lisible ({err.getvalue().strip()!r})")
    else:
        col = layout.column_mm(layout.resolve({}, dict(opts, skin="lisible"), quiet=True))[0]
        wide = max(square_widths(pdf).get(2, [0]))
        if abs(wide - col) > 2:
            bad.append(f"{engine}, lisible tablet 14 dense: wide figure {wide} mm, text column {col} mm (more than 2 mm apart)")
    return bad, seen


# One course that uses every feature, rendered in every skin by the autotest.
SKINS_COURSE = """title: Skins
subtitle: Every feature, every skin
kicker: Autotest
for: A test reader.
lang: en
footer: Skins
cheat: 2
---
# Notion
*Running text long enough to measure the line length*

A walker keeps a steady pace on a flat path. After each hour, she has covered the same distance. On a graph of distance against time, her walk draws a straight line. The steeper the line, the faster she walks. The slope puts one number on that steepness, and the reader can compare two walks at a glance. To compute it, pick two points of the line, then divide the rise by the run, always in the same order.

A second paragraph keeps the measure honest. It has several full lines of ordinary prose, the kind a learner reads in every section, so the mean length of a line reflects the real text column of the skin and not a heading or a caption.

$$m = \\frac{y_2 - y_1}{x_2 - x_1}$$

| Line | Slope |
|---|---|
| Walker | 2/3 |

> [!tip]
> A tip.

> [!question]
> A question.

> [!info]
> More, see [section 1](#s1).

> [!warning]
> A warning.

> [!danger]
> A trap.

> [!abstract]
> A takeaway.

> [!example]
> An example.

> [!quote]
> "A quote."

> [!feynman]
> Explain it.

> [!companion]
> A note.

<!-- rating -->

# Check
*Question*

### Question 1 - The van (4 points)

> [!example] The case
> A van drives 90 km in 2 h.

Answer below.

- **(a) Compute** the slope (2 points)
<!-- zone: 2 -->
- **(b) Explain** it (2 points)
<!-- zone: 2 -->

A ____ to fill in. Back to [section 0](#s0).

# Cheat
*Cheat sheet*

## Cheat sheet

> [!abstract] The rule
> Slope = rise / run.

> [!danger] The trap
> Run / rise.
"""


def layout_checks(d, src):
    """The layout settings: measure in every combination, compact shorter than airy, tablet page,
    priority of the settings, invalid values."""
    import contextlib
    import io
    import itertools
    import fitz
    from playwright.sync_api import sync_playwright
    bad, pages = [], {}
    with sync_playwright() as p:
        browser = launch_browser(p)
        try:
            for skin, sup, size, den in itertools.product(skins.available(), layout.AXES["support"],
                                                          layout.AXES["size"], layout.AXES["density"]):
                pdf = d / "grid.pdf"
                opts = {"support": sup, "size": size, "density": den}
                with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
                    code, info = render(src, pdf, skin, opts, browser)
                tag = f"{skin}/{sup}/{size}/{den}"
                if skin == "lisible" and float(size) < layout.READABLE_FLOOR:  # advice, never a refusal
                    if code != 0 or "print.md §3" not in out.getvalue() or "advice:" not in err.getvalue() \
                            or not info.get("advice"):
                        bad.append(f"layout {tag}: exit {code}, want 0 with the advice (under 12 pt with lisible)")
                        continue
                if code != 0:
                    bad.append(f"layout {tag}: render failed with code {code}")
                    continue
                pages[(skin, sup, size, den)] = info["pages"]
                problem = measure_problem(pdf, layout.resolve({}, dict(opts, skin=skin), quiet=True),
                                          f"layout {tag}")
                if problem:
                    bad.append(problem)
                doc = fitz.open(pdf)
                if "@@" in "".join(pg.get_text() for pg in doc):
                    bad.append(f"layout {tag}: raw marker left in the text")
                if sup == "tablet" and size == "12" and den == "standard":
                    w, h = doc[0].rect.width / 72 * 25.4, doc[0].rect.height / 72 * 25.4
                    if abs(w - 180) > 1 or abs(h - 240) > 1:
                        bad.append(f"layout {tag}: tablet page {w:.0f} x {h:.0f} mm, want 180 x 240")
                    left = min(b[0] for b in doc[0].get_text("blocks")) / 72 * 25.4
                    if left > 12:
                        bad.append(f"layout {tag}: the cover starts {left:.0f} mm from the edge (print margin left)")
                doc.close()  # Windows: grid.pdf is overwritten on the next pass
            # priority: the option beats the header, which beats the profile
            head = src.read_text(encoding="utf-8").replace("lang: en", "lang: en\nprofile: pupil\nsize: 14", 1)
            prio = d / "prio.md"
            prio.write_text(head, encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                code, info = render(prio, d / "prio.pdf", None, {"density": "compact"}, browser)
            want = {"support": "paper", "size": "14", "density": "compact", "writing": "normal", "profile": "pupil"}
            if code != 0 or info.get("layout") != want or info.get("skin") != "basic":
                bad.append(f"layout priority: got {info.get('layout')} in {info.get('skin')}")
            for meta_line, opt in (("density: tight", {}), ("", {"size": "11"}), ("profile: kid", {})):
                wrong = d / "wrong.md"
                wrong.write_text(src.read_text(encoding="utf-8").replace("lang: en", "lang: en\n" + meta_line, 1),
                                 encoding="utf-8")
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    code, _ = render(wrong, d / "wrong.pdf", None, opt, browser)
                if code != 2 or "admitted" not in out.getvalue():
                    bad.append(f"layout: invalid {meta_line or opt} gave code {code} without the admitted values")
        finally:
            browser.close()
    for skin in skins.available():
        airy, compact = pages.get((skin, "paper", "12", "airy")), pages.get((skin, "paper", "12", "compact"))
        if airy and compact and not compact < airy:
            bad.append(f"layout {skin}: compact ({compact} pages) not shorter than airy ({airy})")
        dense = pages.get((skin, "paper", "12", "dense"))
        if dense and compact and dense > compact:
            bad.append(f"layout {skin}: dense ({dense} pages) longer than compact ({compact})")
        eco = pages.get((skin, "paper", "10.5", "compact"))
        if eco and compact and eco > compact:
            bad.append(f"layout {skin}: 10.5 pt compact ({eco} pages) longer than 12 pt compact ({compact})")
    return bad


def autotest():
    import fitz
    bad = []
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        for lang, text in COURSES.items():
            src, pdf = d / f"{lang}.md", d / f"{lang}.pdf"
            src.write_text(text, encoding="utf-8")
            (d / "figures").mkdir(exist_ok=True)
            (d / "figures" / "square.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40"><rect width="40" height="40" fill="#4e79a7"/></svg>',
                encoding="utf-8")
            code, info = render(src, pdf)
            if code != 0:
                bad.append(f"{lang}: render failed with code {code}")
                continue
            labels = load_labels(lang)
            with fitz.open(pdf) as doc:
                full = "\n".join(p.get_text() for p in doc)
            for n, _, count in info["per_section"]:
                if n < 0:
                    continue
                for j in range(count):
                    want = f"{labels['section']} {n} - {labels['page']} {j + 1}/{count}"
                    if want not in full:
                        bad.append(f"{lang}: footer missing: {want}")
            if info["internal_links"] <= 0:
                bad.append(f"{lang}: no internal link")
            if not is_tagged(pdf):
                bad.append(f"{lang}: PDF not tagged")
            if lang in ("lists", "figure_para", "question"):
                if "**" in full or re.search(r"(?m)^\s*[-*+] ", full):
                    bad.append(f"{lang}: raw Markdown left in the PDF text (** or a '- ' list marker)")
                words = (("Bold paragraph straight after the figure", "list item one", "list item two")
                         if lang == "figure_para" else
                         ("Question 9", "Le cas", "donnée deux", "(a) Classe", "(b) Nomme", "Question 10")
                         if lang == "question" else
                         ("alpha", "beta", "gamma", "delta", "numbered", "one", "step", "straight after a figure", "straight after a page break", "Right after the box"))
                for word in words:
                    if word not in full:
                        bad.append(f"{lang}: list text lost: {word}")
            if "@@" in full:
                bad.append(f"{lang}: leftover '@@' marker in the text")
            if labels["back_to_contents"] not in full:
                bad.append(f"{lang}: contents link label missing")
            md_meta = doc.metadata or {}
            if "Chrome" in (md_meta.get("creator") or "") or "Chrome" in (md_meta.get("producer") or ""):
                bad.append(f"{lang}: browser identity left in the PDF metadata")
        # Every skin renders every feature, with no dead link and a measure of 45 to 70 characters.
        src = d / "skins.md"
        src.write_text(SKINS_COURSE, encoding="utf-8")
        for skin in skins.available():
            pdf = d / f"skin-{skin}.pdf"
            code, info = render(src, pdf, skin)
            if code != 0:
                bad.append(f"skin {skin}: render failed with code {code}")
                continue
            if info.get("skin") != skin:
                bad.append(f"skin {skin}: rendered with {info.get('skin')}")
            doc = fitz.open(pdf)
            full = "\n".join(p.get_text() for p in doc)
            for word in ("Question 1", "(a) Compute", "Pitfall", "For the person helping", "Again", "Cheat"):
                if word not in full:
                    bad.append(f"skin {skin}: text lost: {word}")
            if "@@" in full or "**" in full:
                bad.append(f"skin {skin}: raw marker left in the text")
            dead = [l for p in doc for l in p.get_links()
                    if l["kind"] == fitz.LINK_GOTO and not 0 <= l.get("page", -1) < len(doc)]
            if dead or info["internal_links"] <= 0:
                bad.append(f"skin {skin}: dead or missing internal links ({len(dead)} dead)")
            if skin == "lisible" and not any("Atkinson" in f[3] for p in doc for f in p.get_fonts()):
                bad.append("skin lisible: Atkinson Hyperlegible not embedded")
            doc.close()  # Windows: the PDF is overwritten by the next skin
            problem = measure_problem(pdf, layout.resolve({}, {"skin": skin}, quiet=True), f"skin {skin}")
            if problem:
                bad.append(problem)
        code, _ = render(src, d / "nope.pdf", "nope")
        if code != 2:
            bad.append("an unknown skin did not stop with exit code 2")
        bad += autolinks_checks(render, d, "chromium")
        printed, seen = print_checks(render, d, "chromium")
        bad += printed
        # The footer text of both engines: the same characters at the same size, page for page.
        import render_typst
        typst_bad, typst_seen = print_checks(render_typst.render, d, "typst")
        bad += typst_bad
        for tag in seen:
            if seen[tag] != typst_seen.get(tag):
                bad.append(f"footer {tag}: Chromium {seen[tag]}, Typst {typst_seen.get(tag)}")
        bad += layout_checks(d, src)
        eco_bad, eco_rows = eco_checks(render, d, "chromium")
        bad += eco_bad
        print("\n".join(eco_rows))
    bad += guard_checks("chromium")
    for argv, want in ((["a", "--engine", "typst"], "typst"), (["--engine=chromium"], "chromium"), ([], DEFAULT_ENGINE)):
        if pop_engine_arg(argv)[0] != want:
            bad.append(f"--engine: {argv} did not give {want}")
    try:
        pop_engine_arg(["--engine", "latex"])
        bad.append("--engine accepted an unknown engine")
    except ValueError:
        pass
    page = page_html({"title": "t"}, [("s", "", "x")], pathlib.Path("."), load_labels("en"))
    if not cdn_assets.offline_dir():
        bad += cdn_assets.check_page_sri(page)
        if page.count('integrity="sha384-') != 3:
            bad.append("page: expected 3 integrity attributes (katex css, katex js, marked)")
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print("autotest: ok")
    return 0


ENGINES = ("chromium", "typst")
DEFAULT_ENGINE = "typst"


def pop_engine_arg(argv):
    """Remove `--engine <name>` (or `--engine=<name>`); return (engine, rest). ValueError if invalid."""
    engine, rest, i = DEFAULT_ENGINE, [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--engine" or a.startswith("--engine="):
            if "=" in a:
                engine, i = a.split("=", 1)[1], i + 1
            elif i + 1 < len(argv):
                engine, i = argv[i + 1], i + 2
            else:
                raise ValueError("--engine needs a value")
            engine = engine.strip().lower()
            if engine not in ENGINES:
                raise ValueError(f"unknown engine '{engine}'; admitted engines: {', '.join(ENGINES)}")
            continue
        rest.append(a)
        i += 1
    return engine, rest


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        engine, argv = pop_engine_arg(sys.argv[1:])
    except ValueError as e:
        print(f"error: {e}")
        return 2
    explicit = any(a == "--engine" or a.startswith("--engine=") for a in sys.argv[1:])
    if engine == "typst" and not (argv == ["--autotest"] and not explicit):
        import render_typst
        sys.argv = [sys.argv[0]] + argv
        return render_typst.main()
    try:
        defaults, args = pop_defaults_arg(argv)
        args = cdn_assets.pop_offline_arg(args)
        skin, args = skins.pop_skin_arg(args)
        if skin:
            skins.resolve(skin)
        options, args = layout.pop_layout_args(args)
    except (cdn_assets.AssetError, skins.SkinError, layout.LayoutError) as e:
        print(f"error: {e}")
        return 2
    if args == ["--autotest"]:
        return autotest()
    if len(args) != 2 or args[0].startswith("-"):
        print(__doc__)
        return 2
    refused = choice_guard(args[0], skin, options, defaults)
    if refused:
        return refused
    try:
        if cdn_assets.offline_dir():
            for note in cdn_assets.check_offline():
                print("note:", note)
        return render(args[0], args[1], skin, options)[0]
    except cdn_assets.AssetError as e:
        print(f"error: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
