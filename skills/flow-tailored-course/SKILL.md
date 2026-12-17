---
name: flow-tailored-course
description: >-
  Builds a tailored course for one learner, from a course document or from the
  course name alone: a PDF paginated by section (self-assessment on the four
  Anki ratings, notions with figures and analogies from the learner's
  interests, guided practice, answer key, thesaurus, guided cheat sheet), an
  Anki deck and a mock exam; options: NotebookLM, HTML practice, simulations,
  video. For a struggling child or teenager, or an adult in professional
  training (a language certificate, a first-aid certificate, a cloud certification,
  domain-driven design). Trigger on "make a course for my child", "help my kid
  catch up in maths", "tailored course", "revision course for my exam",
  "training course for my certification", "cours sur mesure", "refais ce cours pour mon
  enfant", "cours de rattrapage", "préparer une interro", "un cours pour
  apprendre X", or a course PDF dropped with a request to explain it better.
  Do NOT trigger for an Anki deck alone or a one-off
  explanation.
license: MIT (see LICENSE in this folder)
compatibility: >-
  Any agent that can read files and run shell commands. Needs Python 3.10+ with
  requirements.txt; the PDFs are laid out by Typst (the `typst` package, no browser).
  Network: web search for the official programme when no document is given, and the
  pinned CDN libraries unless assets/offline/ (release zip) or --offline-assets is there.
metadata:
  author: 'flow-tailored-course contributors'
  version: '0.22.0'
  status: 'draft'
  scope: 'transverse'
  lang: 'en, fr'
  public: 'true'
  depends-on: ''
  io-consumes: 'document-source'
  io-produces: 'pdf-imprimable, deck-anki, html-autonome'
  python-packages: 'playwright; PyMuPDF; typst; genanki; sympy'
---

# flow-tailored-course - a course built for one learner

A teacher's chapter, a syllabus or a certification guide is written for everybody. This skill
rewrites it for one person: what this learner does not know yet, what they like, what they
want to become, and how they will be tested. The learner first finds their own gaps, then
understands each notion with a picture and an example from their own world, practises with
help that fades, measures their progress, and keeps it with spaced repetition.

Two audiences, one engine:
- a **child or teenager** who struggles at school;
- an **adult** in training (a language certificate such as CEFR B2, a first-aid certificate,
  the driving theory test, a cloud certification, software design).

Throughout, the person who learns is **the learner**, and **the course always speaks to the learner**.
When someone accompanies them (intake F1: a parent, a tutor, a trainer, a manager or mentor), one
`companion` box in section 0 speaks to that person; nowhere else.

`SKILL_DIR` below is the folder that holds this file. Commands are written for a POSIX shell with `python3`; on Windows (PowerShell) use `py` instead of `python3`, and `$env:SKILL_DIR` or the full path for `"$SKILL_DIR"`.

**Any agent.** This skill follows the open Agent Skills format and names no tool of a particular
agent. It needs only to read files and run shell commands (`python3`). Where a step names a
capability your agent may lack, use the fallback and tell the user once:
- **Questions**: no multiple-choice question tool? Ask the questions as a numbered list in one
  message, options lettered and the default marked, and accept answers like "1b, 2a".
- **Subagents** (steps 4 and 9): no subagents? Do the work yourself in separate passes, as
  written in each step, and say in the recap that the review was not independent.
- **Web search** (step 1): none? Ask the user for the programme or exam outline, as written in step 1.
- **Images** (contact sheet, PNG previews): your agent cannot look at an image? Run the scripted
  checks, give the user the path of the contact sheet and ask them to look at it.
- **No shell**: the checks and the renderers cannot run; say so after the design (step 3) and
  stop there rather than describe outputs that do not exist.

## Outputs (one output, one use)

| Output | Use | Status |
|---|---|---|
| `<YYMMDD>_<Subject>_Course.pdf` | learn and measure oneself | recommended minimum |
| `<YYMMDD>_<Subject>_Deck.apkg` | remember over time | recommended minimum |
| `<YYMMDD>_<Subject>_MockExam.pdf` and `_MockExam_Answers.pdf` | rehearse exam conditions; the key is a separate file so it is not seen first | recommended minimum |
| `notebooklm/` (one Markdown source per section worth listening to: notions, answer key and thesaurus by default, `--sections` to choose; no learner profile) | listen on the move | option |
| `<YYMMDD>_<Subject>_Training.html` (one single file, works offline) | practise notion by notion: the exercises and the simulations ("Explore") of each notion, a rating on each, "I can do it alone" boxes, a summary that ranks the notions to review | option |
| `video/` (per notion: storyboard JSON and Markdown, a playable HTML slideshow) | see a notion unfold step by step | option |
| `Components/` and `<YYMMDD>_<Subject>_Components.zip` | rebuild or fix the course | always |

The user picks the outputs in the intake (block F). Recommend the minimum: course, deck, mock exam.

