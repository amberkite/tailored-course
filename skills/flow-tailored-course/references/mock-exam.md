# Mock exam - format and rules

Read at step 7. Purpose: rehearse exam conditions (retrieval under time, without the course),
then correct with a separate answer key.

## 1. Two source files, two PDFs

- `Components/mock-exam.md` -> `<YYMMDD>_<Subject>_MockExam.pdf` (the statement only).
- `Components/mock-exam-answers.md` -> `<YYMMDD>_<Subject>_MockExam_Answers.pdf` (key and
  marking). Separate so the learner does not see it first: the course says to open it only after the timed sitting.
Same source format as the course (`course-structure.md` §1), with `cheat` omitted and `cover: no`
(a title block on the first page, no cover page for two sections).

## 2. Front page (instructions)

| Item | Content |
|---|---|
| Title | subject, "Mock exam", the notions covered |
| Duration | the real exam's duration when known; otherwise about 1.5 times the sum of expected answer times |
| No exam ahead | an adult or a work subject with no exam: call it a "self-check" in the title, keep the timed sitting and the marking, and say the score is for the learner only |
| Total and marking | total points; points per question shown next to it |
| Allowed material | as in the real exam (calculator, formula sheet, nothing) |
| Conditions | one sitting, timed, alone, course and cards closed, phone away |
| Before starting | the 5-minute starting routine (Waitzkin, *The Art of Learning*, ch. 17) |
| If stuck | read the statement again, move to the next question, come back (Waitzkin ch. 5) |

## 3. Questions

- Cover every notion of the course, weighted by its importance in the programme.
- **No question copied word for word from the course**: same skills, new wording, new
  numbers, new context. Check: compare each statement with the quiz and practice statements.
- Mix types (interleaving): computation, explanation in one sentence, "true or false, why?",
  find the error, transfer to a new situation (Feynman's "look at the water").
- Order: easy start (confidence), then increasing difficulty, one harder transfer question at
  the end.
- Follow the format of the real exam when one exists (multiple choice with four options and
  scenario questions for a certification; open questions at school). Professional exams:
  format from the certifying body's official outline, never from memory.
- Each question (each sub-question when there are several) has room to answer (`<!-- zone: N -->`), no ratings marker (exam
  conditions); the rating happens during correction.
- Interests: at most one question in three uses them; the rest neutral, as in a real exam.

## 3 bis. Layout of one question (mandatory)

A question is never one paragraph. Learners reported that title, case, sub-questions and
points in one block were hard to follow. Every question, and every quiz or exercise with
several parts in the course, has this shape:

1. **A short title with the points**, as a `###` heading: `### Question 9 - The word "lodging" (8 points)`.
2. **The case in its own box**, `> [!example] The case` (FR: `Le cas`): short sentences (20 words
   at most), one idea per sentence; several data go in a list inside the box.
3. **One instruction line** if useful, outside the box.
4. **Sub-questions as a list, one per line**, each with its action verb in bold and its
   points, **followed at once by its own answer zone**: `- **(a) Classify** two of the five activities ... (3 points)`
   then `<!-- zone: N -->`.
5. Never two instructions in one sentence; never one zone shared by several sub-questions.
   A question without sub-questions has one instruction line and one zone.

Before (one block, one shared zone):

```
**Question 9** (8 points). Case B, your bike trips. Imagine you build a tool ... (a) Classify two of the five activities ... (3 points) (b) What do you do with the word ... (2 points) (c) Write three questions ... (3 points)
<!-- zone: 9 -->
```

After:

```
### Question 9 - The word "lodging" (8 points)

> [!example] The case
> You build a tool that prepares your bike trips.
> The word "lodging" has two meanings:
>
> - for the destination comparator: the number of beds in a region;
> - for the roadbook: tonight's bed, with address and arrival time.

- **(a) Classify** two of the five activities as core, generic or supporting, one sentence each (3 points)
<!-- zone: 4 -->
- **(b) Name** the DDD solution for the word "lodging" (2 points)
<!-- zone: 3 -->
- **(c) Write** three questions for the IT team (3 points)
<!-- zone: 4 -->
```

The answer key follows the same structure, sub-question by sub-question (`### Question 9`,
then `- **(a)** ...` with its points, common error, notion to reread). `render_pdf.py` draws
a `###` starting with Question, Exercise (FR: Exercice) or Quiz with a blue bar, and a list
whose items start with a bold `(a)` without bullets. Options of a multiple choice stay a
plain list (`- A. ...`) under the instruction, with one zone.

## 4. Answer key and marking scheme

- For each question, same layout as §3 bis (one `###` per question, one line per sub-question): the full step-by-step solution, the points per step, the common errors
  and how many points they lose, and the notion to reread (link to the course by its name,
  since the PDFs are separate).
- Marking adds up exactly to the stated total: `scripts/mock_check.py` checks it, with the sub-questions and the answer key.
- After correction: the learner rates each question with the four ratings, adds the errors
  to the error log (course section 4), and reopens the notions rated Again or Hard.
- Every answer is verified like the course (sympy checks or the sourced facts table).

## 5. To the learner, at the top of the answer key

A `tip` box addressed to the learner: open this key only after the timed sitting; for each
mistake, say why before reading the correction; count the method, not only the result.
