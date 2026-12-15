kicker: Tailored course · Mock exam
title: Strategic domain-driven design - mock exam
subtitle: Subdomains, ubiquitous language, bounded contexts, context map
footer: Strategic DDD · mock exam · after E. Evans, DDD Reference (2015), CC BY 4.0
lang: en
skin: clean
cover: no
---
# Instructions
*Rehearse exam conditions: once, timed, without the course*

| | |
|---|---|
| Duration | 45 minutes |
| Total | 40 points; the points of each question are shown next to it |
| Allowed material | nothing: no course, no cards, no notes |
| Conditions | in one sitting, timed, alone, course and cards closed, phone away |
| Format | domain-driven design has no official exam. This mock mixes four-option questions, short answers and scenarios, like a workshop where you must answer on the spot. |

> [!tip] Before you start: 5 minutes
> The same routine every time: put the phone away, take three slow breaths, read all the questions once, start with the one that looks easiest.

> [!warning] If you are stuck
> Read the question again. Move to the next one. Come back at the end. A missed question here is a lesson, not a grade.

# The questions
*Show what you can do, alone*

### Question 1 - The meaning of "domain" (3 points)

Circle the letter of the sentence that best matches the meaning of *domain* in domain-driven design.

- A. The internet address of the company's website.
- B. The subject area to which the users apply the software.
- C. The department that pays for the project.
- D. The database that stores the company's data.
<!-- zone: 1 -->

### Question 2 - The generic subdomain (3 points)

> [!example] The case
> A flower shop network (fictional) wins because it delivers in 2 hours.
> A tool predicts, street by street, which bouquets will sell.

Circle the letter of the capability that is most likely a **generic** subdomain.

- A. Street-by-street demand prediction.
- B. The 2-hour delivery promise.
- C. Payroll of the florists.
- D. The schedule of bouquet preparation in each shop.
<!-- zone: 1 -->

### Question 3 - Who works on a generic subdomain? (4 points)

According to the Reference, say who should work on a generic subdomain, and with what priority. Give the reason in one sentence.
<!-- zone: 4 -->

### Question 4 - Bounded context or department? (4 points)

> [!example] The statement
> "A bounded context is the same thing as a department of the company."

Say whether it is true or false, and explain in one or two sentences.
<!-- zone: 3 -->

### Question 5 - The word "loan" (6 points)

> [!example] The case
> A public library (fictional) rebuilds its software.
> The lending desk says "loan" for a book a member takes home for three weeks.
> The team that exchanges books with other libraries says "loan" for a box of books lent to another library for six months.

- **(a) Name** the two bounded contexts (2 points)
<!-- zone: 2 -->
- **(b) Give** the meaning of "loan" in each (2 points)
<!-- zone: 2 -->
- **(c) Say** what you do at the workshop when the two teams argue about the word (2 points)
<!-- zone: 3 -->

### Question 6 - Find the error (6 points)

> [!example] The decision of a hotel's software team (fictional)
> 1. In meetings, housekeeping says "release a room": the room is clean, checked, and can be sold again.
> 2. We add *room* and *release* to the glossary.
> 3. In the code, we keep `StatusUpdate.setFlag3()`: renaming costs time, and the glossary explains it.
> 4. The diagram shows the box `Room` with the action `release`.

- **(a) Say** which step is wrong (2 points)
<!-- zone: 1 -->
- **(b) Explain** why it is wrong (2 points)
<!-- zone: 2 -->
- **(c) Write** the corrected step (2 points)
<!-- zone: 2 -->

### Question 7 - The old system (4 points)

> [!example] The case
> Your downstream context must use data from an old system.
> Its models are mixed and its boundaries unclear.
> Its team will not change anything for you.

- **(a) Circle** the letter of the pattern that protects your model (2 points)
  - A. Separate ways.
  - B. Anticorruption layer.
  - C. Copy the old system's model into yours.
  - D. Merge both teams into one bounded context.
<!-- zone: 1 -->
- **(b) Say** in one sentence what this pattern does (2 points)
<!-- zone: 2 -->

### Question 8 - The home-cooked meals start-up (10 points)

> [!example] The case (transfer)
> A home-cooked meals start-up (fictional) says:
> "Neighbours cook extra portions. Our app matches each portion to a buyer within 1 km before it gets cold."
> The app also takes card payments, sends text messages and lets cooks log in.

- **(a) Name** the core domain, with the reason (3 points)
<!-- zone: 2 -->
- **(b) Name** two bounded contexts where the word "portion" could mean two different things, and give both meanings (3 points)
<!-- zone: 3 -->
- **(c) Give** one upstream-downstream relation between two contexts of this app, with its direction (2 points)
<!-- zone: 2 -->
- **(d) Name** one generic subdomain, and say what the team should do with it first (2 points)
<!-- zone: 2 -->
