<p align="center"><b>English</b> · <a href="README.fr.md">Français</a></p>

# Skins and layout showcase

The same short course, "Reading a slope", shown in each skin and in each layout. It holds a cover and its
contents, a notion with an explanatory figure, every box type (tip, question, going further, warning,
pitfall, key takeaway, example, quote, explain it in your own words, for the person helping), a KaTeX
formula, a table, the four Anki ratings, a question in the mock-exam format (title with points, case box,
one instruction, sub-questions each with its own answer zone) and part of a guided cheat sheet. The content
is neutral: no learner, no name.

<img src="../../../../docs/assets/skins-showcase.png" alt="The same course pages in the four skins">

| File | What it is |
|---|---|
| `Layout_explorer.html` | the layout explorer: the five profiles, the skin and the four settings; the course paginated live in the browser (Paged.js), every page and the page count |
| `Skins_showcase.pdf` | one landscape sheet per skin: the first page of the notion and the first page of the question, side by side |
| `Skins_showcase_basic.pdf`, `_clean.pdf`, `_lisible.pdf`, `_encre.pdf` | the whole course in each skin |
| `showcase.md` | the source |
| `figures.py`, `figures/slope.svg` | the figure, drawn with `scripts/svg_kit.py` |
| `build_showcase.py` | rebuilds everything above |

## Which skin for whom

| Skin | For whom | What changes |
|---|---|---|
| `basic` (default) | no particular need | Helvetica 12 pt, blue titles with a rule, an orange bar on question titles, tinted boxes with a coloured left bar, bordered tables (the first prototype's look) |
| `clean` | the screen, or a colour print | system sans-serif 12 pt, one action blue, light grey panels, airy spacing |
| `lisible` | children, struggling readers, readers with dyslexia | Atkinson Hyperlegible 13 pt, line height 1.5, wider letter and word spacing, cream sheet, bold as the only emphasis, larger headings (after the British Dyslexia Association style guide; sources in `references/presentation.md` §6) |
| `encre` | black-and-white print on a monochrome laser; adults in professional training | Helvetica 12 pt, line height 1.3, black and greys only, boxes drawn with one line style per type and a symbol, figures printed in greys |

At 12 to 14 pt every skin keeps a text column of 45 to 70 characters per line (`references/print.md` §4); at
10 and 10.5 pt (the default profile `eco`, §0) the text runs the full width. The renderer's autotest measures it in
every skin, support, size and density. The PDFs of this folder were rendered before 0.10.0, at the skins' own 12 pt
(13 pt in `lisible`); render them again (`python3 build_showcase.py`) to see `eco`.

## The layout explorer

<img src="../../../../docs/assets/layout-explorer.png" alt="The layout explorer: profiles and settings on the left, the paginated course and its page count on the right">

Built for a fictional learner: 13 years old, no particular need, a printed course. The recommendation is
then the `pupil` profile (basic, A4, 13 pt, standard, normal zones), marked with a star. The page holds the
course as `render_pdf.py` builds it, the four skins and the layout of the 432 admitted combinations (a size under
12 pt is greyed out with `lisible`), and nothing
rendered: at each change of profile, skin or setting, the browser rebuilds the stylesheet and paginates
the course again with Paged.js (300 ms after the last change; about 0.15 s on this course, about 2 s on an
80-page course). Every page shows as a thumbnail; click one, or use the arrows, to enlarge it. Open it in a
browser with network access (the pinned libraries come from the CDN with integrity hashes), or build it
with `--offline-assets <folder>` for a page that never touches the network. On a real course:

```bash
python3 ../../scripts/build_layout_explorer.py ../../path/to/Components/course.md Layout_explorer.html --learner "age=13"
```

**An estimate, the PDF is the reference.** Paged.js lays the pages out in the browser window,
`render_pdf.py` prints them with Chrome. Gap measured on 2026-12-12 (Paged.js against `render_pdf.py`):

| Course | Combination | Paged.js | PDF |
|---|---|---|---|
| this course | basic, A4, 10.5 pt, compact, normal (`eco`, measured 2026-12-13, Typst 4 too) | 4 | 4 |
| this course | basic, A4, 12 pt, standard, normal | 5 | 5 |
| this course | lisible, A4, 14 pt, airy, large | 7 | 7 |
| this course | encre, A4, 12 pt, compact, normal | 5 | 5 |
| this course | clean, tablet, 12 pt, standard, small | 7 | 7 |
| a real 80-page course | clean, A4, 12 pt, standard, normal | 82 | 83 |
| same | basic, A4, 12 pt, standard, normal | 77 | 76 |
| same | encre, A4, 12 pt, compact, normal | 70 | 70 |
| same | lisible, A4, 14 pt, airy, large | 123 | 118 |
| same | clean, tablet, 12 pt, standard, small | 100 | 98 |

The five rows of this course are checked by the explorer's autotest (gap allowed: 1 page, or 10 % on a
course of 20 pages or more). The real course's delivered PDF has 80 pages: it was rendered without any
layout key, so it keeps the skin's own spacing; writing the five settings in its header gives 83.

## Rebuild

```bash
python3 build_showcase.py
```

Or one skin by hand, from this folder: `python3 ../../scripts/render_pdf.py showcase.md out.pdf --skin encre`,
and one layout: `... --profile struggling-child`. In a real course, write `skin: encre` or `profile: pupil`
in the header of `course.md` instead.
