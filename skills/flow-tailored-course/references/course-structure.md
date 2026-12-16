# Course structure - the nine sections, the annexes and the source format

Read at steps 3 and 4. The skeletons in `templates/course-skeleton.<lang>.md` follow this file.

## Contents
1. The source format (`course.md`, `mock-exam.md`)
2. Markers
3. Box types
4. The nine sections (one section, one function)
5. The notion block
6. The four ratings and their criteria
7. The guided cheat sheet
8. Internal links
9. The review calendar (Annex B)

## 1. The source format

A header of `key: value` lines up to the first line that is exactly `---`, then one section
per level-1 heading (`# `). The first line of each section, in italics, states its function.

| Key | Content |
|---|---|
| `title` | course title |
| `subtitle` | one line under the title |
| `kicker` | small line above the title (e.g. "Tailored course") |
| `for` | who the course is for (first name or nickname, age, year, interests); may contain `<b>` |
| `footer` | text shown at the left of the footer of every page, cover included, on one line: set smaller when too long, down to 7 pt, then cut with an ellipsis; in the shipped fonts (a character none has prints as `?`); the page label stays at the right (`print.md` §5) |
| `hero` | cover figure, e.g. `figures/hero.svg` |
| `cover` | `no`: no cover page; a title block (kicker, title, subtitle, `for`) opens the first section (Typst engine). For a short document: the mock exam and its answer key. Absent: a cover with the contents |
| `lang` | `fr` or `en` (labels come from `templates/<lang>.json`) |
| `cheat` | index of the cheat sheet section (8 in the standard course); the renderer lays it out in two columns |
| `autolinks` | `no` turns the automatic links off (§8); absent or `yes`, they are on |
| `secondary` | the numbers of the secondary sections, which get the links back (§8): `5, 6, 7, 9`; `none`; absent, found from their titles |
| `skin` | the style chosen once the content exists (F4, step 8): `basic`, `clean`, `lisible`, `encre` or `encyclo` |
| `profile` | the layout chosen with it (F5, step 8): `eco` (the default), `struggling-child`, `pupil`, `adult-paper`, `adult-tablet`, `quick-review`; `size:`, `density:`, `support:`, `writing:` override one setting (`print.md` §5) |

The renderers refuse a header with neither `skin:` nor `profile:` (exit 2): the style and the layout are
the user's choice, asked once the content exists (F4, F5, step 8).

