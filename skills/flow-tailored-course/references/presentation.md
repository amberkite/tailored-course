# Presentation - 15 checkable layout rules and the 5 common errors

Read at steps 3, 5 and 8. Research compiled on 2026-12-11. Ratings as in `principles.md` §1.
For paper specifically (labels inside figures, faded examples, type size, 45 to 70 characters per line),
read also `print.md`. The four skins of the renderer are described in §6.

**General caveat.** Nearly all of Mayer's studies use adult students and screen media
(animation, narration), not printed A4 for struggling 10-18 year olds. The rules below are
transpositions. The renderer's neutral `clean` theme already applies rules 1, 2, 4, 12, 13.

## 1. The evidence behind the rules

| Principle | Statement | Evidence | Layout rule |
|---|---|---|---|
| Multimedia | words and pictures beat words alone | Mayer (2021), *Multimedia Learning*, 3rd ed.; strong for explanatory pictures (d = 1.35 on 13 comparisons: secondary, to verify; book doi:10.1017/9781316941355, dated 2020 by Cambridge) | each key notion has a picture that explains it |
| Coherence | delete extraneous material | 18 of 19 tests, median d = 0.86 (Mayer, via the "Research-based principles" chapter, UNH repository) | no clipart, textured backgrounds, off-topic anecdotes |
| Signalling | highlight essential material | 26 of 28, d = 0.70 in one source; 24 of 28, d = 0.41 in another: cite "0.4 to 0.7" | headings, key words in bold, arrows and numbers in figures, contents page |
| Spatial contiguity | printed words near the part of the graphic they name | 9 of 9, d = 0.82 | labels inside or against the figure, never "see figure 3 below" |
| Segmenting | learner-paced parts | 7 of 7, d = 0.67 | one idea per block, short pages, an exercise between blocks |
| Pre-training | key concepts before the lesson | 10 of 10, d = 0.78 | "words to know" box before the notions |
| Personalisation | conversational style | 13 of 15, d = 1.00 | direct address, short sentences, without talking down to a teenager |
| Image principle | no static image of the speaker | 4 of 7, d = 0.19 | no mascot repeated on every page |
| Split attention | integrate text and diagram | Chandler and Sweller (1992), *Br. J. Educ. Psych.* 62, 233-246; Ginns (2006), *Learning and Instruction* 16(6), 511-525, doi:10.1016/j.learninstruc.2006.10.001: 50 independent studies (abstract); mean d = 0.85 in one citing paper, 0.89 in another: to verify, cite "large" only | captions and step numbers on the diagram itself |
| Seductive details | interesting but irrelevant material hurts | Harp and Mayer (1998), *J. Educ. Psych.*; Rey (2012), *Educ. Research Review* 7(3) (abstract only) | an image has a declared role (explain, organise, remember) |
| Useful illustrations | non-decorative pictures help | Carney and Levin (2002), *Educ. Psych. Review* 14(1), 5-26 | decorative = margin, small, at most one per double page, never between an instruction and its exercise |
| Perceptual precision | position on a common scale beats length, angle, area, colour | Cleveland and McGill (1984), *JASA* 79, 531-554 | aligned bars and number lines rather than pies or areas |
| Dyslexia fonts | special fonts do not help | Wery and Diliberto (2017), *Annals of Dyslexia*; Kuster et al. (2018), *Annals of Dyslexia* 68(1); Marinus et al. (2016), *Dyslexia* 22(3): the gain came from spacing | a common sans-serif, well spaced; never impose OpenDyslexic |
| Italics | italics hurt reading | Rello and Baeza-Yates (2013), ASSETS '13 | no italics in body text |
| Letter spacing | extra spacing helps dyslexic children | Zorzi et al. (2012), *PNAS* 109(28) | slight extra letter and word spacing |
| Line length | short lines help | Schneps et al. (2013), *PLoS ONE* | 45 to 75 characters per line (Bringhurst: authority, no study) |
| Contrast and colour | WCAG 2.2, 1.4.3, 1.4.11, 1.4.1 | normative authority | 4.5:1 text, 3:1 large text and non-text; never colour alone |
| Plain language | ISO 24495-1:2023 | standard, not an efficacy study | relevant, findable; short sentences, defined terms |
| Tagged PDF | PDF/UA-1 (ISO 14289-1); Playwright `tagged=True`, `outline=True` (from 1.42) | authority | tagged, bookmarks, language, title; Chromium does not reach full PDF/UA |

