# Storyboard 02 - One language, from the meeting to the code

Total: 114.2 s. Language: en.

> Narration is long (114.2 s): split this notion or trim the course text.

## Scene 1 - hook (20.5 s)

- **On screen (label only):** Analogy: the pass of a kitchen
- **Animation:** Fade in the title label, hold on a calm background while the analogy is told.

**Narration:**

> You cook for twelve friends with two helpers.
> The pass is the counter where finished plates leave the kitchen.
> At the pass, you agree on short calls:
> "plated" means on the plate and ready to go; "86 the salmon" means no salmon left.
> The same words are on the paper tickets.
> Nobody translates, so nobody serves the wrong dish.

## Scene 2 - figure (33.5 s)

- **On screen (label only):** Figure
- **Figures:** `figures/language.svg`
- **Animation:** Build the figure progressively, parts appearing in the order they are told.

**Narration:**

> Domain experts speak their jargon.
> Developers speak the language of design.
> The code then uses a third set of words.
> Each translation loses some meaning.
> A ubiquitous language is one language, built on the model, used by the whole team.
> It is used in speech, in writing, in diagrams and in the code.
> From concrete to abstract:
> "plated" in the kitchen is one shared word, said and written.
> In software, the words of the model become the names of classes and methods.
> Your turn to explain:
> why does step 4 rename the code, and not only the glossary?

## Scene 3 - example (21.5 s)

- **On screen (label only):** Worked example
- **Animation:** Reveal each formula one after the other, at the moment it is spoken.

**Narration:**

> The workshop sentence:
> "We merge the small orders into a truck run." Ask the domain expert for the exact term:
> "We say we consolidate pallets into a load." Write the terms in the team's glossary:
> pallet, load, consolidate.
> Check the diagram:
> the boxes are renamed `Load` and `Pallet`.
> Check the code:
> `MergeJob.combineRecs()` becomes `load.consolidate(pallet)`.
> From now on, say "consolidate" in meetings, too.

## Scene 4 - why (12.1 s)

- **On screen (label only):** Why
- **Animation:** Keep the last formula on screen, highlight the part that is explained.

**Narration:**

> When everyone uses the same words, a vague term shows at once.
> The domain expert objects to an awkward word.
> The developer spots an ambiguity.
> Both are fixed in conversation, then in the code.

## Scene 5 - pitfall (16.8 s)

- **On screen (label only):** Pitfall
- **Animation:** Show the wrong formula, then mark it crossed out or in red.

**Narration:**

> "We wrote a glossary document, so we have a ubiquitous language." Wrong:
> a language is what people say and what the code says.
> Counter-example:
> the glossary says "load", but the meetings say "truck run" and the code says `MergeJob`.
> Three words, one thing:
> the translation is still there.

## Scene 6 - recap (9.8 s)

- **On screen (label only):** Remember
- **Animation:** Show the key formula or figure alone, large, for the closing sentence.

**Narration:**

> One language, built on the model, in speech, diagrams and code.
> A new word in the meeting is a change to the model, and to the code.
