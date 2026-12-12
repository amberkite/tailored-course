# Skins showcase

The same short course, "Reading a slope", rendered once per skin. It holds a cover and its contents, a
notion with an explanatory figure, every box type (tip, question, going further, warning, pitfall, key
takeaway, example, quote, explain it in your own words, for the person helping), a KaTeX formula, a
table, the four Anki ratings, a question in the mock-exam format (title with points, case box, one
instruction, sub-questions each with its own answer zone) and part of a guided cheat sheet. The content
is neutral: no learner, no name.

| File | What it is |
|---|---|
| `Skins_showcase.pdf` | one landscape sheet per skin: the first page of the notion and the first page of the question, side by side |
| `Skins_showcase_clean.pdf`, `_basic.pdf`, `_lisible.pdf`, `_encre.pdf` | the whole course in each skin |
| `showcase.md` | the source |
| `figures.py`, `figures/slope.svg` | the figure, drawn with `scripts/svg_kit.py` |
| `build_showcase.py` | rebuilds everything above |

## Which skin for whom

| Skin | For whom | What changes |
|---|---|---|
| `clean` (default) | most learners, on screen or printed in colour | system sans-serif 12 pt, one action blue, light grey panels, airy spacing |
| `basic` | readers who prefer the look of the skill's first prototype | Helvetica 12 pt, blue titles with a rule, an orange bar on question titles, tinted boxes with a coloured left bar, bordered tables |
| `lisible` | children, struggling readers, readers with dyslexia | Atkinson Hyperlegible 13 pt, line height 1.5, wider letter and word spacing, cream sheet, bold as the only emphasis, larger headings (after the British Dyslexia Association style guide; sources in `references/presentation.md` §6) |
| `encre` | black-and-white print on a monochrome laser; adults in professional training | Helvetica 12 pt, line height 1.3, black and greys only, boxes drawn with one line style per type and a symbol, figures printed in greys |

Every skin keeps a text column of 45 to 70 characters per line (`references/print.md` §4); the renderer's
autotest measures it on each skin.

## Rebuild

```bash
python3 build_showcase.py
```

Or one skin by hand, from this folder: `python3 ../../scripts/render_pdf.py showcase.md out.pdf --skin encre`.
In a real course, write `skin: encre` in the header of `course.md` instead.
