# Print - the default for paper, and four evidence-based rules for courses on paper

Researched 2026-12-12, revised 2026-12-13 (0.10.0: the default `eco`). Each rule gives what to do, why, the sources and the level of evidence: **A** meta-analysis, **B** experimental study, **C** expert or official guide. Most typography research was run on screens; where a rule rests on screen studies, it says so. Complements `presentation.md`.

## 0. Sobriety on paper: the default is `eco`

**The decision.** Since 0.10.0 a course that names no profile is laid out with the profile `eco`. The maintainer decided it on 2026-12-13, after courses printed under the 12 pt floor of 0.4.0 to 0.9.0 came out far longer than the first course the skill produced:

> *"Les règles de min. 12 points font des cours beaucoup trop longs en nombre de pages. Revenir aux standards initiaux du premier cours : 10 pt, pleine largeur, petites marges ; il faut penser aux arbres et à la planète."* (the maintainer, 2026-12-13)
>
> *Translation: the 12-point minimum makes courses far too long in pages; go back to the first course's standards, 10 pt, full width, small margins; think of the trees and the planet.*

**What `eco` sets** (measured on the stylesheet of the first prototype's renderer: A4, margins 14 mm at the top and sides and 16 mm at the bottom, Helvetica 10.5 pt, line height 1.45, text the full width of the page, tables 9.8 pt, figures at most 72 % of the width and 82 mm high): the skin `basic`, A4 paper, **10.5 pt**, the text **the full width** between margins of 14 mm (16 mm at the bottom), line height **1.3** with the sections following each other (density `compact`), writing zones `normal`. Tables, captions and notes keep their size (9 to 10 pt in `basic`); headings shrink with the text but never under it; figures keep the skin's share of the (wider) column. The size `10` goes one step further. Any skin but `lisible` takes `eco`; a setting written in the header or given as an option still wins, axis by axis.

**Where the readability rules stay required.** For the profile `struggling-child`, a `pupil` who struggles with reading, the skin `lisible` and any dyslexic or low-vision reader, the rules of §3 and §4 are a recommended floor, advised and not enforced: 12 pt at least, 45 to 70 characters per line, line height 1.3 to 1.5. The renderers advise against a size under 12 pt with the profile `struggling-child` or the skin `lisible`, and `layout.resolve()` does the same for a struggling or dyslexic learner: they render with the size chosen (exit 0) and print one `advice:` line on stderr and in the output (`advice: 10.5 pt is under the 12 pt recommended for ...; print.md §3; keep it or choose 12, 13 or 14`); the skill never refuses a layout choice of the user. With the profile `pupil` they print one `advice:` line too and go on (the renderer does not know whether the pupil struggles: the intake does, and F5 uses it). A course with the skin `lisible` and no profile is not given `eco`: it keeps the skin's own 13 pt and line height 1.5. Everywhere else §3 and §4 become advice: the style question (F5, step 8) proposes a larger profile when the learner needs it, and `scripts/layout.py --recommend` proposes `eco` when nothing points elsewhere.

**Why it holds for a confident reader.** Legge and Bigelow (2011, §3) argue that the type sizes of everyday print sit near the low end of the range where reading speed is at its maximum for readers with normal vision, so 10 to 10.5 pt at a normal reading distance is no extreme for a fluent adult; that this carries over to a course on paper is this skill's reading of the review, not a measure. A full-width line of about 100 characters goes past the 45 to 90 characters Butterick advises (§4, **C**): that is the price paid for the paper, chosen by the maintainer, and the reason why `eco` is never the choice for a reader in difficulty. Line height 1.3 stays inside the 1.3 to 1.5 of §4.

**Measured** (2026-12-13, `examples/ddd-en` and `examples/fractions-fr`, on GitHub when the skill comes from a release zip; pages before 0.10.0, at the skin's own 12 pt, then with `eco`; each course in its own skin, `clean`, then in `basic`):

| Course | Engine | Own skin (`clean`) | `basic` |
|---|---|---|---|
| DDD (adult, 676 lines of source) | Typst | 40 -> 28 (-30 %) | 36 -> 27 (-25 %) |
| DDD | Chromium | 38 -> 29 (-24 %) | 36 -> 25 (-31 %) |
| Fractions (pupil, many answer zones) | Typst | 28 -> 22 (-21 %) | 25 -> 21 (-16 %) |
| Fractions | Chromium | 27 -> 22 (-19 %) | 25 -> 20 (-20 %) |

Full lines hold about 100 characters in `basic` (DDD: 103 with Typst, 101 with Chromium). The renderer's autotest renders the two examples before and after and check that `eco` gives fewer pages with the running text at 10.5 pt. The answer zones keep their height, so a course full of them gains less.

## 1. Put labels inside the figure, cut decoration

**Do:** write each label and short explanation inside the figure, next to the part it names, not in a legend below or on another page. Remove decorative images, anecdotes and colours that carry no meaning.

**Why:** when text and figure are apart, the learner holds one in memory while searching the other (split attention). Interesting but irrelevant details pull attention away from the content.

**Sources:**
- Chandler, P. & Sweller, J. (1991). Cognitive load theory and the format of instruction. *Cognition and Instruction*, 8(4), 293-332. Six experiments; integrated format beats separated format. **B**
- Ginns, P. (2006). Integrating information: A meta-analysis of the spatial contiguity and temporal contiguity effects. *Learning and Instruction*, 16(6), 511-525. 50 independent studies. **A**
- Rey, G. D. (2012). A review of research and a meta-analysis of the seductive detail effect. *Educational Research Review*, 7(3), 216-237. 39 effects; small to medium harm on retention, medium on transfer. **A**

**For the generator:** figure labels live in the SVG (`svg_kit.py`), never only in the caption; one figure per idea; no stock illustration.

## 2. Worked example, then faded example, then full problem

**Do:** for each new skill, print a fully worked example, then the same kind of problem with one step blank, then two steps blank, then a full problem. For learners who already know the field, shorten the worked part.

**Why:** a novice learns more from studying a solution than from struggling alone; removing steps one at a time moves them to independent work. For experts the same help becomes redundant and can hurt (expertise reversal).

**Sources:**
- Atkinson, R. K., Derry, S. J., Renkl, A. & Wortham, D. (2000). Learning from examples: Instructional principles from the worked examples research. *Review of Educational Research*, 70(2), 181-214. **B** (review)
- Renkl, A. & Atkinson, R. K. (2003). Structuring the transition from example study to problem solving in cognitive skill acquisition: A cognitive load perspective. *Educational Psychologist*, 38(1), 15-22. **B**
- Barbieri, C. A., Miller-Cotto, D., Clerjuste, S. N. & Chawla, K. (2023). A meta-analysis of the worked examples effect on mathematics performance. *Educational Psychology Review*, 35, art. 11. Mean g = 0.48. **A**
- Kalyuga, S., Ayres, P., Chandler, P. & Sweller, J. (2003). The expertise reversal effect. *Educational Psychologist*, 38(1), 23-31. **B**

**For the generator:** every notion with a procedure follows the sequence solved, faded, full; the intake level (novice, partial, advanced) sets how much is solved.

## 3. Body text: 12 pt where the readability rules are required, 13-14 pt for struggling readers

**Do:** where the readability rules are required (§0: a child or teenager who struggles, a dyslexic or low-vision reader, the skin `lisible`), set body text at 12 pt at least, 13 to 14 pt for young children and struggling or dyslexic readers. For a confident reader it is advice: the default `eco` sets 10.5 pt (§0). Nothing under 10 pt, captions and footers included; the skins' captions (9 pt) and the eco tables (9.8 pt) fall short of it, as the first prototype's did. Do not go larger "to be safe".

**Why:** reading speed rises until a critical print size, then stays flat; larger type adds pages without helping, and children read no better in much larger type.

**Sources:**
- Legge, G. E. & Bigelow, C. A. (2011). Does print size matter for reading? A review of findings from vision science and typography. *Journal of Vision*, 11(5):8. **B** (review)
- Katzir, T., Hershko, S. & Halamish, V. (2013). Study of print size in 2nd and 5th graders, *PLoS ONE*. Exact title and whether the reading was on screen or paper not confirmed. **B**
- British Dyslexia Association, Dyslexia Style Guide: 12-14 pt. The guide page could not be read (404); figures from secondary sources. **C**

**For the generator:** the `size` setting offers 10, 10.5, 12, 13 and 14 pt and nothing larger (§5); 10.5 pt is the default (`eco`, §0); `basic`, `clean` and `encre` are drawn at 12 pt, the `lisible` skin at 13 pt; a size under 12 pt is refused with the `lisible` skin or the `struggling-child` profile.

## 4. 45-70 characters per line, line spacing 1.3-1.5, left-aligned

**Do:** where the readability rules are required (§0), keep lines between 45 and 70 characters, spaces included; set line spacing at 1.3 to 1.5 times the type size (1.5 for dyslexic readers); align left, ragged right, no justification (or justification only with hyphenation). For a confident reader the measure is advice: at 10 and 10.5 pt (`eco`) the text runs the full width, about 100 characters per line, to save paper (§0).

**Exceptions:** the default `eco` (§0, full width at line height 1.3); the density `dense` (§5, for a long course printed for a confident adult only) sets the line spacing at 1.2 and, at 12 to 14 pt, about 68 characters per line.

**Why:** long lines make the eye lose the start of the next line; justification creates uneven gaps ("rivers") that slow struggling readers.

**Sources:**
- Butterick, M. *Practical Typography*: 45-90 characters per line, line spacing 120-145 %, justify only with hyphenation. **C**
- British Dyslexia Association, Dyslexia Style Guide (via secondary sources): line spacing at least 1.5, left-aligned, not justified. **C**
- Rello, L., Pielot, M. & Marcos, M.-C. (2016). Make it big! The effect of font size and line spacing on online readability. *CHI 2016*, 3637-3648. Line spacing matters little except at extremes; screen study. **B**

**For the generator:** at 12 to 14 pt the column is computed from the size and the support (§5); at 10 and 10.5 pt it is the full width between the eco margins. The renderers' autotests measure 45 to 70 characters per line at 12 to 14 pt in every skin, support and density, and check at 10 and 10.5 pt that the running text spans the column. The Typst engine (default since 0.7.0) takes the same column from `layout.py` and makes it the page margins of each section, and draws each line as a CSS line box (line height around the baseline), so the spacing of each skin is the stylesheet's; measured against the retired Chromium engine on 2026-12-12 (skins course: 68 characters per line in every skin with Typst, 67 with Chromium, at 12 pt). Since 0.16.0 Typst is the only engine (ADR 0005).

## 5. The layout settings: Goldilocks, not a cockpit

**Do:** offer four settings, a few steps each, and a recommended profile with one reason per setting; never a free slider. Larger is not better past the critical print size (§3), and every step up adds pages. Show the user the effect (every page and the page count, paginated live in the browser; an estimate, the PDF is the reference) before printing a long course: `scripts/build_layout_explorer.py`.

| Setting | Steps | Rule it applies | Evidence |
|---|---|---|---|
| `size` | 10 / 10.5 / 12 / 13 / 14 pt | §0: 10.5 pt by default (`eco`), full width at 10 and 10.5; §3: 12 pt minimum where the readability rules are required, 13-14 for young, struggling, dyslexic or low-vision readers, no larger | the maintainer's decision (§0); **B** (Legge and Bigelow 2011), **C** (BDA) |
| `density` | line height 1.5 / 1.4 / 1.3 / 1.2 | §4: 1.3 to 1.5; 1.5 for dyslexic readers (airy); compact (the default, with `eco`) also lets sections follow each other; dense (below) goes to 1.2 and about 68 characters per line | **C** (Butterick, BDA); line spacing matters little except at extremes, **B** (Rello et al. 2016, a screen study: carrying it to paper is this skill's inference) |
| `support` | A4 paper / tablet page 180 x 240 mm | at 12 to 14 pt the measure of §4 holds on both: the column is computed from size and support | design choice of the skill, no study cited |
| `writing` | zones x 0.75 / 1 / 1.5 | larger zones and ruling for a child's handwriting, smaller for an adult who writes little | design choice of the skill, no study cited |

**Two numbers under the settings, not measured.** They are settings of the skill, chosen when the layout was written; no maintainer's calibration and no study set them (checked 2026-12-17).

- **Space between blocks** (`layout.SPACING`, in em of the running text: paragraph, list item, box, heading above): airy 0.75 / 0.35 / 1.1 / 1.6, standard 0.45 / 0.22 / 0.8 / 1.3, compact 0.22 / 0.1 / 0.5 / 0.9, dense 0.15 / 0.06 / 0.4 / 0.75. Nearest reference: Butterick, *Practical Typography*, « space between paragraphs »: 4 to 10 pt, about 0.33 to 0.83 em at 12 pt (**C**). Airy and standard sit inside that range; compact (the default, with `eco`) and dense sit under it, on purpose, to save paper; whether they still separate paragraphs well enough is not measured. To calibrate: print one page of a real course in each density and note, per density, whether a reader sees where a paragraph ends.
- **Ruling of the answer zones** (`layout.RULING`, mm between two writing lines): small 7.0, normal 7.8, large 9.6. Nearest references: college ruled 7.1 mm (9/32 in) and wide ruled 8.7 mm (11/32 in) ([Ruled paper](https://en.wikipedia.org/wiki/Ruled_paper)); no standard found for 7.8 or 9.6. A course written before the `writing` setting keeps the normal ruling (`LEGACY_RULING`). To calibrate: print a zone at each step and have the learner write a sentence in it; keep the smallest step their handwriting fits.

By default the margins follow from the measure: at 12 to 14 pt, from the 45 to 70 characters (aiming at 62; about 68 in `dense`); at 10 and 10.5 pt they are the first prototype's, 14 mm (16 mm at the bottom), and the text fills the width between them.

**Three fine settings** (the maintainer's scenarios of 2026-12-17). They are never part of a profile or a ready-made style: a style leaves them at their first value, which renders the page byte for byte as before them; changing one makes the style "Custom, after <style>". Written in the course header like the four settings, given as options (`--margins`, `--leading`, `--accent`), kept in the plan (`plan.valeurs`).

| Fine setting | Steps | Bound it keeps |
|---|---|---|
| `margins` | normal (the margins above) / narrow / wide; paper narrow 10 mm (12 at the bottom), wide 24 mm at the sides; tablet narrow 6 mm, wide 16 mm | at 12 pt and more the column keeps its measure (§4): narrower margins centre it, they never lengthen the line; at 10 and 10.5 pt the text fills the new width |
| `leading` | auto (the density's) / 1.2 / 1.3 / 1.4 / 1.5 | the space between lines only: the density still sets the space between blocks and the page breaks. Under 1.4, an `advice:` for a learner under 16, struggling or dyslexic, or the skin `lisible` (§4: 1.4 to 1.5 for them); never a refusal |
| `accent` | auto (the skin's) / blue / green / brick / violet / charcoal | titles, rules, links and the footer's accent take the colour; each keeps a contrast of 4.5:1 at least (WCAG 2, level AA) on the sheet, the screen background of every skin and the tinted boxes (`layout.py --autotest`); ignored by `encre`, black and white |

`scripts/layout.py` holds the profiles (`eco`, the default, then `struggling-child`, `pupil`, `adult-paper`, `adult-tablet`, `quick-review`), the priority of the settings and `recommend()`; its reasons, in French and English, are in `templates/<lang>.json`, key `layout.reasons`.

### A long course printed for a confident adult: `density: dense`

**Do:** for a long course (more than about 30 pages) printed for an adult at ease with reading who wants to keep 12 pt, write `density: dense` in the header (any skin but `lisible`). With `eco` (10.5 pt, full width) the course is already shorter. Never for a child, a struggling or a dyslexic reader: keep `airy` or `standard` there. The renderers print one `advice:` line on stderr and in the output (the render goes on) when `dense` meets the `struggling-child` or `pupil` profile or the `lisible` skin, and `layout.resolve()` does the same for a learner under 16, struggling or dyslexic. A course with many answer zones and figures gains less: they keep their height.

**Why:** `dense` sets the line height at 1.2, the low end of Butterick's range (120-145 %, **C**) and under this skill's 1.3 (§4), and widens the column to about 68 characters per line (measured on the DDD example: median 66, 90th percentile 70 to 71 characters on full lines). It also tightens the space between blocks and chains the sections as `compact` does. Rello et al. (2016) found that line spacing matters little except at extremes, but they measured reading on screens; that 1.2 is no extreme on paper for a fluent reader is this skill's own inference, not a finding of the study.

**Measured** (Typst, 2026-12-13, before 0.10.0, `examples/ddd-en` in the GitHub repository, not shipped in the zip; 676 lines of source; pages, then mean characters per full line):

| Skin | Skin's own (12 pt) | 12 compact | 12 dense | 13 dense | 14 dense |
|---|---|---|---|---|---|
| `clean` (the course's skin) | 40, 65 | 35 (-13 %), 60 | 32 (-20 %), 66 | 34 (-15 %), 66 | 38 (-5 %), 66 |
| `basic` (the default skin) | 36, 66 | 32 (-11 %), 60 | 30 (-17 %), 66 | 31 (-14 %), 66 | 32 (-11 %), 67 |

`eco` (§0) gives 28 and 27 pages on the same course. The fractions example, full of answer zones, goes from 28 to 24 pages in `compact` and in `dense` alike, 22 with `eco`. The Chromium engine follows (`clean`, DDD: 38 pages with the skin's own values, 32 in `dense`, 29 with `eco`).

### The footer text

The `footer:` text of the course header stands at the left of the footer of every page, in the skin's
font (characters it lacks come from the other shipped fonts; a character none has prints as `?`, with a
`note:`). When it does not fit beside the page label, it is set smaller, down to 7 pt; under 7 pt it is
cut at 7 pt and ends with an ellipsis (…). Both engines take the text and its size from one function
(`render_pdf.footer_fit`, widths measured by Typst), so they print the same characters at the same size.
Keep it short enough to stay at the skin's footer size (9 to 10 pt): §3 asks nothing under 10 pt,
footers included, and the 7 pt floor is a last resort that the skin's 9 pt footer already falls short of.

### The page colour: on the screen only

A skin may colour the sheet (its `page-bg` token; today only `lisible`, `#fbf5e4`). The colour shows on the screen and **never prints**: Typst paints the sheet white and `scripts/pdf_background.py` lays on each page one annotation in the skin's colour, without the Print flag, in the blend mode Multiply, tagged for PDF/UA-1 (an `Annot` element with a description). A white skin gets nothing. Tested on 2026-12-16: Acrobat Reader (Windows) and pdf.js print white; veraPDF passes PDF/UA-1. An optional content layer was rejected: Acrobat honours its print state only through the `/AS` key, which PDF/UA-1 forbids. On the screen, Multiply also tints the white answer zones and darkens the coloured boxes a little (at most about 4 %). A reader that ignores the Print flag prints the colour.

## Not retained

- "Dyslexia fonts" (OpenDyslexic, Dyslexie): no benefit (Azzarello et al., 2026, *Annals of Dyslexia*, meta-analysis of 15 studies, g = -0.04; Wery & Diliberto, 2017). The apparent gain comes from wider spacing (Marinus et al., 2016). Do not recommend them.
- Atkinson Hyperlegible has no independent study: present it as a legibility choice, not a proven effect.
