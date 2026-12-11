# The notions

*Purpose of this section : Understand: each notion explained simply, shown in a picture, then tried*

**Words to know before you start**

**Domain**: the subject area the software serves; here, moving pallet freight. **Model**: a simplified picture of the domain, chosen to solve its problems. **Context**: the setting that decides what a word means. **Subdomain**: one part of the domain, for example invoicing. **Pattern**: a named solution to a problem that comes back; the Reference is a list of patterns. All the words are in the thesaurus.

Source of this section: E. Evans, *DDD Reference* (2015), CC BY 4.0; quoted, reformulated and shortened, with fictional examples. The Reference sums up DDD in three points (section I, p. 1): focus on the core domain; explore models together, domain people and software people; speak a ubiquitous language inside an explicitly bounded context. The four notions follow these points.

## Notion 1 - Not every part deserves the same effort

**Analogy: your running season**

You write your own training plan: your paces, your rest days, your race. That plan is what makes you faster. You do not sew your own shoes or build your own watch. You buy them. They are necessary, but they are not your edge.

A large system holds many parts, all necessary. Only a few of them make the company win. DDD calls that part the **core domain**. Parts that everyone needs, such as invoicing, are **generic subdomains**. Put the effort, and the best people, on the core.

[Figure : Three columns: the core holds the company's edge; the generic column holds what any company has; the arrow shows where effort goes]

From concrete to abstract: your training plan is your core; shoes and watch are generic. In a company, a short **domain vision statement** (about one page) says where the company wins. That statement decides the core.

**Worked example**

The (fictional) vision statement says: "We fill half-empty trucks by consolidating small pallet orders, and we promise a delivery day at booking."
1. Find the edge in the statement: consolidation, and the delivery-day promise.
2. Capabilities that carry the edge are core: load consolidation planning, delivery-day promise.
3. Capabilities that every company has are generic: invoicing, payroll, user login.
4. Generic means "buy or reuse first": the Reference suggests off-the-shelf solutions or published models.
5. What is left is needed and specific, but not the edge: dock slot booking. Many teams call it "supporting".

**Your turn to explain**: why does step 1 read the vision statement before looking at the list of capabilities?

**Same example, one step missing**

A fictional bike-repair chain says: "We repair any bike in 30 minutes because we predict the parts before the bike arrives."
1. The edge: repair in 30 minutes, thanks to parts prediction.
2. Core: .
3. Generic: payroll, accounting, the web shop's payment.

Now two steps missing, same chain: 1. The edge: . 2. Core: parts prediction. 3. Generic: .

**Why does it work?**

Effort is scarce. The Reference notes that skilled developers drift toward technical puzzles. Then the real business asset gets neglected. Naming the core makes the priority visible, so people and budget follow it.

**From the source**

"Boil the model down. Define a core domain and provide a means of easily distinguishing it from the mass of supporting model and code." Eric Evans, *DDD Reference*, "Core Domain", p. 40 (2015).

**Pitfall**

"The hardest or the biggest module is the core." Wrong: the edge decides, not the size. Counter-example: invoicing in six countries is hard. Yet every competitor also bills. It does not make the company win, so it stays generic.

**The Feynman test: explain it to a new colleague**

Write in two sentences, without the word "core", why the company puts its best people on load consolidation and buys its invoicing.

**Key takeaway**

The vision statement names the edge; the edge is the core. Build the core with your best people. Buy or reuse the generic. "Supporting" is a common later label, not a pattern of the Reference.

## Notion 2 - One language, from the meeting to the code

**Analogy: the pass of a kitchen**

You cook for twelve friends with two helpers. The pass is the counter where finished plates leave the kitchen. At the pass, you agree on short calls: "plated" means on the plate and ready to go; "86 the salmon" means no salmon left. The same words are on the paper tickets. Nobody translates, so nobody serves the wrong dish.

Domain experts speak their jargon. Developers speak the language of design. The code then uses a third set of words. Each translation loses some meaning. A **ubiquitous language** is one language, built on the model, used by the whole team. It is used in speech, in writing, in diagrams and in the code.

[Figure : Left, three different words and two translations; right, the same words in speech, diagram and code]

From concrete to abstract: "plated" in the kitchen is one shared word, said and written. In software, the words of the model become the names of classes and methods.

**Worked example**

The workshop sentence: "We merge the small orders into a truck run."
1. Ask the domain expert for the exact term: "We say we consolidate pallets into a load."
2. Write the terms in the team's glossary: *pallet*, *load*, *consolidate*.
3. Check the diagram: the boxes are renamed `Load` and `Pallet`.
4. Check the code: `MergeJob.combineRecs()` becomes `load.consolidate(pallet)`.
5. From now on, say "consolidate" in meetings, too.

**Your turn to explain**: why does step 4 rename the code, and not only the glossary?

**Same example, one step missing**

The sentence: "We book a slot at the dock for the lorry."
1. Exact term from the warehouse lead: "dock appointment".
2. Glossary: *dock appointment*.
3. Diagram: the box `SlotReservation` becomes .
4. Code: `reserveSlot()` becomes `bookDockAppointment()`.

Now two steps missing: "the driver's papers" are called "driver documents" by the expert. 1. Glossary: . 2. Diagram: `Papers` becomes `DriverDocument`. 3. Code: `validatePapers()` becomes .

**Why does it work?**

When everyone uses the same words, a vague term shows at once. The domain expert objects to an awkward word. The developer spots an ambiguity. Both are fixed in conversation, then in the code.

**From the source**

"Recognize that a change in the language is a change to the model." Eric Evans, *DDD Reference*, "Ubiquitous Language", p. 4 (2015).

**Pitfall**

"We wrote a glossary document, so we have a ubiquitous language." Wrong: a language is what people say and what the code says. Counter-example: the glossary says "load", but the meetings say "truck run" and the code says `MergeJob`. Three words, one thing: the translation is still there.

**The Feynman test: explain it to a new colleague**

Write in two sentences, without the word "ubiquitous", why the code must use the words of the meeting.

**Key takeaway**

One language, built on the model, in speech, diagrams and code. A new word in the meeting is a change to the model, and to the code.

## Notion 3 - A word holds one meaning inside a boundary

**Analogy: the game shelf**

Two game boxes sit on your shelf. In one, a "turn" is one player's move. In the other, a "turn" is a full round of all players. Each box has its own rulebook. Inside one box, the word is strict. Nobody plays with two rulebooks open at once.

Large projects always hold several models. Teams serve different users, with different jobs. Mixing their models in one code base makes the software buggy, and the talk confused. A **bounded context** is an explicit boundary, often a subsystem or one team's work. Inside it, one model applies, with one language.

[Figure : The same word, three meanings: each dashed box is a bounded context with its own model]

From concrete to abstract: a game box is a context; its rulebook is the model; its words are the ubiquitous language of that context. The Reference asks you to set the boundary on purpose: by team, by part of the application, by code base and database.

**Worked example**

At the workshop, two teams argue about "shipment".
1. Ask: "In which context?" Sales means an order with a customer, a price and a promised day.
2. The warehouse means the pallets that pass a dock, with weight and label.
3. Two meanings, two jobs: draw two bounded contexts, Sales and Warehouse.
4. Inside each, keep one meaning, strictly. Name the contexts in the shared language.
5. Where the two meet, translate on purpose: "one Sales shipment becomes one or more Warehouse shipments".

**Your turn to explain**: why does step 3 keep two meanings instead of choosing the better one?

**Same example, one step missing**

Billing also says "shipment".
1. Ask: "In which context?" Billing means one line on an invoice, with an amount and tax.
2. .
3. Inside Billing, "shipment" means only the invoice line.

Now two steps missing: the word "customer". Sales means a company that orders. Warehouse means the person who signs at the dock. 1. . 2. . 3. Translate where Sales and Warehouse meet.

**Why does it work?**

A single model for a whole company must serve every job, so it serves none well. A boundary lets each model stay simple and strict. Inside, the team merges its work often and tests it. The Reference calls this **continuous integration** of the model (p. 5).

**From the source**

"Explicitly define the context within which a model applies." Eric Evans, *DDD Reference*, "Bounded Context", p. 2 (2015).

**Pitfall**

"A bounded context is a department." Wrong: it is the boundary of one model. Counter-example: Sales and Billing are two departments. If they share one model of the customer order, one bounded context may cover both. And one department may need two models.

**The Feynman test: explain it to a new colleague**

Write in two sentences, without the words "bounded context", why two teams may use one word in two ways.

**Key takeaway**

One model, one language, inside one explicit boundary. When a word seems to change meaning, ask "in which context?".

## Notion 4 - Map the terrain before you change it

**Analogy: base game and expansions**

An expansion box needs its base game. When the base game publishes new rules, the expansion must follow. The base game never cares about the expansion. That one-way link is what DDD calls **upstream** and **downstream**.

One bounded context is not enough: other teams, other systems and old software surround it. A **context map** names every bounded context in play, then shows how they touch. It shows who depends on whom, where translation happens, and what is isolated.

[Figure : Six contexts; arrows go from upstream to downstream; the anticorruption layer stands between the old system and Planning; Payroll has no link]

From concrete to abstract: base game to expansion is upstream to downstream. In the Reference, the upstream group's actions affect the downstream group's success, not the reverse (p. 28).

**Worked example**

Map the fictional rebuild, before any redesign.
1. List the models in play: Sales, Planning, Warehouse, Billing, the legacy transport system, Payroll.
2. Name each one; the names join the shared language.
3. Draw who depends on whom: Sales is upstream of Planning; Planning is upstream of Warehouse.
4. The legacy system mixes its models: draw a boundary around it and call it a **big ball of mud**.
5. Planning needs the legacy data. Put an **anticorruption layer** between them: it translates the old terms into Planning's model.
6. Payroll has no real link: mark it **separate ways**.

**Your turn to explain**: why does step 4 draw a boundary around the mess instead of modelling it?

**Same example, one step missing**

A new Customer Portal shows delivery days. It reads them from Planning, which does not adapt to the portal.
1. Name the context: Customer Portal.
2. Direction: Planning is ; the portal is .
3. Draw the arrow from Planning to Customer Portal.

Now two steps missing: the portal must also read invoices from Billing. 1. . 2. Draw the arrow from  to .

**Why does it work?**

Without a map, people on other teams blur the edges without knowing it. Constraints between teams then hit the design by surprise. A map of what exists today makes the strategy realistic. Change comes after.

**From the source**

"Map the existing terrain. Take up transformations later." Eric Evans, *DDD Reference*, "Context Map", p. 29 (2015).

**Warning**

The Reference names more relationship patterns (partnership, shared kernel, customer/supplier, conformist, open-host service, published language, pp. 30-36). This course teaches only those you need at the kickoff. Do not guess the others from their names: read them first.

**Pitfall**

"Let us design the target architecture first, and map the old systems later." Wrong: the old links still constrain you. Counter-example: Planning is redesigned. Then it breaks because the legacy system sends "trip" where Planning expects "load". A map would have shown that translation.

**The Feynman test: explain it to a new colleague**

Write in two sentences, without the word "map", why you name the links between teams before you integrate.

**Key takeaway**

Name every context, draw upstream to downstream, isolate the mess, translate at the border. Map first, transform later.
