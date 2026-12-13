# Print - four evidence-based rules for courses on paper

Researched 2026-12-12. Each rule gives what to do, why, the sources and the level of evidence: **A** meta-analysis, **B** experimental study, **C** expert or official guide. Most typography research was run on screens; where a rule rests on screen studies, it says so. Complements `presentation.md`.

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

## 3. Body text 12 pt minimum, 13-14 pt for struggling readers

**Do:** set body text at 12 pt at least; 13 to 14 pt for young children, struggling or dyslexic readers; nothing under 10 pt, captions and footers included. Do not go larger "to be safe".

**Why:** reading speed rises until a critical print size, then stays flat; larger type adds pages without helping, and children read no better in much larger type.

**Sources:**
- Legge, G. E. & Bigelow, C. A. (2011). Does print size matter for reading? A review of findings from vision science and typography. *Journal of Vision*, 11(5):8. **B** (review)
- Katzir, T., Hershko, S. & Halamish, V. (2013). Study of print size in 2nd and 5th graders, *PLoS ONE*. Exact title and whether the reading was on screen or paper not confirmed. **B**
- British Dyslexia Association, Dyslexia Style Guide: 12-14 pt. The guide page could not be read (404); figures from secondary sources. **C**

**For the generator:** the `size` setting offers 12, 13 and 14 pt and nothing larger (§5); `basic`, `clean` and `encre` are drawn at 12 pt, the `lisible` skin at 13 pt.

## 4. 45-70 characters per line, line spacing 1.3-1.5, left-aligned

**Do:** keep lines between 45 and 70 characters, spaces included; set line spacing at 1.3 to 1.5 times the type size (1.5 for dyslexic readers); align left, ragged right, no justification (or justification only with hyphenation).

**Exception:** the density `dense` (§5, for a long course printed for a confident adult only) sets the line spacing at 1.2 and about 68 characters per line.

**Why:** long lines make the eye lose the start of the next line; justification creates uneven gaps ("rivers") that slow struggling readers.

**Sources:**
- Butterick, M. *Practical Typography*: 45-90 characters per line, line spacing 120-145 %, justify only with hyphenation. **C**
- British Dyslexia Association, Dyslexia Style Guide (via secondary sources): line spacing at least 1.5, left-aligned, not justified. **C**
- Rello, L., Pielot, M. & Marcos, M.-C. (2016). Make it big! The effect of font size and line spacing on online readability. *CHI 2016*, 3637-3648. Line spacing matters little except at extremes; screen study. **B**

**For the generator:** A4 single column at 12 pt runs past 70 characters: use wider margins or a narrower text column; check the measure in each skin. Since 0.4.0 the column is computed from the size and the support (§5), and the renderer's autotest measures it in every skin, support, size and density. The Typst engine (default since 0.7.0) takes the same column from `layout.py` and makes it the page margins of each section, and draws each line as a CSS line box (line height around the baseline), so the spacing of each skin is the stylesheet's; its autotest measures every skin in every support, size and density, and `render_typst.py --parity` compares it with Chromium (measured 2026-12-12, skins course: 68 characters per line in every skin with Typst, 67 with Chromium).

## 5. The layout settings: Goldilocks, not a cockpit

**Do:** offer four settings, three steps at most each (density has a fourth, `dense`, kept for a long
printed course, see below), and a recommended profile with one reason per setting; never a free slider. Larger is not better past the critical print size (§3), and every step up
adds pages. Show the user the effect (every page and the page count, paginated live in the browser; an
estimate, the PDF is the reference) before printing a long course: `scripts/build_layout_explorer.py`.