**Skins (the look).** Five skins, one stylesheet each in `skins/`, chosen once the content exists (F4, always asked, step 8) and written
`skin: <name>` in the course header (or `--skin <name>` at render time, which wins):
`basic` (default, no particular need: blue titles, tinted boxes), `clean` (calm, one accent colour, made for
the screen), `lisible` (children, struggling or dyslexic readers: Atkinson Hyperlegible 13 pt, cream sheet,
line height 1.5, emphasis in bold only) `encre` (black-and-white laser print, adults in training: rules
and symbols, no colour fill) and `encyclo` (a reference encyclopedia: Times, small-capital titles, dropped
capitals, fine rules).
Every skin keeps every feature (zones, typed boxes, pagination per section, cheat sheet, questions kept on
one page, cover, contents); at 12 to 14 pt the text column holds 45 to 70 characters per line, at 10 and
10.5 pt (the default `eco`) it runs the full width (`references/print.md` §0, §4).
The practice, Explore and video pages take the skin's font and colours. Showcase: `examples/layout/`.

**Layout (how much fits on a page).** Four settings, orthogonal to the skin, a few steps each
(Goldilocks: a recommendation and a few steps, never a cockpit; `references/print.md` §5):
`support` (`paper` A4; `tablet`, a 180 x 240 mm screen page with thin margins), `size` (10; 10.5; 12; 13;
14 pt, headings follow), `density` (`airy`, `standard`, `compact`: line height 1.5 / 1.4 / 1.3; in
compact the sections follow each other, except cover, cheat sheet and answer key; `dense`, for a long course
printed for a confident adult only: line height 1.2, about 68 characters per line, sections chained,
`references/print.md` §5) and `writing` (`small`, `normal`, `large`: answer zones x 0.75 / 1 / 1.5).
**The default is the profile `eco`** (since 0.10.0, to spare paper, `references/print.md` §0): skin `basic`,
A4, 10.5 pt, the text the full width between margins of 14 mm (16 mm at the bottom), compact, normal zones;
DDD example: 40 pages before, 28 with `eco` (Typst; Chromium 38 to 29). At 10 and 10.5 pt the text runs the full width; at 12 to 14 pt
margins follow from the measure (45 to 70 characters), never set. The readability rules (12 pt at least,
45 to 70 characters, line height 1.3 to 1.5) stay **required** for the profile `struggling-child`, a pupil
who struggles, the skin `lisible` and any dyslexic or low-vision reader (a size under 12 pt is advised
against there, with a warning, and rendered all the same); elsewhere they are advice. **The skill never
refuses a layout choice of the user; it advises.** Six profiles set everything, skin included: `eco` (the default),
`struggling-child`, `pupil`, `adult-paper`, `adult-tablet`, `quick-review` (`scripts/layout.py --list`).
Header keys `profile:`, `support:`, `size:`, `density:`, `writing:`, or the same options at render time;
priority: option > header > profile > default (`eco`; with the skin `lisible` and no profile, the skin's own
values). `layout.py --recommend` proposes a profile with one sourced reason per setting (intake F5): `eco`
when nothing points elsewhere.

**HTML pages are self-contained and deterministic.** Practice, Explore and video pages run without AI,
without a key and without network at run time (only the pinned KaTeX from the CDN with its integrity hash,
or `--offline-assets`); no randomness: generated numbers come from a seeded generator, so the same JSON
gives the same page, byte for byte, and the same page shows the same exercises at every opening. The
builders refuse a page that breaks this (`scripts/page_guard.py`).
A **delivered** page (the Training page, and any HTML handed to the learner) stands alone: it opens
from the disk (`file://`, a Dropbox folder), offline, and makes **no request at all**. No
`<script type="module">` (Chrome refuses ES modules from `file://`: bundle a kit as one classic script,
with its dynamic imports made static), no file loaded beside the page, no web fonts (embed them in
base64). `page_guard.external()` refuses these in the markup and the CSS; the builder's test opens the
page from `file://` in Chromium and counts the requests: zero.
The Training page takes the **Taste design** by default (`scripts/taste_kit.py`, `assets/taste-kit`):
the kit built as one classic script, its fonts embedded, and Taste's variety dealt with a seed
(`<title>|<date>`), never with an unseeded random (`references/optional-outputs.md` §2).
A page that is a **tool** (exercises, simulations) is not a showcase page with one section per screen:
it uses an application frame, the notions on the left and one step at a time on the right. Above
1280 px the frame fits the screen and its right pane scrolls inside, then hands the wheel back to the
page at its end; below, the page alone scrolls (tested with the wheel at both widths).

**Where the code runs.** Everything is rendered on your machine: the PDF by Typst, the HTML pages in your browser. The course
and the learner header are read from local files and are never uploaded. The pages load KaTeX and marked
(and Paged.js for the layout explorer) from the jsDelivr CDN with a Subresource Integrity hash (`integrity="sha384-..."`, `crossorigin="anonymous"`):
an altered script is refused by the browser. One version of each library serves every script
(`scripts/cdn_assets.py`). To avoid the CDN altogether, download the files once and pass
`--offline-assets <folder>` (or set `FLOW_TAILORED_COURSE_ASSETS`): the libraries are checked against the same
hashes and embedded in the output (`references/optional-outputs.md`, "Libraries"). The release zip ships them
in `assets/offline/`, taken by default: then no page needs the network.

