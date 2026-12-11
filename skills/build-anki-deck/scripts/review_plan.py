"""
review_plan.py - Dated review plan computation.

Pure module (no Anki or reportlab dependency) that computes, from a list of
sections and an optional exam date:
- the suggested start/end dates of introduction for each section
- the pre-exam cram plan (last 7 days by default)
- warnings if the exam is too close

Exposed constants: NEW_CARDS_PER_DAY_DEFAULT, CRAM_DAYS_BEFORE_EXAM.
Exposed functions: parse_exam_date(s), compute_review_plan(sections, exam_date, ...).
No disk input/output. Self-test: python3 review_plan.py --autotest
"""

from __future__ import annotations

import math
from datetime import date, datetime, timedelta
from typing import Any



NEW_CARDS_PER_DAY_DEFAULT = 20
CRAM_DAYS_BEFORE_EXAM = 7  # 7 derniers jours réservés au cram


def parse_exam_date(s: str | None) -> date | None:
    if not s:
        return None
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        return None


def compute_review_plan(
    sections_summary: list[dict[str, Any]],
    exam_date: date | None,
    today: date | None = None,
    new_cards_per_day: int = NEW_CARDS_PER_DAY_DEFAULT,
    cram_buffer_days: int = CRAM_DAYS_BEFORE_EXAM,
    start_now: bool = False,
) -> dict[str, Any]:
    """
    Calcule un plan de révision daté.

    Pour chaque section, détermine :
    - date_intro_debut : jour suggéré pour commencer
    - date_intro_fin   : jour suggéré pour finir l'introduction
    - bloc_cram        : True si la section doit être révisée en cram (dans les N derniers jours)

    Retourne un dict avec :
    - rows : liste enrichie de sections (avec dates ajoutées)
    - cram_block : description du plan de cram pré-examen
    - warnings : avertissements (examen trop proche, etc.)
    """
    if today is None:
        today = date.today()

    rows = [dict(s) for s in sections_summary]
    warnings = []
    cram_block = None

    if exam_date is None:
        # Pas de plan daté
        for r in rows:
            r["date_intro_debut"] = ""
            r["date_intro_fin"] = ""
            r["bloc_cram"] = ""
        return {"rows": rows, "cram_block": None, "warnings": []}

    total_notes = sum(r["notes_count"] for r in rows)
    intro_days_needed = math.ceil(total_notes / new_cards_per_day)
    days_available = (exam_date - today).days

    # Warnings
    if days_available < 0:
        warnings.append(f"Date d'examen ({exam_date}) déjà passée - plan non calculable.")
    elif days_available < 3:
        warnings.append(
            f"Examen dans {days_available} jour(s) : mode CRAM PUR. "
            f"Pas d'introduction progressive possible. Utilise Custom Study → Cram dans Anki."
        )
    elif days_available < intro_days_needed + cram_buffer_days:
        deficit = (intro_days_needed + cram_buffer_days) - days_available
        warnings.append(
            f"Examen dans {days_available} jours. Plan idéal nécessite {intro_days_needed + cram_buffer_days} jours "
            f"({intro_days_needed} d'intro + {cram_buffer_days} de cram). "
            f"Manque {deficit} jour(s). Tu dois augmenter 'new cards/day' à au moins "
            f"{math.ceil(total_notes / max(1, days_available - cram_buffer_days))} dans Anki."
        )

    # Date de début d'introduction
    # Si on a assez de temps : on commence (D - intro_days - cram_buffer)
    # Sinon : on commence aujourd'hui
    cram_buffer_actual = min(cram_buffer_days, max(0, days_available - intro_days_needed))
    # start_now : introduire dès demain et garder tout le reste pour consolider
    # (voyage, examen oral) au lieu de caler l'introduction juste avant la date.
    if start_now:
        intro_start = today + timedelta(days=1)
    else:
        intro_start = max(today, exam_date - timedelta(days=intro_days_needed + cram_buffer_actual))
    cram_start = exam_date - timedelta(days=cram_buffer_actual)

    # Distribuer les sections jour par jour
    current_day = intro_start
    daily_capacity_remaining = new_cards_per_day

    for r in rows:
        section_notes = r["notes_count"]
        section_debut = current_day

        # Combien de jours pour cette section ?
        section_days_needed = math.ceil(section_notes / new_cards_per_day)
        # Première portion sur le jour courant (capacité restante)
        notes_to_place = section_notes
        while notes_to_place > 0:
            placed = min(notes_to_place, daily_capacity_remaining)
            notes_to_place -= placed
            daily_capacity_remaining -= placed
            if daily_capacity_remaining == 0 and notes_to_place > 0:
                current_day += timedelta(days=1)
                daily_capacity_remaining = new_cards_per_day

        section_fin = current_day
        # bloc_cram : si la section commence dans la période de cram (= après cram_start)
        in_cram = section_debut >= cram_start

        r["date_intro_debut"] = section_debut.strftime("%Y-%m-%d")
        r["date_intro_fin"] = section_fin.strftime("%Y-%m-%d")
        r["bloc_cram"] = "Oui" if in_cram else "Non"

    cram_block = {
        "cram_start": cram_start.strftime("%Y-%m-%d"),
        "exam_date": exam_date.strftime("%Y-%m-%d"),
        "days_total": days_available,
        "intro_days": intro_days_needed,
        "cram_days": cram_buffer_actual,
    }

    return {"rows": rows, "cram_block": cram_block, "warnings": warnings}


def _autotest() -> int:
    assert parse_exam_date("2027-01-20") == date(2027, 1, 20)
    assert parse_exam_date("not a date") is None
    sections = [
        {"section": "A", "chapitre": "Ch 1", "notes_count": 30, "minutes_estim": 30.0},
        {"section": "B", "chapitre": "Ch 1", "notes_count": 20, "minutes_estim": 20.0},
    ]
    plan = compute_review_plan(sections, exam_date=date(2027, 3, 1), today=date(2027, 1, 1))
    assert len(plan["rows"]) == 2
    assert plan["rows"][0]["date_intro_debut"] and plan["rows"][1]["bloc_cram"] in ("Oui", "Non")
    undated = compute_review_plan(sections, exam_date=None)
    assert len(undated["rows"]) == 2
    print("OK - review_plan autotest")
    return 0


if __name__ == "__main__":
    import sys
    if "--autotest" in sys.argv[1:]:
        sys.exit(_autotest())
    print("review_plan.py is a library. Run with --autotest to self-check.")
