# Audiences - child, teenager, adult

Read at steps 2 to 4. The choices below are design decisions to be tested in use; where
research exists, it is cited.

## 1. Overview

| | Child (8-11) | Teenager (12-18) | Adult (professional training) |
|---|---|---|---|
| Sentences | 12 words at most; one new word at a time | short; course vocabulary defined before use | ASD-STE100: 20 words at most for an instruction, 25 for a description |
| Address | informal ("tu") | informal ("tu") | formal ("vous") by default, informal on request |
| Examples | daily life, games, animals | the learner's interests, carrying the computation | situations from their job, real cases |
| Images | one per idea, large | at least one per notion | process diagrams, decision tables |
| Thesaurus | simple words, drawings | key words, synonyms, false friends | framework terms; false friends between jargon and everyday language, and between French and English |
| Companion | the parent holds the frame | the parent holds the frame | the manager or mentor sets the goal and asks for explanations |
| New Anki cards per day | 3, or a paper Leitner box | 5 | 10 |

**New cards per day are a design caution**: no study measures them for these ages
(`principles.md` §7). Adjust after two weeks: if the daily review takes more than 15 minutes,
lower new cards.

## 2. Language

- **Children and teenagers.** One idea per sentence. Concrete words. A technical word is
  defined at first use, in the "words to know" box, and in the thesaurus. No double negation.
  Example before the general rule. Never talk down to a teenager.
- **Adults: ASD-STE100 Simplified Technical English** (ASD, Aerospace and Defence Industries
  Association of Europe). Its writing rules limit procedural sentences to 20 words and
  descriptive sentences to 25 words, one instruction per sentence, active voice, verbs in the
  imperative for procedures. Current issue: Issue 9, January 2025, 53 writing rules (Wikipedia; the specification is a free
  download from asd-europe.org, not read here). The 20 and 25 word limits are confirmed by
  secondary sources only; rule numbers (5.1 and 6.3 in unofficial summaries) are
  **not confirmed**: verify on the specification before quoting a number. In French, apply the same limits by analogy (no official French version known).
- Every audience: the same thing always has the same name (the thesaurus fixes it).

## 3. Address and tone

- "Tu" or "vous" chosen in the intake; never mixed in one course.
- Feedback speaks of effort and method ("one step is missing: ..."), never of talent
  (`principles.md` §3, W1).
- Humour only if the intake said yes; never at the learner's expense.
- Gender agreement in French follows the intake (first name and stated form); if unknown,
  rephrase to avoid agreement rather than guess.

## 4. Examples and personalisation

- The interest carries the **structure** of the problem (a ratio from a recipe, a speed from
  a sport, a schedule from a project), not a decorative name (Walkington and Bernacki).
- About one exercise in three stays neutral.
- Invented figures announce themselves ("Imagine...") and stay plausible.
- No real person in an invented figure. A public figure may appear only in a sourced quote.
- Adults: use situations from their life or work (a phone call in the target language, a
  first-aid scene, a bounded context in a code base); keep any real company or colleague out.

## 5. Images

- Children: one picture per idea, large, labels inside.
- Teenagers: at least one explanatory figure per notion; the cheat sheet illustrated.
- Adults: process diagrams, decision tables, before/after comparisons; a figure for each
  rule that has steps or conditions.
- Every audience: no decoration in the path of reading (`presentation.md`).

## 6. Thesaurus

Columns: key word, meaning, synonyms, false friends, see (internal link). For adults, add
the English term when the framework is written in English (a cloud exam guide, DDD books),
and mark false friends between jargon and everyday use ("instance", "region", "aggregate",
"domain").

## 7. The companion

| Audience | Companion | Role in the course |
|---|---|---|
| Child, teenager | parent or tutor | holds the frame: fixed time, quiz done alone, one question a day ("Explain to me what you understood"); does not re-explain, does not correct in the learner's place; uses the step-by-step answer key if the learner is stuck (Hill and Tyson 2009) |
| Adult | manager or mentor | sets the goal and the deadline, asks the learner to explain a notion in a weekly 15-minute slot, gives a real case to apply it to |

The companion box (`> [!companion]`) appears in section 0 only, when intake F1 names someone; the rest of the course speaks to the learner.

## 8. Professional frameworks: source and copyright

| Framework | Source that rules | What may be quoted |
|---|---|---|
| Language certificate (e.g. CEFR B2) | the Council of Europe descriptors (CEFR, companion volume) and the handbook of the exam body | reformulate and cite; exam format from the body's official handbook (verify current version) |
| First-aid certificate, driving theory test | the official syllabus or code published by the issuing body | public texts can be quoted word for word, with their reference and date; training manuals are protected: reformulate |
| Cloud certification | the exam guide of the vendor and its official documentation | reformulate and cite by section; exam format from the official exam guide (verify current version) |
| Software design (e.g. domain-driven design) | the founding book (E. Evans, *Domain-Driven Design*, 2003) and later reference works | reformulate, cite chapter; short quotes only, attributed |

The self-assessment stays the same (four Anki ratings). Quiz and mock exam questions follow
the format of the target exam when one exists (multiple choice, scenario questions, timing).