## Key rules

0. **Speak the user's language from the first message.** This file is written in English; the
   conversation is not. Detect the language of the user's first message and use it for every
   question, option, recap and progress note, and for the course itself unless the user asks
   otherwise. French and English labels are ready in `references/intake.md` and
   `templates/<lang>.json`; for any other language, translate them faithfully. Never switch to
   English because the instructions are in English.
0b. **Talk to the user the same way every time** (`references/intake.md` §1, "How to talk"):
   every question is a multiple choice (lettered options, one marked recommended, "I don't know",
   and "Other: ..." where the list cannot be complete); every message follows the Minto pyramid (the
   answer or the ask first, then the reasons grouped, each group distinct from the others and
   together complete: MECE); the sentences follow ASD-STE100 (Simplified Technical English; in
   French, the same rules): one idea per sentence, at most 20 words for an instruction and 25 for a
   description, the active voice, one word for one meaning, no idiom.
1. **Sourced facts only.** Every fact, rule, figure or date traces to the source document,
   the official programme or a cited reference. What you do not have stays "to complete".
   Never invent a fact; an invented number in an exercise announces itself ("Imagine...").
2. **Quotes are verbatim with author, work and date, or there is no quote.** A translated
   quote says so. Doubtful attribution: drop it.
3. **Copyright.** A protected guide or book (a certification guide, a textbook, a design book)
   is reformulated and cited by section and edition; never copied. Public legal texts
   (regulations) may be quoted word for word with their article.
4. **A minor's profile never leaves the machine.** Name, age, school, interests, difficulties
   stay in `Components/`. Any export to a third-party service (NotebookLM, a video tool, a
   web form) carries the course content only, never the profile. Warn the user that the
   zip contains the profile.
5. **Language fits the age.** Read `references/audiences.md` before writing: sentence length
   (ASD-STE100 for adults), address (tu/vous, informal/formal), examples, images, thesaurus.
6. **Interests carry the structure of a problem, not the decoration.** About one exercise in
   three stays neutral so the method does not stick to one context.
7. **"Inspired by Feynman", never "the Feynman method".** The four-step "Feynman Technique"
   is a later popularisation (`references/principles.md` §2).
8. **No tool is named before it is introduced.** Section 0 presents Anki before any section
   refers to it.
9. **The same four ratings everywhere**: Again, Hard, Good, Easy (French: À revoir,
   Difficile, Correct, Facile), with the written criteria of `references/course-structure.md`
   §6. A right answer found by chance is rated Again.
10. **Every figure explains; none decorates.** At least one explanatory figure per notion.

## Steps

**Say which steps are AI and which are calculation.** Before each step, announce it in one line with
its name and its label from `templates/steps.json` (`scripts/dossier.py steps --lang <fr|en>`):
"[AI] Writing", "[Calculation] Checking the calculations", "[You] Scope". An AI step searches or
writes and can be wrong; a calculation step is a program, same input, same result. The Atelier's Suivi
zone shows the same names and labels (`references/workshop.md`).

### 0. Intake dialogue
Run the dialogue of `references/intake.md`: six blocks (A for whom, B what, C why and by
when, D starting point, E who the learner is, F how), **at most 4 questions per turn**, each
with options and a default. "I don't know" becomes a "to complete" field; never guess. In
block F the user chooses the outputs; recommend course + deck + mock exam. Close with the
one-page recap of `references/intake.md` §4 and wait for an explicit yes. The recap states the
cost (time and tokens) before that yes.

**The style is not asked here.** It is a form of output, chosen once the content exists, at
step 8 (ADR 0006 of the repository, `docs/adr/`). What the intake learns about the
learner (age, struggles, reading needs said freely) feeds the recommendation there.

- **Done when**: the user has said yes to the recap, which lists audience, subject and source,
  deadline, known gaps, profile, conditions and the chosen outputs.
- **Human checkpoint**: nothing is produced before that yes.

### 1. Identify the subject matter
- **A document was given** (course, syllabus, guide, regulation extract): read it in full
  (PDF by page ranges). List its examples, numbered exercises, notations, answer keys, and,
  if the user gave a failed test or a draft, each real error with its page.
  **A PDF: run `python3 "$SKILL_DIR/scripts/read_source.py" <document.pdf> Components/source`
  first.** It marks each page `text` or `render`: a page set with an equation font (Symbol, MT Extra,
  Cambria Math...) loses its formulas in the text layer ("x" becomes "/", "Delta" becomes "D"). Read
  the text of the `text` pages; for every `render` page, look at its image `page-NNN.png` and copy each
  statement from the image, never from the text layer.
  **The document is narrower than the programme it cites** (a syllabus that names a unit but covers
  only part of it): say so with the page, and ask whether to keep the document's scope or add the
  missing notions from the programme (each added notion sourced from the programme, not the document).
  **Many exercises** (more than the notions need, e.g. 150 for 7 notions): keep a selection per notion
  (the most typical, one of each kind, the hardest) and list the ones left out in `design.md`.
