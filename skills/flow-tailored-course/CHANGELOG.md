# Changelog

## 0.22.0 - 2026-12-17
**Three fine settings of the layout (the maintainer's scenarios of 17/12).**
- `margins` (normal, narrow, wide), `leading` (1.2 to 1.5, apart from the density) and `accent` (blue,
  green, brick red, violet, charcoal grey) in `layout.py`, the Typst renderer, the course header, the
  plan and the Atelier's right column. Bounds: at 12 pt and more the line keeps its 45 to 70
  characters; a line height under 1.4 gets an advice for a learner under 16 or struggling; each accent
  keeps a contrast of 4.5:1 (tested); no accent in black and white (encre).
- Left alone, they change nothing: the four ready-made styles render byte for byte as in 0.21.0.

## 0.21.0 - 2026-12-17
**The Atelier after the maintainer's comments of 16/12 (lot 1).**
- Tabs without numbers: Méthode, Sujet et sorties, Génération, Mise en forme, PDF et fichiers.
- E3 (« Qui l'inspire ») is no longer asked, in the page or in the conversation.
- F2 (printed or on screen) moves to the layout: the Atelier asks it in Mise en forme and keeps it in
  `plan.lecture`; the conversation asks it at step 8, with the style. F3 (where to review the cards)
  sits under the cards at the outputs step: it sets the deck's format.
- No « Vérifier et valider » step: « Valider et lancer la génération » closes the outputs step.
- A validated course says it is read-only (its answers and outputs are fixed).
- Saving one's own style is no longer offered: the database accepts the admin only, so another
  user's save would fail.
- Génération lists only the generation (rounds and Périmètre), no longer the layout or the PDFs.
- **Lot 2.** « D'où vient le sujet » is one or the other: a document (the drop zone) or the subject's
  name (B2), never both; the recap reads the subject in the document. E1, E2 and F1 follow the
  learner's age (`intake.json`, key `audience`): an adult gets adult themes, « Ce que ce cours doit lui
  apporter », and a trainer or manager rather than a parent.
- **Lot 3.** The drop starts the analysis: the page writes `analyse` on the Dossier and sends
  « document déposé » (a button and the words to copy if it cannot). Périmètre has three screens: no
  subject (a warning that leads to it), analysis running (a window « J’analyse toujours le sujet »
  with the clock and the agent's last steps), the proposal (read-only until the intake is validated).
  An agent's question opens in a window wherever the user is (« Plus tard » puts it aside).
- **Lot 4 (variant A of the spike, chosen by the maintainer).** Mise en forme shows three standard pages of
  the course side by side (the start of the notions section), with pan and zoom (wheel, drag, pinch,
  keys, « Ajuster »); every setting of the engine and « Imprimé ou à l'écran » sit in the right
  column; the course only (no mock-exam or cards tab); no thumbnails. The page count stays for the
  whole course.

## 0.20.1 - 2026-12-17
**Every text of the Taste design reads, in light mode too.**
- **Readable deals** (`taste_kit.readable`): 31 of the 64 palettes of the catalogue had a text colour
  under 4.5:1 on their ground (the example: an accent heading at 1.94:1 on its orange ground). The
  muted text, the accent and the action of a deal now move in lightness only, darker on a light deal
  and lighter on a dark one, until they read on the ground, the surface and, for the muted text, the
  page's tint; the ink on the accent follows. A deal that already reads is left as dealt. The
  autotest checks all 64 palettes.
- **Browser test:** a text under 4.5:1 is now a failure in light mode and on a deal dealt dark too
  (it was a note), and a translucent bar is measured over what it covers, not over white. Checked
  in Chromium on 32 pages (16 seeds, light and dark): no text under 4.5:1.

## 0.20.0 - 2026-12-16
**The Training page follows the dark mode, in both designs; a browser test written for Safari, run in Chromium.**
- **Taste design in dark mode:** a light deal now has a dark version, used when the system is in dark
  mode (`taste_kit.dark_tokens`): same hues, a dark ground, light text, the accent lightened until it
  reads (4.5:1), the exercise cards dark too. The page in light mode keeps its colours, and a deal
  dealt dark stays as it is. The autotest checks the dark version of the 44 light palettes of the
  catalogue. Known gap, unchanged: some dealt palettes have texts under 4.5:1 in light mode (an accent
  heading on its ground, a grey on a dark deal); the browser test reports them as a note.
- **Dark exercise cards (plain design):** in a dark system scheme the exercise and simulation cards
  turned the page dark but stayed white. The training builder now turns the fixed colours of the two
  engines into variables (`themable()`), dark in a dark scheme; the figures keep their white ground,
  since the simulations draw them in fixed colours. The Taste design is unchanged: its seeded palette
  has no dark mode, and its cards stay light.
- **Safari test:** `scripts/test_training_safari.py` (repository root) checks the five scenarios
  validated on 2026-12-15 (no script error and no request, contrast of at least 4.5:1, a ticked box
  survives a reload, Page Down reaches the summary, the solution shows with MathML) in Safari through
  safaridriver on a Mac, or with `--browser chromium` elsewhere; its `--autotest` runs in CI. Run so
  far in Chromium only (light and dark): GitHub's macOS runners never start a job for this
  repository, and a real Safari stays untested.

## 0.19.0 - 2026-12-16
**The page colour of a skin shows on the screen and never prints** (maintainer, 2026-12-16).
- New `scripts/pdf_background.py`: Typst paints the sheet white; a skin whose `page-bg` is not white
  (today `lisible`) gets one locked annotation per page in its colour, without the Print flag, blend
  mode Multiply, tagged for PDF/UA-1 (`Annot` element, `/Alt` from `render.page_background`). Its
  autotest covers the four validated scenarios (screen colour, white sheet and no Print flag, PDF/UA-1
  and fields kept, no background for a white skin).
- Tested by hand: Acrobat Reader (Windows) prints white; veraPDF 1.28.2 passes PDF/UA-1. A layer
  (optional content) was rejected: Acrobat needs the `/AS` key, which PDF/UA-1 forbids.
- Accepted by the maintainer: on the screen the answer zones take the tint and the coloured boxes darken a
  little (at most about 4 %); a reader that ignores the Print flag prints the colour (one PDF only).

## 0.18.0 - 2026-12-16
**The style is chosen once the content exists** ([ADR 0006](../../docs/adr/0006-style-chosen-after-content.md)).
- The conversation asks the style (F4, F5) at step 8, before the first PDF, no longer in the intake;
  the Atelier already did so since 0.17.0 (« Mise en forme » after the generation). The intake recap
  has no « Style » line any more.
- `dossier.py header` and `dossier.py skin` move to `styles.py header` and `styles.py skin` (same
  arguments): the Dossier no longer knows the styles, the presentation reads the Dossier's plan.
- `dossier.py event` and `exchange` take their time from the command (the course rules read no clock).

## 0.17.0 - 2026-12-15
**The Atelier takes the course document.**
- **The Atelier follows the five steps in order** (maintainer, 2026-12-15): 1 Sujet, 2 Sorties attendues,
  3 Génération, 4 Mise en forme, 5 PDF. Tabs: Méthode, « 1-2 Sujet et sorties », « 3 Génération »,
  « 4 Mise en forme », « 5 PDF et fichiers ». Validating the intake no longer waits for a style; the
  layout is chosen on the generated course, and Suivi shows « Mise en forme » after the generation.
  The plan, with its outputs, is written when the intake is validated.
- **Outputs chosen in the Cadrage, before production.** A new wizard step, « Ce que l’apprenant aura
  en main », comes after the questions and before « Vérifiez avant de valider »; the check page lists
  the outputs with « Modifier ». The last tab is now **Fichiers** (chosen outputs read-only, downloads);
  an old `#sorties` link opens it. Tab order: Méthode, Cadrage, Style, Suivi, Fichiers.
- **Drop zone at question B1** (« Avez-vous un document de cours ? »): an editor drops a PDF, text,
  Markdown or image file (the page's `assets` capability); the page lists it with its size, keeps
  its reference in `cadrage.documents` and answers B1 « oui ». A type the platform refuses: its
  message is shown as it is, never retried. A Word, OpenDocument or PowerPoint file is stopped before
  the upload (the platform takes none) with the way out: export it as PDF, or join it in the conversation.
- **A .docx is converted to Markdown in the page** (mammoth.js 1.13.1, BSD-2-Clause, pinned in
  `build_workshop.py`, served as `vendor/`): only the Markdown is uploaded, `documents[].origine`
  keeps the original name. Word equations (OMML) are lost: the page says so and advises PDF for a
  course with formulas. The file picker takes any file; each refusal says what to do. « Supprimer » removes the reference and the file.
  Without the capability the page shows no zone and the hint sends to the conversation.
- **Feedback loop in Suivi** (4 scenarios validated 2026-12-15): « reçue par l'agent à HH:MM » after
  the first event, the current step with its animation (still when less motion is asked) and the
  time since it started (a clock that moves every second), each step done with its real result, an error with a cross, and after 10
  minutes without news the sentence to copy into the conversation.
- **The agent's questions and messages live in the Atelier** (5 scenarios validated 2026-12-15):
  `schemas/echange.schema.json`, `dossier.py question` and `message`. The page shows a question as a
  card with buttons (Suivi and Cadrage, the turn says « À vous »), writes the answer in the Dossier and
  sends « réponse donnée », or shows the words to copy; the card stays, closed, until the agent reads
  the answer (`lu`). Suivi lists every exchange. The validator now checks `minItems`.
- **The agent reads it:** `references/workshop.md` §4 (`read_asset(id)`), and the intake recap names
  the dropped files. `schemas/cadrage.schema.json` gains `documents` (20 at most).
- **Declaration:** `assets: {}` joins `db`, `downloads` and `comments` (§3).
- **Test:** `scripts/test_workshop_page.py` runs the page on a mock runtime in Chromium (drop,
  refused type, delete, no zone without the capability).

## 0.16.1 - 2026-12-15
**A way back from every catch-up page.**
- **Links back** (`autolinks.py`): a jump to a target in a secondary section now always finds the way
  back where the reader lands. Two gaps, seen on the iPad version of the first real course: a link
  back written at the foot of the target ("then redo question P1 of section 1", often on the next
  page) counted as a way back, so the target got no `↩ Linked from:` line; only a link in its first
  paragraph counts now. And a secondary section that sends to another one (the answer key to a
  catch-up page in an annex, the thesaurus to a prerequisite) was never a caller; it is now, when the
  two are different sections. On that course: 6 prerequisite pages gained their line (each from its
  question and its answer, two from the thesaurus too). The autotest covers both cases.

## 0.16.0 - 2026-12-15
**Typst is the only PDF engine; the form fields join the shared typst-pdf brick.**
- **The Chromium PDF engine is retired** ([ADR 0005](../../docs/adr/0005-typst-only-pdf-engine.md)).
  `render_pdf.py` stays the command line and the course reader and always hands over to
  `render_typst.py`; `--engine typst` is still accepted, `--engine chromium` is a usage error (exit 2)
  that says how to rewrite a formula mitex cannot read. `render_typst.py --parity` is gone. The PDF
  needs no browser; Playwright stays for the self-tests of the HTML pages and the layout explorer.
- **Layout explorer:** still paginates the course's HTML with Paged.js; its self-test measures the
  gap to the Typst PDF only (five combinations, same page count, measured 2026-12-15).
- **Typst autotest:** now also checks the priority of the layout settings (option over header over
  profile) and the refusal of an invalid value, which only the Chromium autotest checked.
- **Form fields from the shared brick:** `pdf_fields.add_fields` moves to
  `assets/typst-pdf/pdf_fields.py` (a pinned copy, sha256 checked by `scripts/pdf_fields.py
  --autotest`), with the labels given by the skill. The PDF is the same, byte for byte.
- `svg_kit.py` stays in the skill: a single user, and no drawing library would do more for the
  agent's figures (ADR 0004).

## 0.15.0 - 2026-12-15
**Typst reads every formula measured so far; the second real test.**
- **Two formulas no longer need Chromium:** `\overparen{AB}` (an arc) becomes `\overset{\frown}{AB}`
  and `alignat` becomes `aligned` before mitex reads them. Measured on the first real course and the
  examples: no formula needs the Chromium engine any more; it stays the fallback for a macro that
  neither mitex nor these rewrites know. Removing it is not planned now: the layout explorer and the
  automatic links still use its HTML.
- **Second real test** (an adult, a work subject: net present value and internal rate of return,
  run without a real learner). What it changed:
  - **« vous » in the HTML pages:** `"address": "vous"` (training.json, practice.json or
    simulation.json) puts the Training page, the exercises and the simulations in « vous »; « tu »
    stays the default. The intake's A4 answer decides it.
  - **Training page:** the "I can do it alone" boxes now come after the exercises of their step, not
    before them (self-test checks the order).
  - **Numbers written the French way** are read: `1 687,30`, `1 687,30 €`, `12 %`.
  - **`styles.py --header`** takes the shown name of a style too ("Aéré", "N&B condensé"), case and
    accents ignored.
  - **No gap on the cover:** the course skeleton's `for:` line no longer asks for the "reported gap"
    (the rule of `course-structure.md` §1 already forbade it).
  - **Docs:** five skins (with `encyclo`), not four; an acronym in a formula goes in `\text{}`;
    prerequisites and pitfalls without an official programme (an adult); a mock exam with no exam
    ahead becomes a "self-check".
  - The self-tests of the practice and simulation pages find the browser of this kind of container too.
  - **`quiz_leak.py`** no longer reads the anchor of an internal link (`](#prerequisite-3-...)`) as
    prose: a long prerequisite title gave a false leak.
  - `anki-guide.md`: a card's `figure` path is relative to `cards.json`.
  - **French « vous » skeletons:** `course-skeleton.fr-vous.md` and `mock-exam-skeleton.fr-vous.md`
    for an adult learner; `scripts/check_skeletons.py` keeps them in step with the « tu » ones
    (same headings, boxes, markers and links, no « tu » word left). The skeletons list `encyclo`.
  - **New `scripts/mock_check.py`:** the marking of a mock exam adds up (total, sub-questions, answer
    key and its table), and no statement shares a formula or 8 words with the course. It found two
    entry-quiz sums reused in the fractions example's mock exam: changed (2/9 + 5/9, 1/3 + 1/5).
  - **Layout explorer:** the course header's style (the intake's choice) is the one starred, even with
    `--learner`: one recommendation, not two. When it loads its libraries from the CDN, the build
    says so and names `--offline-assets`.
  - **Finance generators** in the practice and Training pages: `discount` (present or future value)
    and `npv_annuity` (NPV of an investment and a constant annual flow); numbers written the page's
    way ("1 687,30"); self-test recomputes each one and enters it as the answer.
  - **`function-plot`:** `"zeros": true` marks and reads the zeros of the first curve (before, a
    second curve "0" was needed to read an IRR). The tracked point lands on `track_x` whatever
    `xmin` is (with `xmin: 0.5`, `track_x: 4` gave 4.1 or 3.9).
  - **New `scripts/numbers_in.py`:** the numbers of the text that no check file computed (a typo
    in a copied result passed every check). The check files write their values to
    `Components/values_<writer>.json`; French and English number formats, formulas included.
  - **Sources read in part:** `sources.md` gives each section a status (`read`, `contents only`,
    `not read`); nothing rests on `not read`, the review checks it; a quote from a summarizing web
    reader is an "excerpt". Figures are previewed from the rendered PDF (another PNG converter can
    drop the arrow heads).
  - **`cover: no`** in a header: no cover page, a title block opens the first section (Typst). The
    mock-exam skeletons set it: a 4-page mock exam loses a page of contents for two sections.
- **Shared Typst PDF brick:** the LaTeX checks and rewrites for mitex now come from a pinned copy of a
  shared engine (`assets/typst-pdf/typst_pdf.py`, sha256 checked by `render_typst.py --autotest`;
  ADR 0004). Same output.

## 0.14.0 - 2026-12-15
**A simulation for inequalities.**
- **New widget `sign-chart`** in `build_simulation_html.py` (so also in the Training page): a number
  line with the zeros, the forbidden values and the sign of an expression between them, a sign
  table, and the solution set of `expr > 0` (or `>=`, `<`, `<=`, chosen in the page) shaded and
  written in interval notation. Sliders change the parameters (`a*x^2+b*x+c`). Double roots, where
  the sign does not change, are found too. Everything is computed on the window only, and the page
  says so: its ends are the window's, never infinity. Self-test: second-degree and rational cases.
- **Training page on older Safari and iPad:** checked against the MDN compatibility data (not a real
  Safari, see `docs/compatibility-sources.md`). The colours no longer depend on `light-dark()` (Safari
  17.5): before it, the page takes the same colours from the system's light or dark setting. The top
  bar gets a solid fallback and the `-webkit-` blur. Taste design from Safari 16.2, plain from 15.4.

## 0.13.0 - 2026-12-14
**What the first real test taught, part 2: formula PDFs, scope, Typst layout.**
- **New `scripts/read_source.py`** (PyMuPDF): marks each page of a source PDF as text or render (maths
  fonts, private-use characters, little text beside drawings) and renders the second kind as 150 dpi
  images, with `pages.json`. Step 1 runs it: on the first real syllabus the text layer had lost the
  formulas on 35 pages of 35.
- **Scope rules in step 1:** a document narrower than its programme, many exercises (the kept selection
  is listed in `design.md`), an official text not found online, and more than 7 notions (a
  multiple-choice question, B4 bis, asks the user what to keep).
- **Typst:** a formula in a box title is read as Markdown with its maths; spaces inside `$…$` around
  an operator are removed; a decimal comma (`2,5`, `{,}`) no longer prints a space; a label alone on its
  line ("**Exercise 2.**") is kept with what follows and never ends a page.
- **Step 10 asks where the folder goes**: the user's own filing rules (an instruction file of the agent,
  a rules note) win over any default; none found, the working directory; in doubt, one
  multiple-choice question.
- **Wording after the first real test:** the 14 pt and airy reasons for a learner who only finds the
  subject hard no longer name dyslexia or low vision; the size advice names the age, not the
  profile `pupil`. The guided cheat sheet plans a back page for the drawing box: tighter spacing alone
  did not keep it on one page (measured).
- **One way to write an Anki package:** `build_deck.py` keeps its cards and its guids
  (`guid_for(course_id, id)`, unchanged), but takes the generic part from a pinned copy of
  `build-anki-deck`'s `apkg_core.py` (`assets/apkg-core/`, sha256 checked by the autotest, the copy
  compared with its source in CI).

## 0.12.0 - 2026-12-14
**What the first real test taught, part 1: a shorter intake, no quiz leak.**
- **New `scripts/quiz_leak.py`** (standard library): reports every worked example, exercise,
  cheat-sheet box or card that shares a formula (5 characters or more, with a digit and an operator) or
  a run of 8 words with a quiz or prerequisite question. Step 4 runs it after assembling and again once
  the cards exist; its "done when" and the review checklist require exit 0. On the first real course it
  had been done by hand. The public example `fractions-fr` leaked: Q1, Q3, Q4 and Q5 were the cases of
  its worked examples, cheat sheet and cards; they are now other sums (answer key and
  `checks_writer.py` follow; the shipped PDFs still show the former quiz, rendered with 0.9.0).
- **Step 3 fixes the quiz and the headings in `design.md`** before the writers start, so the answer key
  (writer B) matches the quiz (writer A); the cases of examples, exercises and cards are chosen apart
  from the quiz.
- **D4 asks the current level** (at ease, it just passes, struggling) instead of a "particular
  layout": that question doubled the style question, and a learner in difficulty had no question of
  their own. "Struggling" still makes the recommended style larger (`styles.py`: D4 values `ease`,
  `pass`, `struggling`; the Atelier keeps it in the page only, as before). A reading need (dyslexia, low
  vision) is no longer asked: the style question says the user may mention one.
- **The intake shows the question and its options only:** the notes of `intake.md` are instructions to
  the agent and are never copied into a question (an agent had shown "never a diagnosis").
- **F3 says how the cards reach a phone:** the deck is imported with Anki on a computer, then synced;
  on iPhone or iPad the AnkiMobile app is paid and AnkiWeb in the browser is free; Anki and AnkiDroid are free.
- **The recap states the cost** (time and tokens) before the user says yes; measured: a 75-page course
  with 5 helper agents, about 1.4 million tokens and 30 minutes.
- **No label on the learner** on the cover or in the footer: never a level, grade, difficulty, delay
  or diagnosis (`course-structure.md` §1, review checklist §7).
- `scripts/page_guard.py` is now a thin adapter over `assets/page-guard/page_guard.py`, a pinned copy
  of the shared page-guard engine (sha256 checked by the autotest); same checks, same English messages.

## 0.11.0 - 2026-12-13
**The Atelier: an optional claude.ai page over the same steps** (`references/workshop.md`, ADR 0003).
The conversation stays complete; the page adds a step-by-step intake, the style seen on a sample page
before the course is written, the agent's progress step by step, and the downloads.
- One question for the style (F4 and F5 together): Standard, Airy, B&W condensed, Encyclopedia,
  the recommended one marked, then "adjust a setting" (`scripts/styles.py`, labels in
  `templates/<lang>.json`, key `styles`). The recommendation is still `layout.py --recommend`
  (Standard itself when nothing points elsewhere).
- **The Training page takes the Taste design** (`scripts/taste_kit.py`, `assets/taste-kit`): the kit of
  Taste Skill v2.5.1 (MIT) built as one classic script with its fonts in base64, so the page still opens
  from `file://` with no request; Taste's variety (palette, ground, radius, font pair) is dealt with a
  seed, `"<title>|<date>"` by default, so the same course always gives the same bytes. `--design plain`
  keeps the former look. The kit comes from the vault engine `taste-kit` (see `assets/taste-kit/README.md`).
- **Links back from the secondary sections** (`scripts/autolinks.py`, `references/course-structure.md` §8):
  a target in the answer key, the Anki guide, the thesaurus or the annexes gets one line
  `↩ Linked from:` (`↩ Vient de :`) with a link to every place of the main path that calls it; never
  in a main section. New header key `secondary:` to choose the secondary sections.
- **The `→ answer` link closes the statement** (before the rating boxes, or after the exercise),
  instead of standing right after the label.
- **Boxes to tick for every self-assessment, tables included:** an empty cell under a "rating" /
  "note" column gets four short boxes (a legend follows the table), under a header ending with "?"
  yes/no boxes. New markers `<!-- rating: short -->` and `<!-- yesno -->`.
- **Boxes you tick on the screen:** `scripts/pdf_fields.py` lays a form field on every box of the
  Typst PDF (one radio group per rating or yes/no), tagged so the file stays PDF/UA-1 (checked with
  veraPDF 1.28.2). New dependency `pypdf` (pure Python, also in the Atelier). A 75-page course: 302
  boxes in 80 groups.
- **Answer zones you type in, bookmarks of two levels:** a multi-line text field on every
  `<!-- zone -->`, tagged like the boxes; the bookmarks hold the sections and their `##` headings,
  and the PDF opens on them (`/PageMode /UseOutlines`). veraPDF still passes PDF/UA-1.
- **One Training page** (`scripts/build_training_html.py`, `<YYMMDD>_<Subject>_Training.html`)
  replaces the Practice and Explore pages: every exercise and every simulation in its notion, the
  four Anki ratings on each, a "done" box per step Predict / Manipulate / Explain, three "I can do it
  alone" boxes per notion (`Components/training.json`), and a summary that ranks the notions
  (priority 1, priority 2, known) with its rule shown in the page and a "Copy my summary" button.
  Offline: formulas are MathML made at build time (new dependency `latex2mathml`). Simulation
  sliders now fit a 320 px screen.
- **New styles:** Standard (the base: A4, 10.5 pt, small margins, medium spacing), Airy, B&W
  condensed and Encyclopedia, a new skin `encyclo` (TeX Gyre Termes, titles in small capitals, a
  dropped capital on the first paragraph of each section, droplet 0.3.1 vendored; PDF/UA-1 checked with
  veraPDF). The tablet is a setting, not a style. Classic, Large and airy, On a tablet and Ink saver
  are gone.
- **Atelier, Style zone redone:** styles on the left, the preview in the centre, the settings by group
  (Page, Text, Spacing) on the right; one style for the course, the mock exam and the cards, or one
  each (`plan.lie`, `plan.objets`; `dossier.py header --objet interro`, `dossier.py skin --objet
  cartes`); the user's own styles saved and offered for every course; the number of pages of each
  style, measured by the same engine. The cards take the font and colours of their style
  (`"skin"` in cards.json).
- **A delivered page stands alone** (`page_guard.external()`): opened from `file://`, offline, no
  request; no module script, no file beside the page, no web font. The Training test counts zero
  requests from `file://`.
- **The Training page is an application frame:** the notions on the left, one step at a time on the
  right (Previous / Next, numbered steps); above 1280 px the right pane scrolls inside and hands the
  wheel back to the page at its end; the wheel is tested at 1100 and 1400 px.
- **Pages: no scroll call.** `page_guard.py` refuses `scrollIntoView` (from a sticky bar it pulled the
  Training page back at each notion); the Training autotest checks each wheel step.
- Every question is a multiple choice; every message follows the Minto pyramid, MECE groups and
  ASD-STE100 sentences (SKILL.md key rule 0b, `references/intake.md` §1).
- Intake: the subject comes first; A1 ("who uses this course") is removed; F1 says what it changes
  (one box for the companion in section 0); new D5 (periods without lessons); F2 gains "printed in
  black and white". The privacy sentence says where the details really stay (this machine, this
  conversation, the Atelier's database). The mock exam's answer key opens with a box to the learner.
- Steps announced with their nature, the same in the conversation and in the page: [AI], [Calculation]
  or [You] (`templates/steps.json`, `scripts/dossier.py steps`).
- New `scripts/dossier.py` (Dossier documents, `schemas/*.schema.json`, recap, journal events, packing
  the Components into the page's database in parts of 180,000 bytes: a document holds 256 KiB at most,
  measured), `templates/intake.json`, `workshop/` (the page; assembled by the repository's
  `scripts/build_workshop.py`, with typst.ts 0.7.0 patched for PDF/UA-1 from `tools/typst-ts/`).
- Measured on 2026-12-13 (headless Chromium): the page's PDFs of the DDD example (course, mock exam,
  answers) are byte for byte those of `render_typst.py`; preview in about 5 s with the engine cold.

