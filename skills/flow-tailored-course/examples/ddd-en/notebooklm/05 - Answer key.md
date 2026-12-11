# Answer key

*Purpose of this section : Correct yourself: every step, never the bare answer*

## Prerequisite mini-test
**P1.**
1. The domain is the subject area the software serves: "a sphere of knowledge, influence, or activity" (Definitions, p. vi). Here: moving pallet freight.
2. A model is a system of abstractions. It describes selected aspects of the domain, to solve its problems (p. vi).
3. Key: the domain exists without software; the model is a chosen simplification of it.

**P2.**
1. The same words, "a split", name two things: a timed part of a race, and a gymnastic position.
2. The setting decides which one: a race or a gym.
3. The Reference defines context as the setting that decides a word's meaning (p. vi).

## Quiz
**Q1.**
1. Find the edge: filling half-empty trucks with small orders.
2. The capability that carries it: load consolidation planning.
3. Payroll and user login exist in every company: they are not the edge.
4. Answer: load consolidation planning is core, because it carries the company's edge.

**Q2.**
1. Invoicing is generic: needed, but it does not make the company win.
2. The Reference advises to give it lower priority than the core (p. 41).
3. It advises not to assign core developers to it: they learn little domain knowledge there.
4. It suggests off-the-shelf solutions or published models first.

**Q3.**
1. Risk: two words for one thing. Each conversation needs a translation, and meaning gets lost.
2. A ubiquitous language asks for the same words in speech, diagrams and code (pp. 3-4).
3. So: rename `MergeJob` to a name built on "consolidate" and "load", for example `load.consolidate(pallet)`.
4. Reason: a change in the language is a change to the model.

**Q4.**
1. No. The two meanings serve two different jobs.
2. Draw two bounded contexts, Sales and Warehouse.
3. Inside each, keep one strict meaning of "shipment".
4. Where they meet, translate on purpose.

**Q5.**
1. A context map names every bounded context in play.
2. It shows the points of contact between them: who depends on whom, where translation happens, what is shared or isolated (p. 29).

**Q6.**
1. The old system is a big ball of mud, and its team will not change it.
2. Your context is downstream.
3. Pattern: the anticorruption layer. It talks to the old system through its existing interface, and translates into your model (p. 34).

## Faded examples in the notions
**Notion 1, bike-repair chain.** One step missing: 2. Core: parts prediction (it carries the 30-minute promise). Two steps missing: 1. The edge: repair in 30 minutes, thanks to parts prediction. 3. Generic: payroll, accounting, the web shop's payment.

**Notion 2, dock and driver documents.** One step missing: 3. `SlotReservation` becomes `DockAppointment`. Two steps missing: 1. Glossary: *driver document*. 3. `validatePapers()` becomes `checkDriverDocuments()` (any name built on "driver document").

**Notion 3, Billing and "customer".** One step missing: 2. Draw a third bounded context, Billing. Two steps missing: 1. Ask "in which context?": Sales means the ordering company, Warehouse means the person who signs. 2. Keep both meanings, one strict meaning in each context.

**Notion 4, Customer Portal.** One step missing: 2. Planning is upstream; the portal is downstream. Two steps missing: 1. Direction: Billing is upstream, the portal is downstream. 2. Draw the arrow from Billing to Customer Portal.

## Exercises
**Exercise 1.**
1. Edge in the statement: consolidation and the delivery-day promise.
2. Core: load consolidation planning; delivery-day promise.
3. Generic: user login; payroll.
4. Supporting: dock slot booking; driver document checks.

**Exercise 2.** One acceptable answer; yours may differ in words.
1. Vision statement: "Our app writes each runner a weekly plan. The plan adapts to yesterday's run and sleep. Runners join us because the plan fits them."
2. Find the edge: the adaptive weekly plan.
3. Core: adaptive training planning.
4. Generic: payments; emails (a route map may also be bought).
5. Check: the core is what members join for, not what is hardest to code.

**Exercise 3.**
- 3a. Step 3: `ProductList` becomes `Menu`.
- 3b. Step 1: club term "dietary note". Step 3: `Flag` becomes `DietaryNote`.
- 3c. 1. Club term: "guest list". 2. Glossary: *guest list*, *guest*. 3. Diagram: `UserGroup` becomes `GuestList`. 4. Code: `getUsers()` becomes `getGuests()`.

**Exercise 4.**
1. Two contexts: game A and game B.
2. Game A: a card is a resource you spend. Game B: a card is an event drawn each round.
3. One `Card` class must hold both meanings. Rules mix, and a change for one game breaks the other.
4. Instead: two bounded contexts, each with its own `Card`. Translate only if a score must cross from one to the other.

**Exercise 5.**
1. Contexts: Menu Planning (the cook), School Office head count, Payment.
2. Arrow: Head Count is upstream; Menu Planning is downstream (it reads and cannot change the format).
3. Payment has no real link to menu planning: separate ways.
4. Optional: if the head count format is messy, Menu Planning may add an anticorruption layer.

**Exercise 6.**
1. Wrong step: step 3.
2. Why: complexity does not make a part core. The vision statement does, and invoicing is not in it.
3. The Reference advises against assigning core developers to generic subdomains (p. 41).
4. Fix: "Invoicing is complex but generic. We look at an off-the-shelf product, and our best developers stay on consolidation."

**Exercise 7.**
- 7a. 1. One thing, three words, inside one context: a sign of a broken language. 2. Agree on one term with the domain expert, for example "drop". 3. Use it in speech, in the glossary, in diagrams, on the driver screen and in the code (`Drop`).
- 7b. False. Each context may use the same word with its own meaning. The rule is one meaning **inside** a context, and translation where contexts meet.
- 7c. Anticorruption layer. The Warehouse context builds a layer that talks to the locker network as it is, and translates its status into Warehouse terms.
