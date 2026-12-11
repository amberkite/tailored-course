"""
build_apkg.py - Library of Anki note models and note construction.

This module is a library (not a CLI entry point) used by build_deck.py. The only
command it accepts is --autotest. It provides:
- the Anki templates (Basic, Reversed, Cloze, VocabL2, PhraseL2, ImageOcclusion)
- the construction of a genanki.Note from a card dict
- loading of the shared CSS stylesheet
- stable identifiers (SHA-256 hash) for decks and models

Supported card types:
- basic           : simple front/back card
- cloze           : fill-in-the-blank card (text with {{c1::...}})
- reversed        : Basic plus an automatic mirror card
- vocab_l2        : foreign-language vocabulary, 2 cards (L2 to L1, L1 to L2 with a sentence hint)
- phrase_l2       : a whole sentence, listening card plus production card
- image_occlusion : Basic with a masked image (see image_occlusion.py)

Build entry point: see build_deck.py. Self-test: python3 build_apkg.py --autotest
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path
from typing import Any

try:
    import genanki
except ImportError:
    print("ERREUR: genanki manquant. Installer avec: pip install genanki", file=sys.stderr)
    sys.exit(1)


def _sortie_console() -> None:
    """Force UTF-8 on stdout/stderr (a redirected stream would otherwise die on a
    non-cp1252 character).

    LIBRARY (build_deck.py imports it): never called at module level. The only risky
    print is the "unknown card type" warning in `build_note`, which interpolates
    user-supplied text, so the call sits just before it. The missing-genanki message
    above stays bare on purpose: it is pure ASCII and comes out before anything else.
    """
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


# ----------------------------------------------------------------------------
# Shared CSS (loaded from assets/card_styles.css if present, else a default)
# ----------------------------------------------------------------------------

DEFAULT_CSS = """
.card {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    font-size: 19px;
    line-height: 1.5;
    color: #1a1a1a;
    background-color: #fafafa;
    text-align: left;
    padding: 16px;
    max-width: 800px;
    margin: 0 auto;
}

hr#answer {
    border: none;
    border-top: 1px solid #d0d0d0;
    margin: 14px 0;
}

code, .formula {
    font-family: "SF Mono", Menlo, Monaco, "Courier New", monospace;
    background-color: #eee;
    padding: 2px 6px;
    border-radius: 3px;
    font-size: 0.95em;
}

.cloze {
    color: #0066cc;
    font-weight: 600;
}

small {
    color: #888;
    font-size: 0.85em;
}

i {
    color: #555;
}

