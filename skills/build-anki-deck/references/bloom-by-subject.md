# Bloom's taxonomy applied to Anki

Guide for generating cards by the 3 cognitive levels retained for flashcards: **Remember**, **Understand**, **Apply**. Covers the definition of each level, the typical mix per subject, adjustment by user profile, and concrete generation heuristics from a source.

## Why a multi-level mix?

A deck made only of `Bloom::Remember` cards (pure memorisation) works for vocabulary and facts, but is **not enough for deep understanding and transfer** (applying knowledge in a new situation).

**What the evidence says, and what it does not.** One line of research supports mixing levels in
retrieval practice. Agarwal (2019, *Journal of Educational Psychology*; two college laboratory
experiments and one 6th-grade classroom) found that fact questions improved a final fact test,
higher-order questions improved a higher-order test, and a mix of both helped on both kinds of test
(experiments 2 and 3). Checked on 2026-12-14 on the author's summary (retrievalpractice.org/blooms);
the article itself, its effect sizes and its DOI were not read: treat it as one study, not a consensus.

Two other reasons given for the mix are **design choices of this skill**, not research findings:
- cards of several levels on one notion give the same fact more than one way back into memory;
- variety keeps a daily review less monotonous.

This is what a good teacher does: alternate recall, questioning and exercise. The skill reproduces that rhythm.

---

## The 3 levels

### `Bloom::Remember`

**Task**: restate a fact, term, date or formula. Pure memorisation.

**Typical card format**:
- Short Basic: "Capital of Bolivia?" -> "Sucre / La Paz"
- Cloze on a fact: "The Battle of Waterloo took place in {{c1::1815}}."
- VocabL2: word <-> translation
- Reversed: term <-> definition

**Characteristic**: the answer is **unique and closed**. No interpretation.

### `Bloom::Understand`

**Task**: explain **why** or **how**, distinguish, classify, give the meaning of a concept in context.

**Typical card format**:
- Discrimination question: "Difference between *ser* and *estar* in Spanish?"
- Causal question: "Why does photosynthesis take place in chloroplasts?"
- Interpretation question: "What does *stakeholder management* mean in a strategic context?"
- Cloze on a rule: "A {{c1::cloze}} keeps the context of associative memory - that is its edge over an isolated Basic."

**Characteristic**: the answer is no longer just a fact, it is a **short explanation** (1-3 sentences).

### `Bloom::Apply`

**Task**: use knowledge in a **new context**. Active production, transfer.

**Typical card format**:
- Sentence to produce: "Translate: 'Maria is jealous because her sister got more presents.'" -> use of the vocabulary item in a built context
- Mini-problem: "A car drives at 90 km/h for 2 h 30. Distance covered?"
- Transfer question: "On a team project that is late, how do you apply Drucker's principle on prioritisation?"
- Application of a grammar rule: "Put this sentence in the past perfect using a modal."

**Characteristic**: the answer requires a **transformation** or a **production**. It is the most demanding level for Anki, and the most valuable for learning.

---

## Typical Bloom mix per subject

Reference proportions for a "balanced" deck in each subject. The mix is adjusted by user profile (next section).

| Subject | `Remember` | `Understand` | `Apply` |
|---|---:|---:|---:|
| Modern languages (vocabulary-dominant) | 60% | 25% | 15% |
| Modern languages (grammar-dominant) | 35% | 40% | 25% |
| History | 50% | 35% | 15% |
| Geography | 60% | 25% | 15% |
| Biology | 40% | 40% | 20% |
| Chemistry | 35% | 35% | 30% |
| Physics | 30% | 35% | 35% |
| Mathematics | 25% | 35% | 40% |
| Literature | 40% | 40% | 20% |
| Philosophy | 30% | 60% | 10% |
| Economics / finance | 35% | 40% | 25% |
| Management / leadership | 30% | 45% | 25% |
| Computing / programming | 30% | 35% | 35% |
| Medicine (anatomy/physiology) | 50% | 30% | 20% |
| Medicine (clinical) | 25% | 35% | 40% |
| Law | 35% | 45% | 20% |
| General culture (leisure) | 70% | 25% | 5% |

