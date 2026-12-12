kicker: Tailored course · Public example
title: Strategic domain-driven design
subtitle: Subdomains, one shared language, bounded contexts and the map between them
for: <b>For Sam</b>, 41 (fictional learner), project manager in a logistics company starting a system rebuild with a development team. Likes board games, cooking for friends and running. Reported gap: "When the developers say 'bounded context', I nod and I am lost."
footer: Strategic DDD · tailored course · after E. Evans, DDD Reference (2015), CC BY 4.0
hero: figures/hero.svg
lang: en
cheat: 8
skin: clean
---
# How this course works
*Find your way: why this course is built like this, and with which tools*

## This course follows what science knows about learning
Each part of the course applies a research result. Here they are, one sentence each.

| You do this | Because | Where | Source |
|---|---|---|---|
| You test yourself instead of rereading. | Pulling an answer from memory makes it stronger. | sections 1, 4, 6 | Roediger and Karpicke, 2006 |
| You review several times, with longer and longer gaps. | You forget more slowly. | section 6, Annex B | Cepeda et al., 2006 |
| You first read a worked example. Then the help fades. | You learn faster than by searching alone. | sections 2, 3 | Sweller; Renkl |
| You look at a picture next to its explanation. | Words and pictures together help understanding. | section 2 | Mayer, 2021 |
| You explain in simple words. | You find what you do not understand yet. | section 2 | inspired by Richard Feynman |
| You write down your errors and their cause. | An analysed error becomes a lesson. | section 4 | Josh Waitzkin, 2007 (personal account, not a study) |
| The problems talk about what you like. | You stay motivated, and you remember better. | sections 2, 3 | Walkington, 2013 |

> [!feynman] The golden rule: do not fool yourself
> "The first principle is that you must not fool yourself", and further: "you are the easiest person to fool". Richard Feynman, *Cargo Cult Science* address, 1974. In a meeting with developers, nodding is the easiest way to fool yourself. This course teaches you to find what you do not know yet.

## The source of this course
All the domain-driven design (DDD) content comes from one free text: Eric Evans, *Domain-Driven Design Reference: Definitions and Pattern Summaries* (Domain Language, Inc., 2015). Each notion gives the section and the page. Short quotes are word for word; the rest is reformulated and shortened.

> [!info] Licence and changes
> The Reference is licensed under Creative Commons Attribution 4.0 International (creativecommons.org/licenses/by/4.0). This course quotes it, reformulates it and adds fictional examples. The company, its systems and its people are invented. The author of the Reference has not reviewed this course.