- **Only the course name**: search the web for the **official programme** or reference
  framework that matches the intake: country, school system and track, year (school), or
  body, framework and edition (adult: the exam outline of the certifying body, the official
  syllabus of a language or first-aid certificate, the founding book of a method). Cite
  the source with its URL and date of consultation. Prefer the issuing body over a
  secondary site. **The official text exists but cannot be found online** (an annex "not
  reproduced", a paywall): say so, source each notion on the user's document or a network's programme
  (e.g. for a school system, the programmes of its school networks), and mark the rest "supposed, not
  checked against the official text". **No web search available?** Ask the user for the programme, the table of
  contents or the exam outline, and mark the notion list "from the user's document, not
  checked against an official source".
- **Read in part, or only through a tool that summarizes** (a long guide cut off after some pages, a
  web reader that refuses verbatim text): write in `Components/sources.md`, for each source and
  each section used, one status: `read`, `contents only` or `not read`. Quote only the excerpts the
  tool returned, marked "excerpt"; for a longer quotation of a public legal text, ask the user for
  the official PDF and read it with `read_source.py`. No statement of the course rests on a section
  marked `not read`; the review (step 9) checks it.
- Propose the list of notions (3 to 7 for one course: Waitzkin's "smaller circles", depth
  over breadth), in teaching order, each with its source reference.
- **More than 7 notions** (the user asks for "the whole programme", or the document holds more):
  never decide alone. With B4, ask in one multiple choice (`references/intake.md`, B4 bis): split into
  several courses of 3 to 7 notions (an order, shared prerequisites, a quiz each); group close notions
  into 7 at most (show each group); keep one longer course (less depth per notion, more pages); "I
  don't know". Recommend from C2 and C3: a near deadline and little time per week point to grouping,
  a far deadline to splitting.
- **Done when**: the user has validated or corrected the list of notions, and every notion
  has a source (page, section or article).

### 1b. Establish the prerequisites
A struggling learner often fails on what came before, not on the new notion. From the
official programme or reference framework (earlier years, earlier levels, or the
foundation modules of a certification), list the **prerequisites** of each notion: what
must already be known at this level, with its source (year and programme section, or
framework chapter). Show the list to the user with the notions (intake block B, question B5)
and let them keep, remove or add.
- The course will open section 1 with a **prerequisite mini-test** (one question per
  prerequisite, the same four ratings), before the entry quiz.
- Each prerequisite gets a **one-page catch-up sheet** in Annex A ("Prerequisites to
  review"), linked from its mini-test question, and its own Anki cards (tag `prereq`).
- **No programme or framework** (an adult, a work subject): take the prerequisites from what the
  notions use (a formula, a term, a tool), with the course or text that defines them as the source;
  say in the list that no official framework was found.
- **Done when**: every notion lists its prerequisites with a source (or "none at this
  level"), and the user has validated the list.

### 2. Starting point and profile
Turn the intake into a **learner sheet** (`Components/learner.md`, local only): known gaps
mapped to notions, typical errors (they will feed the "Pitfall" boxes), what is already
mastered, interests ranked by the user, goals and dreams,
humour yes or no, the current level (D4), reading needs only if the user stated them (never asked).
When the user names no typical error (often for an adult), take the "Pitfall" boxes from the errors
commonly made in the domain, each with its source; never invent one for this learner.
- **Done when**: each notion has a "why this learner needs it" line, and each interest is
  matched to at least one notion where it can carry the structure of a problem.

### 3. Design the course
Write `Components/design.md`: per notion, the analogy drawn from the profile, the figure that
explains it (one at least; say what the reader must see), the worked example, the pitfall,
the Feynman test prompt, the takeaway; the prerequisite mini-test and the catch-up sheets
(step 1b); the entry quiz (one question per notion at least, 4 to 10 questions); the practice
ladder (very guided, steps only, method only). Build it with these practices
(`references/principles.md` §4): **faded worked examples** (a full example, then one step
missing, then two, then the problem alone); a **self-explanation prompt** after each worked
example ("why this step?"); **concrete to abstract** (start from a concrete case from the
learner's world, then move to the general notation); **"find the error"** items in practice
and cards; a **spaced and mixed review calendar** in Annex B. Then the thesaurus terms and
the cheat sheet boxes. Check the design against the principle -> component
table of `references/principles.md` §6 and the presentation rules of
`references/presentation.md`.
**Fix the quiz before the writers start.** `design.md` holds the final text of every quiz question
(Q) and prerequisite question (P), and the heading of every notion, exercise and annex (their anchors).
Writer B writes the answers to these questions, writer A the questions themselves: without the text
fixed here, the answer key does not match the quiz. Choose the cases of the worked examples, the
exercises, the cheat sheet and the cards **different from the quiz**: an example of the source document
used as a quiz question is never also a worked example (`scripts/quiz_leak.py`, step 4).
- **Done when**: every notion has a figure with a declared role (explain, organise,
  compare), every quiz question points to a notion, no figure is decorative, and the quiz and the
  headings are written out in `design.md`.

### 4. Write, with two writers in parallel
Fill the skeleton `templates/course-skeleton.<lang>.md` (French « vous », intake A4: `course-skeleton.fr-vous.md`) (format: `references/course-structure.md`)
in a working folder. Launch **two writer subagents in parallel**, each in its own folder,
each given the same brief (learner sheet, design, source document, format rules, this
skill's key rules) and a disjoint part:
- **Writer A**: section 1 (prerequisite mini-test, then entry self-assessment), section 2
  (notions), section 4 (exit self-assessment, same quiz), section 7 (thesaurus), Annex A
  (one catch-up page per prerequisite).
- **Writer B**: section 3 (practice, fading guidance, mixed types, "find the error"),
  section 5 (answer key, step by step, never the bare answer, prerequisite mini-test
  included), section 8 (guided cheat sheet and its corrected version), Annex B (spaced and
  mixed review calendar).

You write sections 0 and 6 yourself from the skeleton and `references/anki-guide.md`.
Then assemble `Components/course.md`.

**No subagents in your environment?** Write part A, then part B, yourself, one after the
other, each against its own check file; the verification below applies unchanged.

**Verification, per writer, before handing back:**
- Mathematics, physics, any computed value: a standalone `checks_<writer>.py` (sympy) that
  recomputes every number and every answer, and exits with code 0. It also writes every number it
  computed or used (the data too) to `Components/values_<writer>.json` (`{"name": value}`); then
  `python3 "$SKILL_DIR/scripts/numbers_in.py" <the writer's files> --values Components/values_<writer>.json`
  lists each number of the text that no value gives at the decimals shown: a typo in a copied
  result ("832,52" for 832,53). Fix each one, or add the missing value to the check file.
- Non-computational subjects (regulation, method, standard): a `facts_<writer>.md` table,
  one row per fact: the claim, its source (document, section or article, edition), and
  "verbatim" or "reformulated".
- Quotes: list them all (`grep` the quote boxes); each is verbatim, from a sure author, with
  work and date. Remove doubtful attributions and duplicates between A and B.
- **No quiz leak:** after assembling, run
  `python3 "$SKILL_DIR/scripts/quiz_leak.py" Components/course.md --cards Components/cards.json`
  (once the cards exist, step 6, again). Each line is a worked example, an exercise, a cheat-sheet box or
  a card that shares a formula or eight words with a quiz question: change the case outside the quiz.
- **Done when**: `quiz_leak.py` exits 0, both check files pass (exit 0, or every fact row sourced), every exercise
  kept in `design.md` (all of the source document's, or the selection of step 1) appears in section 3
  and in section 5, and no quote is doubtful.

### 5. Draw the figures
Draw each figure of the design with `scripts/svg_kit.py` (bars, number line, axes, arrow,
text, save; Tableau 20 palette, readable contrast) in `Components/figures.py`
(`sys.path.insert(0, "$SKILL_DIR/scripts")`, then `import svg_kit as k`; usage in the
module docstring), output to
`Components/figures/<name>.svg`. Labels go inside the figure, next to what they name.
A quiz figure never shows the answer. Every image line has a caption that says what to
observe: `![What to see](figures/name.svg)`.
- **Done when**: every `figures/*.svg` referenced in `course.md` exists, and a preview shows no
  overlapping labels and no answer leaked into a quiz figure. Look at the figures in the rendered
  PDF (or a PNG made from it): a PNG made from the SVG by another library can drop the arrow heads
  (`marker-end`) that the PDF draws.

### 6. Write the cards
Write `Components/cards.json` (schema in `references/anki-guide.md` §5): 6 to 10 cards per
notion, one short answer per card, question before answer, no enumerations, "why" and
"find the error" cards, discrimination cards for close notions, tags per notion and type.
A card may carry the same figure as the course (`figure`, shown on the back by default;
`figure_side: "front"` when the figure is the question) and an `extra` line (tip or source,
shown small under the answer).
Each prerequisite gets 2 to 4 cards tagged `prereq` (and its prerequisite name), so a
learner who fails the mini-test can study them first (filter on the tag).
- **Done when**: every notion and every prerequisite has cards, every card answer is checked
  by step 4's checks,
  and `course_id` is stable (reuse it for every new version so progress is kept).

### 7. Write the mock exam
Follow `references/mock-exam.md`: instructions, duration, marking scheme, conditions, in the
format of the real exam when one exists. Use `templates/mock-exam-skeleton.<lang>.md` (French « vous »: `mock-exam-skeleton.fr-vous.md`)
(French and English skeletons provided). Answers go in a separate
file. No question is copied word for word from the course: same skills, new wording and new
numbers. Verify the answers like step 4.
- **Done when**: `Components/mock-exam.md` and `Components/mock-exam-answers.md` exist and
  `python3 "$SKILL_DIR/scripts/mock_check.py" Components/mock-exam.md Components/mock-exam-answers.md --course Components/course.md`
  exits 0: the marking adds up to the stated total, each question to its sub-questions, the key to
  the exam, and no statement shares a formula or 8 words with the course.

### 8. Render
**First, how the course is read (F2), then the style (F4 and F5 in one question), never skipped.** The content is written: ask it in a
turn of its own, before the first PDF, even when
the user says "you decide" for the rest, even when the brief already names a skin: show the four styles
and wait for the answer. The renderer refuses a course whose header has neither `skin:` nor `profile:`
(exit 2), so a skipped question stops the work here. A style sets the skin and the four layout
settings at once (`scripts/styles.py --list`): Standard, Airy, B&W condensed, Encyclopedia. Run
`scripts/styles.py --recommend "<what the answers say>" --lang <fr|en>` (`references/intake.md` §3);
it names the closest style, or "Custom, after <style>" with the settings that differ and one reason
each (key `reasons`), since the recommendation is `layout.py --recommend`, named (Standard itself
when nothing points elsewhere). Ask with the labels of `templates/<lang>.json`, key `styles`
(question, names, descriptions; translate them faithfully for another language), the recommended
style marked, then "Adjust a setting" (skin, support, size, density, writing zones, and the fine
settings: margins, line spacing, accent colour; `references/print.md` §5). Show
`examples/layout/Skins_showcase.pdf` when the user wants to see the skins (on GitHub when the folder
is absent). Never propose Standard, B&W condensed, `eco` or a size under 12 pt for a child or teenager who struggles,
a dyslexic or low-vision reader, or with the skin `lisible` (`references/print.md` §0); if the user
still chooses one, render it and let the `advice:` line of the renderer stand.

English:
> Which style for the course? Choose a style, then adjust its settings if needed.
> a) Standard: printable A4, 10.5 pt, small margins, medium spacing, in colour
> b) Airy: Standard larger and airier, 12 pt, wide line spacing
> c) B&W condensed: black and white, 10 pt, compact, small writing lines; saves ink and paper
> d) Encyclopedia: a Times face, large titles in small capitals, a dropped capital per section, 12 pt
> Recommended for this learner: {label} ({reasons in one line}). Or adjust a setting.
> A reading need (dyslexia, low vision)? Say it if you wish: the style takes it into account.

French:
> Quel style pour le cours ? Choisissez un style, puis ajustez ses réglages si besoin.
> a) Standard : A4 imprimable, 10,5 pt, petites marges, espacement moyen, en couleur
> b) Aéré : le standard en plus grand et plus aéré, 12 pt, interligne large
> c) N&B condensé : noir et blanc, 10 pt, compact, petites lignes pour écrire ; économise l'encre et le papier
> d) Encyclopédie : police Times, grands titres en petites capitales, lettrine au début de chaque section, 12 pt
> Recommandé pour cet apprenant : {label} ({raisons en une ligne}). Ou ajustez un réglage.
> Un besoin de lecture (dyslexie, basse vision) ? Dites-le si vous le souhaitez : le style en tiendra compte.