**Reading**: for a Spanish course in vocabulary mode (a typical beginner textbook), a deck of 100 cards will hold about 60 `Remember` cards (vocabulary + facts), 25 `Understand` cards (rules, distinctions) and 15 `Apply` cards (translations, sentences).

---

## Adjustment by profile / goal (Phase 0)

The typical mix is **modulated** by the Phase 0 answers.

### By goal (Q2)

| Goal | Mix modulation |
|---|---|
| Exam / test | +10% to 15% on `Apply` (exams often test application). Proportional reduction of `Remember`. |
| Application at work | +15% on `Apply`, +10% on `Understand`. Strong reduction of `Remember`. |
| Passive understanding | +15% on `Understand`, focus on recognition and meaning. Reduction of `Apply`. |
| Pleasure / culture | Focus on `Remember` (70%+). Reduction of `Understand` and `Apply`. |

### By mastery level (Q3)

| Mastery level | Mix modulation |
|---|---|
| Beginner | +20% on `Remember` (foundations needed). Reduction of `Apply`. |
| Intermediate | Typical mix as is. |
| Advanced | +15% on `Apply`, +10% on `Understand`. Reduction of `Remember` (already acquired). |

### Combining modulations

Modulations add up. Example for an **adult preparing a finance certification (advanced, exam goal)** on a finance chapter:

- Finance base: 35 / 40 / 25
- Exam-goal modulation: +15% Apply, -15% Remember -> 20 / 40 / 40
- Advanced-level modulation: +15% Apply, +10% Understand, -25% Remember -> 0 / 50 / 50

-> Final mix: 0% Remember / 50% Understand / 50% Apply.

An advanced learner preparing an exam no longer memorises basic vocabulary: they consolidate understanding and application.

**Minimum floor**: never go below 10% on `Remember` (always a few reference cards) nor below 5% on `Understand`.

---

## Core principle: the base is untouchable

**Absolute rule**: the skill generates **100% of the atomic material extracted from the source**, whatever the target Bloom mix. This base is never truncated to fit proportions. Augmentation (complementary cards created by the skill) is **purely additive**: it is added on top of the base, never in its place.

This guarantee is non-negotiable. It protects the user from the skill "over-interpreting" and sacrificing course concepts to reach an ideal Bloom distribution.

### Mechanics in 3 phases

**Phase 1 - Extract and classify the base**:

The skill extracts every atomic concept of the source and classifies it by nature:
- Facts / definitions / vocabulary / dates -> `Remember`
- Rules / explanations / distinctions / causalities -> `Understand`
- Solved exercises / application examples / case studies -> `Apply`

Let B = (B_remember, B_understand, B_apply) be the actual mix of the base. Typical example for a vocabulary course: B = (80, 15, 5).

**Phase 2 - Compute the deficit against the ideal mix**:

Let I = (I_r, I_u, I_a) be the ideal mix (by subject + profile + goal), with I_r + I_u + I_a = 100%.

The computation is **anchored on the most abundant level in the base** (typically `Remember` for languages, `Apply` for maths). The target total follows:

```
Target_total = B_anchor / I_anchor

For each level X:
  Target_volume_X = Target_total x I_X
  Deficit_X = max(0, Target_volume_X - B_X)
```

Target augmentation = sum of deficits. **Never negative values** (a surplus on one level does not cause a reduction).

**Phase 3 - Proposal to the user (calibration, Phase 2)**:

The skill states explicitly:
- The volume of the base per level (will be generated 100%)
- The proposed augmentation per level (with pedagogical justification)
- The final total
- Three options: accept / refuse the augmentation / set a ceiling

The user decides. No choice touches the base.

### Augmentation ceiling (default)

To respect the "Stay within the source" practice (see `wozniak-rules.md`), a **soft ceiling of 30% of the base volume** applies by default.