## 2. The 15 checkable rules

| # | Rule | How to check |
|---|---|---|
| 1 | One common sans-serif font; no imposed dyslexia font; no italics or all-caps runs in body text | `pdffonts`; visual check |
| 2 | Body text 12 pt at least where the readability rules are required (a struggling child, a dyslexic or low-vision reader, the skin `lisible`; 14 pt aimed for struggling learners), 10.5 pt by default otherwise (`eco`, `print.md` §0); line height 1.3 to 1.5; left-aligned, not justified | stylesheet; measure on the PDF |
| 3 | Lines of 45 to 75 characters where the readability rules are required (full width with `eco`, `print.md` §0); no narrow table column that breaks words | count on 5 lines |
| 4 | Text contrast at least 4.5:1 (3:1 for 18 pt, 14 pt bold, borders and icons) | WCAG computation on the stylesheet colours |
| 5 | No meaning carried by colour alone: each box type has a written label and an icon; readable in greyscale | greyscale render |
| 6 | One idea per block; headings without skipped levels; numbered sections; contents page with internal links | list of headings and bookmarks |
| 7 | Every figure explains (declared role); at most one decorative image per double page, in the margin | review figures against their roles |
| 8 | Text and figure on the same page; labels in or against the figure; no reference to another page to understand a diagram | visual check |
| 9 | Every figure has a caption saying what to observe, and a non-empty alt text if it carries meaning | `alt` present in the source |
| 10 | A "words to know" box before the notions; the full thesaurus at the end | presence check |
| 11 | Each exercise self-contained on its page (statement, help, room to answer); answer space at least 1.5 times the expected answer | visual check |
| 12 | Orienting footer (section, page i/Y) at 9 pt at least; cheat sheet on one A4 page per version | `pdftotext` per page |
| 13 | Metadata: document language, title, bookmarks, tagged PDF | `pdfinfo` (Tagged, Title) |
| 14 | Selectable text; reading order = source order; no page of text as an image | `pdftotext` returns the content in order |
| 15 | Print margins at least 15 mm; no text at the edge; light, ink-saving background | measure on the render |

## 3. The 5 most common presentation errors

Synthesis from the principles above; their relative frequency is not measured by any source read.
1. Decorative or "seductive" illustrations next to a notion (clipart, mascot) that pull
   attention away (Harp and Mayer 1998; Rey 2012).
2. Figure separated from its explanation: caption or reference far from the diagram (split
   attention; Ginns 2006).
3. Wall of justified text, tight line spacing, long lines, italics or capitals for emphasis.
4. Meaning carried by colour alone, and pale colours on white (WCAG 1.4.1, 1.4.3).
5. No wayfinding: no contents, inconsistent headings, no announced goals, no key words
   before use.

## 4. Not found or not verified (do not claim)

- Full text of the British Dyslexia Association style guide: the 2023 PDF refused automated reading
  (403); its figures in §6 come from the search summary of that PDF and from copies hosted by third parties.
- Prevalence of colour blindness; the Okabe-Ito palette.
- Specific evidence for bar models and number lines with struggling learners.
- Evidence for a precise cheat-sheet or sketchnote format for 10-18 year olds.
- Exact PDF/UA requirements on language, reading order and `DisplayDocTitle`.
- Figures of Rey (2012), Larwin et al. (2013), Schroeder and Cenkci (2018).

## 5. Sources

- Mayer, "Research-Based Principles for Designing Multimedia Instruction" (tables based on
  Mayer 2021), University of New Hampshire teaching resource hub (PDF).
