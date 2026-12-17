"""The test courses and the checks of a rendered PDF, shared by the autotests of the renderers.

Rendering context (docs/architecture.md), used by the autotests only: the test courses (COURSES,
AUTOLINKS_COURSE, PRINT_COURSE, SKINS_COURSE), the measures of a PDF (line length, body size,
links, footer) and the checks that take a render function as their argument, so that they never
import the engine they check. Moved as they were from render_pdf.py, which keeps every name.
PyMuPDF and pypdf are needed by the checks only.
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import autolinks  # noqa: E402  (the autolinks test course)
import layout  # noqa: E402  (support, size, density, writing, profiles)
from course_files import load_labels, read_course  # noqa: E402  (the course file and the labels)
from course_prep import ELLIPSIS, FOOTER_FLOOR  # noqa: E402  (the footer's fit)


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
        want = "ask the user the style (F4) and the layout (F5), then write `skin:` and `profile:` in the header"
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

AUTOLINKS_LINKS = 32  # links in the text of AUTOLINKS_COURSE: 25 made by autolinks.py (3 of them links back), 7 written by hand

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

FOOTER_400 = (  # a test fixture, not a setting
    "A long footer text of four hundred characters, much longer than any footer should be, "
    "to check that it is set smaller down to seven points, then cut with an ellipsis. ") * 3

FOOTER_400 = (FOOTER_400 + "x" * 400)[:400]  # a test fixture, not a setting: a footer far too long, cut to 400 characters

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
    facts["tagged"] = is_tagged(pdf_path)
    return facts


def priority_checks(render):
    """The option beats the header, which beats the profile; an invalid value lists the admitted ones.
    render: the engine's render function (render_typst.render)."""
    import contextlib
    import io
    bad = []
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        base = SKINS_COURSE
        prio = d / "prio.md"
        prio.write_text(base.replace("lang: en", "lang: en\nprofile: pupil\nsize: 14", 1), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            code, info = render(prio, d / "prio.pdf", None, {"density": "compact"})
        want = {"support": "paper", "size": "14", "density": "compact", "writing": "normal", "profile": "pupil"}
        if code != 0 or info.get("layout") != want or info.get("skin") != "basic":
            bad.append(f"layout priority: got {info.get('layout')} in {info.get('skin')}")
        for meta_line, opt in (("density: tight", {}), ("", {"size": "11"}), ("profile: kid", {})):
            wrong = d / "wrong.md"
            wrong.write_text(base.replace("lang: en", "lang: en\n" + meta_line, 1), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                code, _ = render(wrong, d / "wrong.pdf", None, opt)
            if code != 2 or "admitted" not in out.getvalue():
                bad.append(f"layout: invalid {meta_line or opt} gave code {code} without the admitted values")
    return bad