## Your memory tool: Anki
Anki is a **flashcard** application. A card has a question on one side and the answer on the other. You rate yourself after each card. Anki then computes when the card must come back: soon if it was hard, later if it was easy. This course comes with its cards, ready to import. The full guide is in [section 6](#s6).

| Device | Free option |
|---|---|
| Computer (Windows, Mac, Linux) | Anki, free |
| Android | AnkiDroid, free |
| iPhone, iPad | AnkiWeb in the browser, free (the AnkiMobile app is paid) |
| No screen | a Leitner box: paper cards in 5 compartments (Sebastian Leitner, 1972) |

> [!tip] The four ratings, the same everywhere
> In Anki you rate yourself with four buttons: **Again**, **Hard**, **Good**, **Easy**. This course uses the same four ratings for your quizzes ([section 1](#s1)).

## The path in 5 steps
Your workshop with the developers is in 4 weeks. At 2 hours a week, this path fits.

| Step | You do | Time |
|---|---|---|
| 1 | The prerequisite mini-test, then the entry quiz ([section 1](#s1)), without looking at the course | 15 min |
| 2 | The notions the quiz points you to ([section 2](#s2)) | 30 min per notion |
| 3 | The exercises, from the most guided to the freest ([section 3](#s3)) | 60 min |
| 4 | The same quiz, to measure your progress ([section 4](#s4)) | 15 min |
| 5 | Every day, your Anki cards ([section 6](#s6)); paper reviews follow the [calendar](#annex-b-review-calendar) | 10 min a day |

> [!companion] For the mentor
> Set the goal: the learner leads the kickoff workshop with the developers. Book a weekly 15-minute slot. In it, ask the learner to explain one notion without notes, then give one real case from the project to apply it to. Do not re-explain at once: ask "how do you know?" first. The step-by-step answers are in [section 5](#s5).

# Entry self-assessment
*Locate yourself: what you already know, and how sure you are*

> [!tip] How to do it, in three steps
> 1. Answer the questions **without the course**.
> 2. Check each answer in the [answer key](#s5).
> 3. Give yourself one of the **four ratings**, honestly.

## The four ratings: how to judge yourself
| Rating | Choose it when... | Then |
|---|---|---|
| **Again** | your answer is wrong, or right by chance, or you could not start | reread the notion, then redo the question |
| **Hard** | your answer is right, but after a long effort, a hesitation, or a look at a hint | reread the notion's takeaway box |
| **Good** | your answer is right, after a normal moment of thought | nothing: carry on |
| **Easy** | your answer is right at once, and you could explain it to someone | nothing: you may skip this notion |

> [!danger] Pitfall
> A right answer "by luck" is **Again**, not Good. Over-rating yourself only fools you; in Anki, the card would come back too late.

## First, the prerequisites
These two questions are about the two words that every DDD notion uses. A rating of **Again** or **Hard**: read the catch-up page in [Annex A](#s9) and study the Anki cards tagged `prereq` before the notions.

**P1.** In one sentence each: what is the *domain* of a piece of software, and what is a *model* of that domain? <!-- rating -->
<!-- zone: 3 -->
Catch-up page: [Domain and model](#prerequisite-1-domain-and-model)

**P2.** A runner says "I did a split". A gymnast says the same words. Why can you not know the meaning from the words alone? <!-- rating -->
<!-- zone: 2 -->
Catch-up page: [Context decides meaning](#prerequisite-2-context-decides-meaning)

## The quiz
**Q1.** The fictional company of this course wins because it fills half-empty trucks with small orders from several customers. Which is its core domain: payroll, load consolidation planning, or user login? Give the reason in one sentence. <!-- rating -->
<!-- zone: 2 -->

**Q2.** The invoicing module is generic. Should the company's best domain developers build it? What does the Reference advise instead? <!-- rating -->
<!-- zone: 3 -->

**Q3.** In meetings, the operations team says "consolidate pallets into a load". In the code, the class is `MergeJob`. What is the risk, and what does a ubiquitous language ask for? <!-- rating -->
<!-- zone: 3 -->

**Q4.** Sales says "shipment" for an order with a price. The warehouse says "shipment" for pallets that pass a dock. Do you force one meaning on both teams? Why or why not? <!-- rating -->
<!-- zone: 3 -->

**Q5.** In one sentence: what does a context map show? <!-- rating -->
<!-- zone: 2 -->

**Q6.** Your new Planning context must read data from an old system whose models are mixed and whose team will not change it. Which pattern protects your model? <!-- rating -->
<!-- zone: 2 -->

## My gap map
Copy your rating. **Again** or **Hard**: follow the link.

| Question | My rating | Notion to reread |
|---|---|---|
| P1 | | [Prerequisite 1](#prerequisite-1-domain-and-model) |
| P2 | | [Prerequisite 2](#prerequisite-2-context-decides-meaning) |
| Q1 | | [Notion 1](#notion-1-not-every-part-deserves-the-same-effort) |
| Q2 | | [Notion 1](#notion-1-not-every-part-deserves-the-same-effort) |
| Q3 | | [Notion 2](#notion-2-one-language-from-the-meeting-to-the-code) |
| Q4 | | [Notion 3](#notion-3-a-word-holds-one-meaning-inside-a-boundary) |
| Q5 | | [Notion 4](#notion-4-map-the-terrain-before-you-change-it) |
| Q6 | | [Notion 4](#notion-4-map-the-terrain-before-you-change-it) |

# The notions
*Understand: each notion explained simply, shown in a picture, then tried*

> [!abstract] Words to know before you start
> **Domain**: the subject area the software serves; here, moving pallet freight. **Model**: a simplified picture of the domain, chosen to solve its problems. **Context**: the setting that decides what a word means. **Subdomain**: one part of the domain, for example invoicing. **Pattern**: a named solution to a problem that comes back; the Reference is a list of patterns. All the words are in the [thesaurus](#s7).

Source of this section: E. Evans, *DDD Reference* (2015), CC BY 4.0; quoted, reformulated and shortened, with fictional examples. The Reference sums up DDD in three points (section I, p. 1): focus on the core domain; explore models together, domain people and software people; speak a ubiquitous language inside an explicitly bounded context. The four notions follow these points.

## Notion 1 - Not every part deserves the same effort
> [!info] Analogy: your running season
> You write your own training plan: your paces, your rest days, your race. That plan is what makes you faster. You do not sew your own shoes or build your own watch. You buy them. They are necessary, but they are not your edge.

A large system holds many parts, all necessary. Only a few of them make the company win. DDD calls that part the **core domain**. Parts that everyone needs, such as invoicing, are **generic subdomains**. Put the effort, and the best people, on the core.

![Three columns: the core holds the company's edge; the generic column holds what any company has; the arrow shows where effort goes](figures/subdomains.svg)

From concrete to abstract: your training plan is your core; shoes and watch are generic. In a company, a short **domain vision statement** (about one page) says where the company wins. That statement decides the core.

> [!example] Worked example
> The (fictional) vision statement says: "We fill half-empty trucks by consolidating small pallet orders, and we promise a delivery day at booking."
> 1. Find the edge in the statement: consolidation, and the delivery-day promise.
> 2. Capabilities that carry the edge are core: load consolidation planning, delivery-day promise.
> 3. Capabilities that every company has are generic: invoicing, payroll, user login.
> 4. Generic means "buy or reuse first": the Reference suggests off-the-shelf solutions or published models.
> 5. What is left is needed and specific, but not the edge: dock slot booking. Many teams call it "supporting".

**Your turn to explain**: why does step 1 read the vision statement before looking at the list of capabilities? <!-- zone: 2 -->

> [!example] Same example, one step missing
> A fictional bike-repair chain says: "We repair any bike in 30 minutes because we predict the parts before the bike arrives."
> 1. The edge: repair in 30 minutes, thanks to parts prediction.
> 2. Core: ____.
> 3. Generic: payroll, accounting, the web shop's payment.
>
> Now two steps missing, same chain: 1. The edge: ____. 2. Core: parts prediction. 3. Generic: ____.

> [!question] Why does it work?
> Effort is scarce. The Reference notes that skilled developers drift toward technical puzzles. Then the real business asset gets neglected. Naming the core makes the priority visible, so people and budget follow it.

> [!quote] From the source
> "Boil the model down. Define a core domain and provide a means of easily distinguishing it from the mass of supporting model and code." Eric Evans, *DDD Reference*, "Core Domain", p. 40 (2015).

> [!danger] Pitfall
> "The hardest or the biggest module is the core." Wrong: the edge decides, not the size. Counter-example: invoicing in six countries is hard. Yet every competitor also bills. It does not make the company win, so it stays generic.

> [!feynman] The Feynman test: explain it to a new colleague
> Write in two sentences, without the word "core", why the company puts its best people on load consolidation and buys its invoicing.
> <!-- zone: 3 -->

> [!abstract] Key takeaway
> The vision statement names the edge; the edge is the core. Build the core with your best people. Buy or reuse the generic. "Supporting" is a common later label, not a pattern of the Reference.

## Notion 2 - One language, from the meeting to the code
> [!info] Analogy: the pass of a kitchen
> You cook for twelve friends with two helpers. The pass is the counter where finished plates leave the kitchen. At the pass, you agree on short calls: "plated" means on the plate and ready to go; "86 the salmon" means no salmon left. The same words are on the paper tickets. Nobody translates, so nobody serves the wrong dish.

Domain experts speak their jargon. Developers speak the language of design. The code then uses a third set of words. Each translation loses some meaning. A **ubiquitous language** is one language, built on the model, used by the whole team. It is used in speech, in writing, in diagrams and in the code.

![Left, three different words and two translations; right, the same words in speech, diagram and code](figures/language.svg)

From concrete to abstract: "plated" in the kitchen is one shared word, said and written. In software, the words of the model become the names of classes and methods.

> [!example] Worked example
> The workshop sentence: "We merge the small orders into a truck run."
> 1. Ask the domain expert for the exact term: "We say we consolidate pallets into a load."
> 2. Write the terms in the team's glossary: *pallet*, *load*, *consolidate*.
> 3. Check the diagram: the boxes are renamed `Load` and `Pallet`.
> 4. Check the code: `MergeJob.combineRecs()` becomes `load.consolidate(pallet)`.
> 5. From now on, say "consolidate" in meetings, too.

**Your turn to explain**: why does step 4 rename the code, and not only the glossary? <!-- zone: 2 -->

> [!example] Same example, one step missing
> The sentence: "We book a slot at the dock for the lorry."
> 1. Exact term from the warehouse lead: "dock appointment".
> 2. Glossary: *dock appointment*.
> 3. Diagram: the box `SlotReservation` becomes ____.
> 4. Code: `reserveSlot()` becomes `bookDockAppointment()`.
>
> Now two steps missing: "the driver's papers" are called "driver documents" by the expert. 1. Glossary: ____. 2. Diagram: `Papers` becomes `DriverDocument`. 3. Code: `validatePapers()` becomes ____.

> [!question] Why does it work?
> When everyone uses the same words, a vague term shows at once. The domain expert objects to an awkward word. The developer spots an ambiguity. Both are fixed in conversation, then in the code.

> [!quote] From the source
> "Recognize that a change in the language is a change to the model." Eric Evans, *DDD Reference*, "Ubiquitous Language", p. 4 (2015).

> [!danger] Pitfall
> "We wrote a glossary document, so we have a ubiquitous language." Wrong: a language is what people say and what the code says. Counter-example: the glossary says "load", but the meetings say "truck run" and the code says `MergeJob`. Three words, one thing: the translation is still there.

> [!feynman] The Feynman test: explain it to a new colleague
> Write in two sentences, without the word "ubiquitous", why the code must use the words of the meeting.
> <!-- zone: 3 -->

> [!abstract] Key takeaway
> One language, built on the model, in speech, diagrams and code. A new word in the meeting is a change to the model, and to the code.

## Notion 3 - A word holds one meaning inside a boundary
> [!info] Analogy: the game shelf
> Two game boxes sit on your shelf. In one, a "turn" is one player's move. In the other, a "turn" is a full round of all players. Each box has its own rulebook. Inside one box, the word is strict. Nobody plays with two rulebooks open at once.

Large projects always hold several models. Teams serve different users, with different jobs. Mixing their models in one code base makes the software buggy, and the talk confused. A **bounded context** is an explicit boundary, often a subsystem or one team's work. Inside it, one model applies, with one language.

![The same word, three meanings: each dashed box is a bounded context with its own model](figures/contexts.svg)

From concrete to abstract: a game box is a context; its rulebook is the model; its words are the ubiquitous language of that context. The Reference asks you to set the boundary on purpose: by team, by part of the application, by code base and database.

> [!example] Worked example
> At the workshop, two teams argue about "shipment".
> 1. Ask: "In which context?" Sales means an order with a customer, a price and a promised day.
> 2. The warehouse means the pallets that pass a dock, with weight and label.
> 3. Two meanings, two jobs: draw two bounded contexts, Sales and Warehouse.
> 4. Inside each, keep one meaning, strictly. Name the contexts in the shared language.
> 5. Where the two meet, translate on purpose: "one Sales shipment becomes one or more Warehouse shipments".

**Your turn to explain**: why does step 3 keep two meanings instead of choosing the better one? <!-- zone: 2 -->

> [!example] Same example, one step missing
> Billing also says "shipment".
> 1. Ask: "In which context?" Billing means one line on an invoice, with an amount and tax.
> 2. ____.
> 3. Inside Billing, "shipment" means only the invoice line.
>
> Now two steps missing: the word "customer". Sales means a company that orders. Warehouse means the person who signs at the dock. 1. ____. 2. ____. 3. Translate where Sales and Warehouse meet.

> [!question] Why does it work?
> A single model for a whole company must serve every job, so it serves none well. A boundary lets each model stay simple and strict. Inside, the team merges its work often and tests it. The Reference calls this **continuous integration** of the model (p. 5).

> [!quote] From the source
> "Explicitly define the context within which a model applies." Eric Evans, *DDD Reference*, "Bounded Context", p. 2 (2015).

> [!danger] Pitfall
> "A bounded context is a department." Wrong: it is the boundary of one model. Counter-example: Sales and Billing are two departments. If they share one model of the customer order, one bounded context may cover both. And one department may need two models.

> [!feynman] The Feynman test: explain it to a new colleague
> Write in two sentences, without the words "bounded context", why two teams may use one word in two ways.
> <!-- zone: 3 -->

> [!abstract] Key takeaway
> One model, one language, inside one explicit boundary. When a word seems to change meaning, ask "in which context?".

## Notion 4 - Map the terrain before you change it
> [!info] Analogy: base game and expansions
> An expansion box needs its base game. When the base game publishes new rules, the expansion must follow. The base game never cares about the expansion. That one-way link is what DDD calls **upstream** and **downstream**.

One bounded context is not enough: other teams, other systems and old software surround it. A **context map** names every bounded context in play, then shows how they touch. It shows who depends on whom, where translation happens, and what is isolated.

![Six contexts; arrows go from upstream to downstream; the anticorruption layer stands between the old system and Planning; Payroll has no link](figures/contextmap.svg)

From concrete to abstract: base game to expansion is upstream to downstream. In the Reference, the upstream group's actions affect the downstream group's success, not the reverse (p. 28).

> [!example] Worked example
> Map the fictional rebuild, before any redesign.
> 1. List the models in play: Sales, Planning, Warehouse, Billing, the legacy transport system, Payroll.
> 2. Name each one; the names join the shared language.
> 3. Draw who depends on whom: Sales is upstream of Planning; Planning is upstream of Warehouse.
> 4. The legacy system mixes its models: draw a boundary around it and call it a **big ball of mud**.
> 5. Planning needs the legacy data. Put an **anticorruption layer** between them: it translates the old terms into Planning's model.
> 6. Payroll has no real link: mark it **separate ways**.

**Your turn to explain**: why does step 4 draw a boundary around the mess instead of modelling it? <!-- zone: 2 -->

> [!example] Same example, one step missing
> A new Customer Portal shows delivery days. It reads them from Planning, which does not adapt to the portal.
> 1. Name the context: Customer Portal.
> 2. Direction: Planning is ____; the portal is ____.
> 3. Draw the arrow from Planning to Customer Portal.
>
> Now two steps missing: the portal must also read invoices from Billing. 1. ____. 2. Draw the arrow from ____ to ____.

> [!question] Why does it work?
> Without a map, people on other teams blur the edges without knowing it. Constraints between teams then hit the design by surprise. A map of what exists today makes the strategy realistic. Change comes after.

> [!quote] From the source
> "Map the existing terrain. Take up transformations later." Eric Evans, *DDD Reference*, "Context Map", p. 29 (2015).

> [!warning] Warning
> The Reference names more relationship patterns (partnership, shared kernel, customer/supplier, conformist, open-host service, published language, pp. 30-36). This course teaches only those you need at the kickoff. Do not guess the others from their names: read them first.

> [!danger] Pitfall
> "Let us design the target architecture first, and map the old systems later." Wrong: the old links still constrain you. Counter-example: Planning is redesigned. Then it breaks because the legacy system sends "trip" where Planning expects "load". A map would have shown that translation.

> [!feynman] The Feynman test: explain it to a new colleague
> Write in two sentences, without the word "map", why you name the links between teams before you integrate.
> <!-- zone: 3 -->

> [!abstract] Key takeaway
> Name every context, draw upstream to downstream, isolate the mess, translate at the border. Map first, transform later.

# Practice
*Practise: from the most guided to the freest, mixed types*

### Exercise 1 (very guided) - Sort the rebuild
The vision statement: "We fill half-empty trucks by consolidating small pallet orders, and we promise a delivery day at booking." Sort these six capabilities: user login, delivery-day promise, dock slot booking, payroll, load consolidation planning, driver document checks.

> [!tip] Where to start?
> I know: the vision statement. I am looking for: the edge, then the rest. So I use: notion 1 (edge = core; what every company has = generic; the rest = supporting).

Edge in the statement: ____ and ____.
Core: ____ ; ____.
Generic: ____ ; ____.
Supporting: ____ ; ____.
<!-- zone: 2 -->

### Exercise 2 (challenge, right to fail) - Your running club
> [!tip] Right to fail
> This exercise comes early on purpose. Try it for 10 minutes, then read the answer. A miss here is an investment, not a grade.

Imagine a running club (fictional) that builds an app. Its members join because the app writes each runner a weekly plan that adapts to yesterday's run and sleep. The app also takes payments, sends emails and shows a map of routes. Write a domain vision statement in three sentences. Then name the core domain and two generic subdomains.
<!-- zone: 6 -->

### Exercise 3 (faded examples) - The supper club's words
> [!example] Worked example
> Your supper club (fictional) builds a small booking app. You say "a seat at the table". The app says `Reservation`. 1. Ask what the club says: "a seat". 2. Glossary: *seat*. 3. Diagram: `Reservation` becomes `Seat`. 4. Code: `addReservation()` becomes `bookSeat()`.

**3a. One step missing.** You say "the menu of the night". The app says `ProductList`. 1. Club term: "menu". 2. Glossary: *menu*. 3. Diagram: `ProductList` becomes ____. 4. Code: `loadProducts()` becomes `loadMenu()`.
<!-- zone: 2 -->

**3b. Two steps missing.** You say "a dietary note" (for example: no nuts). The app says `Flag`. 1. Club term: ____. 2. Glossary: *dietary note*. 3. Diagram: ____. 4. Code: `setFlag()` becomes `addDietaryNote()`.
<!-- zone: 2 -->

**3c. Alone.** You say "the guest list". The app says `UserGroup` and `getUsers()`. Write the four steps.
<!-- zone: 3 -->

### Exercise 4 (steps only) - Two games, one word
In game A, a "card" is a resource you spend. In game B, a "card" is an event drawn at the start of each round. A friend builds one app to score both games, with a single class `Card`. Steps: (1) name the two contexts; (2) give the meaning of "card" in each; (3) say what goes wrong with one `Card` class; (4) say what to do instead.
<!-- zone: 4 -->

### Exercise 5 (method only) - The school canteen
A school canteen (fictional) has three parts: menu planning by the cook, online payment by parents, and the head count sent each morning by the school office. The cook's planning reads the head count and cannot change how the office sends it. Draw a context map: the contexts, one upstream-downstream arrow, and one context with no real link.
<!-- zone: 6 -->

### Exercise 6 (find the error)
A colleague writes this reasoning about the rebuild:
1. The vision statement says the edge is consolidation and the delivery-day promise.
2. So load consolidation planning is core domain.
3. Invoicing is our most complex module, with tax rules for six countries. So it is core too, and our two best domain developers take it.
4. Payroll is generic: we look at an off-the-shelf product first.

Find the wrong step, explain why it is wrong, then fix it.
<!-- zone: 4 -->

### Exercise 7 (mixed) - No method given
**7a.** Inside Planning, the planner says "drop", the code says `StopPoint`, and the driver screen says "delivery point". All three name the place where part of a load is unloaded. What do you propose?
<!-- zone: 2 -->

**7b.** True or false: "Two bounded contexts must never use the same word." Explain in one sentence.
<!-- zone: 2 -->

**7c.** A fictional parcel-locker network sends its status in its own format. It will not change for you. Your Warehouse context must use the status. Name the pattern, and say what it does.
<!-- zone: 2 -->

# Exit self-assessment
*Measure yourself: the same quiz, to see how far you have come*

Redo the questions of [section 1](#s1) without looking at your answers, check them, and rate yourself with the [four ratings](#the-four-ratings-how-to-judge-yourself).

| Question | My rating before | My rating after | Did I progress? |
|---|---|---|---|
| P1 | | | |
| P2 | | | |
| Q1 | | | |
| Q2 | | | |
| Q3 | | | |
| Q4 | | | |
| Q5 | | | |
| Q6 | | | |

> [!tip] Reading your table
> A rating that goes up: the notion goes into Anki. A rating that stays Again or Hard: reread the notion before the workshop.

## My error log
> [!quote] "Investment in loss"
> Josh Waitzkin, *The Art of Learning* (2007), chapter 10, calls "investment in loss" accepting to lose in order to learn: a well-analysed error is worth more than a lucky success.

| My error | Why I made it | What I do next time |
|---|---|---|
| | | |
| | | |
| | | |

# Answer key
*Correct yourself: every step, never the bare answer*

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

# Remember with Anki
*Memorise: install the deck, set it up, keep it alive every day*

## Why cards every day?
![Without review we forget fast; each review at the right moment makes the memory last longer](figures/forgetting.svg)

> [!question] What research says
> Testing beats rereading (Roediger and Karpicke, 2006), and spaced reviews beat one massed review (Cepeda et al., 2006). Anki computes the right moment for each review.

## Install Anki and the deck
1. On a computer, install Anki from the official site apps.ankiweb.net. It is free.
2. Open the `.apkg` file delivered with this course. Anki imports the cards.
3. Create a free AnkiWeb account, then click "Sync".
4. On your iPhone, open AnkiWeb in the browser (free), or buy the AnkiMobile app. Use the same account.

## Update the deck
When you receive a new version of the `.apkg` file, import it the same way: known cards keep your progress, new cards are added.

## The right settings
| Setting | Advised value | Why |
|---|---|---|
| Scheduler | FSRS on | fewer reviews for the same memory |
| Desired retention | 90 % | the Anki manual's default; above it, the workload grows fast |
| New cards per day | 10 | open only what you have understood |
| Maximum reviews per day | 50 | an absence does not crush you |

> [!tip] Study the prerequisites first
> Missed P1 or P2? In Anki, search `tag:prereq` and study those cards before the others.

## Every day, 10 minutes
![The loop of a card: read, try to answer, turn over, rate yourself honestly](figures/loop.svg)

> [!warning] Warning
> The four buttons mean the same as in your [self-assessment](#the-four-ratings-how-to-judge-yourself). Clicking "Good" after an error fools Anki, and the card comes back too late.

# Thesaurus
*Find a word: its meaning, its synonyms, and the false friends*

## Words of the subdomains and the language
| Key word | Meaning | Synonyms | False friends | See |
|---|---|---|---|---|
| Domain | the subject area the software serves (p. vi) | business area | not a department, not a web domain name | [Prerequisite 1](#prerequisite-1-domain-and-model) |
| Model | a system of abstractions that describes selected aspects of a domain (p. vi) | domain model | not a "business model"; not only a database schema | [Prerequisite 1](#prerequisite-1-domain-and-model) |
| Pattern | a named solution to a problem that comes back; the Reference lists them | - | not a code template | [Notion 1](#notion-1-not-every-part-deserves-the-same-effort) |
| Subdomain | one part of the domain | - | not a sub-team | [Notion 1](#notion-1-not-every-part-deserves-the-same-effort) |
| Core domain | the part that makes the company win; gets the best people (p. 40) | core | not "the hardest" or "the biggest" part | [Notion 1](#notion-1-not-every-part-deserves-the-same-effort) |
| Supporting (subdomain) | needed and specific, but not the edge; a later label, not a pattern of the Reference | - | not "less important to run" | [Notion 1](#notion-1-not-every-part-deserves-the-same-effort) |
| Generic subdomain | needed, but common to many companies; buy or reuse first (p. 41) | - | not "useless" | [Notion 1](#notion-1-not-every-part-deserves-the-same-effort) |
| Domain vision statement | a one-page text on the core domain and its value (p. 42) | value proposition | not a company mission poster | [Notion 1](#notion-1-not-every-part-deserves-the-same-effort) |
| Ubiquitous language | one language built on the model, used by the whole team in speech and code, inside a bounded context (pp. vi, 3) | shared language | not a glossary file alone | [Notion 2](#notion-2-one-language-from-the-meeting-to-the-code) |

## Words of the contexts and the map
| Key word | Meaning | Synonyms | False friends | See |
|---|---|---|---|---|
| Context | the setting that decides what a word means (p. vi) | setting | not a software module | [Prerequisite 2](#prerequisite-2-context-decides-meaning) |
| Bounded context | the boundary within which one model is defined and applies (pp. vi, 2) | - | not a department; not a microservice by definition | [Notion 3](#notion-3-a-word-holds-one-meaning-inside-a-boundary) |
| Continuous integration | merging all work often, with automated tests, to keep one context's model whole (p. 5) | - | in DDD, more than a build pipeline: the language is exercised too | [Notion 3](#notion-3-a-word-holds-one-meaning-inside-a-boundary) |
| Context map | the list of bounded contexts and their points of contact (p. 29) | - | not a network diagram | [Notion 4](#notion-4-map-the-terrain-before-you-change-it) |
| Upstream, downstream | the upstream group's actions affect the downstream group's success, not the reverse (p. 28) | - | not "more important"; not the customer/supplier pattern (p. 32) | [Notion 4](#notion-4-map-the-terrain-before-you-change-it) |
| Anticorruption layer | a downstream layer that translates an upstream system into your own model (p. 34) | translation layer | not a security firewall | [Notion 4](#notion-4-map-the-terrain-before-you-change-it) |
| Separate ways | a bounded context with no connection to the others (p. 37) | - | not "a forgotten system" | [Notion 4](#notion-4-map-the-terrain-before-you-change-it) |
| Big ball of mud | a part of a system where models are mixed and boundaries inconsistent (p. 38) | - | not an insult: sometimes practical | [Notion 4](#notion-4-map-the-terrain-before-you-change-it) |

# Cheat sheet
*Review everything on one page: yours first, then the corrected one*

> [!tip] How to fill this page
> 1. Close the course. Answer each question in your own words.
> 2. Stuck? Read the hint: it says where to look. Reread that place, close it, then write.
> 3. Check against the corrected version (next page). Fix in colour what is missing.

> [!info] Word bank
> anticorruption layer · generic · same words · vision statement · boundary · upstream · code · core · map first

> [!abstract] 1. Where the effort goes
> **Question**: what decides the core domain, and what do you do with a generic subdomain?
> <!-- zone: 2 -->
> **Hint**: [notion 1](#notion-1-not-every-part-deserves-the-same-effort), the worked example.

> [!abstract] 2. One language
> **Question**: where must the ubiquitous language appear?
> <!-- zone: 1 -->
> **Hint**: [notion 2](#notion-2-one-language-from-the-meeting-to-the-code), the figure.

> [!abstract] 3. The boundary
> **Question**: what holds inside a bounded context, and what do you ask when a word drifts?
> <!-- zone: 2 -->
> **Hint**: [notion 3](#notion-3-a-word-holds-one-meaning-inside-a-boundary), the takeaway.

> [!abstract] 4. The map
> **Question**: what does a context map show, and what protects you from a messy upstream system?
> <!-- zone: 2 -->
> **Hint**: [notion 4](#notion-4-map-the-terrain-before-you-change-it), steps 4 and 5.

> [!danger] 5. The pitfall
> **Question**: which error must you never make about "core"? Write it, then cross it out.
> <!-- zone: 1 -->
> **Hint**: the "Pitfall" box of notion 1.

> [!feynman] 6. The drawing
> **Question**: draw the context map of the rebuild: four boxes, two arrows, one layer.
> <!-- zone: 4 -->
> **Hint**: the figure of notion 4.

<!-- pagebreak -->

## Corrected version
> [!abstract] 1. Where the effort goes
> The vision statement names the edge; the edge is the core: best people, deep model. Generic: buy or reuse first, lower priority.

> [!abstract] 2. One language
> Same words in speech, writing, diagrams and code, inside one bounded context. A language change is a model change.

> [!abstract] 3. The boundary
> One model and one language per explicit boundary. When a word drifts, ask: "in which context?"

> [!abstract] 4. The map
> All contexts and their links: upstream to downstream, translation, isolation. Against a messy upstream: an anticorruption layer. Map first, transform later.

> [!danger] 5. The pitfall
> ~~"The hardest or biggest module is the core."~~ The edge decides, not the size.

![6. The drawing: arrows go from upstream to downstream; the layer stands at the border with the old system](figures/contextmap.svg)

# Annexes
*Catch up on a prerequisite, and plan your reviews*

## Annex A - Prerequisites to review
### Prerequisite 1 - Domain and model
The **domain** is the subject area the software serves: "a sphere of knowledge, influence, or activity" (Reference, Definitions, p. vi). A **model** is a system of abstractions. It describes selected aspects of the domain, and helps solve its problems (p. vi). A model leaves out on purpose what does not help.

> [!example] Worked example
> A city bus company (fictional).
> 1. Domain: moving passengers by bus on lines and timetables.
> 2. One model: lines, stops, departures, delays.
> 3. Left out on purpose: the colour of the buses, the drivers' music.
> 4. Check: the model helps answer "when is the next bus?". That is its job.

**Your turn.** (1) Give the domain of a recipe app. (2) Name two things a model of it keeps, and one it leaves out. <!-- zone: 3 -->

*Answers*: (1) cooking at home: recipes, ingredients, steps. (2) Keeps: ingredients with quantities, steps in order; leaves out, for example, the photo of the chef's kitchen. Then study the Anki cards tagged `prereq`, and redo question P1 of [section 1](#s1).

<!-- pagebreak -->

### Prerequisite 2 - Context decides meaning
A **context** is "the setting in which a word or statement appears that determines its meaning" (Reference, Definitions, p. vi). The same word can name two things. Only the setting tells you which.

> [!example] Worked example
> The word "pitch".
> 1. At a football ground: the field.
> 2. In a sales meeting: a short talk to convince a client.
> 3. In music: how high a note sounds.
> 4. Rule: before you answer, ask "where are we?".

**Your turn.** Give two meanings of "load": (1) in a warehouse; (2) on a computer. <!-- zone: 3 -->

*Answers*: (1) the goods carried by one truck; (2) to open a file or a program into memory. Then study the Anki cards tagged `prereq`, and redo question P2 of [section 1](#s1).

<!-- pagebreak -->

## Annex B - Review calendar
Each session mixes several notions. Rate yourself with the four ratings. Day 0 is the end of the course; the workshop is about day 21.

| When | What you redo | My rating |
|---|---|---|
| D+1 | Q1, Q4, and exercise 6 (find the error) | |
| D+3 | Q3, Q6, exercise 7b | |
| D+7 | the cheat sheet from memory, then Q1 to Q6 | |
| D+14 | exercises 4 and 5 again, in a new order | |
| D+20 (the day before the workshop) | the mock exam, then the whole quiz | |
| D+30 | the whole quiz, and draw the context map of your real project | |
