# Design (step 3)

## The fictional project used in every job example
A mid-size logistics company (fictional, never named) moves pallet freight by truck. It
rebuilds its transport-management system. Its edge, as stated in its (invented) domain
vision statement: it fills half-empty trucks by **consolidating small pallet orders from
several customers into one load**, and it **promises a delivery day at booking**.

| Capability | Subdomain (reference answer) | Why |
|---|---|---|
| Load consolidation planning | core | the edge in the vision statement |
| Delivery-day promise | core | the second half of the edge |
| Dock slot booking | supporting | specific to this company's warehouses, no edge |
| Driver document checks | supporting | specific rules, no edge |
| Invoicing | generic | every company bills; buy or reuse |
| Payroll | generic | same |
| User login | generic | same |
| Road distances and maps | generic | bought from a map provider |

Contexts: Sales, Planning, Warehouse, Billing; the legacy transport system (a big ball of
mud); Payroll (separate ways). "Shipment" means: Sales, what the customer ordered, with a
price and a promised day; Warehouse, the pallets that pass a dock; Billing, a line on an
invoice.

## Per notion
| Notion | Analogy (interest) | Figure (role) | Worked example | Pitfall | Feynman prompt | Takeaway |
|---|---|---|---|---|---|---|
| 1 Subdomains | running: you write your own training plan, you buy shoes | `subdomains.svg` (organise: three columns, effort arrow) | sort 4 capabilities with the vision statement | "the hardest technical module is the core" | without "core", why put the best people on consolidation and buy invoicing | the edge decides the core; buy or reuse the generic |
| 2 Ubiquitous language | cooking: "plated", "86" at the pass and on the ticket | `language.svg` (compare: with and without translation) | turn a workshop sentence into glossary terms, check the code names | "a glossary document is the language" | without "ubiquitous", why the code must use the words of the meeting | same words in speech, diagrams and code, inside one context; a language change is a model change |
| 3 Bounded context | board games: each box has its own rulebook | `contexts.svg` (compare: one word, three models) | split "shipment" into three contexts | "a bounded context is a department" / "one meaning for the whole company" | without "bounded context", why two teams may use one word differently | one model per explicit boundary; ask "in which context?" |
| 4 Context map | board games: an expansion needs its base game | `contextmap.svg` (organise: contexts and relations) | map Planning, Sales, Billing, legacy | "redesign first, map later" | without "map", why name the relations before integrating | map the existing terrain first; protect your model with an anticorruption layer |

Prerequisite mini-test: P1 domain and model; P2 context decides meaning. Catch-up pages:
Annex A, one each.

## Entry quiz (6 questions, each to one notion)
Q1, Q2 notion 1; Q3 notion 2; Q4 notion 3; Q5, Q6 notion 4.

## Practice ladder
1 very guided (N1, job); 2 challenge with right to fail (N1, running); 3 faded examples
(N2, cooking); 4 steps only (N3, board games); 5 method only (N4, neutral: a school
canteen); 6 find the error (N1 and N3, job); 7 mixed (N2, N3, N4, neutral and job).
Interest-based: 2, 3, 4 (3 of 7 carry an interest; 5 and part of 7 neutral; 1, 6 job).

## Cheat sheet boxes
1 core and generic; 2 ubiquitous language; 3 bounded context; 4 context map; pitfall;
drawing: the context map.

## Thesaurus terms
domain, model, subdomain, core domain, supporting (label), generic subdomain, domain vision
statement, ubiquitous language, context, bounded context, context map, upstream,
downstream, anticorruption layer, separate ways, big ball of mud, continuous integration.
False friends: domain vs department; model vs data model or business model; context vs
module; core vs "hardest" or "biggest"; continuous integration (DDD sense) vs CI pipeline
only.

## Check against principles.md §6 and presentation.md
Retrieval (quizzes, cards, mock exam), spacing (deck, Annex B), worked examples and fading
(each notion, exercise 3), self-explanation (after each worked example), concrete to
abstract (analogy then pattern), find the error (exercise 6, cards, mock exam),
personalisation (3 interests), companion (section 0), learner-made sheet (section 8).
Every figure has a declared role; no decoration; labels inside the figures.