## 0.10.1 - 2026-12-13
**The skill never refuses a layout choice of the user; it advises.** A size under 12 pt used to stop the render (exit 2) for the profile `struggling-child`, the skin `lisible` and a struggling, dyslexic or low-vision learner. It is now rendered with the size chosen (exit 0) and one line on stderr and in the output: `advice: 10.5 pt is under the 12 pt recommended for <who>; print.md §3; keep it or choose 12, 13 or 14`.
- `scripts/layout.py`: `resolve()` no longer raises for a size; the new `readability_advice()` feeds `lay["notes"]`. The advice lines (size, `dense`, a small size for a young reader) now start with `advice:` instead of `note:`; the renderers return them in `info["advice"]`. `layout.py --recommend` still proposes 12 pt and more for these readers.
- The autotests of `render_pdf.py` (both engines) check that the render passes and that the advice is emitted, instead of an exit 2.
- Unchanged: a header with neither `skin:` nor `profile:` stops the render (exit 2, `--defaults` is the way out), and an unknown profile, skin, learner key or size outside the axis is still an error: these are not choices refused. The layout explorer still greys out a size under 12 pt with `lisible` as a recommendation.
- Docs: SKILL.md (rule in the Layout section), `references/print.md`, `references/intake.md`, README EN and FR say "advised against, with a warning" instead of "refused".