**With the Atelier** (optional, `references/workshop.md`): the same question is asked in the page's
« Mise en forme » step, after the generation, and the style is seen on a sample page rendered by the same engine before the
user confirms it. The conversation stays the reference: everything the page does, the questions
above do too.

Write the style in the header of `course.md` and of the mock-exam sources with the lines of
`scripts/styles.py --header <style> [--set size=12,...]` (or `scripts/styles.py header DOSSIER.json` with the Atelier) (`skin:`, `profile:`, then each setting that
differs from the profile), and the `"skin"` key of `practice.json` and `simulation.json`. The course and
the mock exam may each have their own style (the Atelier lets the user choose per output); the tablet
is a setting (`support: tablet`), not a style.
```bash
# skin and layout come from each header (`skin:`, `profile:`, `size:`...), or add the same options
# (--skin, --profile, --support, --size, --density, --writing) to every command below.
# A header with neither `skin:` nor `profile:` is refused (exit 2): ask the style first (below).
python3 "$SKILL_DIR/scripts/render_pdf.py" Components/course.md "<YYMMDD>_<Subject>_Course.pdf"
python3 "$SKILL_DIR/scripts/render_pdf.py" Components/mock-exam.md "<YYMMDD>_<Subject>_MockExam.pdf"
python3 "$SKILL_DIR/scripts/render_pdf.py" Components/mock-exam-answers.md "<YYMMDD>_<Subject>_MockExam_Answers.pdf"
python3 "$SKILL_DIR/scripts/build_deck.py" Components/cards.json "<YYMMDD>_<Subject>_Deck.apkg"
```
**Choice guard.** Both engines refuse to render a source whose header has neither `skin:` nor
`profile:` when no `--skin` or `--profile` is given (exit 2, "ask the user the style (F4) and the
layout (F5), then write `skin:` and `profile:` in the header"). Ask F4 and F5, write the answers, render
again. `--defaults` renders anyway with the default (profile `eco`, skin `basic`) and says so on the output:
only when the user asked for the defaults in so many words.
**Engine.** `render_pdf.py` lays the PDF out with Typst (`scripts/render_typst.py`, same options; the
only engine since 0.16.0, ADR 0005): every skin, no browser, under a second for a long course, the
same PDF on every system, offline (packages and fonts ship in `assets/`), a PDF/UA-1 file (tagged,
every formula with its LaTeX as alt text, every figure with its caption). When Typst stops (exit 1 or
2), read the message and fix the source. Typst stops on a LaTeX macro it does not know (the message
names it; `\overparen` and `alignat` are rewritten for it): rewrite the formula with a common command.
In the Typst PDF the footer carries no link back to the contents (PDF/UA-1 forbids a link in a page
artifact): the bookmarks and the contents on the cover lead to each section.
**Footer and figures.** The `footer:` text of the header stands at the left of the footer of every page, cover
included (on one line, set smaller when too long), and "Section N - page i/Y" at the right; without the key
the left shows "Section N · Title". One figure may take the full width of the text column: write
`<!-- figure: wide -->` on the line just before it (`references/course-structure.md` §2); the others keep the
skin's width.
**Automatic links.** Both engines get the same links from `scripts/autolinks.py`: an exercise or quiz
question and its answer in the answer key are linked both ways (write the answer under the same bold
label, `**Exercise 3.**`, `**Q2.**`), a mention such as "exercise 3" or "Q2" links to the item, and the
terms of a `<!-- links: term = target ; ... -->` marker link to their heading or item. A secondary
section (answer key, Anki guide, thesaurus, annexes; header key `secondary:` to choose) brings the
reader back: a target there shows `↩ Linked from:`, right under its heading, with a link to every place
that calls it from another section (an answer key that sends to an annex counts); the main sections
never carry these lines. The link to the answer closes the
statement. Every self-assessment has boxes to tick, tables included: an empty cell under a "rating"
column, or under a header ending with "?", is filled with boxes, and the Typst engine makes every
box tickable and every answer zone typable on the screen, opening on two levels of bookmarks, still PDF/UA-1 (`scripts/pdf_fields.py`, `references/course-structure.md` §8). A pair
without `=` or an unknown target stops the render (exit 1, the pair named); a `note:` line (an item
written twice, an answer without statement) does not. `autolinks: no` in the header
turns it off. What stays by hand: `references/course-structure.md` §8.
**Before printing a long course** (more than about 15 pages, or when the user hesitates on the layout),
offer the layout explorer: one HTML page, built in a second (no PDF rendered), that paginates the course
live in the browser with Paged.js at each change of profile, skin or setting: every page as a thumbnail,
the chosen page enlarged, "N pages (+k compared with eco)", the advice of each setting and the
recommended combination starred. Give the user the path; the line it shows under "Write in the course
header" goes into `course.md`, then render again. The page count is an estimate (measured on 2026-12-12: no gap
on the 5 to 7-page example, 0 to 5 pages, at most 4.2 %, on an 80-page course); the PDF is the reference.
```bash
python3 "$SKILL_DIR/scripts/build_layout_explorer.py" Components/course.md "<YYMMDD>_<Subject>_Layout_explorer.html"
```
The starred combination is the one of the course header (the style chosen at step 8), never a
second recommendation.
It needs the network for the pinned libraries (CDN with integrity hashes), unless `assets/offline/` or
`--offline-assets <folder>` provides them. Example: `examples/layout/Layout_explorer.html` (on GitHub when
the skill comes from a release zip). It is a working file, not part of the delivery: delete it
once the layout is chosen.

