---
name: build-anki-deck
description: >-
  Builds a pedagogically structured Anki deck (.apkg) and a PDF review plan from a source
  file (PDF, DOCX, PPTX, EPUB, photo) or a topic, adapted to the learner profile (student,
  adult in training, certification candidate, hobbyist). Trigger whenever the user asks for
  flashcards, Anki cards, revision sheets, a study deck or help memorising, or mentions
  preparing an exam, studying a chapter, or learning vocabulary or concepts, even without
  saying Anki. Génère un deck Anki (.apkg) et un PDF de plan de révision depuis un cours, un
  livre, une photo ou un sujet : à déclencher sur « flashcards », « cartes Anki », « fiches
  de révision », « deck d'étude », « aide à la mémorisation », « préparer un examen »,
  « mémoriser du vocabulaire ». Do NOT trigger when the user wants a full course (lessons,
  exercises, mock test) rather than a card deck.
license: MIT (see LICENSE in this folder)
compatibility: >-
  Any agent that can read files and run shell commands. Needs Python 3.10+ with
  requirements.txt (no browser). Reading a photo or a scanned page needs an agent
  with image input.
metadata:
  author: 'build-anki-deck contributors'
  version: '1.4.0'
  status: 'stable'
  scope: 'transverse'
  lang: 'en, fr'
  public: 'true'
  depends-on: ''
  io-consumes: 'document-source'
  io-produces: 'deck-anki, pdf-imprimable'
  requires-python: 'Pillow>=10, PyMuPDF>=1.23, genanki>=0.13,<0.14, jsonschema>=4.0,<5, python-docx>=1.0,<2, python-pptx>=1.0,<2, reportlab>=4.0,<5'
---

# build-anki-deck

Produces Anki decks of real pedagogical quality, **adapted to the user's profile and goal**, from a course, an article, a topic, or a mix of the three.

**Conventions in this file.**
- Script paths are relative to **this skill's directory** (for example `scripts/build_deck.py`, relative to this skill's directory). Resolve them against the folder where this `SKILL.md` lives.
- Outputs go to the user's **working directory** (default `./anki-output/`), never inside the skill folder.
- "Ask the user" means: put the question, with its options, in plain text, or use the question tool your environment provides if it has one. Wait for the answer.
- Python dependencies: `requirements.txt`, installed in a virtual environment or with `pip install --user -r requirements.txt`. Check with `python3 scripts/build_deck.py --autotest`.
- Reply to the user in their own language. Cards are written in the language of the learning goal (see Phase 0 bis).
- **Any agent.** This skill follows the open Agent Skills format and names no tool of a particular agent; it needs to read files and run `python3`. Fallbacks, said once to the user: no question tool, ask the questions as a numbered list in one message with lettered options and the default marked; no image input, ask the user for the text of a photo or scanned page (or a text PDF), and do not offer Image Occlusion level 2; no shell, the deck cannot be built: say so and stop after the calibration (Phase 2) rather than describe a file that does not exist.

## Target audience

The skill serves **every profile**: pupils (primary, secondary, higher education), adults in professional training, certification candidates (finance, accounting, medicine, IT, driving theory...), leisure learners (languages, culture, hobbies).

The orchestration automatically adapts **vocabulary, density, style of examples, mix of card types and the presence of mnemonics** to the detected profile.

---

## Mandatory workflow - 4 phases

### Phase 0 - Framing (mandatory on every invocation)

**Before reading the source content**, the skill asks 3 framing questions (+ 1 conditional if relevant). The answers drive everything that follows.

**Q1 - User profile**:
- Primary pupil (6-12, ask the year)
- Secondary pupil (12-18, ask the year)
- Higher-education student (18+, ask the year and field)
- Adult - professional training / application at work
- Adult - preparing a certification / a specific exam
- Adult - leisure learning / culture / curiosity

**Q2 - Concrete goal**:
- Exam / test (deadline if known) -> triggers Q4
- Practical application (at work, in a project)
- Passive understanding (read/listen better in the language/domain)
- Pleasure, general culture, exploration

**Q3 - Current mastery of the subject**:
- Beginner (discovering, needs definitions)
- Intermediate (knows the basics, consolidating)
- Advanced (masters it, refining and specialising)

**Q4 - Deadline** (only if Q2 = exam/test):
- Exact date as `YYYY-MM-DD`
- A label if there is no exact date (e.g. `Midterm-May-2027`)
- Skip if the user prefers not to say

If Q4 is given: the skill generates a dated review plan (see "Review plan with a deadline" below) and adds an `Exam::<label>` tag to every card of the deck.