If the target augmentation exceeds this ceiling, the skill alerts the user and offers:
- Stay at the ceiling (mix slightly off)
- Lift the ceiling to reach the exact ideal mix
- Set a lower ceiling

The ceiling is always adjustable by the user. The skill never applies one silently.

### Tag for augmentation cards

Cards produced by augmentation carry a distinctive tag:

```
Type::Augmentation
```

(in addition to their standard `Type::` tag.)

It lets the user:
- Tell at a glance what comes from the course and what is generated
- Filter or delete in bulk to return to the pure base
- Review augmentation cards separately (typically harder, being disconnected from the direct course context)

### Generating concretely from a limited base

If the extracted base covers some levels poorly (typical case: pure vocabulary with few direct `Understand` and `Apply` items), the skill may propose augmentation. Generation patterns per level:

#### `Understand` cards to build

From vocabulary, look for **points of cognitive friction**:

1. **Discriminations between close words**: if the vocabulary has *pedir* (to ask for) and *preguntar* (to ask), make a card "Difference between *pedir* and *preguntar* in Spanish?".
2. **Attached grammar rules**: if a word is marked with a gender (`el` / `la`), make a card on gender rules: "How can you tell whether a Spanish noun is masculine or feminine? Give the clues."
3. **Irregular plurals**: if a word has an irregular plural, make a card on the rule (or the exception).
4. **Categorisation**: "Among this list of 10 words, which are positive personality adjectives?"

#### `Apply` cards to build

From vocabulary, build **productive mini-tasks**:

1. **Translation of invented sentences**: "Translate into Spanish: 'My brother is jealous because I get a lot of pocket money.'"
2. **Gap sentences**: "Complete: 'Estoy ___ hoy porque no tengo ___.'" (feeling + noun from the vocabulary)
3. **Mini-dialogues to complete**: "You see a friend stressed before a test. What do you say, using 2 comforting expressions seen?"
4. **Reformulation**: "Reformulate this sentence with a synonym from the vocabulary: 'Él es muy listo.'"

---

## Concrete multi-level generation workflow

Steps applied by the skill **after** calibration (Phase 2) and **before** full generation:

1. **Identify the subject** (Phase 1) -> determine the reference mix.
2. **Read profile/goal/level** (Phase 0) -> modulate the mix.
3. **Count the atomic concepts** extracted from the source by potential Bloom level:
   - How many facts/definitions/vocabulary -> `Remember` potential
   - How many rules/distinctions/causalities -> `Understand` potential
   - How many solved exercises / application examples -> `Apply` potential
4. **Compare** with the target mix.
5. **If there is a deficit on `Understand` or `Apply`**:
   - Identify augmentation opportunities (rules above)
   - **Ask permission** from the user in Phase 2 with a clear announcement of the volume
6. **Generate all the cards** with their correct `Bloom::` tag.

---

## Bloom level tag

Each card carries **exactly one** `Bloom::` tag:

```
Bloom::Remember
Bloom::Understand
Bloom::Apply
```

Typical Anki searches:
- `tag:Bloom::Remember deck:"Spanish Year 9"` -> all pure-memorisation cards in Spanish
- `tag:Bloom::Apply` -> all transfer cards (final review before an exam)
- `tag:Bloom::Understand tag:Topic::Conjugation` -> all understanding cards on conjugation (all languages)

Combined with `Topic::`, this gives a **very powerful** filtering matrix for personalised review.

---

## Advanced variant: `Bloom::Discrimination`

For cards dedicated to **clearing confusions** between two close concepts (Wozniak rule 11 on interference), a specialised tag can be used:

```
Bloom::Discrimination
```

Technically a sub-case of `Understand`, but the dedicated filter lets you **review confusions intensively** before an exam. Examples: "Difference between mitosis and meiosis", "*ser* vs *estar* in Spanish", "Confounder vs mediator in statistics".

**Use sparingly** (5-15% of the `Understand` subtotal at most).
