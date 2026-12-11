# Anki card templates

Reference for the card structures this skill generates. Six templates are defined: Basic, Cloze, Reversed, Vocabulary L2, Phrase L2, and Image Occlusion (= Basic + masked image).

The JSON field names (`matiere_niveau`, `chapitre`, `mot_l2`, `trad_fr`, `exemple_fr`, `phrase_fr`...) are historical identifiers of the format: `matiere_niveau` = subject + level, `chapitre` = chapter, and every `*_fr` field holds the **learner's native language (L1)**, whatever it is.

---

## Intermediate JSON schema

Before calling `build_deck.py`, cards are saved in a JSON file with this structure (formal schema: `scripts/cards.schema.json`):

```json
{
  "deck_name": "History - World War II",
  "matiere_niveau": "History Year 10",
  "source": "Course notes",
  "cards": [
    {
      "type": "basic",
      "front": "Which country started the Second World War?",
      "back": "Nazi Germany, by invading Poland (1 September 1939).",
      "tags": ["Type::Basic", "Bloom::Remember", "Topic::WWII"],
      "source_ref": "Course notes ch. 7, p. 142",
      "chapitre": "Ch 7 - The war in Europe",
      "section": "Outbreak"
    },
    {
      "type": "cloze",
      "text": "The Battle of Stalingrad ended in {{c1::February 1943}} with the victory of {{c2::the USSR}}.",
      "extra": "A major turning point on the Eastern Front.",
      "tags": ["Type::Cloze", "Bloom::Remember", "Topic::WWII"],
      "source_ref": "Course notes ch. 7, p. 156",
      "chapitre": "Ch 7 - The war in Europe",
      "section": "Eastern Front"
    },
    {
      "type": "reversed",
      "front": "Wehrmacht",
      "back": "Armed forces of the Third Reich (army, navy, air force).",
      "tags": ["Type::Reversed", "Bloom::Remember", "Topic::WWII"],
      "chapitre": "Ch 7 - The war in Europe",
      "section": "Vocabulary"
    },
    {
      "type": "vocab_l2",
      "mot_l2": "der Schmetterling",
      "trad_fr": "the butterfly",
      "exemple_l2": "Im Garten flattern viele Schmetterlinge.",
      "exemple_fr": "Many butterflies flutter in the garden.",
      "categorie": "masculine noun",
      "genre": "der (m)",
      "target_lang": "de-DE",
      "tags": ["Type::VocabL2", "Bloom::Remember", "Lang::de-DE"],
      "chapitre": "Unit 5 - Nature",
      "section": "Animals"
    },
    {
      "type": "image_occlusion",
      "image_question_path": "img/cell_masked.png",
      "image_answer_path": "img/cell_original.png",
      "image_question_filename": "cell_masked.png",
      "image_answer_filename": "cell_original.png",
      "label": "Mitochondrion",
      "question": "Which organelle is hidden?",
      "tags": ["Type::ImageOcclusion", "Bloom::Remember", "Topic::Cell"],
      "chapitre": "Ch 2 - The cell",
      "section": "Organelles"
    }
  ]
}
```

`scripts/image_occlusion.py` prints all four image keys of an image-occlusion card. Each card also takes `matiere_niveau`, `source`, `chapitre`, `section` to override the top-level values; `source_ref` is the detailed reference printed on the card (a `p. 142` inside it produces the `Page::p142` tag automatically).

---

## Template 1: Basic

**Anki structure**:
- Fields: `Front`, `Back`, `Source`, `Tags` (automatic)
- Templates:
  - Front: `{{Front}}`
  - Back: `{{Front}}<hr id=answer>{{Back}}<br><br><small style="color:#888">{{Source}}</small>`

**Use**: simple definitions, short single-answer questions, conjugation.

**Example**:
- Front: "Capital of Bolivia?"
- Back: "Sucre (constitutional capital); La Paz (seat of government)."

---

## Template 2: Cloze

**Anki structure**:
- Fields: `Text` (with `{{c1::...}}` syntax), `Extra`, `Source`, `Tags` (automatic)
- Standard Anki Cloze template (built in).

**Use**: facts in a context, dates, formulas, names in a sentence, short lists with a mnemonic.

