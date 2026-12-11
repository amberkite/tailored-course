"""
pdf_plan.py - Review plan / study plan PDF generation.

Adaptive mode:
- exam_date given: summary sheet + dated weekly calendar + cram plan
- exam_date None : summary sheet + sequential plan + cross-cutting topic index

Exposed functions: generate_review_plan_pdf (main entry point), build_calendar_grid.
The PDF text is currently French (labels, weekday names); see README "Known limits".
Self-test: python3 pdf_plan.py --autotest
"""

from __future__ import annotations

import math
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any


# Constantes partagées (dupliquées ici pour autonomie ; à factoriser si plus de modules les utilisent)
NEW_CARDS_PER_DAY_DEFAULT = 20
CRAM_DAYS_BEFORE_EXAM = 7


# slug_tag déplacé dans tag_utils.py (Action 6 refactoring)
# Plus de duplication avec build_deck.py
from tag_utils import slug_tag  # noqa: E402


def generate_review_plan_pdf(
    output_path: Path,
    deck_name: str,
    matiere_niveau: str,
    exam_date: date | None,
    exam_label: str | None,
    plan: dict[str, Any],
    deck_metrics: dict[str, Any],
    bloom_counts: dict[str, int] | None = None,
    subject_counts: dict[str, int] | None = None,
    new_cards_per_day: int = NEW_CARDS_PER_DAY_DEFAULT,
) -> None:
    """
    Génère un PDF paysage A4. Comportement adaptatif :
    - Si exam_date fournie : fiche récap + calendrier hebdomadaire daté + plan de cram
    - Si exam_date None  : fiche récap + plan d'étude séquentiel (sans dates fixes)
    """
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    )
    from reportlab.lib.enums import TA_LEFT, TA_CENTER

    # Couleurs sobres style Information Mapping / documentation pro
    NAVY = colors.HexColor("#1a3d5c")
    GREY_LABEL = colors.HexColor("#555555")
    GREY_LIGHT = colors.HexColor("#f5f5f5")
    GREY_BORDER = colors.HexColor("#cccccc")
    BLUE_BG = colors.HexColor("#e3f2fd")        # phase intro
    ORANGE_BG = colors.HexColor("#fff3e0")      # phase cram
    RED_BG = colors.HexColor("#ffcdd2")         # exam day
    GREEN_BG = colors.HexColor("#e8f5e9")       # today
    PAST_BG = colors.HexColor("#fafafa")        # past days
    WAIT_BG = colors.white                      # before intro starts

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=landscape(A4),
        leftMargin=1.4 * cm, rightMargin=1.4 * cm,
        topMargin=1.3 * cm, bottomMargin=1.3 * cm,
        title=f"Plan de révision - {deck_name}",
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "Title", parent=styles["Title"],
        fontSize=18, leading=22, textColor=NAVY,
        spaceAfter=4, alignment=TA_LEFT,
    )
    subtitle_style = ParagraphStyle(
        "Sub", parent=styles["Normal"],
        fontSize=11, leading=14, textColor=GREY_LABEL,
        spaceAfter=14,
    )
    block_title_style = ParagraphStyle(
        "BlockTitle", parent=styles["Heading2"],
        fontSize=11, leading=14, textColor=colors.white,
        fontName="Helvetica-Bold",
        backColor=NAVY,
        alignment=TA_LEFT,
    )
    label_style = ParagraphStyle(
        "Label", parent=styles["Normal"],
        fontSize=9, leading=11, textColor=GREY_LABEL,
        fontName="Helvetica-Bold", alignment=TA_LEFT,
    )
    value_style = ParagraphStyle(
        "Value", parent=styles["Normal"],
        fontSize=10, leading=13, textColor=colors.black,
        fontName="Helvetica", alignment=TA_LEFT,
    )
    big_value_style = ParagraphStyle(
        "BigValue", parent=styles["Normal"],
        fontSize=13, leading=16, textColor=NAVY,
        fontName="Helvetica-Bold", alignment=TA_LEFT,
    )
    h2_style = ParagraphStyle(
        "H2", parent=styles["Heading2"],
        fontSize=14, leading=18, textColor=NAVY,
        spaceBefore=4, spaceAfter=8,
    )
    cal_day_style = ParagraphStyle(
        "CalDay", parent=styles["Normal"],
        fontSize=8, leading=10, alignment=TA_LEFT,
        spaceAfter=0,
    )
    cal_header_style = ParagraphStyle(
        "CalHeader", parent=styles["Normal"],
        fontSize=10, leading=12, textColor=colors.white,
        fontName="Helvetica-Bold", alignment=TA_CENTER,
    )
    warn_style = ParagraphStyle(
        "Warn", parent=styles["Normal"],
        fontSize=9, leading=12, textColor=colors.HexColor("#a64500"),
        backColor=ORANGE_BG, borderColor=colors.HexColor("#a64500"),
        borderWidth=0.5, borderPadding=6,
        spaceAfter=6,
    )

    story = []
    today = date.today()
    days_to_exam = (exam_date - today).days if exam_date else None
    has_exam = exam_date is not None

    # ========================================================================
    # PAGE 1 - FICHE RÉCAPITULATIVE (Information Mapping, 2 colonnes)
    # ========================================================================

    title_text = "Plan de révision Anki" if has_exam else "Plan d'étude Anki"
    story.append(Paragraph(title_text, title_style))
    story.append(Paragraph(f"<b>{deck_name}</b> - généré le {today.strftime('%d/%m/%Y')}", subtitle_style))

    # ---- Construction du bloc IDENTIFICATION (colonne gauche) ----
    bloom_str = ""
    if bloom_counts:
        items = []
        for en, fr in (("Remember", "connaître"), ("Understand", "comprendre"), ("Apply", "appliquer")):
            n = bloom_counts.get(en, 0) + bloom_counts.get(fr.capitalize(), 0)
            if n:
                items.append(f"{fr} <b>{n}</b>")
        bloom_str = " · ".join(items) if items else "-"

    chapters_str = ", ".join(sorted({r["chapitre"] for r in plan["rows"]}))

    id_rows = [
        [Paragraph("MATIÈRE", label_style), Paragraph(matiere_niveau, big_value_style)],
        [Paragraph("SOURCE", label_style), Paragraph(deck_name.split("-")[-1].strip() if "-" in deck_name else deck_name, value_style)],
        [Paragraph("CHAPITRES", label_style), Paragraph(chapters_str, value_style)],
    ]
    if has_exam:
        id_rows += [
            [Paragraph("EXAMEN", label_style), Paragraph(f"<b>{exam_date.strftime('%d %B %Y')}</b> &nbsp;&nbsp; <font color='#888'>(label : {exam_label})</font>", value_style)],
            [Paragraph("JOURS RESTANTS", label_style), Paragraph(f"<b>{days_to_exam}</b> jours", big_value_style)],
        ]
    else:
        id_rows += [
            [Paragraph("OBJECTIF", label_style), Paragraph("Apprentissage <b>libre</b> (sans date butoir)", value_style)],
        ]
    id_rows += [
        [Paragraph("VOLUME", label_style), Paragraph(f"{deck_metrics['n_notes_total']} notes" + (f" · {deck_metrics['n_cards_total']} cartes" if deck_metrics.get('n_cards_total') else "") + f" · {len(plan['rows'])} sections", value_style)],
        [Paragraph("DURÉE ESTIMÉE", label_style), Paragraph(f"≈ {deck_metrics['minutes_total']:.0f} minutes (~{math.ceil(deck_metrics['minutes_total']/60)} h cumulées)", value_style)],
        [Paragraph("MIX BLOOM", label_style), Paragraph(bloom_str or "-", value_style)],
    ]
    id_table = Table(id_rows, colWidths=[3.4 * cm, 8.6 * cm])
    id_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LINEBELOW", (0, 0), (-1, -2), 0.3, GREY_BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 0), (0, -1), GREY_LIGHT),
    ]))

    # ---- Construction du bloc MÉTHODE (colonne droite) ----
    if has_exam:
        exam_tag = f"Exam::{slug_tag(exam_label)}"
        cram_block = plan.get("cram_block")
        cram_str = ""
        if cram_block:
            cram_str = f"<b>{cram_block['cram_start']}</b> → <b>{exam_date.strftime('%Y-%m-%d')}</b> ({cram_block['cram_days']} jours)"
        method_rows = [
            [Paragraph("ÉTAPE 1", label_style),
             Paragraph(f"<b>Régler New cards/day = {deck_metrics.get('new_cards_anki', new_cards_per_day)}</b><br/><font size=8 color='#666'>Sur le deck Anki (clic droit → Options).</font>", value_style)],
            [Paragraph("ÉTAPE 2", label_style),
             Paragraph(f"<b>Régler Maximum interval = {max(30, days_to_exam)} jours</b><br/><font size=8 color='#666'>Force Anki à revoir avant l'examen.</font>", value_style)],
            [Paragraph("ÉTAPE 3", label_style),
             Paragraph("<b>Vérifier voix TTS installée</b><br/><font size=8 color='#666'>Réglages iOS/macOS → Voix → langue cible. Ou Paramètres Windows → Synthèse vocale.</font>", value_style)],
            [Paragraph("ÉTAPE 4", label_style),
             Paragraph(f"<b>Suivre le calendrier</b> (page 2)<br/><font size=8 color='#666'>Une section par jour en moyenne, 20-25 min par session.</font>", value_style)],
            [Paragraph("PHASE CRAM", label_style),
             Paragraph(f"<b>{cram_str if cram_str else 'Non applicable'}</b><br/><font size=8 color='#666'>Custom Study → Cram, ou Filtered Deck.</font>", value_style)],
            [Paragraph("TAG ANKI", label_style),
             Paragraph(f"<font face='Courier' size=9>{exam_tag}</font><br/><font size=8 color='#666'>Filtre clé pour créer un Filtered Deck de cram.</font>", value_style)],
        ]
    else:
        # Mode sans examen : méthode adaptée à l'apprentissage libre
        method_rows = [
            [Paragraph("ÉTAPE 1", label_style),
             Paragraph(f"<b>Régler New cards/day = {deck_metrics.get('new_cards_anki', new_cards_per_day)}</b><br/><font size=8 color='#666'>Sur le deck Anki (clic droit → Options).</font>", value_style)],
            [Paragraph("ÉTAPE 2", label_style),
             Paragraph("<b>Cadence libre, ~20 min/jour</b><br/><font size=8 color='#666'>Le SRS d'Anki présente les cartes au bon moment automatiquement.</font>", value_style)],
            [Paragraph("ÉTAPE 3", label_style),
             Paragraph("<b>Vérifier voix TTS installée</b><br/><font size=8 color='#666'>Réglages iOS/macOS → Voix → langue cible. Ou Paramètres Windows → Synthèse vocale.</font>", value_style)],
            [Paragraph("ÉTAPE 4", label_style),
             Paragraph("<b>Suivre l'ordre conseillé</b> (page 2)<br/><font size=8 color='#666'>Une section par jour en moyenne. Tu peux sauter/réordonner si besoin.</font>", value_style)],
            [Paragraph("RÉVISION", label_style),
             Paragraph("<b>FSRS recommandé</b> (Anki 23.10+)<br/><font size=8 color='#666'>Tools → Preferences → Scheduling. Ajuste la rétention cible (90% par défaut).</font>", value_style)],
            [Paragraph("FILTRES", label_style),
             Paragraph(f"<font face='Courier' size=9>tag:Topic::&lt;theme&gt;</font><br/><font size=8 color='#666'>Réviser par sujet transversal (cf. tags Topic:: sur chaque carte).</font>", value_style)],
        ]
    method_table = Table(method_rows, colWidths=[3.0 * cm, 9.5 * cm])
    method_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LINEBELOW", (0, 0), (-1, -2), 0.3, GREY_BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 0), (0, -1), GREY_LIGHT),
    ]))

    # ---- Container 2 colonnes avec headers ----
    two_col = Table(
        [
            [Paragraph("IDENTIFICATION", block_title_style),
             Paragraph("MÉTHODE", block_title_style)],
            [id_table, method_table],
        ],
        colWidths=[12.5 * cm, 13.0 * cm],
    )
    two_col.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, 0), 8),
        ("RIGHTPADDING", (0, 0), (-1, 0), 8),
        ("TOPPADDING", (0, 0), (-1, 0), 6),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("LEFTPADDING", (0, 1), (-1, 1), 0),
        ("RIGHTPADDING", (0, 1), (-1, 1), 0),
        ("TOPPADDING", (0, 1), (-1, 1), 0),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 0),
    ]))
    story.append(two_col)
    story.append(Spacer(1, 14))

    # ---- Bloc warnings (si présents) ----
    if plan.get("warnings"):
        for w in plan["warnings"]:
            story.append(Paragraph(f"⚠ <b>Avertissement :</b> {w}", warn_style))

    # ---- Bloc A : Index des sujets transversaux (page 1, mode sans-examen) ----
    # En mode avec examen, la page 1 est déjà bien remplie, on passe.
    if not has_exam and subject_counts:
        # Trier par volume décroissant, top 15
        sorted_subjects = sorted(subject_counts.items(), key=lambda kv: -kv[1])[:15]
        if sorted_subjects:
            # En-tête du bloc
            story.append(Spacer(1, 4))
            story.append(Paragraph(
                "<font size=11 color='white'><b>&nbsp;&nbsp;SUJETS TRANSVERSAUX &nbsp;&nbsp;&nbsp;"
                "<font color='#aac'>(tags Topic:: utilisables pour révision thématique)</font></b></font>",
                ParagraphStyle("BlockH", parent=styles["Normal"], fontSize=11,
                               textColor=colors.white, backColor=NAVY,
                               borderPadding=6, spaceAfter=0, leading=18)
            ))
            # Tableau en pastilles 3 colonnes
            pill_rows = []
            n_per_row = 4
            for i in range(0, len(sorted_subjects), n_per_row):
                row = []
                for j in range(n_per_row):
                    if i + j < len(sorted_subjects):
                        name, count = sorted_subjects[i + j]
                        cell = Paragraph(
                            f"<font size=9><b>{name}</b> "
                            f"<font color='#888'>({count})</font></font>",
                            value_style
                        )
                        row.append(cell)
                    else:
                        row.append("")
                pill_rows.append(row)
            pill_table = Table(pill_rows, colWidths=[6.4*cm] * n_per_row)
            pill_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), GREY_LIGHT),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LINEBELOW", (0, 0), (-1, -1), 0.3, colors.white),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]))
            story.append(pill_table)
            story.append(Spacer(1, 6))

    # ---- Footer page 1 ----
    story.append(Spacer(1, 8))
    p2_label = "calendrier d'étude" if has_exam else "ordre d'étude conseillé"
    story.append(Paragraph(
        f"<font size=8 color='#888'>"
        f"Page 1/2 - Fiche récapitulative. <b>Page 2 :</b> {p2_label} + index des sujets."
        f"</font>",
        value_style
    ))

    # ========================================================================
    # PAGE 2 - CALENDRIER D'ÉTUDE (avec date) ou LISTE SÉQUENTIELLE (sans date)
    # ========================================================================

    story.append(PageBreak())

    if has_exam:
        story.append(Paragraph("Calendrier d'étude", h2_style))
        weeks = build_calendar_grid(plan["rows"], today, exam_date)
    else:
        story.append(Paragraph("Plan d'étude conseillé", h2_style))
        weeks = None
        # Mode séquentiel : tableau des sections dans l'ordre, avec volume + durée + cumul
        seq_data = [[
            Paragraph("<b>Ordre</b>", cal_header_style),
            Paragraph("<b>Chapitre</b>", cal_header_style),
            Paragraph("<b>Section</b>", cal_header_style),
            Paragraph("<b>Cartes</b>", cal_header_style),
            Paragraph("<b>Min.</b>", cal_header_style),
            Paragraph("<b>Cumul (j)</b>", cal_header_style),
        ]]
        cumul_notes = 0
        for i, r in enumerate(plan["rows"], start=1):
            cumul_notes += r["notes_count"]
            cumul_days = math.ceil(cumul_notes / new_cards_per_day)
            seq_data.append([
                Paragraph(f"<b>{i}</b>", value_style),
                Paragraph(f"<font size=9 color='#666'>{r['chapitre']}</font>", value_style),
                Paragraph(f"<b>{r['section']}</b>", value_style),
                Paragraph(f"{r['notes_count']}", value_style),
                Paragraph(f"{r['minutes_estim']}", value_style),
                Paragraph(f"<b>J+{cumul_days}</b>", value_style),
            ])
        seq_table = Table(
            seq_data,
            colWidths=[1.5*cm, 5.5*cm, 9.5*cm, 2.0*cm, 2.0*cm, 2.5*cm],
            repeatRows=1,
        )
        seq_table.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.3, GREY_BORDER),
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("ALIGN", (0, 0), (0, -1), "CENTER"),
            ("ALIGN", (3, 0), (5, -1), "CENTER"),
        ]))
        story.append(seq_table)
        story.append(Spacer(1, 12))
        story.append(Paragraph(
            f"<font size=9 color='#666'>Cadence calculée à <b>{new_cards_per_day}</b> nouvelles notes/jour. "
            f"Ajustable dans Anki (clic droit sur le deck → Options). "
            f"Le SRS replanifie les révisions automatiquement.</font>",
            value_style
        ))

        # ---- Bloc D : Index par sujet avec filtres Anki utilisables ----
        if subject_counts:
            sorted_subjects = sorted(subject_counts.items(), key=lambda kv: -kv[1])
            if sorted_subjects:
                story.append(Spacer(1, 16))
                story.append(Paragraph(
                    "Révision thématique transversale",
                    ParagraphStyle("H3Sujet", parent=styles["Heading3"],
                                   fontSize=12, textColor=NAVY, spaceAfter=6)
                ))
                story.append(Paragraph(
                    "<font size=9 color='#666'>Au lieu de réviser par chapitre (page 2 du tableau ci-dessus), tu peux faire "
                    "des sessions <b>thématiques</b> via le menu Anki <i>Custom Study → Study by card state or tags</i>. "
                    "Copie le filtre voulu :</font>",
                    value_style
                ))
                story.append(Spacer(1, 6))
                # Tableau : Sujet / Nb cartes / Filtre Anki
                d_data = [[
                    Paragraph("<b>Sujet</b>", cal_header_style),
                    Paragraph("<b>Cartes</b>", cal_header_style),
                    Paragraph("<b>Filtre Anki (à coller)</b>", cal_header_style),
                ]]
                for name, count in sorted_subjects:
                    d_data.append([
                        Paragraph(f"<b>{name}</b>", value_style),
                        Paragraph(f"{count}", value_style),
                        Paragraph(f"<font face='Courier' size=9>tag:Topic::{name}</font>", value_style),
                    ])
                d_table = Table(d_data, colWidths=[8.0 * cm, 2.0 * cm, 13.0 * cm], repeatRows=1)
                d_table.setStyle(TableStyle([
                    ("GRID", (0, 0), (-1, -1), 0.3, GREY_BORDER),
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("ALIGN", (1, 0), (1, -1), "CENTER"),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ]))
                story.append(d_table)

    if has_exam:
        if not weeks:
            story.append(Paragraph("Pas de plan calculable (date d'examen trop proche ou passée).", value_style))
        else:
            # Légende
            legend_rows = [[
                _legend_box(BLUE_BG, "Intro"),
                _legend_box(ORANGE_BG, "Cram"),
                _legend_box(RED_BG, "Examen"),
                _legend_box(GREEN_BG, "Aujourd'hui"),
                _legend_box(PAST_BG, "Passé"),
            _legend_box(WAIT_BG, "Avant intro", border=True),
        ]]
        legend_table = Table(legend_rows, colWidths=[3 * cm] * 6, rowHeights=[0.7 * cm])
        legend_table.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("LEFTPADDING", (0, 0), (-1, -1), 2),
            ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ]))
        story.append(legend_table)
        story.append(Spacer(1, 8))

        # Header row : Lun Mar Mer Jeu Ven Sam Dim
        day_headers = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
        cal_data = [[Paragraph(h, cal_header_style) for h in day_headers]]

        # Style global
        cal_style = [
            ("GRID", (0, 0), (-1, -1), 0.4, GREY_BORDER),
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("VALIGN", (0, 0), (-1, 0), "MIDDLE"),
            ("VALIGN", (0, 1), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 1), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 1), (-1, -1), 4),
            ("LEFTPADDING", (0, 1), (-1, -1), 4),
            ("RIGHTPADDING", (0, 1), (-1, -1), 4),
        ]

        for week_idx, week in enumerate(weeks, start=1):
            row = []
            for col_idx, cell in enumerate(week):
                # Couleur de fond selon phase
                phase = cell["phase"]
                if cell["date"] == today:
                    bg = GREEN_BG
                elif phase == "exam":
                    bg = RED_BG
                elif phase == "after_exam":
                    bg = PAST_BG
                elif phase == "cram":
                    bg = ORANGE_BG
                elif phase == "intro":
                    bg = BLUE_BG
                elif phase == "past":
                    bg = PAST_BG
                else:  # wait
                    bg = WAIT_BG
                cal_style.append(("BACKGROUND", (col_idx, week_idx), (col_idx, week_idx), bg))
                row.append(_format_calendar_cell(cell, cal_day_style, exam_date, today))
            cal_data.append(row)

        # Largeur 7 colonnes égales sur la largeur utile (~ 27 cm)
        col_width = 26.5 * cm / 7
        n_weeks = len(weeks)
        # Hauteur dynamique : moins de semaines = cellules plus hautes
        row_h_first = 0.7 * cm
        row_h_cell = min(3.0 * cm, (15.5 * cm) / max(1, n_weeks))

        cal_table = Table(
            cal_data,
            colWidths=[col_width] * 7,
            rowHeights=[row_h_first] + [row_h_cell] * n_weeks,
        )
        cal_table.setStyle(TableStyle(cal_style))
        story.append(cal_table)

    # Build PDF
    doc.build(story)


