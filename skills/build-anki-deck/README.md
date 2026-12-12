<p align="center"><b>English</b> · <a href="README.fr.md">Français</a></p>

# build-anki-deck

An agent skill that turns a study document (course notes, book, handout, photo of a notebook) or a topic into a structured Anki deck, with a clean 4-level hierarchy, a PDF review plan and multilingual card support.

```mermaid
flowchart LR
    A["Source file<br/>or topic"] --> B["Framing<br/>3 + 2 questions"]
    B --> C["Estimate<br/>number of cards"]
    C --> D["Sample<br/>5-10 cards to validate"]
    D --> E["Anki deck<br/>.apkg"]
    D --> F["Review plan<br/>PDF"]
```

## What it produces

From a source file (PDF, DOCX, PPTX, EPUB, photo) **or** a written topic:

1. 🃏 **An Anki `.apkg` file** - one deck with nested sub-decks (Subject, Source, Chapter, Section).
2. 📅 **A PDF review plan** - summary sheet plus a dated calendar or a sequential list, depending on whether an exam date is given.
3. 🧾 **A TSV study plan** - technical, for debugging.

> [!NOTE]
> The delivered ZIP contains **APKG + PDF** only (the TSV stays out of it).

## Who it is for

- School and university students, with or without an exam date.
- Adults in professional training, certification candidates (finance, IT, medicine, language exams...), or anyone learning for pleasure.
- Anyone who wants a deck that is pedagogically structured rather than a dump of flat cards.

## Main features

| Aspect | Behaviour |
|---|---|
| **Scope** | The whole document is processed, never silently reduced. Edition paratext (copyright, dedication, index) is ignored and listed. |
| **Framing** | 3 mandatory questions (profile, goal, level) plus 2 conditional ones (deadline, source language). |
| **Estimate** | A number of cards announced before calibration, broken down by category of atomic units. |
| **Multilingual** | Source language different from the user's: 3 strategies (learn the language, learn the subject, hybrid). |
| **Card types** | Basic, Cloze (max 5 blanks), Reversed (strict bijection), VocabL2 (both directions + native Anki TTS), PhraseL2 (listening + production), Image Occlusion. |
| **Hierarchy** | `<Subject+Level> :: <Source> :: <Chapter> :: <Section>`. |
| **Tags** | `Type::`, `Bloom::`, `Topic::`, `Page::`, `Exam::`, `Lang::`. |
| **Review plan** | A4 landscape PDF, always generated, adaptive with or without an exam date. |

## How to use it

Ask your agent for flashcards, an Anki deck or help memorising a chapter. The agent loads `SKILL.md`, frames the work with a few short questions, shows a cost estimate and a sample of 5-10 cards for validation, then generates the full deck and the PDF plan. Import the `.apkg` into Anki (double-click or drag and drop) and follow the plan.

## Install the Python dependencies

To get the skill itself, the simplest way is the zip of the latest release: see
**[Install](../../docs/install.md)** (every agent, macOS, Windows, Linux, common problems).

<details open>
<summary><b>Install and check</b></summary>

<br>

Use a virtual environment:

```bash
cd build-anki-deck
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

or, without a virtual environment: `pip install --user -r requirements.txt`. Python 3.10 or later.

On Windows (PowerShell), use the `py` launcher:

```powershell
cd build-anki-deck
py -m venv .venv; .venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
```

To put the skill in your agent's skills folder (Claude Code, OpenCode, Codex, Gemini CLI, Cursor,
Copilot or any other agent), see [Use with your agent](../../docs/agents.md).

Check the install: every script has a self-test.

```bash
for s in build_deck build_apkg extract_content image_occlusion pdf_plan review_plan tag_utils; do
  python3 scripts/$s.py --autotest
done
```

```powershell
foreach ($s in 'build_deck','build_apkg','extract_content','image_occlusion','pdf_plan','review_plan','tag_utils') {
  py scripts\$s.py --autotest
}
```

</details>

## Manual run (without an agent)

```bash
python3 scripts/build_deck.py \
    --input cards.json \
    --output-dir ./anki-output \
    --output-name "MySubject_MySource" \
    --exam-date 2027-06-15      # optional
```

On Windows, `py scripts\build_deck.py --input cards.json --output-dir .\anki-output --output-name MySubject_MySource`.

`cards.json` must follow `scripts/cards.schema.json`; the format is detailed in `references/card-templates.md`.

## Layout

<details>
<summary><b>Files of the skill</b></summary>

```
build-anki-deck/
├── SKILL.md                 # agent instructions (entry point)
├── README.md, README.fr.md  # this file, in English and French
├── CHANGELOG.md, ROADMAP.md, LICENSE, requirements.txt
├── references/              # pedagogy references (English)
│   ├── wozniak-rules.md
│   ├── card-templates.md
│   ├── subject-pedagogy.md
│   ├── bloom-by-subject.md
│   ├── subject-taxonomy.md
│   ├── volume-estimation.md
│   ├── iterative-generation.md
│   ├── review-plan.md
│   └── anki-desktop-settings.md
├── scripts/
│   ├── build_deck.py        # orchestration + main()
│   ├── build_apkg.py        # Anki models and note building (library)
│   ├── pdf_plan.py          # PDF review plan
│   ├── review_plan.py       # dated plan computation (pure module)
│   ├── tag_utils.py         # slug and tag helpers (pure module)
│   ├── extract_content.py   # PDF, DOCX, PPTX, EPUB to JSON text
│   ├── image_occlusion.py   # masked image pairs
│   └── cards.schema.json    # validation of the input JSON
└── assets/card_styles.css   # shared card styles
```

</details>

## Known limits

- The text printed in the review-plan PDF (labels, weekday names, warnings) is French. Cards, tags and all documentation are language-neutral or English. Localising `pdf_plan.py` and `review_plan.py` is listed in [`ROADMAP.md`](ROADMAP.md).
- The JSON field names (`matiere_niveau`, `chapitre`, `trad_fr`, `phrase_fr`...) are historical identifiers of the format: `*_fr` means "the learner's native language".
- EPUB: read with the standard library (EPUB 2/3, spine order); DRM-protected books cannot be read.
- Image Occlusion: levels 1 (manual) and 2 (semi-automatic) only.
- No merge into an existing deck: regenerate the whole deck to add a chapter.
- No empirical quality feedback: the skill cannot tell whether its cards turn out to be good in practice.

## Credits

Inspired by Piotr Wozniak's formulation rules (SuperMemo) - see `references/wozniak-rules.md`. Anki files are generated with [genanki](https://github.com/kerrickstaley/genanki) by Kerrick Staley. MIT licence.
