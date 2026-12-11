"""
tag_utils.py - Helpers for Anki tags and slugs.

Pure module (no external dependency) shared by build_deck.py and pdf_plan.py.

Public functions:
- slug(s, max_len)            : ASCII-safe slug for file names
- slug_tag(s)                 : slug for Anki tag values (no spaces, hyphens)
- get_field(card, key, dflt)  : trimmed string field of a card
- extract_page_tag(card)      : Page::pNNN tag from source/source_ref when present
- enrich_tags(card, label)    : add the conditional tags (Page::, Exam::) to a card

Constant: PAGE_PATTERN (regex detecting page references).
Self-test: python3 tag_utils.py --autotest
"""

from __future__ import annotations

import re
from typing import Any


# ----------------------------------------------------------------------------
# Slugs (file names and tags)
# ----------------------------------------------------------------------------

def slug(s: str, max_len: int = 60) -> str:
    """Convert a string to an ASCII-safe slug (for file names)."""
    s = s.strip()
    replacements = {
        "é": "e", "è": "e", "ê": "e", "ë": "e",
        "à": "a", "â": "a", "ä": "a",
        "î": "i", "ï": "i",
        "ô": "o", "ö": "o",
        "ù": "u", "û": "u", "ü": "u",
        "ç": "c", "ñ": "n",
        "É": "E", "È": "E", "Ê": "E",
        "À": "A", "Â": "A",
        "Î": "I", "Ï": "I",
        "Ô": "O", "Ö": "O",
        "Ù": "U", "Û": "U",
        "Ç": "C",
        "œ": "oe", "æ": "ae",
        "Œ": "OE", "Æ": "AE",
    }
    for k, v in replacements.items():
        s = s.replace(k, v)
    s = re.sub(r"[^\w\s-]", "", s)
    s = re.sub(r"\s+", "_", s.strip())
    return s[:max_len] or "untitled"


def slug_tag(s: str) -> str:
    """Slug for an Anki tag value (no spaces, hyphens)."""
    return slug(s, max_len=80).replace("_", "-")


# ----------------------------------------------------------------------------
# Card field helpers
# ----------------------------------------------------------------------------

def get_field(card: dict[str, Any], key: str, default: str = "") -> str:
    """Trimmed string field of a card (default if missing or None)."""
    val = card.get(key, default)
    return str(val).strip() if val is not None else default


# ----------------------------------------------------------------------------
# Page detection for the Page::p<NNN> tag
# ----------------------------------------------------------------------------

PAGE_PATTERN = re.compile(r"p\.?\s*(\d{1,4})", re.IGNORECASE)


def extract_page_tag(card: dict[str, Any]) -> str | None:
    """Extract a Page::pNNN tag from source_ref (preferred) or source.

    Returns "Page::p142" if a page reference is found, else None.
    """
    src = get_field(card, "source_ref") or get_field(card, "source")
    m = PAGE_PATTERN.search(src)
    if m:
        return f"Page::p{int(m.group(1))}"
    return None


# ----------------------------------------------------------------------------
# Tag enrichment (Page:: + Exam::)
# ----------------------------------------------------------------------------

def enrich_tags(card: dict[str, Any], exam_label: str | None = None) -> dict[str, Any]:
    """Add the conditional tags (Page::, Exam::) to a card.

    The functional tags (Type::, Bloom::, Topic::) must already be in card['tags'].
    Does not modify the original card; returns a new dict.

    Args:
        card: card dict with at least a 'tags' field (list[str]).
        exam_label: if given, adds Exam::<slug(label)>.
    """
    existing = set(card.get("tags", []))
    new_tags = list(card.get("tags", []))

    page_tag = extract_page_tag(card)
    if page_tag and page_tag not in existing:
        new_tags.append(page_tag)
        existing.add(page_tag)

    if exam_label:
        exam_tag = f"Exam::{slug_tag(exam_label)}"
        if exam_tag not in existing:
            new_tags.append(exam_tag)
            existing.add(exam_tag)

    card = dict(card)
    card["tags"] = new_tags
    return card


def _autotest() -> int:
    assert slug("Chapitre 3 - Écoute") == "Chapitre_3_-_Ecoute", slug("Chapitre 3 - Écoute")
    assert slug_tag("Mid-term May 2027") == "Mid-term-May-2027"
    c = {"tags": ["Type::Basic"], "source": "Textbook p. 142"}
    out = enrich_tags(c, exam_label="Final 2027")
    assert "Page::p142" in out["tags"] and "Exam::Final-2027" in out["tags"], out
    assert c["tags"] == ["Type::Basic"], "original card must not be modified"
    assert extract_page_tag({"source": "no page here"}) is None
    print("OK - tag_utils autotest")
    return 0


if __name__ == "__main__":
    import sys
    if "--autotest" in sys.argv[1:]:
        sys.exit(_autotest())
    print("tag_utils.py is a library. Run with --autotest to self-check.")
