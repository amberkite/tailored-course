# Independent review (step 9)

No reviewer subagent was available for this example. The same agent reread the outputs in
a separate pass, as a reviewer, with `references/review-checklist.md` only: the PDFs (a
contact sheet of the 38 course pages and four pages at full size), `course.md`, the mock
exam and its key, `cards.json`, `practice.json`, `sim-subdomains.json`, the source (the
Reference, 2015) and `learner.md`. This is weaker than a truly independent reviewer: say
so if the example is reused as a benchmark.

Findings, most severe first. Status: F = fixed, S = set aside (with reason).

| # | Where | Defect | Fix | Status |
|---|---|---|---|---|
| 1 | Course, section 2, the faded examples of notions 1 to 4 | The blanks have no answer anywhere: section 5 covers the quiz and the exercises only | Add "Faded examples in the notions" to section 5 | F |
| 2 | Notion 2, faded example with two steps missing | Step 3 "Code: ____" gives no old name to rename | Give the old name `validatePapers()` | F |
| 3 | Section 0, companion box | The learner's name and deadline appear outside the `for` line (checklist 7) | Write "the learner" | F |
| 4 | Practice HTML, Explore HTML | No CC BY attribution, although they quote and reformulate the Reference | Attribution in their titles | F |
| 5 | Section 2 (exported to NotebookLM and video) | The licence is stated only in section 0, which the exports skip | One attribution line at the top of section 2 | F |
| 6 | Section 7, page 1 | Heading alone on its page: the whole table moves to the next page | Split the thesaurus in two tables with headings | F |
| 7 | Section 1, after Q6 | Forced page break leaves a near-empty page | Remove the page break | F |
| 8 | Explore mission | The model's simplification is stated only in the "expected" text, shown at the end (checklist 2) | State it in the "predict" text | F |
| 9 | Notion 2, analogy | "The pass" is kitchen jargon, not defined (checklist 4) | Define it in the box | F |
| 10 | Words to know (section 2) | "Pattern" is used from notion 1 on, never defined | Add it to the box and the thesaurus | F |
| 11 | Thesaurus, upstream/downstream | Synonyms "supplier, consumer" clash with the Reference's separate customer/supplier pattern | Replace with "-" and a false friend | F |
| 12 | Mock key, Q3 | "Bonus idea" for a counted point: the marking reads as optional | Rename it step 4 | F |
| 13 | Mock key, Q7 | One sentence of 26 words (ASD-STE100: 25 for a description) | Split | F |
| 14 | Course, "p. 3-4" and similar | Page range written "p." | "pp." | F |
| 15 | Video storyboards | Narration about 110 to 120 s per notion; the script advises trimming | Kept: the storyboard is a draft cut from the course text; trimming it would cut the worked example. The user may pass `--notion N` and trim the scenes in a video tool | S |
| 16 | Section 2, last page; section 3, last page | Short last pages (Feynman box and takeaway; exercise 7c) | Kept: section ends always start a new page; no heading is left alone | S |
| 17 | Thesaurus "See" column | "Prerequisite 1" wraps between its two words | Kept: the break falls between words, not inside one | S |

What conforms: sections 0 to 9 in order with their function lines; Anki presented before
any other mention; four ratings with criteria and "a lucky answer is Again"; each notion has
an analogy, a figure with a declared role, a worked example, a self-explanation prompt, a
faded example, a "why", a pitfall with a counter-example, a Feynman test and a takeaway;
two prerequisites, each with a mini-test question, a catch-up page and three `prereq`
cards; a "find the error" exercise, an early exercise with a right to fail, mixed items,
three of seven exercises carried by an interest; every exercise answered step by step; the
mock exam uses new contexts, adds up to 40 and has a separate key; the four quotes from
the Reference match the PDF word for word (`facts_A.md`, `facts_B.md`); "supporting" is
flagged as a later label; `course_id` holds no name; the NotebookLM and video exports
contain no learner name; no em dash or en dash.