**Pre-inference allowed**: if the source clearly reveals the profile (a dated school textbook, a professional-journal article, a university handout with a course code, a recognised certification on the cover), the skill may **propose a pre-filled framing** and ask for quick confirmation instead of asking 3 blank questions. It never skips the framing phase.

**Optional storage**: if the user says they will make several decks with the same profile and the environment offers persistent memory, propose saving the profile. Never do it without explicit agreement.

#### Impact of the answers on generation

Q3 (mastery level) is the most structuring variable. It modulates **volume and difficulty at once**:

| Q3 level | Relative volume | Bloom mix (Remember/Understand/Apply) | Back-side density | Content policy |
|---|---:|---|---|---|
| **Beginner** | 100% (everything extracted) | 50/35/15 (+10-20% Remember over the subject mix) | Rich: complete definitions, context, gloss of technical terms | Everything is kept: concepts, illustrations, vocabulary, statistics, models, actions. Foundations must be laid. |
| **Intermediate** | ~60-70% | standard subject mix | Medium: concise definitions, context only for nuances | Concepts + models + key terms + statistics + actions. Redundant anecdotes are cut (1-2 per concept). |
| **Advanced** | ~30-40% | +15% Apply, +10% Understand, -25% Remember versus the subject mix | Dry: precise answer, little context | Quintessence: applicable models + advanced nuances (exceptions, edge cases) + transfers/actions. Basic vocabulary, illustrations and anecdotal statistics are cut. |

**Absolute rule**: Q3 never reduces the **scope** of the document (every chapter is processed) but it reduces the **extraction density** inside each chapter. The "untouchable base" rule applies to the content judged essential for the level: an advanced learner sees fewer cards, but the cards still cover the essence of the document.

**Mandatory figures in Phase 1**: before calibration, the skill announces **the estimated volume for the chosen Q3 level** and explains what is kept or cut. E.g. "For this book I project ~250 cards at intermediate level (vs ~380 for beginner or ~130 for advanced). At intermediate level I keep concepts, models and actions, but cut about 60% of the illustrative anecdotes." The user can then change Q3 or ask for an adjustment.

Other variables that depend on the framing:

| Variable | How Q1/Q2/Q3 influence it |
|---|---|
| **Style of examples** | Pupil -> daily life. Professional -> workplace situations. Leisure -> natural contexts. |
| **Detailed Bloom mix by subject** | See `references/bloom-by-subject.md` for the full table and modulations. |
| **Mnemonics** | Pupil + Beginner -> frequent. Professional + Advanced -> only for truly arbitrary lists. |
| **Dated review plan** | Q4 given -> automatic plan in the TSV + `Exam::<label>` tag |
| **Multilingual (language, direction, vocab L2)** | Conditional Q5, see Phase 0 bis below |

### Phase 0 bis - Conditional Q5 (multilingual case)

If the skill detects that the **source language differs from the user's language**, it asks a 5th conditional question:

> I detected that the source is in **<language>** while you work in <your language>. What is your main goal?
>
> - **A. Learn the language** (vocabulary/grammar of that language) -> bilingual Vocab L2 cards, both directions (L2->L1 and L1->L2)
> - **B. Learn the subject** (the content of the document; the language is just a vehicle) -> cards entirely in your language, I translate for you
> - **C. Both** (learn the subject while keeping the technical terms in the source language) -> cards in your language with mini VocabL2 cards for the key terms in <language>

**Behaviour per case**:

| Element | Case A (learn the language) | Case B (learn the subject in L1) | Case C (hybrid) |
|---|---|---|---|
| Main template | `vocab_l2` | `basic` / `cloze` in L1 | `basic` (L1) + `vocab_l2` for key terms |
| Vocabulary directions | **2 systematic directions** (L2->L1 and L1->L2 with a full L1 sentence hint on the front) | n/a | 2 directions for the vocab_l2 only |
| `target_lang` | source language | empty | source language on the vocab_l2 |
| TTS | enabled on the source language | no | on the vocab_l2 only |
| Bloom mix | modern languages (60/25/15 vocabulary, or 35/40/25 grammar) | that of the content domain | domain + 10% Remember for vocab_l2 |
| `Lang::<code>` tag | all cards | all cards (e.g. `Lang::en-US`) | differentiated per card |

**Case A - details on two-direction vocabulary cards**:

Each vocabulary entry produces **two complementary cards**:
- **L2 -> L1 card (recognition)**: front = L2 word + TTS. Back = L1 translation + L2 example sentence (with TTS) + L1 translation of the sentence.
- **L1 -> L2 card (active production)**: front = L1 word + L1 example sentence (in italics, **the hint**). The learner must produce both the L2 word AND the full L2 sentence. Back = L2 word + TTS + L2 sentence + TTS.