@media (prefers-color-scheme: dark) {
    .card {
        color: #e8e8e8;
        background-color: #1e1e1e;
    }
    hr#answer { border-top-color: #444; }
    code, .formula { background-color: #2a2a2a; }
    .cloze { color: #6ab0ff; }
    small { color: #999; }
}
"""


def load_css(skill_root: Path) -> str:
    css_path = skill_root / "assets" / "card_styles.css"
    if css_path.exists():
        return css_path.read_text(encoding="utf-8")
    return DEFAULT_CSS


# ----------------------------------------------------------------------------
# Stable IDs derived from a string (idempotent builds)
# ----------------------------------------------------------------------------

# Namespaces of the stable Anki IDs. They are assembled from two parts on purpose:
# changing the resulting strings would change every model ID and break the review
# history of decks that were already imported. Do not "clean them up".
_NS_MODELS = "anki-deck-" + "secondaire"
_NS_PHRASE = "anki-deck-" + "builder"


def stable_id(name: str) -> int:
    """Stable Anki ID (10 digits) derived from a string."""
    h = hashlib.sha256(name.encode("utf-8")).hexdigest()
    return int(h[:10], 16) % (10**10)


# ----------------------------------------------------------------------------
# Anki model definitions
# ----------------------------------------------------------------------------

def make_basic_model(css: str) -> genanki.Model:
    return genanki.Model(
        stable_id(_NS_MODELS + "::basic"),
        "Course Basic",
        fields=[
            {"name": "Front"},
            {"name": "Back"},
            {"name": "Source"},
        ],
        templates=[{
            "name": "Recto → Verso",
            "qfmt": "{{Front}}",
            "afmt": '{{FrontSide}}<hr id="answer">{{Back}}<br><br><small>{{Source}}</small>',
        }],
        css=css,
    )


def make_reversed_model(css: str) -> genanki.Model:
    return genanki.Model(
        stable_id(_NS_MODELS + "::reversed"),
        "Course Basic+Reversed",
        fields=[
            {"name": "Front"},
            {"name": "Back"},
            {"name": "Source"},
        ],
        templates=[
            {
                "name": "Recto → Verso",
                "qfmt": "{{Front}}",
                "afmt": '{{FrontSide}}<hr id="answer">{{Back}}<br><br><small>{{Source}}</small>',
            },
            {
                "name": "Verso → Recto",
                "qfmt": "{{Back}}",
                "afmt": '{{FrontSide}}<hr id="answer">{{Front}}<br><br><small>{{Source}}</small>',
            },
        ],
        css=css,
    )


def make_cloze_model(css: str) -> genanki.Model:
    return genanki.Model(
        stable_id(_NS_MODELS + "::cloze"),
        "Course Cloze",
        fields=[
            {"name": "Text"},
            {"name": "Extra"},
            {"name": "Source"},
        ],
        templates=[{
            "name": "Cloze",
            "qfmt": "{{cloze:Text}}",
            "afmt": '{{cloze:Text}}<br><br>{{Extra}}<br><br><small>{{Source}}</small>',
        }],
        css=css,
        model_type=genanki.Model.CLOZE,
    )


def make_vocab_l2_model(css: str, lang_code: str = "nl-NL", suffix: str = "NL") -> genanki.Model:
    """
    Build a Vocab L2 model with Anki's native TTS tags ({{tts <lang>:Field}}).
    Anki renders them as a player button using the system voice.
    iOS/macOS: native Apple voices. Windows: Microsoft voices.
    AnkiDroid: Android TTS engine if the voice is installed.
    AnkiWeb: no TTS (the tag is silently ignored).
    """
    # A LANG_CODE placeholder is replaced afterwards, to avoid nested braces
    # in an f-string with Mustache.
    qfmt_l2_fr = (
        "{{MotL2}}"
        "{{#Genre}} <i>({{Genre}})</i>{{/Genre}}"
        "<br><br>"
        "{{tts LANG_CODE:MotL2}}"
    ).replace("LANG_CODE", lang_code)

    afmt_l2_fr = (
        '{{MotL2}}{{#Genre}} <i>({{Genre}})</i>{{/Genre}}<hr id="answer">'
        '<b>{{TradFR}}</b><br><br>'
        '{{#ExempleL2}}'
        '<b>Example:</b><br>{{ExempleL2}}<br><i>{{ExempleFR}}</i><br>'
        '{{tts LANG_CODE:ExempleL2}}<br><br>'
        '{{/ExempleL2}}'
        '<small>{{Categorie}} - {{Source}}</small>'
    ).replace("LANG_CODE", lang_code)

    # Recto FR→L2 : on affiche le mot FR ET la phrase FR (le hint), pour
    # that the learner must produce both the L2 word AND the full L2 sentence.
    # Si pas de phrase, on retombe sur la version courte (mot seul).
    qfmt_fr_l2 = (
        "<b>{{TradFR}}</b>"
        "{{#Categorie}} <i>({{Categorie}})</i>{{/Categorie}}"
        "{{#ExempleFR}}"
        "<br><br><i>{{ExempleFR}}</i>"
        "{{/ExempleFR}}"
    )

    afmt_fr_l2 = (
        '{{FrontSide}}'
        '<hr id="answer">'
        '<b>{{MotL2}}</b>{{#Genre}} <i>({{Genre}})</i>{{/Genre}}<br>'
        '{{tts LANG_CODE:MotL2}}<br>'
        '{{#ExempleL2}}'
        '<br>{{ExempleL2}}<br>'
        '{{tts LANG_CODE:ExempleL2}}<br>'
        '{{/ExempleL2}}'
        '<br><small>{{Source}}</small>'
    ).replace("LANG_CODE", lang_code)

    return genanki.Model(
        stable_id(_NS_MODELS + f"::vocab_l2::{lang_code}"),
        f"Course Vocabulary L2 {suffix}",
        fields=[
            {"name": "MotL2"},
            {"name": "TradFR"},
            {"name": "ExempleL2"},
            {"name": "ExempleFR"},
            {"name": "Categorie"},
            {"name": "Genre"},
            {"name": "Source"},
        ],
        templates=[
            {"name": f"L2 ({suffix}) → L1", "qfmt": qfmt_l2_fr, "afmt": afmt_l2_fr},
            {"name": f"L1 → L2 ({suffix})", "qfmt": qfmt_fr_l2, "afmt": afmt_fr_l2},
        ],
        css=css,
    )


def make_phrase_l2_model(css: str, lang_code: str = "it_IT", suffix: str = "IT") -> genanki.Model:
    """
    A whole sentence in L2 (lexical approach), two cards per note:
    - Listening: front = TTS audio only, no text; back = L2 sentence + L1 meaning.
    - Production: front = L1 sentence + typing field; the user types or dictates
      (iOS keyboard microphone) the L2 sentence and Anki compares with the back.
      `nc:` ignores accents: a dictation that misses an accent is not marked wrong.
    TTS language code in the Anki manual's format (`it_IT`, `en_US`), underscore.
    """
    qfmt_ecoute = (
        '<div class="consigne">Listen and understand</div>'
        "{{tts LANG_CODE:PhraseL2}}"
    ).replace("LANG_CODE", lang_code)
    afmt_ecoute = (
        '{{FrontSide}}<hr id="answer">'
        '<div class="l2">{{PhraseL2}}</div>'
        "<i>{{PhraseFR}}</i>"
        "{{#Note}}<br><br>{{Note}}{{/Note}}"
        "<br><br><small>{{Source}}</small>"
    )
    qfmt_prod = (
        '<div class="consigne">Say it in the target language (dictation or keyboard)</div>'
        "<b>{{PhraseFR}}</b><br><br>"
        "{{type:nc:PhraseL2}}"
    )
    afmt_prod = (
        "<b>{{PhraseFR}}</b>"
        '<hr id="answer">'
        "{{type:nc:PhraseL2}}<br>"
        "{{tts LANG_CODE:PhraseL2}}"
        "{{#Note}}<br><br>{{Note}}{{/Note}}"
        "<br><br><small>{{Source}}</small>"
    ).replace("LANG_CODE", lang_code)
    model = genanki.Model(
        stable_id(_NS_PHRASE + f"::phrase_l2::{lang_code}"),
        f"Course Phrase L2 {suffix} (listening + production)",
        fields=[
            {"name": "PhraseL2"},
            {"name": "PhraseFR"},
            {"name": "Note"},
            {"name": "Source"},
        ],
        templates=[
            {"name": f"Listening ({suffix} → L1)", "qfmt": qfmt_ecoute, "afmt": afmt_ecoute},
            {"name": f"Production (L1 → {suffix})", "qfmt": qfmt_prod, "afmt": afmt_prod},
        ],
        css=css,
    )
    # genanki 0.13 calcule les champs requis avec chevron, qui ne lit pas une
    # balise tts comme champ : il exigeait alors les 4 champs pour la carte
    # Listening card and only created it when Note was filled (measured: 34 notes of 148).
    # The required fields are set by hand: PhraseL2 for Listening, PhraseL2 and
    # PhraseFR pour Production.
    model.__dict__["_req"] = [[0, "all", [0]], [1, "all", [0, 1]]]
    return model


def make_image_occlusion_model(css: str) -> genanki.Model:
    return genanki.Model(
        stable_id(_NS_MODELS + "::image_occlusion"),
        "Course Image Occlusion",
        fields=[
            {"name": "Question"},
            {"name": "ImageQuestion"},
            {"name": "Answer"},
            {"name": "ImageAnswer"},
            {"name": "Source"},
        ],
        templates=[{
            "name": "IO",
            "qfmt": "{{Question}}<br>{{ImageQuestion}}",
            "afmt": '{{Question}}<br>{{ImageQuestion}}<hr id="answer"><b>{{Answer}}</b><br>{{ImageAnswer}}<br><br><small>{{Source}}</small>',
        }],
        css=css,
    )


# ----------------------------------------------------------------------------
# Construction des notes selon le type
# ----------------------------------------------------------------------------

def detect_target_lang(card: dict[str, Any]) -> tuple[str, str]:
    """
    Detect the target language code (BCP-47) and the short suffix for a vocab_l2 card.
    Looks at an explicit card['target_lang'] first, then at the tags.
    Returns (lang_code, suffix). Default: ('en-US', 'EN') with a warning.
    """
    explicit = card.get("target_lang", "").strip()
    if explicit:
        # The Anki manual writes the TTS code with an underscore (it_IT): normalise.
        explicit = explicit.replace("-", "_")
        suffix = explicit.split("_")[0].upper()
        return explicit, suffix

    tags = " ".join(card.get("tags", [])).lower()
    # Detection from subject tags; set target_lang explicitly to avoid guessing.
    for words, code, suffix in (
        (("english", "anglais"), "en-US", "EN"),
        (("german", "allemand", "deutsch"), "de-DE", "DE"),
        (("dutch", "nederlands"), "nl-NL", "NL"),
        (("spanish", "espanol", "español", "espagnol"), "es-ES", "ES"),
        (("italian", "italiano", "italien"), "it-IT", "IT"),
        (("french", "francais", "français"), "fr-FR", "FR"),
        (("portuguese", "portugais"), "pt-PT", "PT"),
    ):
        if any(w in tags for w in words):
            return code, suffix
    # No explicit target_lang and no recognisable tag: default to English and say so.
    print("WARN: no target_lang on a vocab_l2 card; defaulting to en-US. "
          "Set target_lang (e.g. 'es-ES') on the card.", file=sys.stderr)
    return "en-US", "EN"


def build_note(card: dict[str, Any], models: dict[str, Any]) -> genanki.Note | None:
    card_type = card.get("type", "basic").lower()
    tags = card.get("tags", [])
    # Anki does not accept spaces in tags
    tags = [t.replace(" ", "_") for t in tags]
    # The "Source" field shown on the card is the DETAILED reference:
    # card['source_ref'] (with page/section) if present, else source (the material).
    source = card.get("source_ref") or card.get("source", "")

    if card_type == "basic":
        return genanki.Note(
            model=models["basic"],
            fields=[card.get("front", ""), card.get("back", ""), source],
            tags=tags,
        )

    if card_type == "reversed":
        return genanki.Note(
            model=models["reversed"],
            fields=[card.get("front", ""), card.get("back", ""), source],
            tags=tags,
        )

    if card_type == "cloze":
        return genanki.Note(
            model=models["cloze"],
            fields=[card.get("text", ""), card.get("extra", ""), source],
            tags=tags,
        )

    if card_type == "vocab_l2":
        # Pick the right vocab_l2 model for the target language
        lang_code, suffix = detect_target_lang(card)
        # Models are cached per language under f"vocab_l2_{lang_code}"; built lazily.
        key = f"vocab_l2_{lang_code}"
        if key not in models:
            # Lazy build with the Basic model's CSS (same CSS for consistency)
            css = models["basic"].css if hasattr(models["basic"], "css") else ""
            models[key] = make_vocab_l2_model(css, lang_code, suffix)
        return genanki.Note(
            model=models[key],
            fields=[
                card.get("mot_l2", ""),
                card.get("trad_fr", ""),
                card.get("exemple_l2", ""),
                card.get("exemple_fr", ""),
                card.get("categorie", ""),
                card.get("genre", ""),
                source,
            ],
            tags=tags,
        )

    if card_type == "phrase_l2":
        lang_code = (card.get("target_lang") or "en_US").strip().replace("-", "_")
        suffix = lang_code.split("_")[0].upper()
        key = f"phrase_l2_{lang_code}"
        if key not in models:
            css = models["basic"].css if hasattr(models["basic"], "css") else ""
            models[key] = make_phrase_l2_model(css, lang_code, suffix)
        return genanki.Note(
            model=models[key],
            fields=[
                card.get("phrase_l2", ""),
                card.get("phrase_fr", ""),
                card.get("note", ""),
                source,
            ],
            tags=tags,
        )

    if card_type == "image_occlusion":
        img_q = card.get("image_question_filename", "")
        img_a = card.get("image_answer_filename", "")
        return genanki.Note(
            model=models["image_occlusion"],
            fields=[
                card.get("question", "Which element is hidden?"),
                f'<img src="{img_q}">' if img_q else "",
                card.get("answer", ""),
                f'<img src="{img_a}">' if img_a else "",
                source,
            ],
            tags=tags,
        )

    _sortie_console()
    print(f"WARN: unknown card type '{card_type}', skipped.", file=sys.stderr)
    return None


def _autotest() -> int:
    """Build one note of every type and check that fields and cards come out."""
    css = load_css(Path(__file__).resolve().parent.parent)
    models = {
        "basic": make_basic_model(css),
        "reversed": make_reversed_model(css),
        "cloze": make_cloze_model(css),
        "image_occlusion": make_image_occlusion_model(css),
    }
    cards = [
        {"type": "basic", "front": "Capital of Peru?", "back": "Lima", "tags": ["Type::Basic", "Bloom::Remember"]},
        {"type": "reversed", "front": "Na", "back": "Sodium", "tags": ["Type::Reversed", "Bloom::Remember"]},
        {"type": "cloze", "text": "Waterloo was fought in {{c1::1815}}.", "tags": ["Type::Cloze", "Bloom::Remember"]},
        {"type": "vocab_l2", "mot_l2": "la mariposa", "trad_fr": "the butterfly", "target_lang": "es-ES",
         "tags": ["Type::VocabL2", "Bloom::Remember"]},
        {"type": "phrase_l2", "phrase_l2": "¿Dónde está la estación?", "phrase_fr": "Where is the station?",
         "target_lang": "es_ES", "tags": ["Type::Phrase", "Bloom::Apply"]},
    ]
    notes = [build_note(c, models) for c in cards]
    assert all(n is not None for n in notes), "a card type was rejected"
    assert detect_target_lang({"target_lang": "es-ES"}) == ("es_ES", "ES")
    assert stable_id("x") == stable_id("x")
    deck = genanki.Deck(stable_id("autotest"), "Autotest")
    for n in notes:
        deck.add_note(n)
    n_cards = sum(len(n.cards) for n in deck.notes)
    assert n_cards >= 7, f"expected at least 7 cards, got {n_cards}"
    print(f"OK - build_apkg autotest: {len(notes)} notes, {n_cards} cards")
    return 0


if __name__ == "__main__":
    if "--autotest" in sys.argv[1:]:
        sys.exit(_autotest())
    print("build_apkg.py is a library used by build_deck.py. Run with --autotest to self-check.")
