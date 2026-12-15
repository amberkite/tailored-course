#!/usr/bin/env python3
"""
build_deck.py - Main script of the build-anki-deck skill.

Produces ONE .apkg file holding all the material, with a clean 4-level Anki
hierarchy:

    <Subject + Level> :: <Source> :: <Chapter> :: <Section>

No artificial chunking: Anki paces learning through "new cards/day".

Tags applied per card (in addition to those given in the JSON):
- Type::<CardType>     (required, read from the JSON)
- Bloom::<Level>       (required, read from the JSON)
- Topic::<theme>       (1-4, read from the JSON)
- Page::p<NNN>         (extracted from the source field when present)
- Type::Augmentation   (augmentation cards)
- Exam::<label>        (added to ALL cards if --exam-date is given)

If --exam-date is given, the study-plan TSV is enriched with computed dates.
A review-plan PDF is always written.

Usage (run from anywhere; the script finds its own assets):
    python3 scripts/build_deck.py \\
        --input cards.json \\
        --output-dir ./anki-output \\
        --output-name "History_Textbook_Unit2" \\
        --exam-date 2027-06-15            # optional

Self-test: python3 scripts/build_deck.py --autotest
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from collections import defaultdict, OrderedDict
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

def _sortie_console() -> None:
    """Parade d'encodage de sortie : force l'UTF-8 sur stdout/stderr, sans quoi une
    sortie redirigée meurt en UnicodeEncodeError au premier caractère hors cp1252."""
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


sys.path.insert(0, str(Path(__file__).resolve().parent))
from apkg_core import note_guid, write_package  # noqa: E402
from build_apkg import (  # noqa: E402
    make_basic_model, make_reversed_model, make_cloze_model,
    make_image_occlusion_model,
    build_note, load_css, stable_id,
)

import genanki  # noqa: E402

# Namespace of the stable deck IDs, assembled from two parts on purpose: changing the
# resulting string would change every deck ID and split already imported decks.
_NS_DECKS = "anki-deck-" + "builder"



# ----------------------------------------------------------------------------
# Helpers : slugs et tags - déplacés dans tag_utils.py (Action 6 refactoring)
# ----------------------------------------------------------------------------
from tag_utils import (  # noqa: E402
    slug,                # noqa: F401  (utilisée dans main())
    slug_tag,            # noqa: F401  (utilisée dans main())
    get_field,           # noqa: F401  (utilisée dans build_chapter_decks)
    extract_page_tag,    # noqa: F401  (utilisée indirectement via enrich_tags)
    enrich_tags,
)



# ----------------------------------------------------------------------------
# Plan de révision - déplacé dans review_plan.py (Action 2 refactoring)
# ----------------------------------------------------------------------------
from review_plan import (  # noqa: E402
    NEW_CARDS_PER_DAY_DEFAULT,  # noqa: F401  (utilisée par d'autres modules importés)
    CRAM_DAYS_BEFORE_EXAM,      # noqa: F401
    parse_exam_date,
    compute_review_plan,
)



# ----------------------------------------------------------------------------
# Construction des decks Anki
# ----------------------------------------------------------------------------

def build_chapter_decks(
    matiere_niveau: str,
    source: str,
    chapitre: str,
    cards_in_chapter: list[dict[str, Any]],
    models: dict[str, Any],
    guid_ns: str | None = None,
) -> dict[str, Any]:
    """
    Construit les sub-decks d'un (matiere, source, chapitre).
    Niveau 4 = section (groupée par sous_section dans les cartes).
    Pas de chunking Pomodoro.
    """
    sections: "OrderedDict[str, list[dict[str, Any]]]" = OrderedDict()
    for card in cards_in_chapter:
        sec = get_field(card, "section") or "Main content"
        sections.setdefault(sec, []).append(card)

    decks: list[genanki.Deck] = []
    media_files: set[str] = set()
    type_counts: dict[str, int] = defaultdict(int)
    bloom_counts: dict[str, int] = defaultdict(int)
    section_summaries: list[dict[str, Any]] = []

    for sec_name, sec_cards in sections.items():
        full_deck_name = f"{matiere_niveau}::{source}::{chapitre}::{sec_name}"
        deck = genanki.Deck(
            stable_id(_NS_DECKS + f"::deck::{full_deck_name}"),
            full_deck_name,
        )
        for card in sec_cards:
            note = build_note(card, models)
            if note is None:
                continue
            if guid_ns and card.get("id"):
                # a card with an id keeps its note across rebuilds, even when its text changes
                note.guid = note_guid(guid_ns, card["id"])
            deck.add_note(note)
            type_counts[card.get("type", "basic")] += 1
            # Compter Bloom (heuristique sur les tags)
            for tag in card.get("tags", []):
                if tag.startswith("Bloom::"):
                    bloom_counts[tag.replace("Bloom::", "")] += 1
                    break
            if card.get("type") == "image_occlusion":
                for k in ("image_question_path", "image_answer_path"):
                    p = card.get(k)
                    if p and Path(p).exists():
                        media_files.add(p)
        decks.append(deck)

        minutes = round(len(sec_cards) * 1.0, 1)  # ~1 min / note
        section_summaries.append({
            "matiere_niveau": matiere_niveau,
            "source": source,
            "chapitre": chapitre,
            "section": sec_name,
            "deck_path": full_deck_name,
            "notes_count": len(sec_cards),
            "minutes_estim": minutes,
        })

    return {
        "decks": decks,
        "media_files": media_files,
        "type_counts": dict(type_counts),
        "bloom_counts": dict(bloom_counts),
        "section_summaries": section_summaries,
    }


# ----------------------------------------------------------------------------
# Génération du PDF Plan de révision
# ----------------------------------------------------------------------------



# Fonctions PDF déplacées dans pdf_plan.py (Action 1 refactoring)
from pdf_plan import generate_review_plan_pdf  # noqa: E402


# ----------------------------------------------------------------------------
# Validation JSON schema (Action 4)
# ----------------------------------------------------------------------------

def _validate_cards_json(data: dict, skill_root: Path) -> None:
    """Valide le JSON d'entrée contre cards.schema.json.

    - Si jsonschema absent, warning sur stderr (skill toujours fonctionnelle).
    - Si schema absent du disque, warning sur stderr.
    - Si validation échoue, lève ValueError avec un message clair pointant la carte problématique.
    """
    schema_path = Path(__file__).resolve().parent / "cards.schema.json"
    if not schema_path.exists():
        print(f"WARN: schema not found ({schema_path}), validation skipped.", file=sys.stderr)
        return

    try:
        import jsonschema
    except ImportError:
        print("WARN: module 'jsonschema' not installed, validation skipped. "
              "Install with: pip install jsonschema (inside a virtual environment, or use --user)",
              file=sys.stderr)
        return

    try:
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        validator = jsonschema.Draft202012Validator(schema)
        errors = sorted(validator.iter_errors(data), key=lambda e: e.path)

        if not errors:
            return  # Tout est bon, silence

        # Construire un message d'erreur lisible
        msg_lines = [f"JSON schema validation: {len(errors)} error(s) found."]
        for i, err in enumerate(errors[:10], 1):  # Limiter à 10 erreurs
            path = " → ".join(str(p) for p in err.path) if err.path else "(root)"
            # Identifier l'index de la carte si applicable
            card_idx = None
            for p in err.path:
                if isinstance(p, int):
                    card_idx = p
                    break
            card_info = f"card #{card_idx}" if card_idx is not None else "root"
            msg_lines.append(f"  {i}. [{card_info}] {path}: {err.message[:200]}")

        if len(errors) > 10:
            msg_lines.append(f"  ... and {len(errors) - 10} more errors.")

        raise ValueError("\n".join(msg_lines))

    except json.JSONDecodeError as e:
        print(f"WARN: malformed schema: {e}", file=sys.stderr)
        return


def main() -> None:
    _sortie_console()   # avant la 1re ligne imprimée
    parser = argparse.ArgumentParser(
        description="Build ONE .apkg with 4-level Anki hierarchy + optional dated review plan PDF."
    )
    parser.add_argument("--input", help="Path to JSON cards file")
    parser.add_argument("--output-dir", help="Directory to write outputs")
    parser.add_argument("--autotest", action="store_true", help="Build a 2-card deck in a temp dir and check outputs.")
    parser.add_argument("--output-name", default=None,
                        help="Slug for output files (without extension). Default: derived from deck_name.")
    parser.add_argument("--exam-date", default=None,
                        help="Exam date as YYYY-MM-DD. If provided, generates dated review plan + Exam:: tag.")
    parser.add_argument("--exam-label", default=None,
                        help="Custom label for the exam (defaults to the date if not provided).")
    parser.add_argument("--new-per-day", type=int, default=None,
                        help="New notes per day for the dated plan (default: review_plan's).")
    parser.add_argument("--start-now", action="store_true",
                        help="Dated plan: start introducing tomorrow rather than just before the deadline.")
    parser.add_argument("--skill-root", default=None, help="Skill root (for assets/CSS).")
    args = parser.parse_args()
    if args.autotest:
        sys.exit(_autotest())
    if not args.input or not args.output_dir:
        parser.error("--input and --output-dir are required (or use --autotest)")

    input_path = Path(args.input)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    skill_root = Path(args.skill_root) if args.skill_root else Path(__file__).resolve().parent.parent

    if not input_path.exists():
        print(f"ERROR: input file not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    data = json.loads(input_path.read_text(encoding="utf-8"))

    # Validation contre le schéma JSON (optionnelle, mais fortement recommandée)
    _validate_cards_json(data, skill_root)
    css = load_css(skill_root)
    cards = data.get("cards", [])

    exam_date = parse_exam_date(args.exam_date)
    exam_label = args.exam_label or (args.exam_date if args.exam_date else None)

    # 1. Enrichir les tags (Page::, Exam::)
    cards = [enrich_tags(c, exam_label=exam_label) for c in cards]

    # 2. Group cards by (matiere_niveau, source, chapitre)
    chapters: "OrderedDict[tuple[str, str, str], list[dict[str, Any]]]" = OrderedDict()
    for c in cards:
        mat = get_field(c, "matiere_niveau") or data.get("matiere_niveau", "Subject")
        src = get_field(c, "source") or data.get("source", "Source")
        chap = get_field(c, "chapitre") or "Chapter"
        chapters.setdefault((mat, src, chap), []).append(c)

    # Cards with an "id": the note guid comes from (deck_id, id), not from the text (apkg_core)
    ids = [c["id"] for c in cards if c.get("id")]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        print(f"ERROR: duplicate card ids: {', '.join(dup[:10])}", file=sys.stderr)
        sys.exit(1)
    guid_ns = data.get("deck_id") or data.get("deck_name") or "AnkiDeck"

    # 3. Build all decks (shared models)
    models = {
        "basic": make_basic_model(css),
        "reversed": make_reversed_model(css),
        "cloze": make_cloze_model(css),
        "image_occlusion": make_image_occlusion_model(css),
    }

    all_decks: list[genanki.Deck] = []
    all_media: set[str] = set()
    chapter_results: list[dict[str, Any]] = []
    all_section_summaries: list[dict[str, Any]] = []
    global_type_counts: dict[str, int] = defaultdict(int)
    global_bloom_counts: dict[str, int] = defaultdict(int)
    global_subject_counts: dict[str, int] = defaultdict(int)

    # Comptage des Topic:: à partir des cartes enrichies
    for c in cards:
        for tag in c.get("tags", []):
            if tag.startswith("Topic::"):
                subject = tag.replace("Topic::", "")
                global_subject_counts[subject] += 1

    for (mat, src, chap), ch_cards in chapters.items():
        info = build_chapter_decks(
            matiere_niveau=mat,
            source=src,
            chapitre=chap,
            cards_in_chapter=ch_cards,
            models=models,
            guid_ns=guid_ns,
        )
        all_decks.extend(info["decks"])
        all_media |= info["media_files"]
        all_section_summaries.extend(info["section_summaries"])
        for t, n in info["type_counts"].items():
            global_type_counts[t] += n
        for b, n in info["bloom_counts"].items():
            global_bloom_counts[b] += n
        chapter_results.append({
            "matiere_niveau": mat,
            "source": src,
            "chapitre": chap,
            "n_sections": len(info["section_summaries"]),
            "n_notes": sum(s["notes_count"] for s in info["section_summaries"]),
        })

    # 4. Compute review plan (with dates if exam_date provided)
    plan_kwargs = {"new_cards_per_day": args.new_per_day} if args.new_per_day else {}
    if args.start_now:
        plan_kwargs["start_now"] = True
    plan = compute_review_plan(all_section_summaries, exam_date=exam_date, **plan_kwargs)

    # 5. Determine output file names
    if args.output_name:
        out_slug = args.output_name
    elif data.get("output_name"):
        out_slug = data["output_name"]
    else:
        out_slug = slug(data.get("deck_name", "AnkiDeck"))

    apkg_path = output_dir / f"{out_slug}.apkg"
    plan_tsv_path = output_dir / f"{out_slug}_plan_etude.tsv"
    plan_pdf_path = output_dir / f"{out_slug}_plan_revision.pdf"  # toujours généré

    # 6. Write the single .apkg
    # Garde-fou 1 : avertir si l'APKG existait déjà (évite la perte silencieuse)
    if apkg_path.exists():
        print(f"WARN: existing APKG overwritten: {apkg_path}", file=sys.stderr)

    # Garde-fou 2 : détecter les collisions de noms de decks (improbable mais possible)
    deck_names_seen: dict[str, int] = {}
    for d in all_decks:
        deck_names_seen[d.name] = deck_names_seen.get(d.name, 0) + 1
    duplicates = {n: c for n, c in deck_names_seen.items() if c > 1}
    if duplicates:
        print("WARN: deck name collisions detected:", file=sys.stderr)
        for name, count in duplicates.items():
            print(f"    - '{name}' appears {count} times (cards would be mixed in Anki)", file=sys.stderr)
        print("   Check that (subject, source, chapter, section) are unique.", file=sys.stderr)

    # Garde-fou 3 : capture les erreurs genanki avec message clair
    try:
        write_package(all_decks, all_media, apkg_path)
    except Exception as e:
        print(f"\nERROR while writing the .apkg: {type(e).__name__}: {e}", file=sys.stderr)
        print(f"   The build produced {len(all_decks)} sub-decks with {sum(len(d.notes) for d in all_decks)} notes.", file=sys.stderr)
        print("   Check that model and deck IDs are unique (hash collision?).", file=sys.stderr)
        raise

    # 7. Write the TSV plan (livrable technique hors ZIP utilisateur)
    plan_rows = plan["rows"]
    if plan_rows:
        # Choisir les colonnes selon présence d'exam
        if exam_date:
            fieldnames = [
                "matiere_niveau", "source", "chapitre", "section",
                "deck_path", "notes_count", "minutes_estim",
                "date_intro_debut", "date_intro_fin", "bloc_cram",
            ]
        else:
            fieldnames = [
                "matiere_niveau", "source", "chapitre", "section",
                "deck_path", "notes_count", "minutes_estim",
            ]
        with plan_tsv_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t", extrasaction="ignore")
            writer.writeheader()
            writer.writerows(plan_rows)

    # 8. Generate review plan PDF (toujours, en mode adaptatif si pas de date)
    deck_metrics = {
        "n_notes_total": sum(r["notes_count"] for r in plan_rows),
        "minutes_total": sum(r["minutes_estim"] for r in plan_rows),
        # Une note peut produire plusieurs cartes (vocab_l2, phrase_l2, cloze à c2) :
        # Anki compte en cartes, le plan en notes.
        "n_cards_total": sum(len(n.cards) for d in all_decks for n in d.notes),
    }
    if args.new_per_day:
        ratio = deck_metrics["n_cards_total"] / max(1, deck_metrics["n_notes_total"])
        deck_metrics["new_cards_anki"] = max(1, round(args.new_per_day * ratio))
    first_mat = list(chapters.keys())[0][0] if chapters else "Subject"
    generate_review_plan_pdf(
        output_path=plan_pdf_path,
        deck_name=data.get("deck_name", out_slug),
        matiere_niveau=first_mat,
        exam_date=exam_date,
        exam_label=exam_label or args.exam_date,
        plan=plan,
        deck_metrics=deck_metrics,
        bloom_counts=dict(global_bloom_counts),
        subject_counts=dict(global_subject_counts),
        **({"new_cards_per_day": args.new_per_day} if args.new_per_day else {}),
    )

    # 9. Print summary
    summary = {
        "deck_name": data.get("deck_name", ""),
        "output_apkg": str(apkg_path),
        "plan_tsv": str(plan_tsv_path),
        "plan_pdf": str(plan_pdf_path) if plan_pdf_path else None,
        "exam_date": str(exam_date) if exam_date else None,
        "exam_label": exam_label,
        "n_chapters_inside": len(chapters),
        "n_sections_total": len(all_section_summaries),
        "n_notes_total": deck_metrics["n_notes_total"],
        "minutes_total": round(deck_metrics["minutes_total"], 1),
        "type_counts": dict(global_type_counts),
        "bloom_counts": dict(global_bloom_counts),
        "warnings": plan["warnings"],
        "chapters": chapter_results,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def _autotest() -> int:
    """Build a minimal 2-card deck in a temp dir through main() and check the outputs."""
    import subprocess
    import tempfile
    cards = {
        "deck_name": "Autotest - Sample textbook",
        "matiere_niveau": "History 101",
        "source": "Sample textbook",
        "cards": [
            {"type": "basic", "id": "b1", "front": "Who wrote the Declaration of Independence draft?", "back": "Thomas Jefferson",
             "chapitre": "Ch 1", "section": "Origins", "source_ref": "Sample textbook p. 12",
             "tags": ["Type::Basic", "Bloom::Remember", "Topic::Revolution"]},
            {"type": "cloze", "text": "The Bastille fell in {{c1::1789}}.", "chapitre": "Ch 1", "section": "Origins",
             "tags": ["Type::Cloze", "Bloom::Remember", "Topic::Revolution"]},
        ],
    }
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        inp = tmp_path / "cards.json"
        inp.write_text(json.dumps(cards), encoding="utf-8")
        out = tmp_path / "out"
        r = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--input", str(inp), "--output-dir", str(out),
             "--output-name", "autotest", "--exam-date", "2099-01-01"],
            capture_output=True, text=True)
        assert r.returncode == 0, f"build failed: {r.stderr[-400:]}"
        for name in ("autotest.apkg", "autotest_plan_etude.tsv", "autotest_plan_revision.pdf"):
            f = out / name
            assert f.exists() and f.stat().st_size > 0, f"missing or empty output: {name}"
        summary = json.loads(r.stdout)
        assert summary["n_notes_total"] == 2, summary
        from apkg_core import note_guid, read_notes
        first, _ = read_notes(out / "autotest.apkg")
        assert note_guid(cards["deck_name"], "b1") in [g for g, _, _ in first], "card with an id: guid from (deck_id, id)"
        # a corrected card keeps its guid: re-import replaces it instead of adding a duplicate
        cards["cards"][0]["back"] = "Thomas Jefferson (with the Committee of Five)"
        inp.write_text(json.dumps(cards), encoding="utf-8")
        r = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--input", str(inp), "--output-dir", str(out),
             "--output-name", "autotest", "--exam-date", "2099-01-01"],
            capture_output=True, text=True)
        assert r.returncode == 0, f"rebuild failed: {r.stderr[-400:]}"
        second, _ = read_notes(out / "autotest.apkg")
        assert note_guid(cards["deck_name"], "b1") in [g for g, _, _ in second], "guid kept after a text change"
        # duplicate ids are refused
        cards["cards"][1]["id"] = "b1"
        inp.write_text(json.dumps(cards), encoding="utf-8")
        r = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--input", str(inp), "--output-dir", str(out),
             "--output-name", "autotest"], capture_output=True, text=True)
        assert r.returncode == 1 and "duplicate card ids" in r.stderr, r.stderr[-300:]
    print("OK - build_deck autotest")
    return 0


if __name__ == "__main__":
    main()