**Special case: words without an example sentence in the source.** In Phase 2 (calibration) the skill proposes:
> I found X vocabulary words without an example sentence in the source. A context sentence suited to the level would strongly reinforce memorisation and allow a solid active-production card. I can generate these sentences (tagged `Type::Augmentation`). OK?

Three user choices: **yes** (the skill generates), **no** (L1->L2 card without a sentence hint, just the word), **selective** (tick the list).

**"One direction only" option**: at the end of Phase 2, if the user says the volume is too high for their level, they may keep only the L2->L1 direction (passive recognition). The volume is then halved. Use for very low levels or a pre-learning cycle before active production.

### Phase 1 - Analysis of the source content

**Accepted inputs** (at least one required):
- **File**: PDF, DOCX, PPTX, EPUB, photo (notebook, board, book page).
- **Written topic**: subject + level (framed in Phase 0).

**Reading**:
- **Photos**: use the agent's native vision. If unreadable, or if the agent has no image input, ask for a clear photo or the typed text rather than guess.
- **PDF already in context**: read it directly. Otherwise use `scripts/extract_content.py`.
- **Scanned PDF (empty text)**: rasterise each page to PNG with PyMuPDF (`fitz`), then read with vision.
- **DOCX / PPTX / EPUB**: `scripts/extract_content.py` (`python-docx`, `python-pptx`, standard library for EPUB). Output is a JSON file with the text per page, slide or chapter.

**Detection to perform during the analysis**:

0. **Source language**: if it differs from the user's language, trigger Q5 (Phase 0 bis).
1. **Subject / domain**: drives the card heuristics (see `references/subject-pedagogy.md`).
2. **Hierarchical structure**: subject -> source -> source chapter -> sub-sections. Reuse the document's names **verbatim** ("Unit 2", "Chapter 7 - The French Revolution", "Reading 42 - Fixed Income").
3. **Atomic concepts**: each independently memorisable idea. One card = one concept (Wozniak rule 4).
4. **Unsolved exercises**: open exercises (questions without a visible answer key). See the policy below.
5. **Volume estimate**: approximate number of cards per chapter.

#### Policy on unsolved exercises

**Each time unsolved exercises are detected**, ask the user:

> "I detected <N> exercises without a visible answer key in the document (e.g. <2-3 examples>). Do you want me to solve them too and generate exam-type Q/A cards, or stick to the concepts of the theory course?"

Three choices:
- **No, concepts only**: the skill extracts the concepts used in the exercises (vocabulary, rules, formulas) but creates no exercise Q/A cards.
- **Yes, solve them**: the skill solves them as best it can and generates Q/A cards. **Flag the risk of error** and recommend a review by the user or a teacher before import.
- **Selectively**: show the list and let the user tick.

#### Policy on detected errors

The source may contain errors (factual, typographical, grammatical, a wrong answer to a solved exercise). The skill applies this rule:

- **Never a silent correction.** Changing it without saying so would betray the course: the learner would learn a version different from their material, creating interference with the teacher.
- **Flag it in Phase 2** (calibration): "I detected a possible error p.X: the course says Y, I think it is Z. What do you want on the card?"
- **The user decides**, with 3 options:
  - Keep the course's version (the skill respects the source)
  - Correct on the card (the learner learns the correct version)
  - Keep the course's version + add a "Probable correction: Z" note on the back (maximum pedagogical option)
- **Cases excluded from flagging**: regional spelling choices (US vs UK English, Portuguese from Brazil vs Portugal), old spellings used on purpose, an author's stylistic quirks. The skill respects these variations without flagging them.

#### Volume estimation heuristic (mandatory before Phase 2)

Before presenting the calibration, the skill produces a **figure for the final number of cards** according to the chosen Q3 level, announced **with a breakdown by category of atomic units** (concepts, models, facts, anecdotes, vocabulary, actions). The user can then adjust the level, move a category slider, or ask for a time envelope.

**Load `references/volume-estimation.md`** for the full detail: the 5 calculation steps, coefficients per level (Beginner/Intermediate/Advanced), multi-level Bloom factor (x1.15), multilingual factor by case A/B/C, alternative modes ("time envelope" with a deadline, "vocabulary-dominant" if more than 70% vocabulary is detected), and the soft pedagogical ceiling at 500 cards (non-blocking alert).

### Phase 2 - Calibration (sample of 5-10 cards)

