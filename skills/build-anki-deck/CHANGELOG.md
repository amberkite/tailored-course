# Changelog - build-anki-deck

## [1.5.0] - 2026-12-14
- **A corrected card no longer makes a duplicate.** A card may carry an `id` (and the file a `deck_id`): its note guid is then `guid_for(deck_id, id)`, so re-importing a corrected deck replaces the card and keeps its review history. Without an id nothing changes (the guid still depends on the text). Duplicate ids are refused. The autotest rebuilds a deck with a changed answer and checks the guid.
- **New `scripts/apkg_core.py`**, the generic part of writing an `.apkg`: stable ids, guids, writing with sorted media and fixed zip dates, reading back. It is the source of truth: `flow-tailored-course` keeps a pinned copy of it (one way to write a package, two skills).
- **markitdown measured, not adopted** for PDF: on a real 75-page course it lost every page break (the `Page::pNNN` tags need them), merged table columns and was about 20 times slower than PyMuPDF. The reasons are in the header of `extract_content.py`.

## [1.4.2] - 2026-12-14
- **The Bloom mix is sourced, or called a choice**: `references/bloom-by-subject.md` no longer says "cognitive-science research converges" without a source. It cites Agarwal (2019, one study: a mix of fact and higher-order retrieval questions helped on both kinds of final test) and calls the other two reasons (more ways back into memory, less monotony) design choices. A repository check (`scripts/check_claims.py`, in CI) now refuses a claim of research without an author and year or a DOI nearby.

## [1.4.1] - 2026-12-12
- **Header conforms to Agent Skills**: `metadata.requires-python` becomes `metadata.python-packages` (items separated by `; `, since some contain commas); `requirements.txt` stays the source of truth. A repository script (`scripts/check_frontmatter.py`, run in CI) checks the six specification fields, the name, the lengths and the string values.
- **Any agent**: without image input, no Image Occlusion is offered at all (levels 1 and 2 both read the image). `SKILL.md` is under 500 lines: the Cloze, Reversed, Image Occlusion and mnemonics doctrines moved to `references/card-doctrines.md`.
- Windows commands (`py`, PowerShell) in the README.

## [1.4.0] - 2026-12-12
- **Portable**: the procedure no longer depends on claude.ai. Script paths are relative to the skill directory, outputs go to the user's working directory, questions are asked in plain text or with whatever question tool the agent has. System-wide pip installs are no longer suggested (virtual environment or `pip install --user`).
- **Bilingual**: `SKILL.md` and all references are in English (`lang: [en, fr]`, triggers in both languages); `README.md` in English, `README.fr.md` in French. Reference files renamed in English.
- **Neutral examples**: personal and regional examples replaced by generic ones (Spanish, history, biology, a professional certification). No default target language is guessed any more: `vocab_l2` without `target_lang` warns and falls back to en-US. Card labels are English.
- **Tag vocabulary in English**: `Topic::` (was `Sujet::`), `Exam::` (was `Examen::`), `Bloom::Remember|Understand|Apply|Discrimination`. The PDF plan counts both spellings of Bloom levels. Existing model and deck IDs are unchanged, so decks already imported keep their review history.
- **EPUB really supported**: `extract_content.py` reads EPUB with the standard library (zip + HTML to text, spine order).
- **`--autotest`** on every script (builds a minimal case in a temporary directory, exit code 0).
- Fixes: `build_apkg.py` docstring (SHA-256, not MD5; library only, no stand-alone mode); one rule for the delivered pack (ZIP = APKG + PDF); neutral `ROADMAP.md`; author and licence holder renamed `build-anki-deck contributors`.

## [1.3.0] - 2026-12-11
- Anonymised for publication; Wozniak rules aligned with the 1999 original (20 rules in order and under their original titles, skill-specific practices in a separate section). MIT licence added.

## [1.2.0]
- New reference on Anki desktop settings (dedicated preset instead of `Default`, Save to All Subdecks, collection-wide FSRS, sibling burying for two-card note types, Easy Days) and pitfalls of driving Anki through computer use.

## [1.1.0]
- New `phrase_l2` type: one whole sentence, two cards (Listening with audio only; Production with a typed or dictated answer, accent-insensitive). Required fields set by hand in the model because genanki 0.13 does not read a `tts` tag as a field.
- TTS language code accepted in Anki's underscore format (`it_IT`).
- Dated plan: `--new-per-day` (pace in notes) and `--start-now` (start tomorrow rather than just before the deadline); the PDF shows notes and cards.

## [1.0.1]
- Creator credit: `metadata.author` set.
