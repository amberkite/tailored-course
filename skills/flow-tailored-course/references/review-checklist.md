# Independent review checklist

Given to the reviewer subagent at step 9, with: the PDFs (course, mock exam, key), the
sources (`course.md`, `mock-exam.md`, `mock-exam-answers.md`, `cards.json`), the source
document or official programme, the learner sheet and this checklist. **Never the author's
opinion or conclusions.** Read-only. Without subagents, the author runs this checklist in a
separate pass and the recap says the review was not independent.

Return at most 60 numbered findings, most severe first, each with page or line, the defect
and the fix. End with one line "What conforms".

## 1. Accuracy
- Recompute at least 25 answers (quiz, practice, key, mock exam, cards) with sympy, and any
  doubtful answer; compare with the answers in the source document.
- Non-computational subjects: check each fact against its cited section or article and
  edition; flag any fact without a source.
- No statement rests on a source section marked `not read` in `Components/sources.md` (status per
  section: `read`, `contents only`, `not read`); a quotation from a summarizing tool is marked "excerpt".
- The entry quiz and the exit quiz are the same questions; the key answers every one.

## 2. Coverage
- Every prerequisite validated in the intake has a mini-test question at the start of
  section 1, a one-page catch-up sheet in Annex A linked from it, and `prereq` cards.
- Each worked example is followed by a self-explanation prompt and a faded example; practice
  holds at least one "find the error" item; Annex B holds a mixed review calendar.
- Each "Explore" simulation (if chosen) has a predict, manipulate, explain mission and
  states the simplifications of its model.
- Every notion validated in the intake is in section 2, the quiz, the practice, the cards and
  the mock exam.
- Every example and numbered exercise kept in `design.md` (all of the source document's, or the
  selection of step 1, the others listed there) has its guided version and its step-by-step answer.
- Every notion has at least one explanatory figure.
- No worked example, exercise, cheat-sheet box or card repeats a quiz question
  (`scripts/quiz_leak.py` exits 0).

## 3. Course rules
- Sections 0 to 8 present, in order, each opening with its italic function line.
- Section 0 explains the science one principle per line with sources, and presents Anki
  before any other mention of it.
- Four ratings with written criteria; a lucky answer rated Again; same scale in the deck.
- Fading guidance (the first exercise of a type is the most guided); mixed types after blocks.
- Interests carry the structure of problems; about one in three neutral; invented figures
  announced.
- Pitfall boxes with a counter-example; warning boxes placed before the risky step.
- Guided cheat sheet: three-step instruction, word bank, one question per box, a hint saying
  where to look; then the corrected version; one page each.
- Mock exam: no question copied word for word from the course; marking adds up; key separate.

## 4. Clarity for this learner
- Sentence length and address match `audiences.md` for the learner's age.
- No symbol or word used before it is defined (words-to-know box, thesaurus).
- No skipped step in the key; no rule without its "why".
- Feedback about effort and method, never about talent.

## 5. Quotes and sources
- Each quote verbatim, sure author, work and date; translation stated. Flag apocrypha,
  vague sources and duplicates.
- "Inspired by Feynman", never "Feynman's method". Waitzkin cited as a personal account.
- Protected guides reformulated, not copied; legal texts quoted with article.
- Items listed in `principles.md` §8 (still to verify on primary source), and the "secondary" figures, not presented as settled; `sources-verified.md` gives the status of each source.

## 6. Form (presentation rules, `presentation.md` §2)
- Body text at least 12 pt for a struggling child, a dyslexic or low-vision reader or the skin `lisible`
  (10.5 pt, full width, with the default `eco` otherwise: `print.md` §0), no italics in body, left-aligned, contrast 4.5:1, no meaning by
  colour alone, footers present, tagged PDF with bookmarks.
- No KaTeX error, missing image, empty box, raw marker, heading alone at the bottom of a page,
  near-empty page, unreadable figure, label overlap, answer visible in a quiz figure.
- Every figure explains and has a caption saying what to observe; none decorative in the
  reading path.
- Internal links lead where their text says.
- Every question with several parts follows `mock-exam.md` §3 bis: `###` title with points, case in its own box (sentences of 20 words at most), one sub-question per line with a bold verb and its points, one zone per sub-question; no question is a single paragraph; the key follows the same structure.
- No em dash or en dash if the user's house style forbids them; capitals accented in French.

## 7. Anonymity and privacy
- The profile appears only in the `for` header line; no school, address, surname, health data.
- No label on the learner in `title`, `subtitle`, `kicker`, `for` or `footer`: no level, grade,
  difficulty, delay or diagnosis (`course-structure.md` §1).
- The NotebookLM export and any other export carry no profile (`for` line absent, no
  learner name, no interests list).
- `course_id` in `cards.json` has no real surname.
- No internal process visible to the learner ("checked by a second agent", file paths).

## 8. Output set
- Every output chosen in the intake exists, named `<YYMMDD>_<Subject>_<Output>`.
- `Components/` and its zip present; check files pass.