Always produce a **sample of 5 to 10 representative cards** before full generation. The sample must cover:
- At least 1 card of each type that will be used.
- At least 1 card on an easy concept and 1 on a hard concept (Bloom gradient).
- 1 mnemonic or tip if the subject lends itself and the profile justifies it.

**Show the sample as a table** in the chat, with columns: `No.`, `Type`, `Front`, `Back`, `Tags`, `Source`.

Then ask the user:
> "Sample above. Any adjustments on tone, level of detail, mix of types, focus? Otherwise I generate the full deck."

Wait for explicit or implicit validation ("go", "ok") before Phase 3.

### Phase 3 - Full generation

#### Iterative mode for long documents

**Trigger**: as soon as one of these 2 criteria is crossed, switch to iterative mode:
- Estimated volume > **150 cards** (beyond it the JSON no longer fits without truncation)
- OR **more than 5 chapters** detected (beyond it narrative consistency degrades without checkpoints)

Below both thresholds: single-turn mode (everything in one generation).

**Principle**: 1 chapter = 1 batch (except a short chapter that can merge, or a chapter of more than 80 cards that splits by section). Strict ceiling: **80 cards generated at once**. State persisted in `anki_build_state/<session_id>/` in the working directory (resumable after an interruption). User validation between batches through a short summary (not the raw JSON). Final merge into ONE `.apkg`.

**Load `references/iterative-generation.md`** for the full detail: state structure (`state.json`), resuming after an interruption, batch size, examples of presentation between batches, anti-patterns.

#### Generation (single-turn mode or end of iterative mode)

Once the calibration is validated (and, in iterative mode, all batches generated):

1. Produce **all the cards** as JSON (schema in `references/card-templates.md` and `scripts/cards.schema.json`). Each card must carry:
   - `matiere_niveau` (string, required): level 1 = subject + level. E.g. `"Spanish Year 9"`, `"Leadership"`, `"Finance L1"`.
   - `source` (string, required): level 2 = the material. E.g. `"Textbook Unit 2"`, `"HBR (1998)"`, `"Drucker - Effective Executive"`.
   - `chapitre` (string, required): level 3 = editorial unit inside the source. E.g. `"Unit 2"`, `"What Makes a Leader"`, `"Ch 3 - Know your time"`.
   - `section` (string, optional): level 4. E.g. `"Character adjectives"`, `"Self-Awareness"`. Falls back to `"Main content"` if absent.
   - `target_lang` (string, required for vocab_l2 and phrase_l2): BCP-47 code `es-ES`, `en-US`, `de-DE`, `it-IT`...
   - `tags` (array of strings): functional tags - `Type::X`, `Bloom::X`, 1-4 `Topic::X`, `Page::pN` if applicable, `Type::Augmentation` for augmentation cards.

2. Save the JSON in the working directory, e.g. `./cards_<project>.json`.

3. Run the build script (produces **ONE** `.apkg` holding all the uploaded material):

```bash
python3 scripts/build_deck.py \
    --input ./cards_<project>.json \
    --output-dir ./anki-output \
    --output-name "<SubjectSlug>_<SourceSlug>" \
    --exam-date YYYY-MM-DD       # optional, only if Q4 was given in Phase 0
```

