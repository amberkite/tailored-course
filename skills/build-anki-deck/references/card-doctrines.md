# Card doctrines: Cloze, Reversed, Image Occlusion, mnemonics

Detail moved out of `SKILL.md` to keep it short. Read the section for the card type you are about to generate. The type table and the special cases stay in `SKILL.md`.

## Cloze doctrine (rigorous use)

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

## Reversed doctrine (generic two-way cards, outside languages)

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

## Image Occlusion doctrine (diagrams, anatomy, maps)

Generated as **Basic + image** (NOT the Image Occlusion Enhanced add-on, which requires installation on the user's side). 100% compatible with vanilla Anki desktop and mobile. See `scripts/image_occlusion.py`.

**Target cases**: anatomy, maps, electrical diagrams, botany, parts of a painting, mechanics, annotated org charts.

**Needs image input.** Both levels read the image with the agent's vision. Without image input, offer no Image Occlusion at all (neither level 1 nor 2): use Basic or Cloze on typed text.

**Generation mode - Level 1 (manual) or Level 2 (semi-automatic)**:
- **Level 1 - Manual**: the user supplies the image and describes the zones in text ("hide the heart, the liver, the kidneys"). The skill positions the masks with native vision.
- **Level 2 - Semi-automatic**: the skill detects annotations already on the image (labels, arrows, numbers) and proposes the zones. The user validates in Phase 2.
- **Level 3** (pure automatic detection without annotations): **not implemented** (false-positive risk too high).

**Anti-patterns**:
- More than 15 elements to mask per image -> split into several images
- Low-resolution image -> unreadable masks
- Pure text disguised as an image (use Cloze or Basic instead)

## Mnemonics doctrine (memory aid on the back)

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
