# Anki guide - section 0 introduction, section 6 content, card rules, cards.json

Read at step 4 (sections 0 and 6) and step 6 (cards). Facts from the Anki manual and FAQ,
consulted on 2026-12-11 and re-checked on 2026-12-12 (`sources-verified.md`).

## 1. Introducing Anki in section 0 (before any other mention)

Short sentences. What it is, what it does, what is free.
- Anki is a **flashcard** application: a question on one side, the answer on the other. You
  rate yourself after each card; Anki computes when the card comes back: soon if it was
  hard, later if it was easy.
- The course comes with its cards, ready to import.

| Device | Free option | Source |
|---|---|---|
| Computer (Windows, Mac, Linux) | Anki, free | apps.ankiweb.net |
| Android | AnkiDroid, free | ankidroid.org / Google Play |
| iPhone, iPad | AnkiWeb in the browser, free; the AnkiMobile app is paid | ankiweb.net; apps.ankiweb.net |
| No screen | a Leitner box: paper cards in 5 compartments | S. Leitner, *So lernt man lernen* (1972) |

Close with the `tip` box: the same four ratings in the quizzes and in Anki.

## 2. Section 6, "Remember with Anki"

### 2.1 Why daily cards
- Figure: a forgetting curve that drops fast without review and flattens after each review
  at the right moment (Ebbinghaus 1885; schematic, not data).
- `question` box: testing beats rereading (Roediger and Karpicke 2006); spaced reviews beat
  massed ones (Cepeda et al. 2006). Anki picks the moment of each review.

### 2.2 Install Anki and the deck
1. Install Anki on the computer from the official site, apps.ankiweb.net (free).
2. Open the `.apkg` file delivered with the course: Anki imports the cards.
3. Create a free AnkiWeb account, then click "Sync": the cards go to the server.
4. On the phone, connect AnkiDroid (Android) or AnkiWeb in the browser (iPhone) to the same account.
Paper option: print the cards and use a Leitner box (move a card up one box when right,
back to box 1 when wrong; box 1 daily, box 2 every 2 days, and so on).

### 2.3 Update the deck
Import the new `.apkg` the same way. The deck keeps the same identifiers from one version to
the next (`build_deck.py` derives them from `course_id` and each card `id`), so known cards
keep their progress and new cards are added. Checked on the manual's "Importing" page
(docs.ankiweb.net/importing/packaged-decks.html, 2026-12-12): notes already imported are
updated when the file's version is newer; the update fails if the note type changed (for
example a field was added), in which case only missing notes are imported; Anki 23.10 adds
the choice to always overwrite, never update, or merge note types. The manual does not say how
notes are matched, nor what happens to scheduling on update: keep fields and card templates
unchanged between versions of a deck.

### 2.4 Settings
| Setting | Advised value | Why | Source |
|---|---|---|---|
| Scheduler | FSRS on | fewer reviews for the same retention, per the Anki FAQ; available since Anki 23.10 | Anki FAQ (faqs.ankiweb.net), read |
| Desired retention | 90 % | the manual: "The default is 90%, which offers a good balance of retention and workload." | Anki manual, Deck Options, read |
| New cards per day | by audience: 3 / 5 / 10 (`audiences.md`) | the manual says new cards temporarily raise the daily reviews (its example: 20 new cards a day gives roughly 200 reviews a day) and that some users are overwhelmed after hundreds of new cards in a few days; values are a design caution | Anki manual, Deck Options (read 2026-12-12; the page states no default for new cards a day: check in the app) |
| Maximum reviews per day | 50 | an absence does not crush you | design caution |
| FSRS parameters | do not edit by hand | the FAQ advises against manual tuning | Anki FAQ |

Higher retention: the manual recommends staying below 97 % and notes that the workload grows
drastically near 100 %.

### 2.5 Every day, 10 minutes
Figure: the loop of a card (read, try to answer, turn over, rate honestly). `warning` box:
the buttons mean the same as in the self-assessment; rating "Good" after an error deceives
Anki and the card returns too late. Open new cards only after the notion has been studied.

## 3. Card types

notion (definition produced, not read); procedure step (cloze on one step or condition);
"which method?"; numeric with varied values; "why?"; "find the error"; figure to expression
and expression to figure; discrimination between close notions. 6 to 10 cards per notion.

## 4. Card-writing rules: Wozniak's twenty rules (February 1999, original list)

Wozniak, "Effective learning: Twenty rules of formulating knowledge", supermemo.com (read):
1 Do not learn if you do not understand. 2 Learn before you memorize. 3 Build upon the basics.
4 Stick to the minimum information principle. 5 Cloze deletion is easy and effective.
6 Use imagery. 7 Use mnemonic techniques. 8 Graphic deletion is as good as cloze deletion.
9 Avoid sets. 10 Avoid enumerations. 11 Combat interference. 12 Optimize wording.
13 Refer to other memories. 14 Personalize and provide examples. 15 Rely on emotional states.
16 Context cues simplify wording. 17 Redundancy does not contradict minimum information
principle. 18 Provide sources. 19 Provide date stamping. 20 Prioritize.

Some circulating lists number these differently or add items that are not in the original
(e.g. "embrace deletion"); do not present those as Wozniak's. Evidence: authority, no study.

Applied: one short answer per card (under about ten words); no lists in answers; no yes/no
questions; the answer cannot be guessed from the question; discrimination cards against
interference; a source in `extra` when the fact comes from a framework.

## 5. `cards.json`

```json
{
  "deck": "Fractions - Tailored course",
  "course_id": "fractions-2026-learner",
  "lang": "en",
  "cards": [
    {
      "id": "n1-same-denominator",
      "front": "What is $\\frac{1}{4} + \\frac{2}{4}$?",
      "back": "$\\frac{3}{4}$: add the numerators, keep the denominator.",
      "tags": ["notion1", "procedure"],
      "extra": "The denominator is the size of a part.",
      "figure": "figures/bars.svg",
      "figure_side": "back"
    }
  ]
}
```
| Field | Required | Meaning |
|---|---|---|
| `deck` | yes | deck name shown in Anki |
| `course_id` | yes | stable identifier of the course; never change it between versions |
| `lang` | yes | `fr` or `en` |
| `cards[].id` | yes | stable card identifier; never reuse for another card |
| `cards[].front`, `back` | yes | maths in `$...$`, converted by the script |
| `cards[].tags` | yes | notion and card type at least; `prereq` plus the prerequisite's name for prerequisite cards (2 to 4 per prerequisite), so the learner can filter on them after the mini-test |
| `cards[].extra` | no | tip or source, shown small under the answer |
| `cards[].figure` | no | an SVG of `figures/`, same as the course; the path is relative to `cards.json`, not to the current folder |
| `cards[].figure_side` | no | `front` (the figure is the question) or `back` (default) |

The `course_id` should not contain the learner's real name when the deck may be shared;
a nickname or "learner" will do. Build: `build_deck.py cards.json out.apkg`.
