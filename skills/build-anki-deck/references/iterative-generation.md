# Iterative generation for long documents

**Reference loaded by the skill in Phase 3 when an iterative threshold is crossed (more than 150 estimated cards OR more than 5 chapters).**

Details the state structure, the batch-by-batch mechanics, resuming after an interruption, and the presentation patterns between batches.

## Why an iterative mode

When a book has 9 chapters x ~80 cards = 720 cards:
- The complete JSON (~3600 lines) saturates the conversation context.
- If the thread is lost at chapter 7, everything must be regenerated.
- The user cannot validate 720 cards at once.
- Consistency between chapters degrades without checkpoints.

**Solution**: generation in batches, state persisted on disk, user validation between batches. The final result remains **ONE** `.apkg` (the merge is internal).

## Trigger thresholds

The iterative mode starts as soon as **one** of these criteria is crossed (announced to the user in Phase 2):

| Criterion | Threshold | Reason |
|---|---|---|
| Total estimated volume | > 150 cards | Beyond it the JSON no longer fits in one answer without truncation |
| Number of chapters detected | > 5 | Beyond it consistency degrades without checkpoints |

Below both thresholds: single-turn mode (generation in one answer).

## Persisted state structure

In a work folder inside the user's working directory, `anki_build_state/<session_id>/` (session_id = slug of the deck name). Do not use a system temp folder: it may be purged between sessions.

```
anki_build_state/leadership_grant/
├── state.json              # Meta: Phase 0 params, chapters done/remaining
├── chapter_1.json          # Cards of chapter 1 (batch 1)
├── chapter_2.json          # Cards of chapter 2 (batch 2)
├── ...
└── final.json              # Merge of all batches (written on the last turn)
```

**`state.json`** contains:

```json
{
  "session_id": "leadership_grant",
  "deck_name": "Leadership - Give and Take",
  "matiere_niveau": "Leadership",
  "source": "Grant - Give and Take",
  "started_at": "2027-05-17T14:23:00",
  "phase_0": {
    "q1_profile": "adult_professional",
    "q2_goal": "practical_application",
    "q3_level": "intermediate",
    "q5_multilingual_case": "C",
    "exam_date": null
  },
  "estimation": {
    "total_cards_estimated": 350,
    "categories": {"concepts": 11, "models": 9, "...": "..."}
  },
  "batches": [
    {"n": 1, "chapter": "Ch 1 - Good Returns", "cards_n": 32, "status": "done"},
    {"n": 2, "chapter": "Ch 2 - The Peacock", "cards_n": 0,  "status": "pending"}
  ],
  "current_batch": 2
}
```

Writing `state.json` after every batch allows **resuming after an interruption**: if the session is lost, a new exchange can read `state.json` and continue at the next batch.

## Batch size

| Case | Batch |
|---|---|
| Standard chapter (~30-80 estimated cards) | **1 chapter = 1 batch** |
| Short chapter (< 30 cards) | May merge with the next one if the total is < 50 cards |
| Long chapter (> 80 estimated cards) | Split by section (1 batch = half a chapter) |
| Appendix / recap / "actions" chapter | Always alone (the tone is often different) |

**Strict ceiling: 80 cards generated at once.** Beyond it, splitting by section is mandatory.

## Detailed workflow

### Step 1 - Announce the execution plan (end of Phase 2)

After the calibration is validated, before generating:

> "The document has 9 chapters + 1 appendix for ~350 estimated cards at intermediate level. I will proceed in 10 batches:
> - Batch 1: Ch 1 (~32 cards)
> - Batch 2: Ch 2 (~35 cards)
> - ...
> - Batch 10: Actions for Impact (~17 cards)
>
> A quick check at the end of each batch (one second of your time). Shall we go?"

### Step 2 - Generate one batch

For each batch:

1. Read the target chapter from the source.
2. Apply the estimation coefficients (Phase 1 result).
3. Generate the JSON of the batch's cards.
4. **Write to disk**: `anki_build_state/<session_id>/chapter_<N>.json`.
5. **Update `state.json`**: mark the batch `done`, increment `current_batch`.
6. Present a **short summary** to the user (not the raw JSON):

```
Batch 1/10 - Ch 1 "Good Returns": 32 cards generated
  Bloom: Remember 18 (56%) / Understand 9 (28%) / Apply 5 (16%)
  Types: Basic 22 / Cloze 4 / VocabL2 6
  Topics: Reciprocity (24), Leadership-Style (5), Communication (3)
  Sample:
    - "According to Grant, what is a *giver*?"
    - "*otherish* -> strategically altruistic"

Continue with Ch 2? [yes / adjust / pause]
```

### Step 3 - User validation

Three possible answers:

| Answer | Effect |
|---|---|
| "yes" / "continue" / implicit silence | Move on to the next batch |
| "adjust: ..." | Changes before the next batch (Bloom mix, topic focus...). The skill applies them to the remaining batches. |
| "pause" / "stop" | State saved, clean exit. Resume later by reading `state.json`. |

### Step 4 - Final merge (last batch done)

When `current_batch == number of batches` and the last batch is `done`:

1. Merge all `chapter_<N>.json` into a single `final.json`.
2. Run the normal build with `final.json` as input.
3. Produce APKG + PDF + ZIP as in single-turn mode.
4. **Optional**: delete `anki_build_state/<session_id>/` after a successful delivery.

## Resuming

If a session is interrupted (disconnection, closed window, truncated message), resuming is possible:

1. The user comes back and says: "resume my Give and Take deck".
2. The skill looks in `anki_build_state/` for a matching session_id.
3. If found, it reads `state.json`: "You were at batch 4/10. Shall I resume with batch 5?"
4. It reloads the cards already generated from the existing `chapter_<N>.json`.
5. It continues from the current batch.

**Limit**: if the state folder is gone, tell the user and offer to start over.

## Anti-patterns

- Generating 2 batches in one answer without validating between them (defeats the checkpoint).
- Showing the full JSON to the user between batches (wastes context and invites scrolling instead of validating).
- Skipping `state.json` (loses the chance of a clean resume).
- Asking to re-validate Phase 0/2 between batches (done at the start; do not go back unless the user asks).
- Forcing iterative mode below the threshold (for 50 cards, single-turn is better).

## Benefits

- **Context preserved**: each batch generates ~30-80 cards, the JSON fits comfortably.
- **Narrative consistency**: the user keeps the thread chapter by chapter.
- **Resumable**: an interruption is not fatal.
- **Quick validation**: 2 seconds of feedback per chapter, but early correction if things drift.
- **Same result** as single-turn mode: **ONE** final `.apkg`, transparent merge.