(`scripts/build_deck.py` is relative to this skill's directory; use its absolute path when your shell is elsewhere.)

The script produces:
- **One `.apkg`** named `<output-name>.apkg`, holding **all the uploaded material** in a clean 4-level Anki hierarchy `<Subject+Level> :: <Source> :: <Chapter> :: <Section>`.
- A study-plan TSV `<output-name>_plan_etude.tsv`. With `--exam-date`, the TSV gains the columns `date_intro_debut`, `date_intro_fin`, `bloc_cram` (see `references/review-plan.md`).
- A PDF review plan `<output-name>_plan_revision.pdf` (always; adaptive with or without a date).
- With `--exam-date`: the tag `Exam::<label>` on every card.

**`.apkg` naming convention**:
- Format: `<SubjectSlug>_<SourceSlug>.apkg` (ASCII-safe, underscores). E.g. `Spanish_Y9_TextbookUnit2.apkg`, `Leadership_HBR1998_WhatMakesLeader.apkg`, `Finance_L1_Reading42.apkg`.
- `SubjectSlug` = slug of Anki level 1; `SourceSlug` = short slug identifying the material.
- Keep this naming stable from one upload to the next: it lets the user find their decks. For one course uploaded chapter by chapter, keep the **same SubjectSlug** and **same SourceSlug** so Anki groups everything under the same parent.

4. **Zip the delivery**: the user's ZIP contains **APKG + PDF only**. The TSV is a technical by-product and is **not** put in the ZIP:

```bash
cd ./anki-output && zip <output-name>_Pack.zip <output-name>.apkg <output-name>_plan_revision.pdf
```

The PDF is **always generated** (adaptive mode): with an exam date = summary sheet + dated calendar + cram plan; without a date = summary sheet + sequential list of sections with a cumulative day count.

5. **Hand the files to the user**: tell them the paths of the ZIP and of the PDF (and open or attach them if your environment can). In the text answer, list the ZIP contents (table: file / size / role) and the key metrics (number of notes, estimated duration, Bloom mix obtained).

6. Give 3-5 lines of Anki usage advice (pace, where to download a TTS voice if not installed, and the "Maximum interval" setting if the exam is close). For the Anki desktop options themselves see `references/anki-desktop-settings.md`.

---

## Anki deck naming scheme (4 clean levels)

```
<Subject + Level> :: <Source> :: <Chapter> :: <Section>
```

| Level | Role | Examples |
|---|---|---|
| 1 | **Subject + Level** (groups decks by domain) | `Spanish Year 9`, `Math Year 10`, `Leadership`, `Finance L1`, `Anatomy M1` |
| 2 | **Source** (the physical material) | `Textbook Unit 2`, `HBR (1998)`, `Drucker - Effective Executive`, `Lecture podcast` |
| 3 | **Chapter** (editorial unit of the material) | `Unit 2`, `What Makes a Leader`, `Ch 3 - Know your time`, `Ep 428 - Goleman` |
| 4 | **Section** (sub-section inside the chapter) | `Character adjectives`, `Self-Awareness`, `Time as a resource`, `Segment 2` |

**Strict semantic logic**: the Source is the MATERIAL (the book, the textbook, the podcast); the Chapter is a UNIT INSIDE that source. **Never** mix the two in one level (not "Drucker EffectiveExecutive Ch3" at level 2 - it is `Drucker - Effective Executive` then `Ch 3 - Know your time`, separate).

**Benefit**: incremental feeding is logical. If you upload `Ch 3` today and `Ch 4` tomorrow, Anki groups both automatically under `Drucker - Effective Executive`, which appears once.

**Alphabetical sorting in Anki**: the decks `Spanish Year 9`, `Spanish Year 10`, `Spanish Year 11` stay close in the Anki tree. Keeping the same `Subject + Level` naming from year to year is essential.

**No Pomodoro chunking of the hierarchy**: Anki handles pace through the "New cards per day" setting (20 by default). No need to split a 36-card section into `Part 1/2` + `Part 2/2` - Anki will present 20 new cards on day 1 and 16 on day 2.

**Missing level 4** (a document without explicit sections, e.g. a short memo): the skill **proposes a thematic split in Phase 2** from the content and the user validates. Fallback: a single section `"Main content"`. Consistency beats local optimisation (always 4 levels).

**Long documents** (a whole book, a dense handout, a podcast series): **the skill NEVER reduces the scope the user supplied.** If the user uploads 9 chapters, the skill processes the 9 chapters and produces ONE `.apkg` holding them all. The user must not have to split the document by hand.

**Processing mechanics**:
- The skill extracts the document's structure itself (table of contents, EPUB navigation, PDF outline) in Phase 1.
- It processes **chapter by chapter internally** to manage volume without saturating the conversation context.
- All chapters are merged into one final `.apkg` by `build_deck.py`.
- Before the mass generation, the calibration sample (Phase 2) covers 2-3 representative chapters with a few cards each, for user validation.

**Scope versus paratext**: the skill processes all the **pedagogical content** of the document. It ignores edition paratext with no pedagogical value: title page, copyright, dedication, automatic table of contents, acknowledgements, raw bibliographic references, index. These are not "content" to memorise. The skill lists explicitly what it ignores in Phase 1 for transparency.

**Announcement in Phase 1**: the skill announces the estimated total volume ("the book has 9 chapters + 1 appendix, estimate 250-400 cards"). The user may **ask in Phase 2** for a volume reduction if judged excessive ("cap at X cards per chapter", "keep only the main concepts"). But it is the user who asks, **never** the skill proposing to reduce the scope by itself.

---

## Simplified Anki tags

Each card carries **4 to 6 functional tags**, chosen to avoid redundancy with the deck hierarchy.

### Mandatory tags

1. **`Type::<CardType>`**: `Type::Basic`, `Type::Cloze`, `Type::Reversed`, `Type::VocabL2`, `Type::Phrase`, `Type::ImageOcclusion`. Gives the card format.
2. **`Bloom::<Level>`**: `Bloom::Remember`, `Bloom::Understand`, `Bloom::Apply` (and `Bloom::Discrimination`, see `references/bloom-by-subject.md`). Gives the cognitive level.
3. **`Topic::<theme>`** (1 to 4 per card): cross-cutting thematic taxonomy (see `references/subject-taxonomy.md`). Finds cards by topic regardless of the material - e.g. `tag:Topic::Conjugation-Present` finds all present tenses in Spanish, English, German.

### Conditional tags

4. **`Page::p<NNN>`**: page number of the material, if applicable (added automatically when `source_ref` contains "p. 142"). Allows targeted review before an oral test (`tag:Page::p142 OR tag:Page::p143...`).
5. **`Type::Augmentation`**: added on cards the skill generates beyond the extracted base (augmentation principle). Allows filtering or deleting them in bulk.
6. **`Exam::<label>`**: added if a deadline is given in Phase 0 (Q4). Label = date `YYYY-MM-DD` or a name (`Midterm-May-2027`). Lets the learner create an Anki Filtered Deck for intensive cram before the exam.
7. **`Lang::<BCP-47-code>`**: main language of the card's content. Allows cross-deck filtering (e.g. `tag:Lang::es-ES` = every card in Spanish across all decks). Added in the multilingual case (Q5 cases A / B / C).

### No redundancy with decks

Deliberately dropped: `Source::`, `Chapter::`, `Section::` - this information is already carried by the deck hierarchy; duplicating it in tags would be noise. To filter every card of a source or a chapter, use `deck:"Spanish Year 9::Textbook Unit 2"` in Anki.

### Naming rules

- **No spaces** (native Anki limitation): replace with hyphens or underscores -> `Topic::Conjugation-Present`, `Exam::Midterm-May-2027`.
- **Canonical convention** for `Topic::`: see the vocabulary in `references/subject-taxonomy.md`. Limit: 1-4 `Topic::` tags per card (beyond that it is noise).

---

## Review plan with a deadline

**Trigger**: Q4 of Phase 0 given (exam date known).

### Plan computation, enriched TSV content, Filtered Deck for cram

**Load `references/review-plan.md`** for the full detail:
- Computation of the dated plan (study start date, cram period D-7, emergency modes if the exam is too close)
- Enriched columns of the study-plan TSV (`date_intro_debut`, `date_intro_fin`, `bloc_cram`)
- "Pre-exam cram plan" block with specific Anki actions (D-7 to D-3, D-3 to D-1, exam day)
- Use of the `Exam::<label>` tag + an Anki Filtered Deck for intensive cram without touching the SRS

---

## Native Anki TTS (for Vocab L2 and Phrase L2 cards)

Foreign-language cards use Anki's **native text-to-speech** through the tag `{{tts <lang>:<Field>}}`. It is built into the templates by `make_vocab_l2_model(lang_code, suffix)`.

**Supported codes**: BCP-47 `es-ES`, `en-US`, `de-DE`, `it-IT`, `pt-PT`, and any other standard code. The Anki manual writes the code with an underscore (`it_IT`): `detect_target_lang` normalises the hyphen into an underscore. Detection comes from the explicit `target_lang` field (always set it) or, failing that, recognisable language tags; with neither, the build warns and defaults to `en-US`.

**Platform coverage**:
- iOS / macOS (AnkiMobile): native Apple voices, excellent quality.
- Windows: Microsoft voices (enable in Settings -> Language).
- Android (AnkiDroid): Google TTS engine (download the voice in the system settings).
- AnkiWeb: not supported (the tag is silently ignored).

**Always mention** these caveats in the final delivery.

---

## Card formulation rules

**Read `references/wozniak-rules.md` before the first generation** in a conversation. Rules 4 (atomicity), 5 (cloze for context), 7 (mnemonics for lists), 12 (unambiguous wording), 18 (sources) have the most impact.

### Choosing the card type

| Content | Recommended type |
|---|---|
| Simple definition ("What is X?") | Basic |
| Two-way vocabulary (word <-> translation) | VocabL2 (foreign languages) or Reversed |
| Date, formula, name inside a sentence | Cloze |
| List with a mnemonic acronym | Cloze (one blank per item) |
| Annotated diagram, anatomy, map | Image Occlusion |
| Quotation, famous theorem | Cloze or Basic |
| Conjugation (verb + form) | Basic + fine tags |
| A useful spoken sentence | Phrase L2 |

### Cloze doctrine (rigorous use)

Cloze is powerful but easy to misuse. The skill applies the following rules systematically.

**Target cases (use Cloze when)**:
1. **Series of statistics / figures** in one context sentence (e.g. *"In {{c1::1999}}, the services sector made up {{c2::50%}} of GDP, against {{c3::66%}} in 1995."*)
2. **Short ordered lists** (3-5 items) where order and number matter
3. **Quotations to complete** (memorable key phrases, short)
4. **Formulas / equations** with surrounding context (sciences, finance)
5. **Conjugations / declensions** inside a full sentence (languages)

**Anti-patterns**:
- A cloze on a word that is too obvious (*"The sky is {{c1::blue}}."*) -> ridiculous
- A cloze without surrounding context (*"{{c1::Wharton}}"*) -> no idea what to answer
- More than 5 blanks per card -> cognitive interference, frustration
- A cloze redundant with an existing Basic card -> useless duplication
- A cloze on an ambiguous word (3 possible answers)

**Technical rules**:
- **Max 5 blanks per card.** Beyond that, split or rethink as Basic.
- **The `Extra` field** (back only): a short explanation of *why this information matters* OR a mnemonic. **Not** a repetition of the cloze content.
- **Grouping blanks**: by default each blank becomes a separate Anki card. To group blanks to be revealed **together** (e.g. inseparable first and last name), use the **same number**: `{{c1::Adam}} {{c1::Grant}}`.
- **Minimum context**: the sentence around must be rich enough for the learner to at least identify the **type** of answer expected.

**Mandatory check before production**: for each envisaged Cloze, the skill asks itself "**Why does this content deserve a Cloze rather than a Basic?**". If the answer is not obvious (series of statistics / ordered list / quotation / formula / grammatical context), **go back to Basic**. The check is internal - no need to state it to the user - but it filters gratuitous clozes.

**Basic/Cloze mix per subject**: see `references/subject-pedagogy.md`.

### Reversed doctrine (generic two-way cards, outside languages)

The `Reversed` template generates **2 Anki cards per note** (Front->Back and Back->Front). Distinct from VocabL2 (structured fields + TTS + sentence hint). Reversed is generic: any bijective content can be reversed.

**Target cases**:
| Domain | Bijective example |
|---|---|
| Geography | Country <-> Capital, Flag <-> Country |
| History | Landmark event <-> Date |
| Sciences | Chemical symbol <-> Element |
| Anatomy | Organ <-> Main function |
| Art history | Famous work <-> Artist |

**Strict rule**: Reversed ONLY if the relation is **bijective AND cognitively symmetric**. Test both directions mentally: if one direction has no single obvious answer, **use Basic**.

**Anti-patterns**:
- Asymmetric definitions ("What is a giver?" has an answer, but "person who gives more" -> ?? has not a single one)
- Cause -> effect relations: the inverse is not symmetric
- Nuanced or contextual concepts

### Image Occlusion doctrine (diagrams, anatomy, maps)

Generated as **Basic + image** (NOT the Image Occlusion Enhanced add-on, which requires installation on the user's side). 100% compatible with vanilla Anki desktop and mobile. See `scripts/image_occlusion.py`.

**Target cases**: anatomy, maps, electrical diagrams, botany, parts of a painting, mechanics, annotated org charts.

**Generation mode - Level 1 (manual) or Level 2 (semi-automatic)**:
- **Level 1 - Manual**: the user supplies the image and describes the zones in text ("hide the heart, the liver, the kidneys"). The skill positions the masks with native vision.
- **Level 2 - Semi-automatic**: the skill detects annotations already on the image (labels, arrows, numbers) and proposes the zones. The user validates in Phase 2.
- **Level 3** (pure automatic detection without annotations): **not implemented** (false-positive risk too high).

**Anti-patterns**:
- More than 15 elements to mask per image -> split into several images
- Low-resolution image -> unreadable masks
- Pure text disguised as an image (use Cloze or Basic instead)

### Mnemonics doctrine (memory aid on the back)

**Target cases**:
1. Arbitrary lists to memorise in order (planets, rainbow colours, cranial nerves)
2. Abstract codes/sequences (formulas with no apparent logic)
3. Discriminating false friends (*its/it's*, *who/whom*, *ser/estar*)

**Strict format**: the mnemonic goes on the **back** of a Basic card, at the bottom, in a dedicated *"Tip"* box. **NEVER** a dedicated mnemonic card - the learner should try to retrieve WITHOUT the aid first; the mnemonic appears only in case of failure, as a visible help after the flip.

**Generation doctrine**:
- The skill offers a mnemonic on **at most 1 card in 10** (absolute sparing use)
- Q3 modulation: beginner -> frequent (1/8); intermediate -> moderate (1/12); advanced -> exceptional (1/20)
- Profile modulation: pupil -> frequent; professional/leisure -> sparing
- **NEVER** a mnemonic on a card that is already intuitive to memorise

**Anti-patterns**:
- A mnemonic more complex than what it helps memorise
- A generic, unmemorable mnemonic ("it's the M of Maison")
- Multiplying mnemonics -> the learner mixes them all up
- A mnemonic culturally specific to the generator (unmemorable for the learner)

### Special cases

**Vocabulary L2**: use the dedicated template (`vocab_l2`) with fields `mot_l2`, `trad_fr` (translation into the learner's language), `exemple_l2`, `exemple_fr`, `categorie`, `genre`, plus `target_lang`.

**Phrase L2** (`phrase_l2`, spoken language, intermediate level and above): a whole sentence, two cards. **Listening** = TTS audio alone on the front, sentence and meaning on the back. **Production** = L1 meaning on the front and a `{{type:nc:PhraseL2}}` field: the user types or dictates with the keyboard microphone (iOS), Anki compares ignoring accents; AnkiMobile's "Record Voice" serves shadowing. Fields: `phrase_l2`, `phrase_fr`, `note`, `target_lang` (Anki underscore format, `es_ES`). Prefer it over `vocab_l2` when the goal is to speak: the lexical approach learns ready-to-say chunks.

**Image Occlusion**: generate as Basic+image (Front = masked image; Back = original image). See `scripts/image_occlusion.py`.

---

## Heuristics by subject / profile

Read `references/subject-pedagogy.md` for the patterns specific to each subject (history, biology, languages, finance, leadership...).

---

## Special case: a topic alone (no file)

If the user supplies only a topic + level (Phase 0), **do not invent an arbitrary curriculum**. Procedure:

1. Ask the user to **specify the scope**: how many sessions/chapters, which precise points?
2. If the scope stays vague, propose a generic **concept tree** for the target level and ask for validation before producing cards.
3. In the Source field write: `Generic topic - level <X> - generated on <date>`.
4. State explicitly that the cards may not match exactly the curriculum in force in the user's country or region, and that a review by a teacher or a referent is advised.

---

## Anti-patterns

- **Wall-of-text cards**: back longer than 2 lines -> probably several cards to split.
- **Ambiguous questions**: reformulate or add context.
- **Cards without context**: "1969" -> bad card. "{{c1::1969}} - First man on the Moon" -> good card.
- **Vocabulary L2 without an example sentence**: always include a concrete sentence.
- **Tag overload**: Type + Bloom + 1-4 Topic are enough. No noise.
- **Image Occlusion forced** on an image without clear labels.
- **Skipping Phase 0**: never generate without framing the profile.
- **Skipping Phase 2 (calibration)**: never generate all the cards without a validated sample.

---

## References

- `references/wozniak-rules.md` - the 20 formulation rules in detail.
- `references/card-templates.md` - JSON schemas and Anki templates for each card type.
- `references/subject-pedagogy.md` - heuristics by subject (school and non-school).
- `references/bloom-by-subject.md` - Bloom mix per subject, modulation, augmentation rules.
- `references/subject-taxonomy.md` - canonical `Topic::` vocabulary.
- `references/volume-estimation.md` - volume estimation heuristic (Phase 1).
- `references/iterative-generation.md` - batch generation for long documents (Phase 3).
- `references/review-plan.md` - dated plan and pre-exam cram.
- `references/anki-desktop-settings.md` - setting an imported deck's options in Anki desktop (dedicated preset, Save to All Subdecks, collection-wide FSRS, sibling burying, Easy Days) and pitfalls of driving it by computer use. Load as soon as the user asks to configure the deck or have it configured.

## Scripts

All scripts take `--autotest` (builds a minimal case in a temporary folder, exit code 0).

- `scripts/extract_content.py` - text extraction from PDF/DOCX/PPTX/EPUB.
- `scripts/image_occlusion.py` - masking of labels on an image for IO cards.
- `scripts/build_deck.py` - **main script**. Produces ONE `.apkg` holding all the uploaded material in the clean 4-level hierarchy, plus the TSV and the PDF plan. No artificial chunking: Anki handles the learning pace. `--exam-date` generates a dated review plan.
- `scripts/build_apkg.py` - library of common functions (Anki models, build_note, CSS), imported by `build_deck.py`. Not a stand-alone command.
- `scripts/pdf_plan.py`, `scripts/review_plan.py`, `scripts/tag_utils.py` - libraries imported by `build_deck.py` (PDF plan, dated plan, tags and slugs).

## Assets

- `assets/card_styles.css` - shared CSS (readable on mobile, automatic dark mode).