Options, only if chosen in block F (`references/optional-outputs.md`):
```bash
python3 "$SKILL_DIR/scripts/export_notebooklm.py" Components/course.md notebooklm/ --redact "<first name>,<nickname>"
python3 "$SKILL_DIR/scripts/build_training_html.py" Components/practice.json "<YYMMDD>_<Subject>_Training.html" \
    [--sim Components/simulation.json] --training Components/training.json
python3 "$SKILL_DIR/scripts/export_video_storyboard.py" Components/course.md video/ [--notion N]
```
- NotebookLM: `--redact` removes the learner's names from the text; the script lists the
  capitalised words left, read that list before handing the folder over.
- Training: one page for the exercises (`practice.json`) and the simulations (`simulation.json`), each
  card in its notion; `training.json` gives, per notion, the "Remember" box and three "I can do it
  alone" sentences taken from it (write them, then show them to the user for validation), and the
  notion of each simulation. Full example: `examples/fractions-fr/Components/` (`practice.json`,
  `simulation.json`, `training.json`). Every formula is MathML written at build time: the page loads
  nothing. Deliver this page, not separate Practice and Explore pages; `build_practice_html.py` and
  `build_simulation_html.py` stay for a page of one kind only.
- Practice and Explore take the skin from their `"skin"` key or `--skin`; the video slideshows from the
  course header or `--skin` (font and accent only: the stage stays dark).