**No label on the learner.** `title`, `subtitle`, `kicker`, `for` and `footer` are printed on the cover
or on every page, and the course is left on a desk. They name the learner, the subject and what
drives them (interests, goal); never a level, a grade, a difficulty, a delay or a diagnosis ("struggling
since September", "failing", "dyslexic", "weak in maths"). A gap is said as a goal ("to master the
sign of a trinomial"), inside the course, not on its cover. The reviewer checks it (step 9).

The `for` line is the only place the profile appears in the course. `export_notebooklm.py`
drops it.

Headings: `#` section, `##` part, `###` notion or exercise, `####` below. Maths in KaTeX
between `$...$` and `$$...$$`. A word or an acronym inside a formula goes in `\text{}`
(`$\text{VAN} = \sum \dots$`, `$\text{NPV}$`): bare letters are set as a product of variables, in
italics and spaced as such. Every page of a section gets a footer: at the left the `footer` text, or
"Section N · Title" when the header has none; at the right "Section N - page i/Y". The footer is text only
(a page artifact of the PDF/UA-1 file, with no link in the Typst PDF).

**Exercises and quiz questions with several parts** use the layout of `mock-exam.md` §3 bis:
a `###` title with its points, the case in a `> [!example] The case` box (sentences of 20 words
at most, data in a list), one instruction line, then the sub-questions as a list, one per line,
each with its bold action verb and its points, each followed by its own zone. Never several
instructions in one sentence, never one zone shared by several sub-questions.

## 2. Markers

| Marker | Effect |
|---|---|
| `> [!type] Title` | typed box (types in §3); continuation lines start with `>` |
| `<!-- zone: N -->` | blank writing zone of N lines (2 to 10) |
| `<!-- rating -->` | the four Anki ratings as tick boxes, after a quiz question; in a table cell, the short form (four boxes with an initial, a legend under the table) |
| `<!-- yesno -->` | two boxes to tick, yes and no |
| `<!-- pagebreak -->` | page break |
| `____` | a blank to fill in the text |
| `\boxed{\phantom{0}}` | a blank inside a formula |
| `![What to observe](figures/x.svg)` | figure; the caption says what to see, it becomes the alt text |
| `<!-- figure: wide -->` | on the line just before a figure (any case: `Wide`, `WIDE`): that figure fills the width of the text column (at most 85 % of the page body high); the others keep the skin's width. Invisible in any Markdown viewer; a marker no figure follows changes nothing |
| `<!-- anchor: name -->` | an anchor where it stands, the target of `[text](#name)` (§8) |
| `<!-- links: term = target ; term = target -->` | key terms linked to where they are explained (§8); removed from the PDF |

A figure stands on a line of its own, outside any list: a figure inside a list item (`- ![...](...)`, or
indented under an item) is not supported by either engine, with or without the wide marker; put it after
the list.

Aliases accepted from the first prototype: `<!-- note -->` = `<!-- rating -->`,
`<!-- saut -->` = `<!-- pagebreak -->`, box type `parent` = `companion`; and `<!-- liens: ... -->` =
`<!-- links: ... -->`.

A word between angle brackets in running text (`<tag>`, `<x>`) is read as inline HTML (CommonMark) and
disappears from the PDF: write it in backticks (`` `<tag>` ``) or escape it (`\<tag>`). Other HTML comments
are dropped too; a `<!--raw-typst ...-->` comment never runs (Typst code from a course is refused).

## 3. Box types

Each type has a written label, an icon and a colour in the renderer (never colour alone).
The default label comes from `templates/<lang>.json`; the title you write after `[!type]`
replaces it.

| Type | Use | Typical titles (EN / FR) |
|---|---|---|
| `tip` | method, where to start, how to use a page | Where to start? / Par où commencer ? |
| `question` | why it works | Why does it work? / Pourquoi ça marche ? |
| `info` | analogy from the learner's world; word bank | Analogy: ... / Analogie : ... |
| `warning` | caution, placed just **before** the risky step | Warning / Attention |
| `danger` | pitfall: the typical error, why it is wrong, a counter-example | Pitfall / Piège à éviter |
| `abstract` | takeaway; words to know; cheat sheet box | Key takeaway / À retenir |
| `example` | worked example | Worked example / Exemple résolu |
| `quote` | verbatim quote with source; optional joke | Quote / Citation |
| `feynman` | explain it in your own words; the "don't fool yourself" rule | Explain it to an 8-year-old / Explique-le à un enfant de 8 ans |
| `companion` | for the person who helps | For the person helping / Pour la personne qui accompagne |

## 4. The nine sections

| # | Section (EN / FR) | Function | Must contain |
|---|---|---|---|
| 0 | How this course works / Comment fonctionne ce cours | find one's way | table "you do this / because / where / source", one principle per line (`principles.md` §6); the `feynman` box with the 1974 quote; Anki presented with its free options (`anki-guide.md` §1); the path in 5 steps with durations; the `companion` box |
| 1 | Entry self-assessment / Autoévaluation d'entrée | locate oneself | how-to box (answer without the course, check in the answer key, rate honestly); the four ratings table (§6); the `danger` box "a lucky answer is Again"; **first the prerequisite mini-test** (one question per prerequisite, `<!-- rating -->`, each linked to its catch-up page in Annex A: Again or Hard there means "read the catch-up page and study the `prereq` cards before the notions"); then the quiz (4 to 10 questions, at least one per notion, each followed by `<!-- rating -->` and a zone); the gap map table (question, my rating, notion to reread with link) |
| 2 | The notions / Les notions | understand | the "words to know" box first; one notion block per notion (§5) |
| 3 | Practice / L'entraînement | practise | exercises from the most guided to the freest (very guided, steps only, method only); mixed types after the blocks; at least one "find the error" item (a worked solution with one wrong step to find, explain and fix); one in three neutral; an early hard exercise with a right to fail |
| 4 | Exit self-assessment / Autoévaluation de sortie | measure oneself | the same quiz (link back to section 1, no copy); table before / after / progress; how to read it; the error log (my error, why, what I do next time) with the Waitzkin "investment in loss" box |
| 5 | Answer key / Le correctif | correct oneself | every quiz question and exercise, step by step, one operation per line; never the bare answer |
| 6 | Remember with Anki / Retenir avec Anki | memorise | why daily cards (forgetting-curve figure), install, import, update, settings, daily loop (`anki-guide.md` §2) |
| 7 | Thesaurus / Le thésaurus | find a word | table: key word, meaning, synonyms, false friends, see (link) |
| 8 | Cheat sheet / La cheat sheet | review everything on one page | guided version to fill (§7), page break, corrected version |
| 9 | Annexes / Annexes | catch up and plan reviews | `## Annex A - Prerequisites to review` (one page per prerequisite, separated by `<!-- pagebreak -->`: what it is, one worked example, two quick exercises with answers, the `prereq` cards to study, a link back to the mini-test); `## Annex B - Review calendar` (§9) |

The renderer numbers sections from 0 in their order of appearance; nothing limits their
number, so the annexes are simply section 9.

## 5. The notion block

In this order, under `## Notion N - <short claim>`:
1. **Analogy** (`info`), drawn from the learner's interests, carrying the structure.
   **Concrete to abstract**: start from this concrete case, then move to the general
   notation (Fyfe et al. 2014).
2. **The idea** in 2 to 4 short sentences.
3. **Figure** that explains, with a caption saying what to observe (at least one per notion).
4. **Worked example** (`example`), every step written; then a **faded example**: the same
   type with one step left blank (`____`), the next with two (Renkl and Atkinson).
5. **Self-explanation prompt**, right after the worked example: "Why this step?" with a
   short zone (Chi). Then **why it works** (`question`).
6. **Pitfall** (`danger`): the typical or real error, why it is wrong, a counter-example.
7. **Feynman test** (`feynman`): "explain in two sentences, without the word X, why ..."
   followed by a zone.
8. **Takeaway** (`abstract`): one or two lines.

A notion rated Easy by most learners of its kind may shrink to idea, figure and takeaway.

## 6. The four ratings and their criteria

The same scale in the entry quiz, the exit quiz and the deck.

| Rating (EN / FR) | Choose it when... | Then |
|---|---|---|
| **Again / À revoir** | the answer is wrong, or right by chance, or you could not start | reread the notion, then redo the question |
| **Hard / Difficile** | right, but after a long effort, a hesitation, or a look at a hint | reread the notion's takeaway |
| **Good / Correct** | right, after a normal moment of thought | nothing: carry on |
| **Easy / Facile** | right at once, and you could explain it to someone | nothing: you may skip this notion |

In French the labels are exactly À revoir, Difficile, Correct, Facile (the French Anki buttons).

## 7. The guided cheat sheet

The learner makes the sheet (`principles.md` §4, cheat sheets). The guided version has:
1. **A three-step instruction** (`tip`): close the course and answer in your own words;
   stuck, read the hint, reread that place, close it and write; check against the corrected
   version and fix in colour.
2. **A word bank** (`info`): the key words, shuffled.
3. **One box per key idea**, each with one question, blanks or a zone, and a **hint that says
   where to look** (a link to the notion, the figure or the box).
4. A drawing box (`feynman`) when the subject allows a picture.
Then `<!-- pagebreak -->` and `## Corrected version` with the same boxes filled in, and the
figure. Each version fits on one sheet of A4: the boxes on the front; the drawing box, when the front
is full, on the back (`<!-- pagebreak -->` then `## On the back: the drawing`). A drawing zone of
10 lines does not fit beside 7 notions in airy or standard density: tighter line spacing alone does
not save it (measured on the first real test), so plan the back from the start rather than shrink
the zones. Read the render's page count for the section (`S8 ...: n page(s)`): 3 pages = front,
back, corrected version; 4 or more = cut a box or shorten a zone.

## 8. Internal links

As `render_pdf.py` builds them (checked in its source on 2026-12-13), in both engines:
- A section: `#s<n>`, n counted from 0 in order of the `# ` headings: `[section 6](#s6)`,
  annexes `#s9`.
- A `##` or `###` heading (not `####`): its slug, i.e. lowercase, accents removed, every run
  of characters other than `a-z` and `0-9` turned into one hyphen, leading and trailing
  hyphens dropped: `## Notion 2 - Changer la taille` -> `#notion-2-changer-la-taille`;
  `## Annex A - Prerequisites to review` -> `#annex-a-prerequisites-to-review`.
- Two headings with the same text get the same slug: keep `##` and `###` titles unique.
- Anywhere else, `<!-- anchor: name -->` (letters, digits, `-`, `_`) sets an anchor where it
  stands, the target of `[text](#name)`: in front of a bold label, `<!-- anchor: q2-why -->**Q2.**`.
  Inside code it is plain text. Two anchors with one name: links go to the first, and the render prints
  a `note:` naming it.
- The renderer fails on a link without a target: run it, read the error, fix the slug.
- Link text says where it goes ("notion 2, the worked example"), never "click here".

**Automatic links** (`scripts/autolinks.py`, the same Markdown for both engines; on unless the header
says `autolinks: no`, and then the PDF is what it was without them):
- **Items.** A `##`/`###` heading, or a bold label at the start of a line, whose text starts with an
  item word and a number (`Exercise 3`, `Q2`, `Exercise 2.1`; a number alone is no item), followed by
  the end of the label, `.`, `:`, `)`, ` (` or ` - ` and a title: `### Exercise 3 (guided) - The walker`,
  `**Q2.**`, `**P1.**`, `## Notion 2 - ...`. `## Q3 2025 results` and `**Exercise 3 times a day**` are
  not items. The words are `render.autolinks.items` of `templates/<lang>.json` (English: Exercise,
  Question or Q, P, Notion, Prerequisite; French: Exercice, Question or Q, P, Notion, Prérequis); a course
  language without its file uses the English words and labels. `Q` and `P` count in capitals only.
- **Statement and answer.** The answer key is recognised by its section title: every section whose
  title contains "answer key", "answers", "solutions", "corrig" (Corrigé) or "correctif", in any case.
  Exercises, quiz questions (`Q`) and prerequisite questions (`P`) have answers (`answered: true` in
  the template); notions and prerequisites do not. When such an item appears outside the answer key
  and inside one, the first occurrence outside gets `→ answer` (French `→ correctif`) and the answer
  gets `← statement` (`← énoncé`), right after the label or on the line after the heading.
  `**Quiz.**` in the answer key links back to the quiz heading. So write the answer under the same
  label: `**Exercise 3.**`, `**Q2.**`. The render prints a `note:` line (never an error) for an item
  written twice outside the answer key (links go to the first) and, in a course that pairs other
  statements with their answers, for an answer without statement.
- **Mentions.** In running text, "exercise 3", "Q2", "notions 1 and 3" link to the item, unless the
  number is followed by another number (`Q1 2026`) or a word of `not_before` (English "times", "x";
  French "fois", "x"). Never in a heading, a link (inline, reference-style, or with its text over two
  lines), a reference definition, a URL, an image, code, a formula, a comment, a box title, or the
  item's own block; a mention of an item that does not exist stays plain text.
- **Key terms.** `<!-- links: bounded context = Notion 3 - A word holds one meaning inside a boundary ;
  ubiquitous language = Notion 2 - One language, from the meeting to the code -->`, once anywhere in
  the course, links the first occurrence of each term in each section (whole word, any case, plural s
  allowed) to its target: a `##`/`###` heading text, a section title, an item name (`Exercise 3`), or
  an anchor written `#slug`, `#s<n>` or `#name`. Each pair splits at its first ` = `, so a target may
  hold `=`; pairs are separated by `;`, so a heading whose text holds `;` is given by its slug
  (`#its-slug`). Never inside the target's own block. A marker inside code is plain text and is
  ignored. A pair without `=` or an unknown target stops the renderer (exit 1) with the pair in the
  message.
- **Answer link after the statement.** The `→ answer` link closes the statement: before the rating
  boxes of a bold-label question, at the end of its running text, or in its own paragraph after the
  last line of an exercise; the `← statement` link of the answer stays right after its label.
- **Links back, from the secondary sections only.** The main path (how-to, self-assessments,
  notions, practice, cheat sheet) sends the reader to secondary sections (answer key, Anki guide,
  thesaurus, annexes) and must bring them back. A target in a secondary section that another section
  links to, without a link back already in the first paragraph the reader lands on, gets one line
  `↩ Linked from: [A](#a) · ...` (French `↩ Vient de :`, key `came_from`) with a link to every place
  that calls it from another section: under its heading, after the first paragraph of its bold label,
  or at the top of its section for `#s<n>`. Never in a main section, never within one section. A
  secondary section that sends to another one (the answer key to a catch-up page in an annex) is a
  caller too: a PDF reader on a tablet often has no back button. A link back written at the foot of
  the target ("then redo question P1") does not count: the reader lands at the top. Secondary
  sections: the answer keys and the titles holding a word of `render.autolinks.secondary` ("answer
  key", "Anki", "thesaurus", "annex"...), or the header key `secondary: 5, 6, 7, 9`. A jump from main
  to main (gap map to a notion) has no written way back: the PDF reader's back button covers it.
  Never write these lines by hand.

**Boxes to tick, always.** Every self-assessment has boxes to tick, never an empty cell. The
renderers fill a table by themselves: in a column whose header holds "note" ("rating" in English),
an empty cell gets the four short rating boxes; under a header ending with "?", it gets yes/no
boxes; a legend of the initials follows the table. So the skeleton's empty cells (gap map,
before/after table, review calendar) come out as boxes. With the Typst engine every box can be
ticked on the screen too: `scripts/pdf_fields.py` lays a form field on it (one radio group per
rating or yes/no, a second click unticks), tagged so the file stays PDF/UA-1 (a `Form` element per
field, its description "Q3 · My rating before: Hard"). Each answer zone (`<!-- zone: N -->`) gets a
multi-line text field the same way, to type the answer on a tablet, and the file opens on its
bookmarks: the sections, then their `##` headings.

Still by hand: links to a section (`[section 6](#s6)`), to a notion from the gap map, the thesaurus
or a cheat-sheet hint, to a catch-up page of Annex A, and any link whose target is not an item.
A link already written is never touched, so a hand link and the automatic ones live together.

## 9. The review calendar (Annex B)

Spaced and mixed (interleaved) review on paper, alongside the Anki deck. A table with one row
per session: day (D+1, D+3, D+7, D+14, D+30 from the end of the course, or counted back from
the exam date given in the intake), what to redo (a few quiz questions from **different**
notions, one "find the error" item, the cheat sheet from memory), and a box for the four
ratings. Sources: Cepeda et al. 2006, 2008 (spacing); Rohrer and Taylor 2007 (mixing). The
exact intervals are a design caution, not a measured optimum.