**Example**:
- Text: "Photosynthesis takes place in the {{c1::chloroplasts}}, which contain {{c2::chlorophyll}}."
- Extra: "Green pigment that absorbs light."

**Rule**: several `c1::`, `c2::` in one sentence make a multi-blank note (Anki generates one card per number). Avoid unless the concepts are strongly linked. For independent cards, use separate sentences.

---

## Template 3: Reversed (Basic + Reverse)

**Anki structure**: same as Basic but with **two generated cards**:
1. Front -> Back
2. Back -> Front

**Use**: bidirectional vocabulary, terminology, person/work pairs.

**Warning**: do not enable reversed when the reverse direction is ambiguous (a word can have several translations). Prefer one-way Basic in that case.

---

## Template 4: Vocabulary L2

**Anki structure**:
- Fields: `MotL2`, `TradFR`, `ExempleL2`, `ExempleFR`, `Categorie`, `Genre`, `Source`, `Tags`
- Templates (2 generated cards):
  - **Card 1 - L2 -> L1**:
    - Front: `{{MotL2}}` + (if present) `<i>({{Genre}})</i>` + native TTS
    - Back: the word, the translation, the example in L2 with TTS and its translation, category and source
  - **Card 2 - L1 -> L2**:
    - Front: the translation + (if present) the L1 example sentence as a hint
    - Back: the L2 word with TTS, gender, then the L2 example with TTS

**Language notes**: for German, `Genre` holds `der`/`die`/`das` (+ plural where relevant); for Spanish, `el`/`la`; for English, `Genre` is usually empty and `Categorie` says noun/verb/adjective. Always set `target_lang` (BCP-47, e.g. `de-DE`): without it the build warns and defaults to `en-US`.

---

## Template 5: Image Occlusion (built as Basic)

**Anki structure**:
- Fields: `Question`, `ImageQuestion`, `Answer`, `ImageAnswer`, `Source`
- Templates:
  - Front: `{{Question}}<br>{{ImageQuestion}}`
  - Back: `{{Question}}<br>{{ImageQuestion}}<hr id=answer><b>{{Answer}}</b><br>{{ImageAnswer}}<br><br><small>{{Source}}</small>`

**Generation pipeline**:
1. Load the original image.
2. For each label (manual, or detected from the image by the agent's vision), compute the bounding box.
3. Generate two variants with `scripts/image_occlusion.py`:
   - **ImageQuestion**: image with a grey rectangle (#888888) covering the label, with a thin border so it is visible.
   - **ImageAnswer**: untouched original image.
4. Include both images in the `.apkg` media (genanki handles this through `package.media_files`).

**Advantage**: 100% compatible with vanilla Anki, no add-on required.

**Limit**: no interactive zone (the learner sees where the hidden area is, not its content). Where progressive reveal matters, the Image Occlusion Enhanced add-on would be better - this skill accepts the trade-off for portability.

---

## Template 6: Phrase L2 (listening + production)

**Anki structure**: fields `PhraseL2`, `PhraseFR`, `Note`, `Source`; two cards.
- **Listening**: front = `{{tts es_ES:PhraseL2}}` alone; back = L2 sentence, L1 meaning, note.
- **Production**: front = `{{PhraseFR}}` + `{{type:nc:PhraseL2}}` (typed or dictated; accent-insensitive); back = comparison, audio, note.

**Use**: spoken language, from intermediate level. One card = one useful sentence in a situation, ready to say.

```json
{"type": "phrase_l2", "phrase_l2": "Somos seis en bici: ¿tendrían sitio para plantar tres tiendas esta noche?",
 "phrase_fr": "There are six of us on bikes: would you have room to pitch three tents tonight?",
 "note": "", "target_lang": "es_ES", "tags": ["Type::Phrase", "Bloom::Apply"]}
```

---

## Shared CSS (applied to all templates)

See `assets/card_styles.css`. Characteristics:
- System sans-serif font, 18-20 px (readable on mobile and desktop).
- Light background (#fafafa), near-black text (#1a1a1a).
- Code and formulas in monospace.
- Discreet front/back separator (`<hr id=answer>`).
- `<small>` for the source, grey (#888).
- Anki dark-mode compatible (`prefers-color-scheme` media query).