- Explore runs can be compared: the mission "Manipulate" may ask "pin a run, change one setting only,
  compare" (control of variables); the page keeps up to 3 pinned runs, a difference line and a runs table.
- Explore: only for a notion whose parameters vary (a function, a fraction, a trajectory, a
  circuit, a critical path), each with a guided mission "predict, manipulate, explain":
  unguided discovery teaches poorly (`references/optional-outputs.md` §3).
- Video: per notion, `storyboard-NN.json` and `.md` plus a playable slideshow
  `notion-NN.html` (subtitles, browser read-aloud), cut from the course text, never invented.
The renderer fails (exit 1) on a KaTeX error, a missing image, an internal link without a
target, a malformed `links` pair or unknown target, or a missing section: fix the source, never the PDF. Each script has `--autotest`;
run it once if the environment is new.
- **Done when**: every chosen output is written without error, and a contact sheet of the
  pages (PyMuPDF: `page.get_pixmap(matrix=fitz.Matrix(0.35, 0.35))` for each page, tiled in one
  image) shows no near-empty page, no heading alone at the bottom of a page, no raw marker
  left in the text.

### 9. Independent review
A reviewer subagent receives the PDFs, `course.md`, the mock exam and its key, the source
document or programme, the learner sheet and `references/review-checklist.md`, **never your
opinion of the work nor your conclusions**. It returns at most 60 numbered findings, most
severe first, each with page or line, defect and fix. Fix in the writers' files (relaunch A
or B with their list when the fix is large), reassemble, rerun the checks and the render.
**No subagents in your environment?** Do the review yourself in a separate pass, after a pause
in the work: reread only the outputs, the source and the checklist, as if someone else wrote
them, and tell the user in the recap that this review was not independent.
The reviewer also checks that no statement rests on a source section marked `not read` in
`Components/sources.md`.
- **Done when**: every finding is fixed, or set aside with its reason told to the user.

