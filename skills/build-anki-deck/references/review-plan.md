# Review plan with a deadline

**Reference loaded by the skill when Q4 (exam date) is given in Phase 0.**

Detail of the dated plan computation, the enriched TSV content, and the use of Anki Filtered Decks for pre-exam cram.

## Plan computation

From the deadline `D` and the total number `N` of cards in the deck, the skill computes:

1. **Available time**: `(D - today)` in days.
2. **Introduction pace**: Anki introduces 20 new cards a day by default, so at least `ceil(N / 20)` days are needed to introduce every card.
3. **Cram period**: 7 days reserved before the exam for final consolidation (Custom Study + cram mode).
4. **Suggested start date**: `D - (introduction_days + 7)`, or `today` if the deadline is too close.

**Urgent cases**:
- If available time < introduction_days + 3 -> **alert**: "Exam too close, condensed plan. You will have to raise new cards/day to X in Anki."
- If available time < 7 days -> **pure cram mode**: no SRS, only intensive Custom Study cram. The skill recommends Custom Study without progressive introduction.

## Content of the plan TSV

The study-plan TSV gains extra columns when Q4 is given:

| Column | Content |
|---|---|
| `matiere_niveau` | Level 1 of the deck |
| `source` | Level 2 of the deck |
| `chapitre` | Level 3 of the deck |
| `section` | Level 4 of the deck |
| `deck_path` | Full deck path (the 4 levels joined by `::`) |
| `notes_count` | Number of notes in the section |
| `minutes_estim` | Estimated introduction time |
| `date_intro_debut` | Suggested date to start this section |
| `date_intro_fin` | Suggested date to finish introducing it |
| `bloc_cram` | "Oui" / "Non": whether the section falls in the pre-exam cram phase |

(The two-valued `bloc_cram` column keeps its historical French values.)

The PDF and the agent's answer also give the actions of the **pre-exam cram plan** for the last 7 days:

```
D-7 to D-3 : Custom Study -> Increase today's review limit (200 cards). Catch up on overdue cards.
D-3 to D-1 : Custom Study -> Cram mode on the whole Exam::<label> tag.
Exam day   : No Anki in the morning. Rest the brain.
```

## Filtered Deck for cram

The tag `Exam::<label>` is added to every card of the deck. It lets the learner create in Anki a **Filtered Deck** gathering all these cards for intensive review without touching the original SRS:

```
Anki -> Create Filtered Deck
Search : tag:Exam::Midterm-May-2027
Cards selected by : Random
Limit : 500
Reschedule : Off (preserves SRS intervals)
```

The learner does cram sessions in this filtered deck in the days before the exam, then deletes it afterwards - the card history stays intact.