def _legend_box(color, label, border=False):
    """Crée une mini-cellule de légende colorée pour le calendrier."""
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors as rc
    from reportlab.lib.units import cm
    t = Table([[" ", label]], colWidths=[0.7 * cm, 2.3 * cm])
    style = [
        ("BACKGROUND", (0, 0), (0, 0), color),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("LEFTPADDING", (1, 0), (1, 0), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]
    if border:
        style.append(("BOX", (0, 0), (0, 0), 0.5, rc.HexColor("#999999")))
    t.setStyle(TableStyle(style))
    return t


def _format_calendar_cell(cell: dict[str, Any], style, exam_date: date, today: date):
    """Formate le contenu d'une cellule calendrier."""
    from reportlab.platypus import Paragraph
    day = cell["date"]
    day_num = day.day
    phase = cell["phase"]
    sections = cell.get("sections", [])

    # Marquer le mois quand on change
    if day.day == 1:
        date_label = f"<b>1 {day.strftime('%b')}</b>"
    else:
        date_label = f"<b>{day_num}</b>"

    parts = [date_label]

    # Marqueurs spéciaux
    if day == exam_date:
        parts.append("<font size=8 color='#c62828'><b>EXAMEN</b></font>")
    elif phase == "cram":
        parts.append("<font size=7 color='#a64500'><b>CRAM</b></font>")
    elif phase == "past":
        parts.append("<font size=7 color='#999'>passé</font>")

    # Sections du jour
    for s in sections[:2]:  # Max 2 sections affichées
        # Nom court (max 22 chars)
        name = s["name"]
        if len(name) > 22:
            name = name[:21] + "…"
        notes = s.get("notes", 0)
        parts.append(f"<font size=7>{name} <font color='#888'>({notes})</font></font>")

    if len(sections) > 2:
        parts.append(f"<font size=6 color='#888'>+{len(sections) - 2} autres</font>")

    return Paragraph("<br/>".join(parts), style)


def build_calendar_grid(
    plan_rows: list[dict[str, Any]],
    today: date,
    exam_date: date,
    cram_buffer_days: int = CRAM_DAYS_BEFORE_EXAM,
) -> list[list[dict[str, Any]]]:
    """
    Construit une grille calendrier hebdomadaire (lundi à dimanche).

    Retourne une liste de semaines. Chaque semaine = liste de 7 cellules.
    Chaque cellule = dict avec : date, phase, sections.

    La grille commence au lundi de la semaine d'intro_start (ou today si en retard),
    et finit au dimanche de la semaine d'examen.
    """
    if not plan_rows:
        return []

    intro_dates = [
        datetime.strptime(r["date_intro_debut"], "%Y-%m-%d").date()
        for r in plan_rows if r.get("date_intro_debut")
    ]
    if not intro_dates:
        return []

    intro_start = min(intro_dates)
    cram_start = exam_date - timedelta(days=cram_buffer_days)

    # Grid commence à la semaine d'intro_start (sauf si today est plus tard = élève en retard)
    grid_start_anchor = max(intro_start, today) if today > intro_start else intro_start
    # On garde une semaine en arrière pour mettre today en évidence si présent
    if today < intro_start and today >= intro_start - timedelta(days=7):
        grid_start_anchor = today
    grid_start = grid_start_anchor - timedelta(days=grid_start_anchor.weekday())

    # Alignement sur le dimanche de la semaine du exam
    grid_end = exam_date + timedelta(days=(6 - exam_date.weekday()))

    # Map jour → infos (sections commençant ce jour-là)
    day_info: dict[date, dict[str, Any]] = {}
    for r in plan_rows:
        if not r.get("date_intro_debut"):
            continue
        debut = datetime.strptime(r["date_intro_debut"], "%Y-%m-%d").date()
        info = day_info.setdefault(debut, {"sections": []})
        info["sections"].append({
            "name": r["section"],
            "chapitre": r["chapitre"],
            "notes": r["notes_count"],
        })

    # Phases
    weeks = []
    current = grid_start
    while current <= grid_end:
        week = []
        for i in range(7):
            day = current + timedelta(days=i)
            info = day_info.get(day, {"sections": []})
            info = dict(info)
            info["date"] = day
            if day == exam_date:
                info["phase"] = "exam"
            elif day > exam_date:
                info["phase"] = "after_exam"
            elif day < today:
                info["phase"] = "past"
            elif day < intro_start:
                info["phase"] = "wait"
            elif day >= cram_start:
                info["phase"] = "cram"
            else:
                info["phase"] = "intro"
            week.append(info)
        weeks.append(week)
        current += timedelta(days=7)

    return weeks



# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------


def _autotest() -> int:
    import tempfile
    from review_plan import compute_review_plan
    sections = [
        {"matiere_niveau": "Course", "source": "Book", "chapitre": "Ch 1", "section": "A",
         "deck_path": "Course::Book::Ch 1::A", "notes_count": 30, "minutes_estim": 30.0},
        {"matiere_niveau": "Course", "source": "Book", "chapitre": "Ch 2", "section": "B",
         "deck_path": "Course::Book::Ch 2::B", "notes_count": 25, "minutes_estim": 25.0},
    ]
    metrics = {"n_notes_total": 55, "minutes_total": 55.0, "n_cards_total": 60}
    with tempfile.TemporaryDirectory() as tmp:
        for exam in (date.today() + timedelta(days=45), None):
            plan = compute_review_plan(sections, exam_date=exam)
            out = Path(tmp) / f"plan_{'dated' if exam else 'free'}.pdf"
            generate_review_plan_pdf(out, "Autotest deck", "Course", exam, "Final" if exam else None,
                                     plan, metrics, {"Remember": 30, "Apply": 25}, {"Sample": 10})
            assert out.exists() and out.stat().st_size > 1000, f"empty PDF: {out}"
    print("OK - pdf_plan autotest")
    return 0


if __name__ == "__main__":
    import sys
    if "--autotest" in sys.argv[1:]:
        sys.exit(_autotest())
    print("pdf_plan.py is a library. Run with --autotest to self-check.")