### 10. Deliver
Folder `<YYMMDD>_<Subject>/` with the chosen outputs at top level, `Components/` (course.md,
mock exam sources, cards.json, practice.json, figures.py and figures/, check files, sources
list, learner.md, design.md) and `<YYMMDD>_<Subject>_Components.zip` next to it. Then give
the user a recap: what was produced, where, what was set aside in review and why, and how to
start (entry quiz first, then section 6 to install the deck).
- **Where the folder goes**: the user's own filing rules win. Before writing, look for them where
  the agent already reads instructions (CLAUDE.md, AGENTS.md, a rules note the user named) and
  follow them as written: place, folder name, a record file to add. Found none: the working
  directory. Never invent a tree. In doubt, one multiple-choice question: **the working directory**;
  the place the user's rules give (name it); another folder. Scripts of the user that file or mirror
  outputs are not run from here: say so in the recap.
- **Done when**: every file named in the recap exists at the stated path, and the user has
  been told that the zip contains the learner profile.
- **Human checkpoint**: nothing is sent, shared or uploaded by you; the user does it.

## Decisions
- Source exercise without an answer: compute it, verify it; never estimate.
- Source notation differs from common usage: keep the source's, flag the difference in the
  notions' "words to know" box.
- Real error from the learner's draft: it becomes a "Pitfall" box; the learner is never named
  as the one at fault.
- Drawing or graphing exercise: an empty frame and a writing zone.
- No official programme found: say so, propose a list from the best available source,
  marked as such, and let the user decide.
- Learner already at "Easy" on a notion in the entry quiz: keep the notion short (takeaway and
  one exercise), spend the pages on the gaps.

## Definition of done
The recap validated; every notion sourced; checks at zero failure; every chosen output
rendered without error; review findings handled; delivery folder and zip in place; no
profile data in any export.

## References (read when the step says so)
| File | Read at |
|---|---|
| `references/intake.md` | step 0 |
| `references/audiences.md` | steps 2 to 4 |
| `references/principles.md` | step 3, and section 0 of the course |
| `references/presentation.md` | steps 3, 5, 8 (skins: §6) |
| `references/print.md` | steps 3, 5, 8 (F4, F5): the default `eco` and where the readability rules stay required (§0), evidence-based rules for paper (labels in figures, faded examples, type size, line length) and the layout settings (§5) |
| `references/course-structure.md` | steps 3, 4 |
| `references/anki-guide.md` | steps 4 (section 6), 6 |
| `references/mock-exam.md` | step 7 |
| `references/review-checklist.md` | step 9 (given to the reviewer) |
| `references/optional-outputs.md` | step 8, options |
| `references/workshop.md` | when the user accepts the Atelier (optional claude.ai page): the Dossier in its database, the commands the page sends, the journal of the steps, the deposit of the Components |

> History: see [`CHANGELOG.md`](./CHANGELOG.md).