## 0.10.0 - 2026-12-13
**The default layout is now `eco`: 10.5 pt, full width, small margins.** Courses printed under the 12 pt floor of 0.4.0 to 0.9.0 came out far too long. The maintainer decided to go back to the first course's standards, to spare paper: "think of the trees and the planet" (`references/print.md` §0, with the decision quoted).
- New profile `eco`, the default: a course that names no profile gets it on every axis it does not set. Skin `basic`, A4, margins 14 mm at the top and sides and 16 mm at the bottom (the first prototype's sheet), 10.5 pt, the text the full width of the page body (no column of 45 to 70 characters), line height 1.3 with the sections following each other (density `compact`), writing zones `normal`. Tables, captions and notes keep their size (9 to 10 pt in `basic`); headings shrink with the text, never under it (`layout.scaled_size()`, the same rule in the stylesheets, the Typst skins and the layout explorer).
- The `size` setting gains `10` and `10.5` (`10,5` and `10 pt` are accepted). At these two sizes the text runs the full width between the eco margins, in both engines (Typst by default, Chromium in fallback).
- Measured on 2026-12-13 (pages before, at the skin's own 12 pt, then with `eco`): DDD example 40 to 28 with Typst, 38 to 29 with Chromium (its own skin, `clean`; 36 to 27 and 36 to 25 in `basic`); fractions example 28 to 22 with Typst, 27 to 22 with Chromium (25 to 21 and 25 to 20 in `basic`). Both autotests now render the two examples before and after and check fewer pages and running text at 10.5 pt.
- The readability rules (12 pt at least, 45 to 70 characters per line, line height 1.3 to 1.5) stay required for the profile `struggling-child`, a pupil who struggles, the skin `lisible` and any dyslexic or low-vision reader; elsewhere they become advice. A size under 12 pt is refused (exit 2, citing `print.md` §3) with the profile `struggling-child`, the skin `lisible`, or a struggling or dyslexic learner (`layout.resolve()`); with the profile `pupil` it prints one `note:` and renders. A course with the skin `lisible` and no profile keeps the skin's own values, as before. `density: dense` keeps its 0.9.0 `note:`.
- `layout.py --recommend` proposes `eco` when nothing points elsewhere (an adult on paper included; `adult-paper`, in `basic`, for a struggling adult who prints in colour). The autotests that imposed 45 to 70 characters per line everywhere now apply them where the measure applies (12 to 14 pt); at 10 and 10.5 pt they check that the running text spans the column.
- The layout explorer follows: 432 admitted combinations (480, less the sizes under 12 pt with `lisible`, greyed out in the page), the page count compared with `eco`, a fifth fidelity row (`eco`: Paged.js 4, Chromium 4, Typst 4 pages on the showcase). `examples/layout/Layout_explorer.html` is rebuilt; the example PDFs are not (they were rendered with 0.9.0: their READMEs say so and give the `eco` page counts).
- Typst cover: a spaced hyphen in the title or subtitle never starts a line (a no-break space before it); the smaller eco headings had moved the line break of a mock-exam title before its hyphen, which `render_typst.py --parity` reported as a raw list marker.
- **The style and the layout can no longer be skipped** (tested in another agent, which did not ask the style despite `references/intake.md`). SKILL.md step 0 now holds the questions F4 (the four skins with their one-line description) and F5 (the six profiles, `eco` proposed by default) word for word, in English and in French, taken from `templates/<lang>.json`; `skins.py --autotest` checks that SKILL.md keeps them. The intake recap has its own line "Style and layout" ("Habillage / mise en page").
- **Minor breaking change: the renderers refuse a source that names no style and no layout.** `render_pdf.py` (both engines) and `render_typst.py` stop with exit 2 when the header has neither `skin:` nor `profile:` and no `--skin` or `--profile` is given; the message says to ask the user the style (intake F4) and the layout (F5), then write `skin:` and `profile:` in the header. `--defaults` renders anyway with the default and writes what it used on the output. The course and mock-exam skeletons (`templates/`) now carry `skin:` and `profile:` lines to fill in; the shipped examples already named their skin; `examples/layout/build_showcase.py` passes `--skin`.

- `layout.py --recommend` refuses an unknown learner key (exit 2) instead of ignoring it: `low_vision=yes` and a few other natural spellings are aliases of `dyslexia=yes`, so a low-vision reader never falls back to 10.5 pt. An unfilled `{{...}}` profile placeholder says to ask F4 and F5.

## 0.9.0 - 2026-12-13
**Print options for a long course.** A long course printed by an older renderer came out a good third longer with this engine at default settings, without its own footer on each page, and with every figure at one width. Three options close the gaps, in both engines (Typst and Chromium).
- Density `dense`, a fourth step of the `density` setting (`density: dense` in the header, or `--density dense`): line height 1.2, the column widened to about 68 characters per line (measured on the DDD example: median 66, 90th percentile 70 to 71 on full lines), less space between blocks, the sections chained as in `compact`. For a long course printed for a confident adult only (`references/print.md` §5). `layout.resolve()` prints one `note:` line on stderr, naming every reason, when `dense` meets the `struggling-child` or `pupil` profile, the `lisible` skin, or a learner under 16, struggling or dyslexic (the renderers know no learner: profile and skin only); the render goes on. No profile and no recommendation sets it. Its rules live in `layout.py` (`LINE_HEIGHT`, `SPACING`, `DENSE_CHARS`, `chained()`, `dense_notes()`), read by both engines; the layout explorer has 288 combinations (216 before) and `examples/layout/Layout_explorer.html` is rebuilt.
- Measured first, on `examples/ddd-en` with Typst (2026-12-13): no combination of the existing settings shortens the course by a quarter (12 pt compact: 40 to 35 pages in `clean`, its own skin, 36 to 32 in `basic`); `dense` gives 32 and 30 pages (-20 %, -17 %). Chromium: 38 to 32 pages in `clean`. A course full of answer zones gains less (fractions example: 24 pages in `compact` and in `dense`, 28 by default). Sizes under 12 pt are still not offered (§3). `print.md` §4 names the exception, §5 marks the use of Rello et al. (2016), a screen study, for paper as the skill's own inference.
- The `footer:` text of the header now stands at the left of the footer of every page, cover included, as `references/course-structure.md` promised; until now it showed on the cover only. The page label `Section N - page i/Y` stays at the right. The text is drawn in the skin's font, the characters it lacks in the other shipped fonts (TeX Gyre Heros, Atkinson Hyperlegible, Noto Emoji); a character none has prints as `?` in both engines, with a `note:`. Chromium drew it in PyMuPDF's built-in Helvetica, which garbled letters beyond Latin-1. Too long, it is set smaller down to 7 pt, then cut at 7 pt with an ellipsis; `render_pdf.footer_fit` decides text and size once, with widths measured by Typst, and both engines print the result, so they show the same characters at the same size. In Chromium the link back to the contents moves next to the page label. The footer stays a page artifact without link (PDF/UA-1). The courses that have the key (the skeletons and the examples have one) lose the section title at the left of the footer; without the key, the footer is the one of 0.8.0: the Typst PDF of `examples/layout/showcase.md` without its `footer:` line is byte for byte the one of 0.8.0 in the four skins (and pixel for pixel at 60 dpi).
- `<!-- figure: wide -->` (any case) on the line just before a figure makes that figure fill the text column (at most 85 % of the page body high, scaled as a whole); the others keep the skin's width. The marker is invisible in any Markdown viewer, a marker no figure follows changes nothing, and the NotebookLM and storyboard exports drop it like any comment. A title attribute (`![caption](x.svg "wide")`) was not retained: the other scripts read everything between the brackets as the path. A figure inside a list item stays unsupported (documented in `course-structure.md` §2).
- Chromium, tablet page: the browser's 8 px body margin is removed, as Typst has none; a column wider than the page body less 16 px lost up to 4.2 mm in Chromium. A wide figure drops the 4 px padding of `lisible`. Measured (lisible, tablet, 14 pt, dense): 160.0 mm in both engines, against 153.7 in Chromium before; basic tablet 158.0 in both.
- The autotests of both renderers render a course with a footer text (every page holds it on one line), the string `Łódź`, dashes, `œ`, an arrow and a check mark (the same text in both engines, the check mark as `?` with a note), a footer set smaller, a 400-character footer on paper and on a tablet page (cut with an ellipsis at 7 pt), none (the section title is back), a wide figure (as wide as the text column, the other under half of it), and `lisible` on a tablet page in dense (wide figure within 2 mm of the column, one note); the Chromium autotest also renders them with Typst and compares the footer text and size. Both grids now run the four densities and check that `dense` is not longer than `compact`. `layout.py --autotest` checks the dense column, line height, chaining and the notes.
- Not fixed: in a numbered list whose item starts with a tall formula (`$\boxed{\phantom{00}}$`), Typst places the item number at the top of the first line, above the baseline of its text. Typst aligns list numbers to the top (`number-align: end + top`); `end + bottom` fixes a one-line item but breaks an item of several lines, and a list drawn by hand would lose the PDF/UA list tags. Chromium is not affected.

## 0.8.0 - 2026-12-13
**Automatic navigation in the course.** Until now every internal link was written by hand as `[text](#slug)`. `scripts/autolinks.py` (standard library) now rewrites the sections before either engine sees them, so Typst and Chromium get the same links. Both renderers (and the layout explorer) call it right after reading the course.
- Items: a `##`/`###` heading or a bold label whose text starts with an item word and a number, followed by the end of the label, `.`, `:`, `)`, ` (` or ` - ` and a title (`## Q3 2025 results` is no item). `Q` and `P` count in capitals only.
- Statement and answer: an exercise, a quiz question (`Q2`) or a prerequisite question (`P1`) found outside the answer key and again inside it gets `→ answer` after its label or heading, and the answer `← statement` (French `→ correctif`, `← énoncé`). Notions and prerequisites have no answers (`answered` per kind in the templates). `**Quiz.**` in the answer key links back to the quiz heading. Every section the renderer already keeps on a new page (`render_pdf.BREAK_KEPT`: answer key, answers, solutions, corrigé, correctif) is an answer key. An item written twice outside the answer key, or an answer without statement in a course that pairs others, prints a `note:` line on stderr; the render goes on.
- Mentions: "exercise 3", "Q2", "notions 1 and 3" in running text link to the item, but not "Q1 2026" or "exercise 3 times" (`not_before` words per language). Never in a heading, a link (inline, reference-style, or wrapped over two lines), a reference definition, a URL, an image, code, a formula, a comment, a box title or the item's own block. A mention of no item stays plain text.
- Key terms: `<!-- links: term = target ; ... -->` (French alias `liens`) links the first occurrence of each term in each section to a heading, a section title, an item, or an anchor written `#slug` or `#s<n>`. A pair splits at its first ` = `. A marker inside code is plain text. A malformed pair or an unknown target stops the render with exit 1 and names the pair.
- A new marker, `<!-- anchor: name -->`, sets an anchor where it stands (an `id` in Chromium, a Typst label through the existing `tcanchor` tag); the automatic links put one in front of a bold label they point to, and an author may write it by hand. Inside code it prints as text. Of two anchors with one name, both engines keep the first and print a `note:`.
- The item words live in `render.autolinks` of `templates/en.json` and `templates/fr.json`, not in the code. The course skeletons answer each quiz question under its own label (`**P1.**`, `**Q1.**`), so both get their link.
- `autolinks: no` in the header turns it all off: the Typst PDF of `examples/layout/showcase.md` with the key is byte for byte the one of 0.7.2, in the four skins. The rewrite is idempotent.
- The French answer key "Le correctif" (the title of the skeleton and of the fractions example) is now recognised by `BREAK_KEPT`, which matched "Corrigé" but not "correctif": in compact density it starts on a new page, as the English "Answer key" already did.
- Typst: DejaVu Sans Mono (embedded in Typst) follows Noto Emoji in the font list, for the arrows that Atkinson Hyperlegible lacks (`lisible`).
- Measured on the public examples with Typst (2026-12-13): the DDD course goes from 58 to 125 internal links, and from 35 to 36 pages in `basic` and 47 to 48 in `lisible` (`clean` 40 and `encre` 33 unchanged); the fractions course from 56 to 112 links, with the same page counts in the four skins. The mock exams are unchanged. The committed example PDFs are not re-rendered.
- The autotests of both renderers render a course with the new links in each engine, check the count of links and that each one has a target, and check that `autolinks: no` leaves only the link written by hand.

## 0.7.2 - 2026-12-13
**The colours of a skin live in one file.** Each skin has `skins/tokens/<name>.json`, in the W3C Design Tokens format (DTCG 2025.10): its palette, the footer and page colours, the colours and font of the HTML outputs, and the two numbers the scripts read. Until now the stylesheet and the Typst template each wrote the same colours.
- `tools/tokens` (maintainer tool, Style Dictionary 5.8.0) turns the tokens into `skins/tokens/<name>.css` (the CSS variables, put in front of the stylesheet by `skins.py`) and `skins/tokens/<name>.typ` (the `tok` dictionary, read by the Typst templates). Both are committed: using the skill still needs Python only. CI fails when a generated file is out of date.
- Nothing changes on the page: every page of the skins course and of the layout showcase, in the four skins, is pixel for pixel what it was (measured at 60 dpi), and the footer, page and HTML tokens have the same values.
- `examples/layout/Layout_explorer.html` is rebuilt: the stylesheets it holds now start with the generated variables.
- To change a colour: edit the token file, run `npm run build` in `tools/tokens`, commit the three files.

## 0.7.1 - 2026-12-12
**The intake always asks the style and the layout.** Tested from another agent, the intake skipped them: the skin was shown only "if the user asks", inside the layout question.
- F4 is now its own question: the four skins with their one-line description, the recommended one marked, and the showcase `examples/layout/Skins_showcase.pdf`. F5 is the layout (profile and settings), F6 the outputs.
- The agent speaks the user's language from the first message (key rule 0): tested in OpenCode, it asked the intake questions in English to a French speaker, because the instructions are in English.
- F4 and F5 have a turn of their own and are never skipped, even when the user says "you decide" for the rest; the recap must list the chosen skin and layout before the yes.

## 0.7.0 - 2026-12-12
**Typst is the default PDF engine** (phase 2 of the migration from Chromium). `render_pdf.py` lays every PDF out with Typst; `--engine chromium` is the fallback. `--autotest` without `--engine` still tests the Chromium renderer; `--engine typst --autotest` (or `render_typst.py --autotest`) the Typst one.
- Every skin has its Typst template. `skins/_common.typ` holds the functions (cover, contents, sections, boxes, zones, ratings, figures, cheat sheet, footer); `basic.typ`, `clean.typ`, `encre.typ` and `lisible.typ` declare only their theme: fonts, colours, sizes, box frame, table rules. No function is copied from one template to another.
- PDF/UA-1: Typst writes and checks the standard (`pdf_standards: ua-1`). The footer no longer carries the link back to the contents (PDF/UA-1 forbids a link in a page artifact); the bookmarks and the contents on the cover lead to each section. A Markdown heading keeps the look of its level, while its tag level never skips one.
- Fonts: TeX Gyre Heros (GUST Font License, the free clone of Helvetica) for `basic`, `clean` and `encre`; Atkinson Hyperlegible for `lisible`; Noto Emoji (monochrome, SIL OFL) for the symbols of the box titles, which the 0.6.0 PDF left out. Files unchanged, licences, sources and sha256 in `assets/fonts/SOURCES.txt`. The symbols of `encre` come from fonts already in the PDF (Noto Emoji, and New Computer Modern Math and DejaVu Sans Mono, embedded in Typst); ⓘ, in no free font at hand, is drawn. No glyph falls back to Libertinus Serif any more: the autotest refuses any font outside the shipped set.
- Spacing as in the browser: each line is a CSS line box (line height around the baseline), and each skin keeps the spacing of its stylesheet (paragraphs, lists, boxes, headings) and the size of its formulas.
- A LaTeX macro or environment that mitex does not know stops with exit code 1 and names it (mitex would have printed it as plain text); the list is read from mitex's own spec, shipped in `assets/typst-packages/`.
- A zone marker at the end of a line of text (`... de botte. <!-- zone: 2 -->`) is drawn, as in Chromium (0.6.0 dropped it).
- `render_typst.py --parity` renders the skins course and the public examples in every skin with both engines and checks pages within 10 %, 45 to 70 characters per line, footers, internal links, bookmarks and PDF/UA-1 (measured 2026-12-12: same page count in 10 of 12 course renders, `clean` DDD 40 pages against 38 and `clean` fractions 28 against 27; Typst 0.1 to 0.5 s per course against 1.0 to 3.7 s, files 2 to 7 times smaller). The mock exams are reported, not gated.
- A course cannot run Typst code: cmarker reads it with `raw-typst: false`, and the renderer's own markers (blanks, ratings, anchors, heading looks) travel as custom HTML tags mapped in `skins/_common.typ`. The autotest renders `#panic` and `#while true {}` comments and expects them dropped.
- A course without `title:` takes the title of its first section (else the file name) for the PDF/UA-1 document title; a source saved with a UTF-8 BOM is read as such. A figure on another Windows drive than the course stops with exit 1 and a clear message.
- `render_pdf.line_measure` sizes a line by most of its characters (a formula set a touch larger no longer moves the line to another size).
- The layout explorer's estimate does not depend on the engine; its autotest now compares it with both PDFs.
- Examples: the course and mock exam PDFs and `examples/layout/Skins_showcase*.pdf` are rendered with Typst.
- Not reproduced: a table of the running text takes its natural width (cmarker gives no column widths, and rebuilding the table breaks the PDF/UA structure); `encre` cannot grey the figures (Typst has no image filter); `clean` uses Helvetica's free clone, as SF Pro cannot be shipped, without its negative letter spacing.

## 0.6.0 - 2026-12-12
Feature: a second PDF engine, Typst (phase 1 of the migration from Chromium). `scripts/render_typst.py` takes the same source, options and exit codes as `render_pdf.py`, which gains `--engine chromium|typst` (default `chromium` until parity is proved on every skin; Chromium then stays the fallback).
- Engine: the `typst` Python package 0.14.9 (bindings of the Typst compiler 0.14.2, the version of typst.ts 0.7.0 that a later claude.ai artifact will use), pinned in `requirements.txt`; one wheel per system (Linux, macOS, Windows), no browser and no separate binary.
- Markdown through the Typst package cmarker 0.1.8 (MIT), LaTeX through mitex 0.2.8 (Apache-2.0), both shipped in `assets/typst-packages/` with their licences and loaded from there: no request to packages.typst.org. Text font Atkinson Hyperlegible (TTF, SIL OFL, `assets/fonts/`); maths font New Computer Modern Math, embedded in Typst. System fonts are ignored: the same PDF on every system.
- Template `skins/basic.typ`, written once for the command line and the future artifact: cover and contents, number and function of each section, footer "Section N - page i/Y" with the link back to the contents, tinted boxes, ruled answer zones, rating boxes, blanks, figures, tables that overhang the text column, two-column cheat sheet, compact chaining. Page attribution: the section running at the top of the page.
- Kept from Chromium: answer zones stay with the line above them, a question block (`### Question...`) is never split unless taller than a page, the anchors of `[text](#heading)` are the same slugs, a LaTeX error (unbalanced braces, `\left` without `\right`, `\begin` without `\end`) and an internal link without target stop with exit code 1.
- Not PDF/UA-1: Typst 0.14 refuses a link inside a page artifact, and the footer carries the link back to the contents. The PDF stays tagged, every formula has its LaTeX source as alt text and every figure its caption.
- `render_typst.py --autotest` replays the parity contract (footers, bookmarks, internal links, tagged PDF, embedded fonts, 45 to 70 characters per line, no raw Markdown, question kept whole) on the test courses, the layout grid of `basic` (18 renders), the usage errors and the public example `ddd-en`. `scripts/package.py` checks that a zip ships the template, the packages and the fonts.

## 0.5.0 - 2026-12-12
Feature: offline by default from the release zip. `scripts/cdn_assets.py` now takes the skill's `assets/offline/` when it holds KaTeX, marked (and Paged.js): the release zips built by `scripts/package.py` of the repository ship that folder, so the PDF and the HTML pages need no network. Order: `--offline-assets`, then `FLOW_TAILORED_COURSE_ASSETS`, then `assets/offline/`, then the CDN; `FLOW_TAILORED_COURSE_ASSETS=cdn` forces the CDN. In a git checkout the folder is absent and nothing changes. The self-tests of `build_practice_html.py`, `build_simulation_html.py` and `build_layout_explorer.py` now pass in offline mode too: the inline copies of the pinned libraries are checked by hash, not scanned for addresses, and the "KaTeX blocked" fallback test runs only online.

## 0.4.1 - 2026-12-12
Fix: header and fallbacks for any agent. `metadata.requires-python` becomes `metadata.python-packages` (items separated by `; `; `requirements.txt` stays the source of truth), so the header conforms to Agent Skills and `scripts/check_frontmatter.py` (run in CI) passes. The README gains a "Manual run" section and the Windows commands (`py`, PowerShell). Fallbacks for an agent without a question tool, subagents, web search or image input are stated in `SKILL.md` and `docs/agents.md`.

## 0.4.0 - 2026-12-12
**Default skin: basic.** With no `skin:` and no profile, a course renders in `basic` (it was `clean`); the
intake recommends `basic` when the learner has no particular need. `clean` stays the look the HTML pages
are written in (`skins.HTML_BASE`: no override, byte for byte as before); a practice, Explore or video page
built without a skin now takes `basic`. The `fractions-fr` and `ddd-en` examples write `skin: clean` in their
headers and JSON and keep their rendering: course 27 and 38 pages, every HTML page identical byte for byte.

**Layout: four settings, five profiles, a recommendation (Goldilocks, not a cockpit).**
- New `scripts/layout.py`. Four settings, orthogonal to the skin: `support` (`paper` A4, default;
  `tablet`, a 180 x 240 mm 4:3 portrait screen page, margins 10/10/15 mm, links and contents unchanged),
  `size` (12, default; 13; 14 pt: the skin's point sizes are scaled, headings and notes follow), `density`
  (`airy`, `standard` default, `compact`: line height 1.5 / 1.4 / 1.3 and the space between blocks; in compact
  the sections follow each other, except the cover and contents, the cheat sheet (and the section after it)
  and an answer key, which keep their page break) and `writing` (`small`, `normal` default, `large`: answer
  zones x 0.75 / 1 / 1.5, ruled every 7 / 7.8 / 9.6 mm, a whole number of lines).
- Margins are not a setting: the text column is 62 characters x a per-skin token (`--layout-char`, measured)
  x the size, capped by the page; the table overhang follows. The renderer's autotest renders every skin x
  support x size x density (72 renders, one browser) and checks 45 to 70 characters per line in each, compact
  shorter than airy, the tablet page (180 x 240 mm, cover within 12 mm of the edge, no print margin).
- Five profiles set everything, skin included: `struggling-child` (lisible, paper, 14, airy, large), `pupil`
  (basic, paper, 13, standard, normal), `adult-paper` (encre, paper, 12, compact, normal), `adult-tablet`
  (clean, tablet, 12, standard, small), `quick-review` (basic, paper, 12, compact, small).
- Choice: header keys `profile:`, `support:`, `size:`, `density:`, `writing:` and the same options of
  `render_pdf.py`; priority, axis by axis: option > header > profile > default. A setting nothing sets keeps
  the skin's own value, so a course without layout keys renders as in 0.3.0. An invalid value stops with exit
  2 and the admitted values.
- `recommend(learner)` (age, struggling, dyslexia or low vision, reading on paper or tablet, black-and-white
  print, quick review) returns a profile, adjusted settings and one reason per setting, sourced in
  `references/print.md` (new §5: the settings, their rule and level of evidence; support and writing are
  marked as design choices with no study cited). CLI: `layout.py --recommend "age=13" --lang fr`.
  Labels and reasons in `templates/fr.json` and `en.json` (key `layout`).
- Intake F4 becomes "the layout": the recommended profile with its reasons, then any setting changed;
  recap and defaults updated (`references/intake.md`). SKILL.md, `references/presentation.md` §6,
  README.md and README.fr.md updated.
- The renderer: `render()` takes the layout options and an optional browser to reuse; markers of several
  sections on one page are all removed; the footer sits 10 mm from the side on the tablet page.

**Layout explorer.**
- New `scripts/build_layout_explorer.py <course.md> <out.html> [--learner ...] [--offline-assets <folder>]`:
  a live preview, no PDF rendered and no browser at build time (one second). One HTML page holds the course
  as `render_pdf.py` builds it (its `page_html`: boxes, zones, question blocks, cheat sheet, KaTeX, figures
  embedded), the four skins and, for the 216 combinations, the lines `layout.rules()` adds; in the browser,
  each change of profile, skin or setting rebuilds the very stylesheet of `render_pdf.py` (checked byte for
  byte by the autotest) and paginates the course again with Paged.js (MIT, pinned 0.4.3 with an integrity
  hash in `cdn_assets.py`, or embedded offline), debounced 300 ms, with an indicator. Shown: every page as a
  clickable thumbnail, the chosen page enlarged, "N pages (+k compared with standard)" (standard computed
  once at loading), the advice of each setting with its source, the recommended combination starred, the
  header lines to copy. Keyboard: arrows inside each group. Deterministic and checked by `page_guard.py`.
  The count is an estimate: the autotest compares it with `render_pdf.py` on four combinations of the
  fictional course (gap allowed 1 page, or 10 % on a long course; measured 0); on an 80-page course the gap
  measured 0 to 5 pages (`examples/layout/README.md`). `page_guard.strip_pinned()` leaves out the inline
  copies of the pinned libraries; `layout.stylesheet()` is split into `layout.rules()` (same output).
- `examples/skins/` becomes `examples/layout/` (the skins showcase is kept) with `Layout_explorer.html`
  for a fictional 13-year-old learner; `build_showcase.py` rebuilds it. SKILL.md step 8 offers the
  explorer before printing a long course.

**Examples of adult training made generic.**

## 0.3.0 - 2026-12-12
**Skins: the user chooses the look of the course.**
- Four skins, one stylesheet each in `skins/<name>.css` (tokens as CSS variables, then the rules), loaded by the new
  `scripts/skins.py`: `clean` (default, the look of 0.2.3), `basic` (the first prototype's look, transposed from its
  stylesheet: Helvetica, Tableau blue titles, an orange bar on question titles, tinted boxes with a 4 px coloured bar,
  bordered tables), `lisible` (children, struggling or dyslexic readers, after the British Dyslexia Association
  *Dyslexia Style Guide* 2023: Atkinson Hyperlegible 13 pt, line height 1.5, wider letter and word spacing, cream
  sheet margins included, bold as the only emphasis, left-aligned) and `encre` (black-and-white laser print: no colour
  fill, boxes drawn with one line style per type and a monochrome symbol, figures printed in greys).
- Choice: `skin:` in the course header, or `--skin <name>` (the option wins); an unknown skin stops with exit 2 and
  the list of skins. The footer drawn by PyMuPDF takes the skin's colours and size (`--footer-*` tokens), and a tinted
  sheet is painted under the content (`--page-bg`).
- Atkinson Hyperlegible (Braille Institute, SIL Open Font License 1.1) ships in `assets/fonts/` with its `OFL.txt` and
  is embedded in the outputs: no network needed, offline mode included.
- Every feature works in every skin (zones, typed boxes, pagination per section, cheat sheet, questions kept on one
  page, cover, contents). The `render_pdf.py` autotest renders a course with every feature in each skin and checks
  text, links (no dead link) and the line length.
- **Print rules (`references/print.md`, written in another session) applied to the four skins**: running text 12 pt
  at least (13 pt in `lisible`), line height 1.3 to 1.5, left-aligned, 45 to 70 characters per line. A4 single column
  ran to about 84 characters in `clean`: the text column is now 134 mm (156 mm in `lisible`), centred; the cover, the
  tables and the cheat sheet keep the full width. `basic` and `encre` go from 10.5 to 12 pt for running text, as the
  rule asks (`encre` stays dense through line height 1.3 and tighter spacing). New `line_measure()` in
  `render_pdf.py`, checked at 45 to 70 by the autotest. **Consequence: `clean` is no longer the 0.2.3 page.** Before
  the measure rule it was checked identical pixel for pixel to 0.2.3 on the six example PDFs; with the rule, the
  `fractions-fr` course goes from 25 to 27 pages, `ddd-en` from 36 to 38, its mock exam from 7 to 8 (the others keep
  their page count).
- The practice page, the Explore page and the video slideshows take the skin's font and colours (`--skin`, or a
  `"skin"` key in the JSON, or `skin:` in the course for the video). `clean` adds nothing to them.
  Limits: the widget drawings and the SVG figures keep their own palette (the `encre` skin prints the course figures
  in greys; the video stage stays dark).
- Intake: new question F4 (the skin, with a recommendation: a struggling child `lisible`, a black-and-white print
  `encre`, otherwise `clean`), labels in `templates/fr.json` and `en.json` (key `skins`); outputs move to F5. SKILL.md,
  `references/presentation.md` §6 (skins, sources, font licence), README.md and README.fr.md updated.
- Showcase: `examples/skins/` (source `showcase.md`, `Skins_showcase_<skin>.pdf`, `Skins_showcase.pdf` with one sheet
  per skin, `build_showcase.py`, README).

**HTML pages: deterministic, no AI, no network at run time.**
- New `scripts/page_guard.py`: the practice and Explore builders refuse a page whose own code holds randomness
  (`Math.random`, `crypto.getRandomValues`), a network call (`fetch(`, `XMLHttpRequest`, `WebSocket`, `sendBeacon`,
  `EventSource`, dynamic `import(`) or an AI service; the course data is not checked, so a course about AI may name one.
  The pinned KaTeX from the CDN with its integrity hash, or `--offline-assets`, stays allowed. Autotests: a trapped page
  is refused, and two builds of the same JSON are identical byte for byte.
- `build_practice_html.py`: generated numbers come from a seeded generator (mulberry32; seed from `course_id` or the
  title, the set number and the item), no longer `Math.random`. The same page shows the same exercises at every
  opening; "New set" / "Nouvelle série" moves to the next set (kept in page memory). Browser autotest: same numbers on
  reopening, new numbers in set 2, set 2 the same at every opening.
- Rule written in SKILL.md and `references/optional-outputs.md`.

**Explore: compare runs.**
- `build_simulation_html.py` takes `--skin <name>` or a `"skin"` key in sim.json (the option wins): the page gets the
  skin's colours and font, the widget drawings keep their palette, and `clean` leaves the page byte-identical.
- Compare runs: function-plot, fraction-bars, geometry, projectile, pendulum and circuit-ohm can pin up to 3 runs
  ("Pin this run" / "Figer cet essai"). Each run is drawn pale with its own colour and dash pattern and labelled with
  its settings. A difference line compares the last pinned run with the current one (for example "Period: 2.02 s →
  4.03 s (+100 %)"), and a table of the runs has a caption and headers. "Clear runs" removes the pins, and "Back to
  starting values" restores the spec values. The pendulum gains a θ(t) trace. Autotest: pin at L = 1, set L = 4, the
  period shows +100 %, the table has 2 rows, both resets empty what they should.
- Missions can ask for control of variables ("pin a run, change one setting only, compare"), documented in
  `references/optional-outputs.md` §3 and shown in `examples/simulation-physics-en.json` and the `fractions-fr` example.
- Example PDFs, practice and Explore pages, video slideshows and Components zips regenerated.

## 0.2.3 - 2026-12-12
- **render_pdf.py**: a question never splits across pages. Each `###` Question, Exercise/Exercice or Quiz block (title, case, sub-questions, zones) is kept on one page, and each answer zone stays with the line before it. Found on Q4 of the `fractions-fr` mock exam, where the case box sat at the bottom of a page and the question on the next.
- Example PDFs re-rendered.

## 0.2.2 - 2026-12-12
- **Question layout (mandatory)**, after a learner reported that mock-exam questions were hard to follow (title, case, sub-questions and points in one paragraph, one shared zone). New rule in `references/mock-exam.md` §3 bis, with a before/after example: a `###` title with the points, the case in its own `> [!example]` box (sentences of 20 words at most), one instruction line, sub-questions as a list each with a bold verb, its points and its own zone; the answer key follows the same structure. Also stated in `references/course-structure.md` (exercises and quiz questions with several parts), `references/review-checklist.md` (one check point) and the two mock-exam skeletons.
- **render_pdf.py**: a `###` heading starting with Question, Exercise/Exercice or Quiz gets a blue bar; a list whose items start with a bold `(a)` is drawn without bullets; new autotest case `question` (heading, case box, list, one zone per sub-question).
- Example mock exams (`fractions-fr`, `ddd-en`) rewritten to the new layout and re-rendered.

## 0.2.1 - 2026-12-12
- **SKILL.md**: `io:` block restored in the frontmatter (consumes `document-source`; produces `pdf-imprimable`, `deck-anki`, `html-autonome`).
- **export_video_storyboard.py**: the `README.md` written in the output folder follows the course language (`lang: fr` or `en`), like `export_notebooklm.py`; the autotest checks both languages.
- **render_pdf.py**: new autotest case `figure_para` (a figure straight followed by a bold paragraph and a list, no blank line): no raw `**` or `- ` may remain in the extracted text.

## 0.2.0 - 2026-12-12
Changes after an independent review before publication.
- **Libraries pinned and checked.** New `scripts/cdn_assets.py`: one KaTeX (0.16.11) and one marked (12.0.2) for every
  script (the PDF renderer and the video slideshow used 0.16.9, the practice and simulation pages 0.16.11). Every CDN
  `<script>` and `<link>` now carries `integrity="sha384-..."` and `crossorigin="anonymous"`.
- **Offline option.** `--offline-assets <folder>` (or `FLOW_TAILORED_COURSE_ASSETS`) on `render_pdf.py`,
  `build_practice_html.py`, `build_simulation_html.py` and `export_video_storyboard.py`: local copies are checked against
  the same hashes (a different file is refused, exit 2) and embedded in the output. Documented in SKILL.md and
  `references/optional-outputs.md`.
- **render_pdf.py**: a blank line is now guaranteed after callouts, figures and page breaks (a list or paragraph right
  after them printed raw `**` and `- `); the autotest has a "lists" case (list after a paragraph, nested list inside a
  box, list after a figure, a box and a page break) and fails on any raw marker; PDF metadata is neutral (no browser
  or operating-system string, no creation date).
- **build_deck.py**: `.apkg` members get a fixed date, so the file no longer reveals the builder's time zone.
- `fractions-fr` example rebuilt as a complete delivery: three notions (new notion 3, check and simplify), figures
  drawn with `svg_kit`, prerequisites sourced on a made-up programme, `Components/` (checks, sources, learner sheet,
  design) and its zip, files named `<YYMMDD>_<Subject>_...`; the `[!quote]` that paraphrased is now an `info` box;
  no school-year wording that points to a country. The duplicate `examples/practice-fractions-fr.json` is removed.
- One Explore file per course: `<YYMMDD>_<Subject>_Explore.html`, from `Components/simulation.json`, with one or
  several simulations. NotebookLM wording aligned with the script (notions, answer key, thesaurus by default).
- New `templates/mock-exam-skeleton.en.md`. Frontmatter: `sympy` added to `requires`, the host-specific `io` field and
  the contributors' name replaced, description shortened (929 characters), "Anki deck alone" exclusion kept.
- Self-contained line added to the header of `render_pdf.py`, `build_deck.py` and `svg_kit.py`. SKILL.md: fallbacks when
  there are no subagents (step 4), no web search (step 1), and how to make the contact sheet (step 8).

## 0.1.0 - 2026-12-11
First version (draft).
- Intake dialogue in six blocks, at most four questions per turn, validated recap.
- Prerequisites from the official programme, tested first, with catch-up pages (Annex A) and cards.
- Course PDF in nine sections plus annexes, paginated per section, tagged, with bookmarks and internal links.
- Self-assessment on the four Anki ratings, same scale in quizzes and deck.
- Anki deck with stable identifiers; mock exam with a separate answer key.
- Options: NotebookLM sources without profile, single-file HTML practice, guided "Explore"
  simulations, video storyboards with playable slideshows.
- References: principles (Feynman, Waitzkin, learning science with evidence ratings),
  presentation rules, intake, audiences, course structure, Anki guide, mock exam, review
  checklist, optional outputs. French and English course skeletons.
