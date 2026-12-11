# Card volume estimation heuristic

**Reference loaded by the skill in Phase 1, before calibration (Phase 2).**

Details the 5 steps for computing the target number of cards, modulated by the Q3 level, the Q5 multilingual case and the detected content type.

## Overview

Before presenting the calibration, the skill produces a **figure for the final number of cards** according to the chosen Q3 level. The figure is announced to the user, who can then adjust the level or ask for a change before calibration.

Five steps: inventory, coefficients per level, Bloom factor, multilingual factor, negotiable presentation. Three alternative modes (time envelope, vocabulary-dominant, soft ceiling) handle special cases.

**Step 1 - Inventory of atomic units.** During Phase 1 the skill counts (an approximation is enough) the atomic units per category in the document:

| Category | Definition |
|---|---|
| **Defined concepts** | Key terms introduced with an explicit or implicit definition (e.g. "giver", "opportunity cost") |
| **Models / frameworks** | Structured schemes, processes, methods with steps or components (e.g. "the 4 Ps of marketing") |
| **Facts / statistics** | Figures, dates, percentages, notable study results |
| **Studies / anecdotes** | Concrete illustrative cases (stories of people, situations, running examples) |
| **Technical vocabulary** | Words and expressions of the domain's jargon (VocabL2 cards in the multilingual case, or a Basic glossary) |
| **Actions / recommendations** | Practical advice, operational to-dos (typical of professional books and teaching appendices) |

**Step 2 - Retention coefficients per Q3 level.**

| Category | Beginner | Intermediate | Advanced |
|---|---:|---:|---:|
| Defined concepts | 1.0 | 0.9 | 0.7 |
| Models / frameworks | 1.0 | 1.0 | 1.0 |
| Facts / statistics | 1.0 | 0.7 | 0.3 |
| Studies / anecdotes | 1.0 | 0.4 | 0.1 |
| Technical vocabulary | 1.0 | 0.7 | 0.3 |
| Actions / recommendations | 1.0 | 1.0 | 1.0 |

Reading: **models/frameworks** and **actions** are kept at 100% whatever the level (they are the pedagogical essence). **Illustrative studies** are the first to be cut for advanced learners (90% cut) because they are redundant for someone who already masters the subject.

**Step 3 - Multi-level Bloom factor.** A multi-level Bloom mix can generate 1 extra card for the same concept (e.g. a Remember card "what is X?" plus an Apply card "apply X to a case"). Multiplier: about **x1.15**.

**Step 4 - Multilingual factor** (Q5 cases A/B/C):
- Case A: L2 vocabulary in both directions (each vocabulary entry = 2 Anki cards). 100 entries -> +100 cards.
- Case B: no multiplier (cards entirely in the user's language).
- Case C: mini-vocabulary L2 added for the key terms (often 20-40 key terms -> +20-40 cards).

**Step 5 - Decomposed presentation and negotiation.**

The skill NEVER presents an opaque final figure ("about 250 cards"). It presents the **transparent breakdown by category** and lets the user move each slider:

```
Inventory detected in the document:
  Defined concepts      : 45    -> keeps 41 at intermediate level
  Models/frameworks     : 12    -> keeps 12 (always 100%)
  Facts/statistics      : 30    -> keeps 21
  Studies/anecdotes     : 50    -> keeps 20
  Technical vocabulary  : 40    -> keeps 28
  Practical actions     : 20    -> keeps 20 (always 100%)
                          ---
                          142 units x 1.15 (Bloom) = ~163 cards

You can: (a) accept, (b) adjust a category ("keep all anecdotes"),
         (c) change your Q3 level, (d) set an overall ceiling ("max X cards").
```

This dialogue comes **before Phase 2** (calibration). The user reaches calibration with a negotiated, informed target.

## "Time envelope" mode (alternative or complement to Q3)

If Q4 (exam date) is given, OR if the user states a time budget ("I have 30 min a day for 3 weeks"), the skill offers an **estimate by time envelope** rather than by Q3 level:

```
Available envelope : 21 days x 25 min/day = 525 min
Anki introduction capacity : ~20 new cards/day -> 420 cards at most introduced
Optimal volume to stay in the envelope : ~350 cards (margin for reviews)
```

The skill then adjusts the coefficients to reach this target, showing the breakdown (step 5). The user arbitrates between "level" (Q3) and "envelope" according to what speaks to their situation.

## "Vocabulary-dominant" mode

If more than 70% of the detected content is pure vocabulary (typical of language textbooks), the skill switches to a dedicated heuristic replacing the 6 generic categories:

| Element | Beginner | Intermediate | Advanced |
|---|---:|---:|---:|
| L2 vocabulary entries | 1.0 (all) | 1.0 (all) | 0.85 (drops very basic words already known) |
| Direction multiplier (case A) | x2 | x2 | x2 |
| Grammar rules | 1.0 | 1.0 | 0.9 |
| Discriminations (false friends, near-synonyms...) | 0.7 (before the basics are in place) | 1.0 | 1.0 |

For a Spanish textbook (~180 vocabulary entries + ~30 rules + ~10 discriminations), intermediate level in case A: 180x2 + 30 + 10 = 400 cards. The "untouchable base" rule applies strictly: no vocabulary entry of the source is cut for beginner or intermediate learners.

## Soft pedagogical ceiling

If the estimate exceeds **500 cards for a single `.apkg`**, the skill raises an alert (not a block):

```
Warning, high volume: ~580 cards. At 20 new cards a day that is ~29 days
of introduction. You can:
  - Continue as is (volume preserved, pace adjustable in Anki)
  - Cap at ~400 cards (I proportionally cut anecdotes and statistics)
  - Split the content by chapter in Anki (sub-decks already provided)
```

The user decides. The ceiling is **never applied silently** - it is a pedagogical safety signal, not an imposed reduction.
