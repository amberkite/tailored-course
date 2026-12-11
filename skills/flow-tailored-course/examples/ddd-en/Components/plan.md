# Plan - notions and prerequisites (steps 1 and 1b)

Source of every reference below: Eric Evans, *Domain-Driven Design Reference: Definitions
and Pattern Summaries*, Domain Language, Inc., 2015, CC BY 4.0 (see `sources.md`). Page
numbers are the printed numbers of the Reference (roman numerals for the front matter).

## Step 1 - notions, in teaching order (validated in block B4)

| # | Notion | Reference section | Page |
|---|---|---|---|
| 1 | Core, supporting and generic subdomains: not every part deserves the same effort | V "Distillation for Strategic Design": Core Domain, Generic Subdomains, Domain Vision Statement | 39-42 |
| 2 | The ubiquitous language: one language in speech, diagrams and code | I "Putting the Model to Work": Ubiquitous Language; "Definitions" | vi, 3-4 |
| 3 | The bounded context: a model, and its words, hold inside an explicit boundary | I: Bounded Context, Continuous Integration; "Definitions" | vi, 2, 5 |
| 4 | The context map: name every context and draw the relations between them | IV "Context Mapping for Strategic Design": Context Map, upstream-downstream, Anticorruption Layer, Separate Ways, Big Ball of Mud | 28-29, 34, 37, 38 |

Four notions: Waitzkin's "smaller circles", depth over breadth. Tactical patterns
(entities, aggregates, repositories) are out of scope: the learner talks with developers
and does not write the code.

### A sourcing decision to flag
The Reference names **core domain** and **generic subdomains** as patterns (p. 40, 41). It
does **not** define "supporting subdomain" as a pattern: it speaks of "the mass of
supporting model and code" (p. 40) and of specialties that "play a supporting role"
(p. 41). The three-way label "core / supporting / generic" is common in later DDD books;
none of them is used as a source here. The course says this in notion 1 and in the
thesaurus.

## Step 1b - prerequisites (validated in block B5)

| # | Prerequisite | Needed by | Source |
|---|---|---|---|
| P1 | Domain and model: what the software is about, and the simplified picture of it | notions 1 to 4 | "Definitions", p. vi (domain, model) |
| P2 | Context decides meaning: the same word changes meaning with its setting | notions 2 and 3 | "Definitions", p. vi (context) |

Each gets a mini-test question (section 1), a catch-up page (Annex A) and 3 cards tagged
`prereq`.

## Writers (step 4)

This example was written by one agent in sequence, with the same split as two parallel
writers: writer A (sections 1, 2, 4, 7, Annex A; facts in `facts_A.md`) then writer B
(sections 3, 5, 8, Annex B; facts in `facts_B.md`). Sections 0 and 6 come from the
skeleton and `references/anki-guide.md`. The independent review was done afterwards,
with `references/review-checklist.md` only (`review.md`).
