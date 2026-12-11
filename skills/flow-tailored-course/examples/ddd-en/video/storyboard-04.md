# Storyboard 04 - Map the terrain before you change it

Total: 107.6 s. Language: en.

> Narration is long (107.6 s): split this notion or trim the course text.

## Scene 1 - hook (12.8 s)

- **On screen (label only):** Analogy: base game and expansions
- **Animation:** Fade in the title label, hold on a calm background while the analogy is told.

**Narration:**

> An expansion box needs its base game.
> When the base game publishes new rules, the expansion must follow.
> The base game never cares about the expansion.
> That one-way link is what DDD calls upstream and downstream.

## Scene 2 - figure (30.5 s)

- **On screen (label only):** Figure
- **Figures:** `figures/contextmap.svg`
- **Animation:** Build the figure progressively, parts appearing in the order they are told.

**Narration:**

> One bounded context is not enough:
> other teams, other systems and old software surround it.
> A context map names every bounded context in play, then shows how they touch.
> It shows who depends on whom, where translation happens, and what is isolated.
> From concrete to abstract:
> base game to expansion is upstream to downstream.
> In the Reference, the upstream group's actions affect the downstream group's success, not the reverse (p.
> 28).
> Your turn to explain:
> why does step 4 draw a boundary around the mess instead of modelling it?

## Scene 3 - example (31.5 s)

- **On screen (label only):** Worked example
- **Animation:** Reveal each formula one after the other, at the moment it is spoken.

**Narration:**

> Map the fictional rebuild, before any redesign.
> List the models in play:
> Sales, Planning, Warehouse, Billing, the legacy transport system, Payroll.
> Name each one; the names join the shared language.
> Draw who depends on whom:
> Sales is upstream of Planning; Planning is upstream of Warehouse.
> The legacy system mixes its models:
> draw a boundary around it and call it a big ball of mud.
> Planning needs the legacy data.
> Put an anticorruption layer between them:
> it translates the old terms into Planning's model.
> Payroll has no real link:
> mark it separate ways.

## Scene 4 - why (12.5 s)

- **On screen (label only):** Why
- **Animation:** Keep the last formula on screen, highlight the part that is explained.

**Narration:**

> Without a map, people on other teams blur the edges without knowing it.
> Constraints between teams then hit the design by surprise.
> A map of what exists today makes the strategy realistic.
> Change comes after.

## Scene 5 - pitfall (13.5 s)

- **On screen (label only):** Warning
- **Animation:** Show the wrong formula, then mark it crossed out or in red.

**Narration:**

> The Reference names more relationship patterns (partnership, shared kernel, customer/supplier, conformist, open-host service, published language, pp.
> 30-36).
> This course teaches only those you need at the kickoff.
> Do not guess the others from their names:
> read them first.

## Scene 6 - recap (6.8 s)

- **On screen (label only):** Remember
- **Animation:** Show the key formula or figure alone, large, for the closing sentence.

**Narration:**

> Name every context, draw upstream to downstream, isolate the mess, translate at the border.
> Map first, transform later.
