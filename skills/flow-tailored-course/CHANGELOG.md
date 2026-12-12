# Changelog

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
- New `templates/mock-exam-skeleton.en.md`. Frontmatter: `sympy` added to `requires`, the vault-specific `io` field and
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
