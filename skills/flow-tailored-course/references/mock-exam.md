# Mock exam - format and rules

Read at step 7. Purpose: rehearse exam conditions (retrieval under time, without the course),
then correct with a separate answer key.

## 1. Two source files, two PDFs

- `Components/mock-exam.md` -> `<YYMMDD>_<Subject>_MockExam.pdf` (the statement only).
- `Components/mock-exam-answers.md` -> `<YYMMDD>_<Subject>_MockExam_Answers.pdf` (key and
  marking). Separate so the learner does not see it first; the companion keeps it.
Same source format as the course (`course-structure.md` §1), with `cheat` omitted.

## 2. Front page (instructions)

| Item | Content |
|---|---|
| Title | subject, "Mock exam", the notions covered |
| Duration | the real exam's duration when known; otherwise about 1.5 times the sum of expected answer times |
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
- Each question has room to answer (`<!-- zone: N -->`), no ratings marker (exam
  conditions); the rating happens during correction.
- Interests: at most one question in three uses them; the rest neutral, as in a real exam.

## 4. Answer key and marking scheme

- For each question: the full step-by-step solution, the points per step, the common errors
  and how many points they lose, and the notion to reread (link to the course by its name,
  since the PDFs are separate).
- Marking adds up exactly to the stated total (check it).
- After correction: the learner rates each question with the four ratings, adds the errors
  to the error log (course section 4), and reopens the notions rated Again or Hard.
- Every answer is verified like the course (sympy checks or the sourced facts table).

## 5. Companion box

A `companion` box at the top of the answer key: keep this key until the end of the timed
sitting; correct together; ask "how do you know?" before giving a point; praise method and
effort, not talent.