- WCAG 2.2 Understanding 1.4.3 and 1.4.1: w3.org/WAI/WCAG22/Understanding/.
- Wery and Diliberto: PMC5629233. Kuster et al.: PMC5934461. Zorzi et al.: PubMed 22665803.
- ISO 24495-1:2023, iso.org/standard/78907.html.
- Chromium tagged PDF test against veraPDF: dev.classmethod.jp, "accessible-pdf-generation".

## 6. The four skins

One stylesheet per skin in `skins/<name>.css` (the rules) and one token file in `skins/tokens/<name>.json` (its colours, in the W3C Design Tokens format, generated into CSS variables and a Typst dictionary), chosen by
`skin:` in the course header or `--skin <name>` (the option wins), or set by a layout profile
(`print.md` §5). The default is `basic` since 0.4.0 (`clean` before). How much fits on a page
(support, size, density, writing) is a separate choice, the layout: `print.md` §5 and `scripts/layout.py`; by
default the profile `eco` (10.5 pt, full width, `print.md` §0) in any skin but `lisible`. Every skin keeps every
feature and, at 12 to 14 pt, a text column of 45 to 70 characters per line in A4 single column (`print.md` §4),
measured by the renderer's autotest on the text extracted from the PDF.

| Skin | For whom | What it sets |
|---|---|---|
| `clean` | the screen (profile `adult-tablet`), or a colour print | SF Pro or the system sans-serif, 12 pt, line height 1.47, one action blue, light grey panels |
| `basic` (default) | no particular need (profiles `pupil`, `quick-review`); the first prototype's look | Helvetica 12 pt, Tableau blue titles, an orange bar on question titles, tinted boxes with a 4 px coloured bar, bordered tables |
| `lisible` | children, struggling readers, readers with dyslexia | Atkinson Hyperlegible 13 pt, line height 1.5, slightly wider letter and word spacing, cream sheet, bold as the only emphasis (no italics, no underline), left-aligned, space between paragraphs, larger bold headings |
| `encre` | black-and-white print on a monochrome laser; adults in training | Helvetica 12 pt, line height 1.3, black ink and greys only, no colour fill, boxes drawn with one line style per type and a monochrome symbol, figures printed in greys |

**Source of `lisible`: British Dyslexia Association, *Dyslexia Style Guide* (2023),
cdn.bdadyslexia.org.uk/uploads/documents/Advice/style-guide/BDA-Style-Guide-2023.pdf, consulted
2026-12-12 through a search summary (the PDF itself refused automated reading).** Retained: a plain
sans-serif font; body text 12 to 14 pt (1 to 1.2 em), some readers preferring larger; line spacing
about 1.5; a single-colour background that is light but not white, with dark text; emphasis in bold,
not italics or underlining; left alignment without justification; short paragraphs with space between
them. "Cream or a soft pastel colour" instead of white is the wording of an earlier edition hosted by a
local authority (wigan.gov.uk, *Dyslexia Style Guide*): to check against the 2023 text.
Level **C** (expert guide), not an efficacy study: the evidence in §1 (Zorzi et al. 2012 on spacing,
Rello and Baeza-Yates 2013 on italics) and in `print.md` §3 and §4 is what supports the choices.

**Font of `lisible`: Atkinson Hyperlegible**, Braille Institute of America, SIL Open Font License 1.1,
shipped in `assets/fonts/` with its `OFL.txt` (regular and bold, woff2, from the font's public
repository) and embedded in every output, so it needs no network. It is a legibility choice: no
independent study shows a reading gain (`print.md`, "Not retained"); it is not a "dyslexia font".

**`encre`, no colour alone.** The box types differ by line style (solid, dashed, dotted, double, thick
left bar) and by a symbol before the title, in addition to the written title; the pinned runs of the
Explore page differ by dash pattern. Figures drawn with `svg_kit.py` keep their colours in the SVG;
the skin prints them in greys, so labels and positions must carry the meaning (rule 5 above).
