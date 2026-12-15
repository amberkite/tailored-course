kicker: Tailored course · Mock exam · Answer key
title: Strategic domain-driven design - mock exam answers
subtitle: Step-by-step answers, marking, common errors, notion to reread
footer: Strategic DDD · mock exam answers · after E. Evans, DDD Reference (2015), CC BY 4.0
lang: en
skin: clean
cover: no
---
# How to correct
*Correct yourself: points per step, then the four ratings*

> [!companion] For the mentor
> Keep this key until the 45 minutes are over. Correct together. Ask "how do you know?" before you give a point. Praise the method and the effort, not talent.

| Question | Points | Notion to reread (course) |
|---|---|---|
| 1 | 3 | Prerequisite 1 - Domain and model |
| 2 | 3 | Notion 1 - Not every part deserves the same effort |
| 3 | 4 | Notion 1 |
| 4 | 4 | Notion 3 - A word holds one meaning inside a boundary |
| 5 | 6 | Notion 3 |
| 6 | 6 | Notion 2 - One language, from the meeting to the code |
| 7 | 4 | Notion 4 - Map the terrain before you change it |
| 8 | 10 | Notions 1 to 4 |
| **Total** | **40** | |

After correction: rate each question with the four ratings (Again, Hard, Good, Easy). Add each error to your error log (course, section 4). Reopen the notions rated Again or Hard.

# Answers
*Every step, with its points*

### Question 1 - The meaning of "domain" (3 points)

- **Answer: B** (3 points). The Reference: "The subject area to which the user applies a program is the domain of the software" (Definitions, p. vi).
- Common error: C, a department (0 points). A domain is a subject area, not a unit of the org chart.

### Question 2 - The generic subdomain (3 points)

- **Answer: C** (3 points). Every company pays its staff; payroll is not the edge.
- A and B carry the edge: core (0 points). D is specific to the network, not the edge: "supporting" (0 points).

### Question 3 - Who works on a generic subdomain? (4 points)

1. Not the core developers (1 point): the Reference advises to "avoid assigning your core developers to the tasks" (Generic Subdomains, p. 41).
2. Lower priority than the core domain (1 point).
3. Reason: they "will gain little domain knowledge from them" (p. 41) (1 point).
4. Consider off-the-shelf solutions or published models first (1 point).
- Common error: "the best developers, because it is complex" (0 points for steps 1 and 3).

### Question 4 - Bounded context or department? (4 points)

**False** (1 point).

1. A bounded context is the boundary within which one model is defined and applies (Definitions, p. vi) (1 point).
2. Its boundary follows a model: a team, a part of the application, a code base (Bounded Context, p. 2) (1 point).
3. One department may need two models, and two departments may share one (1 point).
- Common error: "true, one per department" (0 points).

### Question 5 - The word "loan" (6 points)

- **(a) The two contexts** (2 points: 1 per context): for example Lending and Inter-library Exchange.
- **(b) The two meanings** (2 points: 1 per meaning): Lending, one book taken home by a member for three weeks. Exchange, a box of books lent to another library for six months.
- **(c) At the workshop** (2 points): ask "in which context?"; keep both meanings, each strict inside its own context; translate where the two meet. Forcing one meaning on both teams: 0 points for (c).

### Question 6 - Find the error (6 points)

- **(a) The wrong step** (2 points): **step 3**.
- **(b) Why** (2 points): a ubiquitous language is used in speech, diagrams **and code**; a glossary that translates `setFlag3()` keeps the translation alive. The Reference asks to refactor the code, "renaming classes, methods, and modules to conform to the new model" (Ubiquitous Language, p. 4).
- **(c) The corrected step** (2 points): "In the code, we replace `StatusUpdate.setFlag3()` with `room.release()`." Any name built on the terms *room* and *release* is accepted.
- Common error: choosing step 2 (0 points): the glossary is right, it is only not enough.

### Question 7 - The old system (4 points)

- **(a) The pattern** (2 points): **B, anticorruption layer**. A (separate ways) means no connection at all: wrong, you need the data. C lets the mess into your model. D does not fit: the other team will not change.
- **(b) What it does** (2 points): a layer in your downstream system talks to the old system through its existing interface. It translates the old data into your own model (Anticorruption Layer, p. 34).

### Question 8 - The home-cooked meals start-up (10 points)

One acceptable answer per sub-question; other names are fine if the reasoning holds.

- **(a) The core domain** (3 points): matching portions to nearby buyers before they get cold (2 points), because the statement names it as the edge (1 point). Common error: "payments, because money is critical" (0 points): necessary is not the edge.
- **(b) Two contexts** (3 points: 1 for the two contexts, 1 per meaning): for example Cooking (the cook's side) and Delivery. Cooking: a portion is a dish the cook prepares, with ingredients and allergens. Delivery: a portion is a parcel to pick up and carry, with an address and a deadline.
- **(c) An upstream-downstream relation** (2 points: 1 for the pair, 1 for the right direction): for example Matching is upstream, Delivery is downstream: delivery follows the matches and does not change them.
- **(d) A generic subdomain** (2 points): card payments, text messages or login (1 point); first look at an off-the-shelf product or service (1 point).

Check of the total: 3 + 3 + 4 + 4 + 6 + 6 + 4 + 10 = 40.