| Setting | Steps | Rule it applies | Evidence |
|---|---|---|---|
| `size` | 12 / 13 / 14 pt | §3: 12 pt minimum, 13-14 for young, struggling, dyslexic or low-vision readers, no larger | **B** (Legge and Bigelow 2011), **C** (BDA) |
| `density` | line height 1.5 / 1.4 / 1.3 / 1.2 | §4: 1.3 to 1.5; 1.5 for dyslexic readers (airy); compact also lets sections follow each other; dense (below) goes to 1.2 and about 68 characters per line | **C** (Butterick, BDA); line spacing matters little except at extremes, **B** (Rello et al. 2016, a screen study: carrying it to paper is this skill's inference) |
| `support` | A4 paper / tablet page 180 x 240 mm | the measure of §4 holds on both: the column is computed from size and support | design choice of the skill, no study cited |
| `writing` | zones x 0.75 / 1 / 1.5 | larger zones and ruling for a child's handwriting, smaller for an adult who writes little | design choice of the skill, no study cited |

Margins are not a setting: they follow from the measure (45 to 70 characters, aiming at 62; about 68 in
`dense`).

`scripts/layout.py` holds the profiles, the priority of the settings and `recommend()`; its reasons,
in French and English, are in `templates/<lang>.json`, key `layout.reasons`.

### A long course printed for a confident adult: `density: dense`

**Do:** for a long course (more than about 30 pages) printed for an adult at ease with reading, write
`density: dense` in the header (any skin but `lisible`, size 12). Never for a child, a struggling or a
dyslexic reader: keep `airy` or `standard` there. The renderers print one `note:` line on stderr (the
render goes on) when `dense` meets the `struggling-child` or `pupil` profile or the `lisible` skin, and
`layout.resolve()` does the same for a learner under 16, struggling or dyslexic. A course with many answer
zones and figures gains less: they keep their height.

**Why:** `dense` sets the line height at 1.2, the low end of Butterick's range (120-145 %, **C**) and under
this skill's 1.3 (§4), and widens the column to about 68 characters per line (measured on the DDD example:
median 66, 90th percentile 70 to 71 characters on full lines). It also tightens the space between blocks
and chains the sections as `compact` does. Rello et al. (2016) found that line spacing matters little except
at extremes, but they measured reading on screens; that 1.2 is no extreme on paper for a fluent reader is
this skill's own inference, not a finding of the study. The size stays at 12 pt at least (§3): the sizes
under 12 pt of some legacy course renderers are not offered.

**Measured** (Typst, 2026-12-13, `examples/ddd-en`, on GitHub when the skill comes from a release zip; 676 lines of source; pages, then mean characters per full line):

| Skin | Default | 12 compact | 12 dense | 13 dense | 14 dense |
|---|---|---|---|---|---|
| `clean` (the course's skin) | 40, 65 | 35 (-13 %), 60 | 32 (-20 %), 66 | 34 (-15 %), 66 | 38 (-5 %), 66 |
| `basic` (the default skin) | 36, 66 | 32 (-11 %), 60 | 30 (-17 %), 66 | 31 (-14 %), 66 | 32 (-11 %), 67 |

No combination of the first three densities shortens this course by a quarter (best: 12 pt compact, -11 to
-13 %); `dense` reaches -17 to -20 % in the two skins. The fractions example, full of answer zones, goes
from 28 to 24 pages in `compact` and in `dense` alike. The Chromium engine follows (`clean`, DDD: 38 pages
by default, 32 in `dense`).

### The footer text

The `footer:` text of the course header stands at the left of the footer of every page, in the skin's
font (characters it lacks come from the other shipped fonts; a character none has prints as `?`, with a
`note:`). When it does not fit beside the page label, it is set smaller, down to 7 pt; under 7 pt it is
cut at 7 pt and ends with an ellipsis (…). Both engines take the text and its size from one function
(`render_pdf.footer_fit`, widths measured by Typst), so they print the same characters at the same size.
Keep it short enough to stay at the skin's footer size (9 to 10 pt): §3 asks nothing under 10 pt,
footers included, and the 7 pt floor is a last resort that the skin's 9 pt footer already falls short of.

## Not retained

- "Dyslexia fonts" (OpenDyslexic, Dyslexie): no benefit (Azzarello et al., 2026, *Annals of Dyslexia*, meta-analysis of 15 studies, g = -0.04; Wery & Diliberto, 2017). The apparent gain comes from wider spacing (Marinus et al., 2016). Do not recommend them.
- Atkinson Hyperlegible has no independent study: present it as a legibility choice, not a proven effect.
