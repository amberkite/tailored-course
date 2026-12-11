# Storyboard 03 - A word holds one meaning inside a boundary

Total: 120.4 s. Language: en.

> Narration is long (120.4 s): split this notion or trim the course text.

## Scene 1 - hook (16.8 s)

- **On screen (label only):** Analogy: the game shelf
- **Animation:** Fade in the title label, hold on a calm background while the analogy is told.

**Narration:**

> Two game boxes sit on your shelf.
> In one, a "turn" is one player's move.
> In the other, a "turn" is a full round of all players.
> Each box has its own rulebook.
> Inside one box, the word is strict.
> Nobody plays with two rulebooks open at once.

## Scene 2 - figure (38.5 s)

- **On screen (label only):** Figure
- **Figures:** `figures/contexts.svg`
- **Animation:** Build the figure progressively, parts appearing in the order they are told.

**Narration:**

> Large projects always hold several models.
> Teams serve different users, with different jobs.
> Mixing their models in one code base makes the software buggy, and the talk confused.
> A bounded context is an explicit boundary, often a subsystem or one team's work.
> Inside it, one model applies, with one language.
> From concrete to abstract:
> a game box is a context; its rulebook is the model; its words are the ubiquitous language of that context.
> The Reference asks you to set the boundary on purpose:
> by team, by part of the application, by code base and database.
> Your turn to explain:
> why does step 3 keep two meanings instead of choosing the better one?

## Scene 3 - example (26.8 s)

- **On screen (label only):** Worked example
- **Animation:** Reveal each formula one after the other, at the moment it is spoken.

**Narration:**

> At the workshop, two teams argue about "shipment".
> Ask:
> "In which context?" Sales means an order with a customer, a price and a promised day.
> The warehouse means the pallets that pass a dock, with weight and label.
> Two meanings, two jobs:
> draw two bounded contexts, Sales and Warehouse.
> Inside each, keep one meaning, strictly.
> Name the contexts in the shared language.
> Where the two meet, translate on purpose:
> "one Sales shipment becomes one or more Warehouse shipments".

## Scene 4 - why (16.1 s)

- **On screen (label only):** Why
- **Animation:** Keep the last formula on screen, highlight the part that is explained.

**Narration:**

> A single model for a whole company must serve every job, so it serves none well.
> A boundary lets each model stay simple and strict.
> Inside, the team merges its work often and tests it.
> The Reference calls this continuous integration of the model (p.
> 5).

## Scene 5 - pitfall (15.1 s)

- **On screen (label only):** Pitfall
- **Animation:** Show the wrong formula, then mark it crossed out or in red.

**Narration:**

> "A bounded context is a department." Wrong:
> it is the boundary of one model.
> Counter-example:
> Sales and Billing are two departments.
> If they share one model of the customer order, one bounded context may cover both.
> And one department may need two models.

## Scene 6 - recap (7.1 s)

- **On screen (label only):** Remember
- **Animation:** Show the key formula or figure alone, large, for the closing sentence.

**Narration:**

> One model, one language, inside one explicit boundary.
> When a word seems to change meaning, ask "in which context?".
