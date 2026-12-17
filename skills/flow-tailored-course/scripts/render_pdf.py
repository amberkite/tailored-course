#!/usr/bin/env python3
"""Render a course written in Markdown to an A4 PDF, one pagination per section.

The command line of the PDF, and the course reader shared by the renderer and the layout explorer.
The PDF is laid out by Typst (render_typst.py, the only engine since 0.16.0: ADR 0005 retired the
Chromium engine). This script reads the source (header, sections, boxes, automatic links), checks
the user's choice of style and layout, then hands over to render_typst.py. It also builds the HTML
of the course (`page_html`) that the layout explorer paginates in the browser.

Self-contained script: standard library, plus `cdn_assets.py` (KaTeX and marked, pinned, for the
explorer's page), `skins.py`, `layout.py`, `autolinks.py` and `render_typst.py` from the same skill.
It imports nothing from any other skill or project. PyMuPDF is used by the checks only.

Usage:
    python3 render_pdf.py <source.md> <output.pdf> [--skin <name>] [--profile <name>]
        [--support paper|tablet] [--size 10|10.5|12|13|14] [--density airy|standard|compact|dense]
        [--writing small|normal|large] [--offline-assets <folder>] [--defaults]
    python3 render_pdf.py --autotest       the reader and the command line
    python3 render_typst.py --autotest     the PDF

The style and the layout are the user's choice (F4 and F5, asked once the content exists): a source whose header has neither
`skin:` nor `profile:`, rendered without --skin or --profile, is refused (exit 2) with the message
"ask the user the style (F4) and the layout (F5), then write `skin:` and `profile:` in the
header". --defaults renders it anyway with the defaults (the profile eco, skin basic) and says so on
the output.

`--engine typst` is still accepted (it is the only engine); `--engine chromium` is a usage error
(exit 2) that says the engine was retired and how to rewrite a formula mitex cannot read.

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

--offline-assets <folder> is accepted and means nothing to the PDF (Typst needs no CDN).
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

Automatic links (autolinks.py): the statement and the answer of an exercise or a
quiz question are linked both ways, a mention such as "exercise 3" or "Q2" links to the item, key
terms link to where they are explained. `autolinks: no` in the header turns this off.

Requirements: python3 and the `typst` Python package (requirements.txt); no browser, no network.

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
import course_files  # noqa: E402  (the course file and the labels, read from the disk)
import cdn_assets  # noqa: E402  (pinned KaTeX and marked, integrity hashes, offline copies)
import layout  # noqa: E402  (support, size, density, writing, profiles)
import skins  # noqa: E402  (the stylesheets of ../skins/, footer colours, embedded fonts)
from course_prep import (  # noqa: E402,F401  (moved to course_prep.py; kept here for the callers)
    BREAK_KEPT, CALLOUT_ALIASES, CHOICE_MISSING, ELLIPSIS, FONTS_DIR, FOOTER_FLOOR, FOOTER_FONTS, LIST_ITEM,
    RATING_SHORT, SKIN_TEXT_FONT, WIDE_FIGURE, YESNO, choice_guard, fill_boxes, fit_footer, font_codepoints,
    footer_chain, footer_room, footer_runs, footer_text, link_course, list_spacing, pop_defaults_arg)
from render_checks import (  # noqa: E402,F401  (moved to render_checks.py; kept here for the callers)
    ANCHORS_COURSE, AUTOLINKS_COURSE, AUTOLINKS_HAND, AUTOLINKS_LINKS, COURSES, ECO_EXAMPLES, FOOTER_400,
    FOOTER_GLYPHS, PRINT_COURSE, PRINT_FOOTER, SKILL_DIR, SKINS_COURSE, SQUARE, autolinks_checks, body_size,
    eco_checks, footer_line, guard_checks, is_tagged, line_measure, measure_problem, print_cases, print_checks,
    square_widths, text_links, widest_line)

TEMPLATES = HERE.parent / "templates"

# The look of the page lives in ../skins/<name>.css (see skins.py); `basic` is the default.
# How much fits on a page (support, size, density, writing) lives in layout.py.


def load_labels(lang):
    """Return the `render` labels of templates/<lang>.json: course_files.load_labels."""
    return course_files.load_labels(lang)


def read_course(md_path):
    """(meta, sections) of a course file: course_files.read_course."""
    return course_files.read_course(md_path)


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


# ---- the course's footer text: one font chain, one fit, for both engines -------------------------


def footer_fit(meta, skin, lay, labels, size):
    """(text, size) of the course's footer text, measured by Typst with the shipped fonts."""
    text, missing = footer_text(meta, skin)
    if missing:
        print(f"note: the footer text holds characters no shipped font has, printed as '?': {' '.join(missing)}",
              file=sys.stderr)
    if not text:
        return "", size
    import render_typst
    return render_typst.footer_fit(text, skin, lay, labels, size)


def autotest():
    """The reader and the command line: --engine, the retired Chromium engine, the page the layout
    explorer gets. The PDF itself is tested by render_typst.py --autotest."""
    bad = []
    for argv, want in ((["a", "--engine", "typst"], "typst"), (["--engine=typst"], "typst"), ([], DEFAULT_ENGINE)):
        if pop_engine_arg(argv)[0] != want:
            bad.append(f"--engine: {argv} did not give {want}")
    for argv, word in ((["--engine", "latex"], "unknown engine"), (["--engine", "chromium"], "retired")):
        try:
            pop_engine_arg(argv)
            bad.append(f"--engine accepted {argv[1]}")
        except ValueError as e:
            if word not in str(e):
                bad.append(f"--engine {argv[1]}: message without '{word}': {e}")
    with tempfile.TemporaryDirectory() as d:
        src = pathlib.Path(d) / "c.md"
        src.write_text(COURSES["en"], encoding="utf-8")
        meta, sections = read_course(src)
        code, sections = link_course(meta, sections)
        if code or not sections:
            bad.append(f"the test course could not be read and linked (exit {code})")
        else:
            page = page_html(meta, sections, pathlib.Path(d), load_labels("en"))
            if "@@SEC$" not in page or "window.ready" not in page:
                bad.append("page_html: no section marker or no ready flag (the layout explorer needs them)")
            if not cdn_assets.offline_dir():
                bad += cdn_assets.check_page_sri(page)
                if page.count('integrity="sha384-') != 3:
                    bad.append("page: expected 3 integrity attributes (katex css, katex js, marked)")
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print("autotest: ok (reader, --engine, Chromium retired, explorer page)")
    return 0


ENGINES = ("typst",)
RETIRED = {"chromium": "the Chromium engine was retired in 0.16.0 (ADR 0005): Typst renders every course; "
                       "rewrite a formula mitex cannot read (references/print.md)"}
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
            if engine in RETIRED:
                raise ValueError(RETIRED[engine])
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
        _, argv = pop_engine_arg(sys.argv[1:])
    except ValueError as e:
        print(f"error: {e}")
        return 2
    if argv == ["--autotest"]:
        return autotest()
    import render_typst
    sys.argv = [sys.argv[0]] + argv
    return render_typst.main()


if __name__ == "__main__":
    sys.exit(main())
