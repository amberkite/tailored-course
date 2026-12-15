#!/usr/bin/env python3
"""Build a self-contained interactive-simulation page (one HTML file) from a sim.json.

Standalone script (standard library only, plus `cdn_assets.py`, `skins.py` and
`page_guard.py` from the same folder; Playwright is optional and used only by
--autotest). It imports nothing from any other skill or project.

Usage:
    build_simulation_html.py <sim.json> <out.html> [--skin <name>] [--offline-assets <folder>]
    build_simulation_html.py <sim.json> <out.html> --autotest
    build_simulation_html.py --autotest

--skin <name> gives the page the colours and font of a skin of ../skins/
(basic, the default, clean, lisible, encre); it wins over the "skin" key of
sim.json. An unknown skin stops with exit 2 (option) or 1 (key), listing the
skins. The widget drawings keep their own palette.

Deterministic and offline: the page holds no randomness, no network call
besides the pinned KaTeX (CDN with integrity hash, or inline with
--offline-assets), no AI service and no storage; the same sim.json gives the
same page, byte for byte. build() refuses a page whose own code breaks that
rule (see page_guard.py).

Compare runs: the widgets with continuous parameters (function-plot,
fraction-bars, geometry, projectile, pendulum, circuit-ohm) have "Pin this
run" (up to 3 runs, each drawn pale with its own dash pattern and colour and
labelled with its settings), a line per output giving the difference between
the last pinned run and the current one ("Period: 2.01 s -> 4.02 s (+100 %)"),
a table of the runs (settings and results, a real table with caption and
headers), "Clear runs" and "Back to starting values". A mission can ask
"pin a run, change one setting only, compare" (control of variables).

Exit codes: 0 success, 1 invalid spec or failed autotest, 2 usage or I/O error.
With --autotest and no arguments the script tests itself on a built-in spec
(one simulation per widget). With --autotest and arguments it also builds and
checks the given sim.json.

sim.json
--------
{
  "title": "...", "lang": "fr" | "en",
  "skin": "clean" | "basic" | "lisible" | "encre"      # optional, default basic
  "simulations": [{
    "id": "s1", "notion": "what the simulation is about",
    "widget": "function-plot" | "fraction-bars" | "geometry" | "projectile"
              | "pendulum" | "circuit-ohm" | "logic-truth-table"
              | "algorithm-stepper" | "critical-path"
              | "domain-partition" | "sign-chart",
    "params": { ...widget parameters, see below... },
    "mission": {"predict": "...", "manipulate": "...", "explain": "...",
                "expected": "..."}           # expected is optional
  }]
}

Every simulation is a three-step mission: 1. Predict (a written prediction is
required before the controls unlock), 2. Manipulate (a precise instruction),
3. Explain (a written explanation, then "Compare with the explanation" shows
the expected explanation when one is given). Mission text may use $...$ and
$$...$$ LaTeX (KaTeX from the jsDelivr CDN with an integrity hash, or inline with --offline-assets <folder>; readable without it) and **bold**.

Nothing from the JSON is ever executed. Function expressions go through a small
safe parser (+ - * / ^, parentheses, x, sin cos tan exp log sqrt abs, constants
pi and e, named slider parameters; implicit products such as 2x are accepted),
both here at build time and in the page; any other identifier, call or symbol
is rejected. Boolean expressions use a separate safe parser (and or not xor
nand nor, & | ! ^ ~, 0 1 true false, variables A..Z).

Slider specs are {"min","max","step","value","label"?,"unit"?}; omitted keys
take the defaults shown below.

Widgets and params
------------------
function-plot       {"functions": [{"expr": "a*x+b", "label": "f"?}] (1 or 2),
                     "sliders": [{"name": "a", "min", "max", "step", "value", "label"?}],
                     "view": {"xmin","xmax","ymin","ymax"} (default -10..10),
                     "track": true, "track_x": 1,
                     "zeros": false}   zeros: true marks and reads the zeros of the first curve
                     (an IRR: where the NPV curve crosses 0); the tracked point lands on track_x
fraction-bars       {"a": {"n": 1, "d": 2}, "b": {"n": 1, "d": 3}, "max_den": 12}
geometry            {"points": [[2,2],[10,2],[2,8]], "snap": 0.5,
                     "show": ["angles", "pythagoras"]}   (grid is 16 x 10 units)
projectile          {"v": slider (5..50, 20 m/s), "angle": slider (5..85, 45 deg),
                     "g": slider (1.6..25, 9.8 m/s2), "h0": 0 (initial height, m)}
pendulum            {"length": slider (0.2..3, 1 m), "g": slider (1.6..25, 9.8),
                     "amplitude": slider (2..60, 15 deg)}
circuit-ohm         {"u": slider (0..24, 12 V), "r1": slider (1..100, 10 ohm),
                     "r2": slider (1..100, 20 ohm),
                     "mode": "single" | "series" | "parallel",
                     "mode_choice": true}
logic-truth-table   {"expr": "(A and B) or not C", "initial": {"A": true}?}
                    (up to 4 variables)
algorithm-stepper   {"code": ["line", ...]?, "variables": {"i": 0, "total": 0},
                     "steps": [{"explain": "...", "line": 1-based?,
                                "set": {"i": "i + 1"}? | "state": {"i": 1}?}]}
                    "set" expressions are evaluated with the safe parser on
                    the state before the step (simultaneous assignment).
critical-path       {"tasks": [{"id": "A", "name": "...", "duration": 3,
                                "deps": ["..."]}], "unit": "days"?}

domain-partition    {"items": [{"id": "a", "label": "...", "detail": "..."?}] (3 to 16),
                     "suggested_names": ["core", "supporting"]?,
                     "reference": {"zones": [{"name": "...", "items": ["a"], "why": "..."?}],
                                   "alternatives": "other partitions that hold"?,
                                   "notes": {"a": "why this item is there"}?}}
                    The learner creates and names zones, sorts the items by drag
                    or by a list, then compares with the reference partition. The
                    comparison is on which items are together, never on zone
                    names, and says the reference is not the only answer when
                    "alternatives" is given.

sign-chart          {"expr": "a*x^2+b*x+c", "sliders": [...] (as function-plot),
                     "view": {"xmin": -10, "xmax": 10},
                     "relation": ">" | ">=" | "<" | "<=",   (default ">")
                     "relation_choice": true}
                    A number line with the zeros (o), the forbidden values (||)
                    and the sign of the expression between them, a sign table,
                    and the solution set of "expr relation 0", shaded on the
                    line and written in interval notation. Zeros where the sign
                    does not change (double roots) are found too. Everything is
                    computed on the window [xmin ; xmax] only, and the page says
                    so: the ends are the window's, never infinity.

To add a widget: (1) add a normalizer to NORMALIZERS; (2) add a function
W["name"] = function (host, params) {...} to the page script in HTML_TEMPLATE;
(3) add a case to AUTOTEST_SPEC and to the browser checks. --autotest checks
that every registered widget exists in the page script.
"""

import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cdn_assets  # noqa: E402  (pinned KaTeX, integrity hash, offline copies)
import page_guard  # noqa: E402  (no randomness, no network, no AI service in the page)
import skins  # noqa: E402  (page colours and font of ../skins/<name>.css)

CDN_PREFIX = cdn_assets.CDN_PREFIX  # the only host a built page may load from

WIDGET_NAMES = (
    "function-plot", "fraction-bars", "geometry", "projectile", "pendulum",
    "circuit-ohm", "logic-truth-table", "algorithm-stepper", "critical-path", "domain-partition",
    "sign-chart",
)

I18N = {
    "fr": {
        "intro": "Chaque simulation se fait en trois temps : prédis d'abord, manipule ensuite, explique enfin. Tant que ta prédiction n'est pas écrite et validée, les curseurs restent verrouillés. Rien n'est envoyé : tout reste dans ce navigateur.",
        "sim_n": "Simulation {n} sur {total}",
        "step1": "1. Prédis",
        "step2": "2. Manipule",
        "step3": "3. Explique",
        "predict_label": "Ta prédiction",
        "predict_btn": "Valider ma prédiction et débloquer la simulation",
        "predict_need": "Écris d'abord une prédiction (quelques mots suffisent), puis valide.",
        "predict_saved": "Prédiction validée. La simulation est débloquée.",
        "locked_note": "Simulation verrouillée : écris et valide ta prédiction pour débloquer les curseurs.",
        "unlocked_note": "Simulation débloquée : suis la consigne ci-dessus.",
        "legend": "Simulation : {notion}",
        "explain_label": "Ton explication",
        "compare_btn": "Comparer avec l'explication",
        "compare_need": "Écris d'abord ton explication, puis compare.",
        "your_explanation": "Ton explication",
        "expected_title": "Explication attendue",
        "no_expected": "Pas d'explication de référence pour cette simulation : relis ce que tu as observé et confronte-le à ta prédiction.",
        "your_prediction": "Rappel de ta prédiction",
        "reset": "Réinitialiser",
        "run_pin": "Figer cet essai", "run_clear": "Effacer les essais", "run_reset": "Revenir aux réglages de départ",
        "run_full": "{n} essais figés au plus : efface-les pour en figer d'autres.",
        "run_pinned": "Essai {n} figé : {params}.", "run_cleared": "Essais effacés.", "run_restored": "Réglages de départ rétablis.",
        "run_none": "Fige un essai, change un seul réglage, puis compare : l'écart s'affiche ici.",
        "run_delta": "Écart avec l'essai {n}", "run_line": "{label} : {a} → {b} {pct}",
        "run_table": "Essais comparés", "run_col": "Essai", "run_n": "Essai {n}", "run_now": "Actuel",
        "pd_period": "Période", "pd_trace": "Angle du pendule au cours du temps", "pd_time": "temps (s)",
        "pj_short_v": "v", "pj_short_angle": "angle", "fb_short_a": "A", "fb_short_b": "B",
        "fp_zoom_in": "Zoom avant", "fp_zoom_out": "Zoom arrière", "fp_reset": "Vue d'origine",
        "fp_track": "Point suivi : x", "fp_intersection": "Intersection", "fp_no_inter": "aucune intersection dans la fenêtre",
        "fp_zeros": "Zéros de {f}", "fp_no_zero": "aucun zéro dans la fenêtre",
        "fp_label": "Graphique de fonction",
        "fb_num_a": "Numérateur de A", "fb_den_a": "Dénominateur de A",
        "fb_num_b": "Numérateur de B", "fb_den_b": "Dénominateur de B",
        "fb_bar_a": "A", "fb_bar_b": "B", "fb_bar_sum": "A + B",
        "fb_split": "Redécouper au dénominateur commun", "fb_unsplit": "Revenir aux parts d'origine",
        "fb_common": "Dénominateur commun", "fb_a": "A redécoupée", "fb_b": "B redécoupée",
        "fb_sum": "Somme", "fb_decimal": "Valeur décimale",
        "fb_unequal": "Les parts de A et de B n'ont pas la même taille : on ne peut pas encore additionner les numérateurs.",
        "fb_equal": "Toutes les parts ont maintenant la même taille : on additionne les numérateurs, le dénominateur ne change pas.",
        "fb_label": "Barres de fractions",
        "geo_move": "Déplace les sommets A, B, C à la souris, ou au clavier (flèches) après avoir sélectionné un sommet avec Tab.",
        "geo_vertex": "Sommet {name}", "geo_angle": "Angle en {name}", "geo_side": "Côté {name}",
        "geo_sum": "Somme des angles", "geo_small": "Somme des carrés des deux petits côtés",
        "geo_big": "Carré du plus grand côté", "geo_right": "Triangle rectangle (au demi-degré près) : Pythagore s'applique.",
        "geo_notright": "Triangle non rectangle : les deux carrés ne sont pas égaux.",
        "geo_flat": "Triangle aplati : les trois points sont alignés.",
        "geo_label": "Triangle dont les sommets se déplacent",
        "pj_v": "Vitesse initiale", "pj_angle": "Angle de tir", "pj_g": "Gravité g",
        "pj_launch": "Lancer", "pj_range": "Portée", "pj_hmax": "Hauteur maximale", "pj_time": "Durée du vol",
        "pj_note": "Trait pointillé : la trajectoire des curseurs actuels. Trait plein : le dernier lancer. Gris : le lancer d'avant.",
        "pj_label": "Trajectoire d'un projectile",
        "pd_length": "Longueur L", "pd_g": "Gravité g", "pd_amp": "Amplitude de départ",
        "pd_measured": "Période mesurée (simulation)", "pd_theory": "Période théorique 2π√(L/g)",
        "pd_diff": "Écart", "pd_play": "Lecture", "pd_pause": "Pause", "pd_phase": "Position dans le cycle",
        "pd_elapsed": "Temps écoulé", "pd_label": "Pendule qui oscille",
        "ck_u": "Tension U", "ck_r1": "Résistance R1", "ck_r2": "Résistance R2",
        "ck_mode": "Montage", "ck_single": "Une résistance", "ck_series": "Deux en série", "ck_parallel": "Deux en parallèle",
        "ck_req": "Résistance équivalente", "ck_i": "Courant total I", "ck_p": "Puissance",
        "ck_u1": "Tension aux bornes de R1", "ck_u2": "Tension aux bornes de R2",
        "ck_i1": "Courant dans R1", "ck_i2": "Courant dans R2", "ck_law": "I = U / R",
        "ck_label": "Schéma du circuit électrique",
        "lg_inputs": "Entrées (clique pour changer)", "lg_output": "Sortie", "lg_table": "Table de vérité",
        "lg_gates": "Schéma des portes", "lg_now": "ligne actuelle", "lg_label": "Schéma de portes logiques",
        "lg_col_out": "Sortie",
        "al_code": "Algorithme", "al_vars": "Variables", "al_prev": "Étape précédente", "al_next": "Étape suivante",
        "al_reset": "Recommencer", "al_auto": "Lecture automatique", "al_stop": "Arrêter",
        "al_step": "Étape {n} sur {total}", "al_start": "État initial, avant la première étape.",
        "al_var": "Variable", "al_value": "Valeur",
        "cp_task": "Tâche", "cp_name": "Nom", "cp_dur": "Durée", "cp_es": "Début tôt", "cp_ef": "Fin tôt",
        "cp_ls": "Début tard", "cp_lf": "Fin tard", "cp_float": "Marge", "cp_crit": "Critique",
        "cp_yes": "oui", "cp_no": "non", "cp_total": "Durée du projet", "cp_path": "Chemin critique",
        "cp_unit": "jours", "cp_gantt": "Diagramme de Gantt", "cp_crit_short": "critique",
        "cp_alt": "(+ {n} autre(s) chemin(s))", "cp_label": "Diagramme de Gantt des tâches",
        "cp_table": "Tâches et dates",
        "sc_label": "Droite des réels avec le signe de l'expression",
        "sc_rel": "Inéquation", "sc_zeros": "Zéros", "sc_none": "aucun", "sc_poles": "Valeurs interdites",
        "sc_solution": "Solutions", "sc_empty": "aucune solution dans la fenêtre", "sc_all": "toute la fenêtre",
        "sc_table": "Tableau de signes", "sc_window": "Calculé sur la fenêtre [{a} ; {b}] seulement : les bornes sont celles de la fenêtre, pas l'infini.",
        "sc_sign": "Signe", "sc_zero_mark": "0", "sc_pole_mark": "interdit",
        "dp_label": "Éléments à ranger dans des zones",
        "dp_hint": "Glisse un élément sur une zone, ou choisis sa zone dans la liste de l'élément (clavier compris).",
        "dp_name": "Nom de la nouvelle zone", "dp_add": "Créer la zone", "dp_suggest": "Noms proposés :",
        "dp_pool": "À ranger", "dp_zones": "Tes zones", "dp_none": "Non rangé", "dp_empty": "(vide)",
        "dp_place": "Zone de « {item} »", "dp_del": "Supprimer la zone {name}",
        "dp_compare": "Comparer avec la référence", "dp_need_zone": "Crée d'abord au moins une zone et range tes éléments.",
        "dp_need_all": "Il reste {n} élément(s) à ranger avant de comparer.",
        "dp_ref": "Découpage de référence", "dp_agree": "Accord avec la référence : {a} paires d'éléments sur {t} sont traitées pareil (ensemble ou séparées).",
        "dp_together": "Dans la référence, ces éléments vont ensemble : {items}.", "dp_you_together": "Toi aussi, tu les as rangés ensemble.",
        "dp_you_apart": "Toi, tu les as séparés : {where}.", "dp_mixed": "Ta zone « {name} » réunit des éléments que la référence sépare : {groups}.",
        "dp_ok": "Ta zone « {name} » correspond à une zone de la référence.",
        "dp_alt": "Autres découpages acceptables", "dp_notone": "La référence n'est pas la seule bonne réponse : un autre découpage peut tenir si tu sais le justifier.",
        "dp_why": "Pourquoi", "dp_in": "dans « {name} »",
    },
    "en": {
        "intro": "Every simulation has three steps: predict first, then manipulate, then explain. Until your prediction is written and confirmed, the controls stay locked. Nothing is sent anywhere: everything stays in this browser.",
        "sim_n": "Simulation {n} of {total}",
        "step1": "1. Predict",
        "step2": "2. Manipulate",
        "step3": "3. Explain",
        "predict_label": "Your prediction",
        "predict_btn": "Confirm my prediction and unlock the simulation",
        "predict_need": "Write a prediction first (a few words are enough), then confirm.",
        "predict_saved": "Prediction confirmed. The simulation is unlocked.",
        "locked_note": "Simulation locked: write and confirm your prediction to unlock the controls.",
        "unlocked_note": "Simulation unlocked: follow the instruction above.",
        "legend": "Simulation: {notion}",
        "explain_label": "Your explanation",
        "compare_btn": "Compare with the explanation",
        "compare_need": "Write your explanation first, then compare.",
        "your_explanation": "Your explanation",
        "expected_title": "Expected explanation",
        "no_expected": "No reference explanation for this simulation: reread what you observed and set it against your prediction.",
        "your_prediction": "Reminder of your prediction",
        "reset": "Reset",
        "run_pin": "Pin this run", "run_clear": "Clear runs", "run_reset": "Back to starting values",
        "run_full": "At most {n} pinned runs: clear them to pin new ones.",
        "run_pinned": "Run {n} pinned: {params}.", "run_cleared": "Runs cleared.", "run_restored": "Starting values restored.",
        "run_none": "Pin a run, change one setting only, then compare: the difference shows here.",
        "run_delta": "Difference from run {n}", "run_line": "{label}: {a} → {b} {pct}",
        "run_table": "Compared runs", "run_col": "Run", "run_n": "Run {n}", "run_now": "Current",
        "pd_period": "Period", "pd_trace": "Angle of the pendulum over time", "pd_time": "time (s)",
        "pj_short_v": "v", "pj_short_angle": "angle", "fb_short_a": "A", "fb_short_b": "B",
        "fp_zoom_in": "Zoom in", "fp_zoom_out": "Zoom out", "fp_reset": "Original view",
        "fp_track": "Tracked point: x", "fp_intersection": "Intersection", "fp_no_inter": "no intersection in the window",
        "fp_zeros": "Zeros of {f}", "fp_no_zero": "no zero in the window",
        "fp_label": "Function graph",
        "fb_num_a": "Numerator of A", "fb_den_a": "Denominator of A",
        "fb_num_b": "Numerator of B", "fb_den_b": "Denominator of B",
        "fb_bar_a": "A", "fb_bar_b": "B", "fb_bar_sum": "A + B",
        "fb_split": "Re-cut to the common denominator", "fb_unsplit": "Back to the original pieces",
        "fb_common": "Common denominator", "fb_a": "A re-cut", "fb_b": "B re-cut",
        "fb_sum": "Sum", "fb_decimal": "Decimal value",
        "fb_unequal": "The pieces of A and B are not the same size: you cannot add the numerators yet.",
        "fb_equal": "All pieces are now the same size: add the numerators, the denominator does not change.",
        "fb_label": "Fraction bars",
        "geo_move": "Drag the vertices A, B, C with the mouse, or with the arrow keys after selecting a vertex with Tab.",
        "geo_vertex": "Vertex {name}", "geo_angle": "Angle at {name}", "geo_side": "Side {name}",
        "geo_sum": "Sum of the angles", "geo_small": "Sum of the squares of the two shorter sides",
        "geo_big": "Square of the longest side", "geo_right": "Right triangle (to within half a degree): Pythagoras applies.",
        "geo_notright": "Not a right triangle: the two squares are not equal.",
        "geo_flat": "Flat triangle: the three points are in line.",
        "geo_label": "Triangle with movable vertices",
        "pj_v": "Launch speed", "pj_angle": "Launch angle", "pj_g": "Gravity g",
        "pj_launch": "Launch", "pj_range": "Range", "pj_hmax": "Maximum height", "pj_time": "Flight time",
        "pj_note": "Dashed line: the path for the current sliders. Solid line: the last launch. Grey: the launch before.",
        "pj_label": "Path of a projectile",
        "pd_length": "Length L", "pd_g": "Gravity g", "pd_amp": "Starting amplitude",
        "pd_measured": "Measured period (simulation)", "pd_theory": "Theoretical period 2π√(L/g)",
        "pd_diff": "Difference", "pd_play": "Play", "pd_pause": "Pause", "pd_phase": "Position in the cycle",
        "pd_elapsed": "Elapsed time", "pd_label": "Swinging pendulum",
        "ck_u": "Voltage U", "ck_r1": "Resistance R1", "ck_r2": "Resistance R2",
        "ck_mode": "Circuit", "ck_single": "One resistor", "ck_series": "Two in series", "ck_parallel": "Two in parallel",
        "ck_req": "Equivalent resistance", "ck_i": "Total current I", "ck_p": "Power",
        "ck_u1": "Voltage across R1", "ck_u2": "Voltage across R2",
        "ck_i1": "Current in R1", "ck_i2": "Current in R2", "ck_law": "I = U / R",
        "ck_label": "Electric circuit diagram",
        "lg_inputs": "Inputs (click to toggle)", "lg_output": "Output", "lg_table": "Truth table",
        "lg_gates": "Gate diagram", "lg_now": "current row", "lg_label": "Logic gate diagram",
        "lg_col_out": "Output",
        "al_code": "Algorithm", "al_vars": "Variables", "al_prev": "Previous step", "al_next": "Next step",
        "al_reset": "Start over", "al_auto": "Auto-play", "al_stop": "Stop",
        "al_step": "Step {n} of {total}", "al_start": "Initial state, before the first step.",
        "al_var": "Variable", "al_value": "Value",
        "cp_task": "Task", "cp_name": "Name", "cp_dur": "Duration", "cp_es": "Early start", "cp_ef": "Early finish",
        "cp_ls": "Late start", "cp_lf": "Late finish", "cp_float": "Float", "cp_crit": "Critical",
        "cp_yes": "yes", "cp_no": "no", "cp_total": "Project duration", "cp_path": "Critical path",
        "cp_unit": "days", "cp_gantt": "Gantt chart", "cp_crit_short": "critical",
        "cp_alt": "(+ {n} other path(s))", "cp_label": "Gantt chart of the tasks",
        "cp_table": "Tasks and dates",
        "sc_label": "Number line with the sign of the expression",
        "sc_rel": "Inequality", "sc_zeros": "Zeros", "sc_none": "none", "sc_poles": "Forbidden values",
        "sc_solution": "Solutions", "sc_empty": "no solution in the window", "sc_all": "the whole window",
        "sc_table": "Sign table", "sc_window": "Computed on the window [{a}, {b}] only: the ends are the window's, not infinity.",
        "sc_sign": "Sign", "sc_zero_mark": "0", "sc_pole_mark": "undefined",
        "dp_label": "Items to sort into zones",
        "dp_hint": "Drag an item onto a zone, or pick its zone from the item's list (keyboard friendly).",
        "dp_name": "Name of the new zone", "dp_add": "Create the zone", "dp_suggest": "Suggested names:",
        "dp_pool": "To sort", "dp_zones": "Your zones", "dp_none": "Not sorted", "dp_empty": "(empty)",
        "dp_place": "Zone of \u201c{item}\u201d", "dp_del": "Delete the zone {name}",
        "dp_compare": "Compare with the reference", "dp_need_zone": "Create at least one zone and sort your items first.",
        "dp_need_all": "{n} item(s) left to sort before comparing.",
        "dp_ref": "Reference partition", "dp_agree": "Agreement with the reference: {a} of {t} pairs of items are treated the same way (together or apart).",
        "dp_together": "In the reference, these items go together: {items}.", "dp_you_together": "You put them together too.",
        "dp_you_apart": "You separated them: {where}.", "dp_mixed": "Your zone \u201c{name}\u201d joins items that the reference keeps apart: {groups}.",
        "dp_ok": "Your zone \u201c{name}\u201d matches a zone of the reference.",
        "dp_alt": "Other acceptable partitions", "dp_notone": "The reference is not the only right answer: a different partition can hold if you can justify it.",
        "dp_why": "Why", "dp_in": "in \u201c{name}\u201d",
    },
}


# French « vous » (an adult learner): only the strings that address the learner change.
FR_VOUS = {
    "intro": "Chaque simulation se fait en trois temps : prédisez d'abord, manipulez ensuite, expliquez enfin. Tant que votre prédiction n'est pas écrite et validée, les curseurs restent verrouillés. Rien n'est envoyé : tout reste dans ce navigateur.",
    "step1": "1. Prédisez", "step2": "2. Manipulez", "step3": "3. Expliquez",
    "predict_label": "Votre prédiction",
    "predict_need": "Écrivez d'abord une prédiction (quelques mots suffisent), puis validez.",
    "locked_note": "Simulation verrouillée : écrivez et validez votre prédiction pour débloquer les curseurs.",
    "unlocked_note": "Simulation débloquée : suivez la consigne ci-dessus.",
    "explain_label": "Votre explication",
    "compare_need": "Écrivez d'abord votre explication, puis comparez.",
    "your_explanation": "Votre explication",
    "no_expected": "Pas d'explication de référence pour cette simulation : relisez ce que vous avez observé et confrontez-le à votre prédiction.",
    "your_prediction": "Rappel de votre prédiction",
    "run_full": "{n} essais figés au plus : effacez-les pour en figer d'autres.",
    "run_none": "Figez un essai, changez un seul réglage, puis comparez : l'écart s'affiche ici.",
    "geo_move": "Déplacez les sommets A, B, C à la souris, ou au clavier (flèches) après avoir sélectionné un sommet avec Tab.",
    "lg_inputs": "Entrées (cliquez pour changer)",
    "dp_hint": "Glissez un élément sur une zone, ou choisissez sa zone dans la liste de l'élément (clavier compris).",
    "dp_zones": "Vos zones",
    "dp_need_zone": "Créez d'abord au moins une zone et rangez vos éléments.",
    "dp_you_together": "Vous aussi, vous les avez rangés ensemble.",
    "dp_you_apart": "Vous, vous les avez séparés : {where}.",
    "dp_mixed": "Votre zone « {name} » réunit des éléments que la référence sépare : {groups}.",
    "dp_ok": "Votre zone « {name} » correspond à une zone de la référence.",
    "dp_notone": "La référence n'est pas la seule bonne réponse : un autre découpage peut tenir si vous savez le justifier.",
}


def labels(lang, address=None):
    """The interface strings: French « vous » when the spec says "address": "vous", else the default (« tu » in French)."""
    base = dict(I18N[lang])
    if lang == "fr" and address == "vous":
        base.update(FR_VOUS)
    return base

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="__LANG__">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
__KATEX_TAGS__
<style>
:root { --ink:#1d1d1f; --muted:#515154; --blue:#0066cc; --box:#f5f5f7; --line:#c7c7cc; --ok:#116329; --bad:#a1260d; --r:11px; }
* { box-sizing: border-box; }
body { margin:0; background:#fff; color:var(--ink); font:17px/1.55 -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }
main { max-width:820px; margin:0 auto; padding:24px 20px 64px; }
h1 { font-size:1.7rem; line-height:1.25; margin:0 0 8px; }
h2 { font-size:1.3rem; margin:0 0 10px; }
h3 { font-size:1.05rem; margin:0 0 6px; }
p { margin:0 0 12px; }
.muted { color:var(--muted); }
.card { background:var(--box); border-radius:var(--r); padding:18px 20px; margin:26px 0; }
.tag { display:inline-block; font-size:.82rem; color:var(--muted); margin-bottom:4px; }
.step { background:#fff; border:1px solid var(--line); border-radius:var(--r); padding:12px 16px; margin:12px 0; }
label { font-weight:600; display:block; margin-bottom:4px; }
textarea { font:inherit; width:100%; min-height:72px; padding:9px 11px; border:1px solid #767676; border-radius:8px; background:#fff; color:var(--ink); resize:vertical; }
textarea[readonly] { background:var(--box); }
button, select { font:inherit; cursor:pointer; border-radius:8px; border:1px solid var(--blue); background:#fff; color:var(--blue); padding:7px 13px; }
button.primary { background:var(--blue); color:#fff; }
button[aria-pressed=true] { background:var(--blue); color:#fff; }
button[disabled], input[disabled] { border-color:var(--line); color:#6e6e73; cursor:not-allowed; }
button.primary[disabled] { background:#6e6e73; color:#fff; border-color:#6e6e73; }
button[aria-pressed=true][disabled] { background:#6e6e73; color:#fff; border-color:#6e6e73; }
button:focus-visible, input:focus-visible, textarea:focus-visible, select:focus-visible, g[tabindex]:focus-visible { outline:3px solid #1d1d1f; outline-offset:2px; }
.actions { display:flex; gap:10px; flex-wrap:wrap; margin:10px 0 4px; }
.msg { margin:8px 0 0; font-weight:600; min-height:1.2em; }
.msg.bad { color:var(--bad); }
.msg.ok { color:var(--ok); }
.box { background:var(--box); border-radius:var(--r); padding:10px 14px; margin:10px 0; }
fieldset.widget { border:1px solid var(--line); border-radius:var(--r); background:#fff; margin:12px 0; padding:12px 14px; min-width:0; }
fieldset.widget legend { font-weight:600; padding:0 6px; }
fieldset.widget.locked .reads, fieldset.widget.locked svg, fieldset.widget.locked .wbody > .tablewrap { opacity:.35; }
fieldset.widget.locked .reads { visibility:hidden; }
.lock-note { color:var(--muted); margin:0 0 8px; }
.ctls { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(230px,100%),1fr)); gap:8px 18px; margin-bottom:10px; }
.ctl { display:flex; flex-direction:column; }
.ctl label { font-weight:500; margin:0; font-size:.95rem; }
.ctl input[type=range] { width:100%; accent-color:#0066cc; }
.ctl output { font-variant-numeric:tabular-nums; color:var(--muted); font-size:.92rem; }
.btns { display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin:6px 0; }
.reads { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(250px,100%),1fr)); gap:4px 18px; margin:10px 0 0; }
.read { display:flex; justify-content:space-between; gap:10px; border-bottom:1px solid var(--line); padding:3px 0; }
.read .rl { color:var(--muted); }
.read output { font-weight:600; font-variant-numeric:tabular-nums; text-align:right; }
svg { display:block; width:100%; height:auto; max-width:700px; margin:0 auto; background:#fff; }
svg text { font:12px -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; fill:#1d1d1f; }
table { border-collapse:collapse; width:100%; background:#fff; }
th, td { text-align:left; border-bottom:1px solid var(--line); padding:6px 8px; vertical-align:top; }
th { background:var(--box); }
.tablewrap { overflow-x:auto; margin:8px 0; }
tr.now td { background:#e6f0fb; font-weight:600; }
td input[type=number] { width:4.5em; font:inherit; padding:3px 5px; border:1px solid #767676; border-radius:6px; }
.code { font:14px/1.5 ui-monospace, Menlo, Consolas, monospace; background:var(--box); border-radius:8px; padding:8px 0; margin:0; list-style:none; }
.code li { padding:1px 12px; white-space:pre-wrap; }
.code li[aria-current=step] { background:#e6f0fb; border-left:4px solid var(--blue); padding-left:8px; font-weight:600; }
.mfallback { font-family:ui-monospace, Menlo, Consolas, monospace; font-size:.95em; }
.swatch { display:inline-block; width:14px; height:4px; margin-right:6px; vertical-align:middle; border-radius:2px; }
.changed { background:#fff3c4; }
.runs { margin:12px 0 0; border-top:1px solid var(--line); padding-top:8px; overflow-x:auto; }  /* a wide table of runs scrolls in its box, never the page at 320 px */
.runs .delta ul { margin:4px 0 6px; padding-left:20px; }
.runs .delta li, .runs td { font-variant-numeric:tabular-nums; }
.runs caption { text-align:left; font-weight:600; padding:4px 0; }
.runs tr.run th { font-weight:600; white-space:nowrap; }
.runsw { display:inline-block; width:36px; height:10px; max-width:none; margin:0 6px 0 0; vertical-align:middle; background:transparent; }
fieldset.widget.locked .runs { visibility:hidden; }
@media (prefers-reduced-motion: reduce) { * { transition:none !important; animation:none !important; } }
</style>
</head>
<body>
<main>
<header>
  <h1 id="page-title">__TITLE__</h1>
  <p class="muted" id="intro"></p>
</header>
<noscript><p>This page needs JavaScript to run its simulations.</p></noscript>
<div id="sims"></div>
</main>
<script type="application/json" id="sim-data">__DATA__</script>
<script>
(function () {
"use strict";
var DATA = JSON.parse(document.getElementById("sim-data").textContent);
var T = DATA.i18n, LANG = DATA.lang, sims = DATA.simulations;
var TAB = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"];
var NS = "http://www.w3.org/2000/svg";
var uid = 0;
var W = {};

/* ---------- small helpers ---------- */
function reduced() { return !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches); }
function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }
function nf(v, d) {
  if (!isFinite(v)) return "-";
  try { return v.toLocaleString(LANG, { maximumFractionDigits: d === undefined ? 2 : d, minimumFractionDigits: 0 }); }
  catch (e) { return String(Math.round(v * 1e6) / 1e6); }
}
function decimals(step) { var s = String(step), k = s.indexOf("."); return k < 0 ? 0 : s.length - k - 1; }
function fill(text, vars) { return String(text).replace(/\{(\w+)\}/g, function (m, k) { return vars && vars[k] !== undefined ? vars[k] : m; }); }
function el(tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html !== undefined) e.innerHTML = html; return e; }
function S(tag, attrs, parent, text) {
  var n = document.createElementNS(NS, tag);
  if (attrs) for (var k in attrs) n.setAttribute(k, attrs[k]);
  if (text !== undefined) n.textContent = text;
  if (parent) parent.appendChild(n);
  return n;
}
function clear(n) { while (n.firstChild) n.removeChild(n.firstChild); }
function gcd(a, b) { a = Math.abs(a); b = Math.abs(b); while (b) { var t = a % b; a = b; b = t; } return a || 1; }
function lcm(a, b) { return a / gcd(a, b) * b; }
function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }
function niceStep(range, target) {
  var raw = range / target, mag = Math.pow(10, Math.floor(Math.log(raw) / Math.LN10)), f = raw / mag;
  return (f < 1.5 ? 1 : f < 3.5 ? 2 : f < 7.5 ? 5 : 10) * mag;
}
function ticksOf(a, b, target) {
  var st = niceStep(b - a, target || 8), out = [], k0 = Math.ceil(a / st - 1e-9), k1 = Math.floor(b / st + 1e-9);
  for (var k = k0; k <= k1; k++) out.push(parseFloat((k * st).toPrecision(12)));
  return out;
}

/* ---------- rich text and math (as in the practice page) ---------- */
var usedFallback = false;
function plain(tex) {
  var s = tex, prev;
  do { prev = s; s = s.replace(/\\d?frac\{([^{}]*)\}\{([^{}]*)\}/g, "$1/$2"); } while (s !== prev);
  return s.replace(/\\times/g, "×").replace(/\\neq/g, "≠").replace(/\\approx/g, "≈")
    .replace(/\\cdot/g, "·").replace(/\\leq?/g, "≤").replace(/\\geq?/g, "≥").replace(/\\pi/g, "π")
    .replace(/\\sqrt\{([^{}]*)\}/g, "√($1)").replace(/\\(left|right|,|;|!)/g, "").replace(/[{}]/g, "");
}
function mathSpan(tex, display) {
  if (window.katex) {
    try { return window.katex.renderToString(tex, { throwOnError: false, displayMode: display }); } catch (e) {}
  }
  usedFallback = true;
  return '<span class="mfallback">' + esc(plain(tex)) + "</span>";
}
function bold(h) { return h.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>"); }
function rich(text) {
  var out = "", re = /\$\$([^$]+)\$\$|\$([^$]+)\$/g, last = 0, m;
  text = String(text);
  while ((m = re.exec(text))) {
    out += bold(esc(text.slice(last, m.index)));
    out += mathSpan((m[1] || m[2]).trim(), !!m[1]);
    last = re.lastIndex;
  }
  return out + bold(esc(text.slice(last)));
}

/* ---------- safe arithmetic expressions ---------- */
var FUNCS = { sin: Math.sin, cos: Math.cos, tan: Math.tan, exp: Math.exp, log: Math.log, sqrt: Math.sqrt, abs: Math.abs };
var CONSTS = { pi: Math.PI, e: Math.E };
function has(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }

function tokenize(src) {
  src = String(src).replace(/[\u2212\u2013]/g, "-").replace(/[\u00d7\u00b7]/g, "*");
  if (src.length > 200) throw new Error("expression too long");
  var re = /\s*(?:(\d+(?:\.\d*)?(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?)|([A-Za-z_][A-Za-z_0-9]*)|([-+*\/^()]))/y;
  var toks = [], m;
  re.lastIndex = 0;
  for (;;) {
    if (/^\s*$/.test(src.slice(re.lastIndex))) break;
    m = re.exec(src);
    if (!m) throw new Error("unexpected character");
    if (m[1] !== undefined) toks.push({ t: "num", v: parseFloat(m[1]) });
    else if (m[2] !== undefined) toks.push({ t: "id", v: m[2] });
    else toks.push({ t: "op", v: m[3] });
  }
  return toks;
}

function parseExpr(src, names) {
  var toks = tokenize(src), i = 0, depth = 0, prev = "";
  var known = Object.create(null);
  names.forEach(function (n) { known[n] = true; });
  function isOp(v) { var t = toks[i]; return !!t && t.t === "op" && t.v === v; }
  function expect(v) { if (!isOp(v)) throw new Error("expected " + v); i++; }
  function expr() {
    var n = term();
    while (isOp("+") || isOp("-")) { var op = toks[i++].v; n = [op, n, term()]; }
    return n;
  }
  function term() {
    var n = unary();
    for (;;) {
      if (isOp("*") || isOp("/")) { var op = toks[i++].v; n = [op, n, unary()]; }
      else if ((prev === "num" || prev === "paren" || prev === "var") && toks[i] && (toks[i].t === "id" || isOp("("))) { n = ["*", n, power()]; }
      else break;
    }
    return n;
  }
  function unary() {
    if (isOp("-")) { i++; return ["neg", unary()]; }
    if (isOp("+")) { i++; return unary(); }
    return power();
  }
  function power() {
    var b = primary();
    if (isOp("^")) { i++; return ["^", b, unary()]; }
    return b;
  }
  function primary() {
    if (++depth > 60) throw new Error("too deeply nested");
    var tok = toks[i++], n;
    if (!tok) throw new Error("unexpected end");
    if (tok.t === "num") { n = ["n", tok.v]; prev = "num"; }
    else if (tok.t === "id") {
      if (has(FUNCS, tok.v) && isOp("(")) { i++; var a = expr(); expect(")"); n = ["f", tok.v, a]; prev = "paren"; }
      else if (known[tok.v]) { n = ["v", tok.v]; prev = "var"; }
      else if (has(CONSTS, tok.v)) { n = ["n", CONSTS[tok.v]]; prev = "var"; }
      else throw new Error("unknown name: " + tok.v);
    } else if (tok.v === "(") { n = expr(); expect(")"); prev = "paren"; }
    else throw new Error("unexpected symbol");
    depth--;
    return n;
  }
  var ast = expr();
  if (i < toks.length) throw new Error("unexpected trailing input");
  function comp(n) {
    switch (n[0]) {
      case "n": var v = n[1]; return function () { return v; };
      case "v": var k = n[1]; return function (env) { return env[k]; };
      case "neg": var a = comp(n[1]); return function (env) { return -a(env); };
      case "f": var fn = FUNCS[n[1]], b = comp(n[2]); return function (env) { return fn(b(env)); };
      case "+": var p1 = comp(n[1]), p2 = comp(n[2]); return function (env) { return p1(env) + p2(env); };
      case "-": var q1 = comp(n[1]), q2 = comp(n[2]); return function (env) { return q1(env) - q2(env); };
      case "*": var r1 = comp(n[1]), r2 = comp(n[2]); return function (env) { return r1(env) * r2(env); };
      case "/": var s1 = comp(n[1]), s2 = comp(n[2]); return function (env) { return s1(env) / s2(env); };
      case "^": var t1 = comp(n[1]), t2 = comp(n[2]); return function (env) { return Math.pow(t1(env), t2(env)); };
    }
    throw new Error("bad node");
  }
  return { fn: comp(ast) };
}

/* ---------- safe boolean expressions ---------- */
var BKEYS = { and: "and", or: "or", not: "not", xor: "xor", nand: "nand", nor: "nor", et: "and", ou: "or", non: "not", "true": "1", "false": "0" };
function parseBool(src) {
  src = String(src);
  if (src.length > 200) throw new Error("expression too long");
  var re = /\s*(?:([A-Za-z][A-Za-z0-9]*)|(&&|\|\||[!~&|^()]|[01]))/y, toks = [], m;
  re.lastIndex = 0;
  for (;;) {
    if (/^\s*$/.test(src.slice(re.lastIndex))) break;
    m = re.exec(src);
    if (!m) throw new Error("unexpected character");
    if (m[1] !== undefined) {
      var low = m[1].toLowerCase();
      if (has(BKEYS, low)) { var kk = BKEYS[low]; toks.push(kk === "1" || kk === "0" ? { t: "const", v: kk === "1" } : { t: "op", v: kk }); }
      else if (/^[A-Za-z][0-9]?$/.test(m[1])) toks.push({ t: "var", v: m[1] });
      else throw new Error("unknown name: " + m[1]);
    } else {
      var s = m[2];
      if (s === "0" || s === "1") toks.push({ t: "const", v: s === "1" });
      else toks.push({ t: "op", v: s === "&&" || s === "&" ? "and" : s === "||" || s === "|" ? "or" : s === "!" || s === "~" ? "not" : s === "^" ? "xor" : s });
    }
  }
  var i = 0, vars = [], depth = 0;
  function isOp() { var t = toks[i]; if (!t || t.t !== "op") return false; for (var k = 0; k < arguments.length; k++) if (t.v === arguments[k]) return true; return false; }
  function orE() { var n = xorE(); while (isOp("or", "nor")) { var o = toks[i++].v; n = { k: o, a: n, b: xorE() }; } return n; }
  function xorE() { var n = andE(); while (isOp("xor")) { i++; n = { k: "xor", a: n, b: andE() }; } return n; }
  function andE() { var n = notE(); while (isOp("and", "nand")) { var o = toks[i++].v; n = { k: o, a: n, b: notE() }; } return n; }
  function notE() { if (isOp("not")) { i++; if (++depth > 40) throw new Error("too deep"); var a = notE(); depth--; return { k: "not", a: a }; } return prim(); }
  function prim() {
    var t = toks[i++];
    if (!t) throw new Error("unexpected end");
    if (t.t === "const") return { k: "const", v: t.v };
    if (t.t === "var") { if (vars.indexOf(t.v) < 0) vars.push(t.v); return { k: "var", name: t.v }; }
    if (t.t === "op" && t.v === "(") { if (++depth > 40) throw new Error("too deep"); var n = orE(); depth--; if (!isOp(")")) throw new Error("expected )"); i++; return n; }
    throw new Error("unexpected symbol");
  }
  var ast = orE();
  if (i < toks.length) throw new Error("unexpected trailing input");
  return { ast: ast, vars: vars };
}
function evalBool(n, env) {
  switch (n.k) {
    case "const": return n.v;
    case "var": return !!env[n.name];
    case "not": return !evalBool(n.a, env);
    case "and": return evalBool(n.a, env) && evalBool(n.b, env);
    case "or": return evalBool(n.a, env) || evalBool(n.b, env);
    case "xor": return evalBool(n.a, env) !== evalBool(n.b, env);
    case "nand": return !(evalBool(n.a, env) && evalBool(n.b, env));
    case "nor": return !(evalBool(n.a, env) || evalBool(n.b, env));
  }
  return false;
}

/* ---------- animation helpers ---------- */
function tween(from, to, ms, onFrame, onDone) {
  var raf = null, t0 = null, dead = false;
  if (reduced() || ms <= 0) { onFrame(to); if (onDone) onDone(); return { stop: function () {} }; }
  function step(ts) {
    if (dead) return;
    if (t0 === null) t0 = ts;
    var k = Math.min(1, (ts - t0) / ms);
    onFrame(from + (to - from) * k);
    if (k < 1) raf = requestAnimationFrame(step); else if (onDone) onDone();
  }
  raf = requestAnimationFrame(step);
  return { stop: function () { dead = true; if (raf) cancelAnimationFrame(raf); } };
}

/* ---------- controls and readouts ---------- */
function addSlider(parent, spec, onChange) {
  var id = "c" + (++uid), row = el("div", "ctl");
  var lab = el("label", "", esc(spec.label)); lab.htmlFor = id;
  var inp = document.createElement("input");
  inp.type = "range"; inp.id = id; inp.min = spec.min; inp.max = spec.max; inp.step = spec.step; inp.value = spec.value;
  inp.setAttribute("data-ctl", spec.key);
  var out = el("output", "");
  out.setAttribute("for", id);
  function show() { out.textContent = nf(+inp.value, decimals(spec.step)) + (spec.unit ? " " + spec.unit : ""); }
  inp.addEventListener("input", function () { show(); onChange(+inp.value); });
  show();
  row.appendChild(lab); row.appendChild(inp); row.appendChild(out);
  parent.appendChild(row);
  return { input: inp, row: row, get: function () { return +inp.value; }, set: function (v) { inp.value = v; show(); } };
}
function addReads(parent) { var r = el("div", "reads"); parent.appendChild(r); return r; }
function addRead(parent, key, label) {
  var row = el("div", "read"), l = el("span", "rl", esc(label)), o = document.createElement("output");
  o.setAttribute("data-out", key);
  row.appendChild(l); row.appendChild(o); parent.appendChild(row);
  return function (text, val) { o.textContent = text; if (val !== undefined) o.setAttribute("data-val", String(val)); };
}
function isLocked(host) { var f = host.closest("fieldset"); return !!f && f.disabled; }
function svgPoint(svg, e, vbw, vbh) {
  var r = svg.getBoundingClientRect();
  return { x: (e.clientX - r.left) / r.width * vbw, y: (e.clientY - r.top) / r.height * vbh };
}

/* ---------- compare runs: pin up to 3 runs, show the difference, list them in a table ----------
   Everything lives in page memory: nothing is stored, nothing is random, the same state gives the same
   drawing. Each pinned run has a colour AND a dash pattern, so runs stay apart in grey print too. */
var RUN_STYLE = [{ color: "#6e6e73", dash: "8 4" }, { color: "#9467bd", dash: "2 4" }, { color: "#8c564b", dash: "12 4 3 4" }];
var MAX_RUNS = 3;
function runSwatch(k) {
  var st = RUN_STYLE[k];
  return '<svg class="runsw" width="36" height="10" viewBox="0 0 36 10" aria-hidden="true" focusable="false"><line x1="1" y1="5" x2="35" y2="5" stroke="' + st.color + '" stroke-width="3" stroke-dasharray="' + st.dash + '"/></svg>';
}
function runAttrs(k, width) { var st = RUN_STYLE[k]; return { stroke: st.color, "stroke-width": width || 2.5, "stroke-dasharray": st.dash, fill: "none", opacity: 0.9 }; }
function pctOf(a, b) { if (!isFinite(a) || !isFinite(b) || a === 0) return null; var pc = (b - a) / Math.abs(a) * 100; return Math.abs(pc) < 0.005 ? 0 : pc; }
function pctText(pc) { return pc === null ? "" : "(" + (pc > 0 ? "+" : "") + nf(pc, Math.abs(pc) >= 10 ? 0 : 1) + " %)"; }
function paramsText(s) { return s.params.map(function (q) { return q[0] + " = " + q[1]; }).join(", "); }
function runTag(r) { return fill(T.run_n, { n: r.k + 1 }); }
/* opt.snap() -> {params: [[label, text]], outs: [[key, label, value, text]], data: {...}} with a fixed shape;
   opt.redraw() redraws the widget; opt.reset() puts the controls back to the values of the spec. */
function addRuns(body, opt) {
  var box = el("div", "runs"); body.appendChild(box);
  var btns = el("div", "btns"); box.appendChild(btns);
  function mk(txt, act) { var b = el("button", "", esc(txt)); b.type = "button"; b.setAttribute("data-act", act); btns.appendChild(b); return b; }
  var bPin = mk(T.run_pin, "pin-run"), bClear = mk(T.run_clear, "clear-runs"), bReset = mk(T.run_reset, "reset-start");
  var msg = el("p", "muted", ""); msg.setAttribute("role", "status"); box.appendChild(msg);
  var delta = el("div", "delta"); delta.setAttribute("aria-live", "polite"); box.appendChild(delta);
  var wrap = el("div", "tablewrap"); box.appendChild(wrap);
  var R = { pinned: [], key: null };
  bPin.addEventListener("click", function () {
    if (R.pinned.length >= MAX_RUNS) { msg.textContent = fill(T.run_full, { n: MAX_RUNS }); return; }
    var s = opt.snap(); s.k = R.pinned.length; R.pinned.push(s);
    msg.textContent = fill(T.run_pinned, { n: R.pinned.length, params: paramsText(s) });
    R.key = null; opt.redraw();
  });
  bClear.addEventListener("click", function () { R.pinned = []; msg.textContent = T.run_cleared; R.key = null; opt.redraw(); });
  bReset.addEventListener("click", function () { opt.reset(); msg.textContent = T.run_restored; });
  R.update = function () {
    var cur = opt.snap();
    var key = R.pinned.length + "|" + paramsText(cur) + "|" + cur.outs.map(function (o) { return o[3]; }).join("|");
    if (key === R.key) return;
    R.key = key;
    box.setAttribute("data-runs", String(R.pinned.length));
    if (!R.pinned.length) delta.innerHTML = '<p class="muted">' + esc(T.run_none) + "</p>";
    else {
      var last = R.pinned[R.pinned.length - 1];
      var html = "<strong>" + esc(fill(T.run_delta, { n: last.k + 1 })) + "</strong><ul>";
      if (!cur.outs.length) html += "<li>" + esc(paramsText(last)) + " → " + esc(paramsText(cur)) + "</li>";
      cur.outs.forEach(function (o, i) {
        var a = last.outs[i], pc = pctOf(a[2], o[2]);
        html += '<li data-key="' + esc(o[0]) + '" data-pct="' + (pc === null ? "" : pc) + '">' +
          esc(fill(T.run_line, { label: o[1], a: a[3], b: o[3], pct: pctText(pc) })) + "</li>";
      });
      delta.innerHTML = html + "</ul>";
    }
    var t = "<table><caption>" + esc(T.run_table) + '</caption><thead><tr><th scope="col">' + esc(T.run_col) + "</th>";
    cur.params.forEach(function (q) { t += '<th scope="col">' + esc(q[0]) + "</th>"; });
    cur.outs.forEach(function (o) { t += '<th scope="col">' + esc(o[1]) + "</th>"; });
    t += "</tr></thead><tbody>";
    function row(s, head, cls) {
      var r = '<tr class="' + cls + '"><th scope="row">' + head + "</th>";
      s.params.forEach(function (q) { r += "<td>" + esc(q[1]) + "</td>"; });
      s.outs.forEach(function (o) { r += "<td>" + esc(o[3]) + "</td>"; });
      return r + "</tr>";
    }
    R.pinned.forEach(function (s) { t += row(s, runSwatch(s.k) + esc(runTag(s)), "run"); });
    t += row(cur, esc(T.run_now), "now");
    wrap.innerHTML = t + "</tbody></table>";
  };
  return R;
}

/* ================= WIDGET: function-plot ================= */
W["function-plot"] = function (host, p) {
  var names = ["x"].concat(p.sliders.map(function (s) { return s.name; }));
  var fns = p.functions.map(function (f, i) {
    return { fn: parseExpr(f.expr, names).fn, expr: f.expr, label: f.label || (i ? "g" : "f"), color: TAB[i] };
  });
  var env = Object.create(null);
  var view0 = { x0: p.view.xmin, x1: p.view.xmax, y0: p.view.ymin, y1: p.view.ymax }, view = { x0: view0.x0, x1: view0.x1, y0: view0.y0, y1: view0.y1 };
  var body = el("div", "wbody"); host.appendChild(body);
  var ctl = el("div", "ctls"); body.appendChild(ctl);
  var sls = {};
  p.sliders.forEach(function (s) {
    env[s.name] = s.value;
    sls[s.name] = addSlider(ctl, { key: s.name, label: (s.label || s.name), min: s.min, max: s.max, step: s.step, value: s.value }, function (v) { env[s.name] = v; draw(); });
  });
  var xt = null;
  if (p.track) {
    var xr = view0.x1 - view0.x0;
    // the slider's grid goes through track_x: a range input counts its steps from its min
    var tst = niceStep(xr, 100), tx = clamp(p.track_x, view0.x0, view0.x1);
    var tmin = parseFloat((tx - tst * Math.floor((tx - view0.x0) / tst + 1e-9)).toPrecision(12));
    xt = addSlider(ctl, { key: "x0", label: T.fp_track, min: tmin, max: view0.x1, step: tst, value: tx }, function () { draw(); });
  }
  var btns = el("div", "btns"); body.appendChild(btns);
  function mkBtn(txt, fn) { var b = el("button", "", esc(txt)); b.type = "button"; b.addEventListener("click", fn); btns.appendChild(b); return b; }
  function zoom(f) {
    var cx = (view.x0 + view.x1) / 2, cy = (view.y0 + view.y1) / 2, hx = (view.x1 - view.x0) / 2 * f, hy = (view.y1 - view.y0) / 2 * f;
    view = { x0: cx - hx, x1: cx + hx, y0: cy - hy, y1: cy + hy }; draw();
  }
  mkBtn(T.fp_zoom_in, function () { zoom(0.5); });
  mkBtn(T.fp_zoom_out, function () { zoom(2); });
  mkBtn(T.fp_reset, function () { view = { x0: view0.x0, x1: view0.x1, y0: view0.y0, y1: view0.y1 }; draw(); });
  var legend = el("div", "", ""); body.appendChild(legend);
  fns.forEach(function (f) {
    var d = el("div", "", '<span class="swatch" style="background:' + f.color + '"></span><code>' + esc(f.label + "(x) = " + f.expr) + "</code>");
    legend.appendChild(d);
  });
  var VW = 640, VH = 400, ML = 44, MR = 14, MT = 12, MB = 30, pw = VW - ML - MR, ph = VH - MT - MB;
  var cid = "clip" + (++uid);
  var svg = S("svg", { viewBox: "0 0 " + VW + " " + VH, role: "img", "aria-label": T.fp_label }, body);
  var defs = S("defs", null, svg), cp = S("clipPath", { id: cid }, defs);
  S("rect", { x: ML, y: MT, width: pw, height: ph }, cp);
  var gGrid = S("g", null, svg), gCurves = S("g", { "clip-path": "url(#" + cid + ")" }, svg), gTrack = S("g", null, svg);
  var reads = addReads(body), setY = [], setI = null;
  if (p.track) fns.forEach(function (f, i) { setY.push(addRead(reads, "y" + i, "")); });
  if (fns.length === 2) setI = addRead(reads, "inter", T.fp_intersection);
  var setZ = p.zeros ? addRead(reads, "zeros", fill(T.fp_zeros, { f: fns[0].label })) : null;
  // the zeros of the first curve in the window: sign changes on 400 steps, then bisection
  function zerosOf(e) {
    var f = fns[0].fn, out = [], M = 400;
    function y(x) { e.x = x; return f(e); }
    var px = view.x0, py = y(px);
    for (var k = 1; k <= M && out.length < 6; k++) {
      var cx = view.x0 + (view.x1 - view.x0) * k / M, cy = y(cx);
      if (isFinite(py) && isFinite(cy) && (py === 0 || py * cy < 0)) {
        var lo = px, hi = cx, dl = py;
        for (var it = 0; it < 60; it++) { var mid = (lo + hi) / 2, dm = y(mid); if (dl * dm <= 0) hi = mid; else { lo = mid; dl = dm; } }
        var xm = (lo + hi) / 2;
        if (Math.abs(y(xm)) < 1e-6 * Math.max(1, view.y1 - view.y0) && (!out.length || xm - out[out.length - 1] > 1e-9)) out.push(xm);
      }
      px = cx; py = cy;
    }
    return out;
  }
  function intersection(e) {
    var f0 = fns[0].fn, f1 = fns[1].fn, found = null, M = 400;
    function dd(x) { e.x = x; return f0(e) - f1(e); }
    var px = view.x0, pd = dd(px);
    for (var k = 1; k <= M && found === null; k++) {
      var cx = view.x0 + (view.x1 - view.x0) * k / M, cd = dd(cx);
      if (isFinite(pd) && isFinite(cd) && (pd === 0 || pd * cd < 0)) {
        var lo = px, hi = cx, dl = pd;
        for (var it = 0; it < 50; it++) { var mid = (lo + hi) / 2, dm = dd(mid); if (dl * dm <= 0) hi = mid; else { lo = mid; dl = dm; } }
        var xm = (lo + hi) / 2;
        if (Math.abs(dd(xm)) < 1e-3) found = xm;
      }
      px = cx; pd = cd;
    }
    return found;
  }
  function envCopy() { var e = Object.create(null); p.sliders.forEach(function (s) { e[s.name] = env[s.name]; }); return e; }
  var runs = addRuns(body, {
    snap: function () {
      var e = envCopy(), x0 = xt ? xt.get() : null, outs = [];
      if (p.track) fns.forEach(function (f, i) { e.x = x0; var y = f.fn(e); outs.push(["y" + i, f.label + "(" + nf(x0, 3) + ")", y, nf(y, 3)]); });
      if (fns.length === 2) { var xi = intersection(e); outs.push(["inter", T.fp_intersection + " (x)", xi === null ? NaN : xi, xi === null ? "-" : nf(xi, 3)]); }
      if (setZ) { var zs = zerosOf(e); outs.push(["zeros", fill(T.fp_zeros, { f: fns[0].label }), zs.length ? zs[0] : NaN, zs.length ? zs.map(function (z) { return nf(z, 3); }).join(" ; ") : "-"]); }
      var params = p.sliders.map(function (s) { return [s.label || s.name, nf(e[s.name], decimals(s.step))]; });
      if (p.track) params.push(["x", nf(x0, 3)]);
      return { params: params, outs: outs, data: { env: e } };
    },
    redraw: function () { draw(); },
    reset: function () {
      p.sliders.forEach(function (s) { env[s.name] = s.value; sls[s.name].set(s.value); });
      if (xt) xt.set(clamp(p.track_x, view0.x0, view0.x1));
      draw();
    }
  });
  function sx(x) { return ML + (x - view.x0) / (view.x1 - view.x0) * pw; }
  function sy(y) { return MT + (view.y1 - y) / (view.y1 - view.y0) * ph; }
  function draw() {
    clear(gGrid); clear(gCurves); clear(gTrack);
    S("rect", { x: ML, y: MT, width: pw, height: ph, fill: "#fff", stroke: "#c7c7cc" }, gGrid);
    ticksOf(view.x0, view.x1, 8).forEach(function (v) {
      S("line", { x1: sx(v), x2: sx(v), y1: MT, y2: MT + ph, stroke: "#e5e5ea" }, gGrid);
      S("text", { x: sx(v), y: VH - 10, "text-anchor": "middle" }, gGrid, nf(v, 4));
    });
    ticksOf(view.y0, view.y1, 6).forEach(function (v) {
      S("line", { x1: ML, x2: ML + pw, y1: sy(v), y2: sy(v), stroke: "#e5e5ea" }, gGrid);
      S("text", { x: ML - 6, y: sy(v) + 4, "text-anchor": "end" }, gGrid, nf(v, 4));
    });
    if (view.y0 < 0 && view.y1 > 0) S("line", { x1: ML, x2: ML + pw, y1: sy(0), y2: sy(0), stroke: "#1d1d1f", "stroke-width": 1.4 }, gGrid);
    if (view.x0 < 0 && view.x1 > 0) S("line", { x1: sx(0), x2: sx(0), y1: MT, y2: MT + ph, stroke: "#1d1d1f", "stroke-width": 1.4 }, gGrid);
    var yr = view.y1 - view.y0, N = 360;
    function curvePath(f, e) {
      var d = "", pen = false, prev = null;
      for (var k = 0; k <= N; k++) {
        var x = view.x0 + (view.x1 - view.x0) * k / N;
        e.x = x;
        var y = f.fn(e);
        if (!isFinite(y)) { pen = false; prev = null; continue; }
        if (prev !== null && Math.abs(y - prev) > yr * 1.5) pen = false;
        var yy = clamp(y, view.y0 - yr, view.y1 + yr);
        d += (pen ? "L" : "M") + sx(x).toFixed(1) + " " + sy(yy).toFixed(1);
        pen = true; prev = y;
      }
      return d || "M0 0";
    }
    runs.pinned.forEach(function (r) {
      fns.forEach(function (f, i) {
        var a = runAttrs(r.k, 2); a.d = curvePath(f, r.data.env); a["data-run"] = r.k; S("path", a, gCurves);
        if (i === 0) {
          var e = r.data.env, xl = view.x0 + (view.x1 - view.x0) * (0.12 + 0.2 * r.k); e.x = xl; var yl = f.fn(e);
          if (isFinite(yl) && yl > view.y0 && yl < view.y1)
            S("text", { x: sx(xl), y: sy(yl) - 8, "text-anchor": "middle", style: "fill:" + RUN_STYLE[r.k].color + ";font-weight:600" }, gTrack, runTag(r));
        }
      });
    });
    fns.forEach(function (f) {
      var d = "", pen = false, prev = null;
      for (var k = 0; k <= N; k++) {
        var x = view.x0 + (view.x1 - view.x0) * k / N;
        env.x = x;
        var y = f.fn(env);
        if (!isFinite(y)) { pen = false; prev = null; continue; }
        if (prev !== null && Math.abs(y - prev) > yr * 1.5) pen = false;
        var yy = clamp(y, view.y0 - yr, view.y1 + yr);
        d += (pen ? "L" : "M") + sx(x).toFixed(1) + " " + sy(yy).toFixed(1);
        pen = true; prev = y;
      }
      S("path", { d: d || "M0 0", fill: "none", stroke: f.color, "stroke-width": 2.5, "stroke-linejoin": "round" }, gCurves);
    });
    if (p.track) {
      var x0 = xt.get();
      fns.forEach(function (f, i) {
        env.x = x0;
        var y = f.fn(env);
        if (isFinite(y)) {
          S("line", { x1: sx(x0), x2: sx(x0), y1: sy(clamp(y, view.y0, view.y1)), y2: sy(clamp(0, view.y0, view.y1)), stroke: f.color, "stroke-dasharray": "4 3" }, gTrack);
          if (y >= view.y0 && y <= view.y1 && x0 >= view.x0 && x0 <= view.x1)
            S("circle", { cx: sx(x0), cy: sy(y), r: 6, fill: f.color, stroke: "#fff", "stroke-width": 2 }, gTrack);
          setY[i](f.label + "(" + nf(x0, 3) + ") = " + nf(y, 3), y);
        } else setY[i](f.label + "(" + nf(x0, 3) + ") = -", "");
      });
    }
    if (setI) {
      var f0 = fns[0].fn, f1 = fns[1].fn, found = null, M = 400;
      function dd(x) { env.x = x; return f0(env) - f1(env); }
      var px = view.x0, pd = dd(px);
      for (var k = 1; k <= M && found === null; k++) {
        var cx = view.x0 + (view.x1 - view.x0) * k / M, cd = dd(cx);
        if (isFinite(pd) && isFinite(cd) && (pd === 0 || pd * cd < 0)) {
          var lo = px, hi = cx, dl = pd;
          for (var it = 0; it < 50; it++) { var mid = (lo + hi) / 2, dm = dd(mid); if (dl * dm <= 0) hi = mid; else { lo = mid; dl = dm; } }
          var xm = (lo + hi) / 2;
          if (Math.abs(dd(xm)) < 1e-3) found = xm;
        }
        px = cx; pd = cd;
      }
      if (found !== null) { env.x = found; var yi = f0(env); setI("(" + nf(found, 3) + " ; " + nf(yi, 3) + ")", found); S("circle", { cx: sx(found), cy: sy(yi), r: 5, fill: "#fff", stroke: "#1d1d1f", "stroke-width": 2 }, gTrack); }
      else setI(T.fp_no_inter, "");
    }
    if (setZ) {
      var zs = zerosOf(env);
      setZ(zs.length ? "x = " + zs.map(function (z) { return nf(z, 3); }).join(" ; ") : T.fp_no_zero, zs.length ? zs[0] : "");
      zs.forEach(function (z) { if (view.y0 <= 0 && view.y1 >= 0) S("circle", { cx: sx(z), cy: sy(0), r: 5, fill: "#fff", stroke: fns[0].color, "stroke-width": 2.5 }, gTrack); });
    }
    runs.update();
  }
  draw();
};

/* ================= WIDGET: fraction-bars ================= */
W["fraction-bars"] = function (host, p) {
  var st = { n1: p.a.n, d1: p.a.d, n2: p.b.n, d2: p.b.d }, t = 0, split = false, tw = null;
  var body = el("div", "wbody"); host.appendChild(body);
  var ctl = el("div", "ctls"); body.appendChild(ctl);
  var st0 = { n1: p.a.n, d1: p.a.d, n2: p.b.n, d2: p.b.d }, sls = {};
  [["n1", T.fb_num_a, 0], ["d1", T.fb_den_a, 1], ["n2", T.fb_num_b, 0], ["d2", T.fb_den_b, 1]].forEach(function (c) {
    sls[c[0]] = addSlider(ctl, { key: c[0], label: c[1], min: c[2], max: p.max_den, step: 1, value: st[c[0]] }, function (v) { st[c[0]] = v; draw(); });
  });
  var btns = el("div", "btns"); body.appendChild(btns);
  var b = el("button", "", esc(T.fb_split)); b.type = "button"; btns.appendChild(b);
  b.addEventListener("click", function () {
    split = !split; b.textContent = split ? T.fb_unsplit : T.fb_split; b.setAttribute("aria-pressed", split ? "true" : "false");
    if (tw) tw.stop();
    tw = tween(t, split ? 1 : 0, 900, function (v) { t = v; draw(); });
  });
  var VW = 640, VH = 290, X0 = 20, BW = 600, BH = 44;
  var svg = S("svg", { viewBox: "0 0 " + VW + " " + VH, role: "img", "aria-label": T.fb_label }, body);
  var note = el("p", "muted", ""); note.style.marginTop = "8px"; body.appendChild(note);
  var reads = addReads(body);
  var rLcm = addRead(reads, "lcm", T.fb_common), rA = addRead(reads, "a2", T.fb_a), rB = addRead(reads, "b2", T.fb_b),
      rSum = addRead(reads, "sum", T.fb_sum), rDec = addRead(reads, "decimal", T.fb_decimal);
  function fr(n, d) { return n + "/" + d; }
  function sumOf(q) {
    var L = lcm(q.d1, q.d2), num = q.n1 * L / q.d1 + q.n2 * L / q.d2, g = gcd(num, L);
    return { L: L, s: num / L, text: fr(num / g, L / g) };
  }
  var runs = addRuns(body, {
    snap: function () {
      var q = { n1: st.n1, d1: st.d1, n2: st.n2, d2: st.d2 }, r = sumOf(q);
      return { params: [[T.fb_short_a, fr(q.n1, q.d1)], [T.fb_short_b, fr(q.n2, q.d2)]],
               outs: [["sum", T.fb_sum, r.s, r.text + " = " + nf(r.s, 3)], ["lcm", T.fb_common, r.L, String(r.L)]],
               data: { s: r.s } };
    },
    redraw: function () { draw(); },
    reset: function () { ["n1", "d1", "n2", "d2"].forEach(function (k) { st[k] = st0[k]; sls[k].set(st0[k]); }); draw(); }
  });
  function draw() {
    clear(svg);
    var L = lcm(st.d1, st.d2), a2 = st.n1 * L / st.d1, b2 = st.n2 * L / st.d2, a = st.n1 / st.d1, bb = st.n2 / st.d2, s = (a2 + b2) / L;
    var smax = Math.max(a, bb, s);
    runs.pinned.forEach(function (r) { smax = Math.max(smax, r.data.s); });
    var scale = Math.max(1, Math.ceil(smax - 1e-9)), uw = BW / scale;
    function bar(y, label, segs, d, op) {
      var g = S("g", { opacity: op }, svg);
      S("text", { x: X0, y: y - 8, "font-weight": "600" }, g, label);
      segs.forEach(function (sg) { S("rect", { x: X0 + sg[0] * uw, y: y, width: Math.max(0, (sg[1] - sg[0]) * uw), height: BH, fill: sg[2] }, g); });
      if (t < 1) for (var j = 1; j < d * scale; j++) S("line", { x1: X0 + j / d * uw, x2: X0 + j / d * uw, y1: y, y2: y + BH, stroke: "#1d1d1f", "stroke-width": 1.2, opacity: 1 - t }, g);
      if (t > 0) for (var q = 1; q < L * scale; q++) S("line", { x1: X0 + q / L * uw, x2: X0 + q / L * uw, y1: y, y2: y + BH, stroke: "#1d1d1f", "stroke-width": 1.2, opacity: t }, g);
      S("rect", { x: X0, y: y, width: BW, height: BH, fill: "none", stroke: "#1d1d1f", "stroke-width": 1.5 }, g);
      for (var k = 1; k < scale; k++) S("line", { x1: X0 + k * uw, x2: X0 + k * uw, y1: y - 4, y2: y + BH + 4, stroke: "#1d1d1f", "stroke-width": 3 }, g);
    }
    bar(30, T.fb_bar_a + " = " + fr(st.n1, st.d1), [[0, a, TAB[0]]], st.d1, 1);
    bar(100, T.fb_bar_b + " = " + fr(st.n2, st.d2), [[0, bb, TAB[1]]], st.d2, 1);
    bar(180, T.fb_bar_sum + " = " + fr(a2 + b2, L), [[0, a2 / L, TAB[0]], [a2 / L, s, TAB[1]]], L, 0.4 + 0.6 * t);
    runs.pinned.forEach(function (r) {
      var xr = X0 + r.data.s * uw, at = runAttrs(r.k, 3); at.x1 = xr; at.x2 = xr; at.y1 = 168; at.y2 = 180 + BH + 12; at["data-run"] = r.k;
      S("line", at, svg);
      S("text", { x: xr, y: 180 + BH + 26 + 14 * r.k, "text-anchor": "middle", style: "fill:" + RUN_STYLE[r.k].color + ";font-weight:600" }, svg, runTag(r));
    });
    svg.setAttribute("aria-label", T.fb_label + ": " + fr(st.n1, st.d1) + " + " + fr(st.n2, st.d2));
    var g2 = gcd(a2 + b2, L), simp = fr((a2 + b2) / g2, L / g2);
    rLcm(String(L), L); rA(fr(a2, L), a2 / L); rB(fr(b2, L), b2 / L);
    rSum(fr(a2 + b2, L) + (g2 > 1 ? " = " + simp : ""), s); rDec(nf(s, 4), s);
    note.textContent = t >= 1 ? T.fb_equal : T.fb_unequal;
    runs.update();
  }
  draw();
};

/* ================= WIDGET: geometry ================= */
W["geometry"] = function (host, p) {
  var UN = 40, WW = 16, HH = 10, VW = WW * UN, VH = HH * UN;
  var pts = p.points.map(function (q) { return { x: q[0], y: q[1] }; }), NAMES = ["A", "B", "C"], drag = null;
  var body = el("div", "wbody"); host.appendChild(body);
  body.appendChild(el("p", "muted", esc(T.geo_move)));
  var svg = S("svg", { viewBox: "0 0 " + VW + " " + VH, role: "group", "aria-label": T.geo_label }, body);
  svg.style.touchAction = "none";
  var showAng = p.show.indexOf("angles") >= 0, showPy = p.show.indexOf("pythagoras") >= 0;
  var gGrid = S("g", null, svg);
  for (var gx = 0; gx <= WW; gx++) S("line", { x1: gx * UN, x2: gx * UN, y1: 0, y2: VH, stroke: "#ececf0" }, gGrid);
  for (var gy = 0; gy <= HH; gy++) S("line", { x1: 0, x2: VW, y1: gy * UN, y2: gy * UN, stroke: "#ececf0" }, gGrid);
  var gDyn = S("g", null, svg), gV = S("g", null, svg);
  function PX(q) { return q.x * UN; } function PY(q) { return VH - q.y * UN; }
  var vEls = pts.map(function (q, i) {
    var g = S("g", { "class": "vertex", tabindex: 0, role: "application", "data-v": i, style: "cursor:grab" }, gV);
    S("circle", { r: 13, fill: "#0066cc", stroke: "#fff", "stroke-width": 2 }, g);
    S("text", { y: 4, "text-anchor": "middle", fill: "#fff", style: "fill:#fff;font-weight:700;pointer-events:none" }, g, NAMES[i]);
    g.addEventListener("pointerdown", function (e) { if (isLocked(host)) return; drag = i; svg.setPointerCapture(e.pointerId); e.preventDefault(); });
    g.addEventListener("keydown", function (e) {
      if (isLocked(host)) return;
      var step = p.snap > 0 ? p.snap : 0.25, dx = 0, dy = 0;
      if (e.key === "ArrowLeft") dx = -step; else if (e.key === "ArrowRight") dx = step; else if (e.key === "ArrowUp") dy = step; else if (e.key === "ArrowDown") dy = -step; else return;
      e.preventDefault(); move(i, q.x + dx, q.y + dy);
    });
    return g;
  });
  svg.addEventListener("pointermove", function (e) {
    if (drag === null) return;
    var pt = svgPoint(svg, e, VW, VH); move(drag, pt.x / UN, HH - pt.y / UN);
  });
  function endDrag() { drag = null; }
  svg.addEventListener("pointerup", endDrag); svg.addEventListener("pointercancel", endDrag);
  function move(i, x, y) {
    if (p.snap > 0) { x = Math.round(x / p.snap) * p.snap; y = Math.round(y / p.snap) * p.snap; }
    pts[i].x = clamp(x, 0.5, WW - 0.5); pts[i].y = clamp(y, 0.5, HH - 0.5);
    draw();
  }
  var cmp = S("svg", { viewBox: "0 0 640 84", role: "img", "aria-label": T.geo_small + " / " + T.geo_big }, showPy ? body : null);
  var reads = addReads(body);
  var rAng = [addRead(reads, "angleA", T.geo_angle.replace("{name}", "A")), addRead(reads, "angleB", T.geo_angle.replace("{name}", "B")), addRead(reads, "angleC", T.geo_angle.replace("{name}", "C"))];
  var rSumA = addRead(reads, "angleSum", T.geo_sum);
  var rSide = [addRead(reads, "sideA", T.geo_side.replace("{name}", "a (BC)")), addRead(reads, "sideB", T.geo_side.replace("{name}", "b (CA)")), addRead(reads, "sideC", T.geo_side.replace("{name}", "c (AB)"))];
  var rSmall = null, rBig = null, rRight = null;
  if (showPy) { rSmall = addRead(reads, "pythSmall", T.geo_small); rBig = addRead(reads, "pythBig", T.geo_big); }
  var verdict = el("p", "msg", ""); verdict.setAttribute("role", "status"); body.appendChild(verdict);
  function measure(q) {
    var A = q[0], B = q[1], C = q[2], sides = [dist(B, C), dist(C, A), dist(A, B)];
    var flat = Math.abs((B.x - A.x) * (C.y - A.y) - (C.x - A.x) * (B.y - A.y)) / 2 < 1e-6;
    var angs = flat ? [NaN, NaN, NaN] : [angleAt(A, B, C), angleAt(B, C, A), angleAt(C, A, B)];
    var sq = sides.map(function (s) { return s * s; }).sort(function (x, y) { return x - y; });
    return { sides: sides, angs: angs, small: sq[0] + sq[1], big: sq[2] };
  }
  var runs = addRuns(body, {
    snap: function () {
      var q = pts.map(function (v) { return { x: v.x, y: v.y }; }), m = measure(q), outs = [];
      NAMES.forEach(function (n, k) { outs.push(["angle" + n, fill(T.geo_angle, { name: n }), m.angs[k], isFinite(m.angs[k]) ? nf(m.angs[k], 1) + "°" : "-"]); });
      ["a", "b", "c"].forEach(function (n, k) { outs.push(["side" + n, n, m.sides[k], nf(m.sides[k], 2)]); });
      if (showPy) { outs.push(["pythSmall", T.geo_small, m.small, nf(m.small, 2)]); outs.push(["pythBig", T.geo_big, m.big, nf(m.big, 2)]); }
      return { params: q.map(function (v, k) { return [NAMES[k], "(" + nf(v.x, 2) + " ; " + nf(v.y, 2) + ")"]; }), outs: outs, data: { pts: q } };
    },
    redraw: function () { draw(); },
    reset: function () { p.points.forEach(function (q, i) { pts[i].x = q[0]; pts[i].y = q[1]; }); draw(); }
  });
  function dist(a, b) { return Math.sqrt((a.x - b.x) * (a.x - b.x) + (a.y - b.y) * (a.y - b.y)); }
  function angleAt(v, a, b) {
    var ux = a.x - v.x, uy = a.y - v.y, wx = b.x - v.x, wy = b.y - v.y, lu = Math.sqrt(ux * ux + uy * uy), lw = Math.sqrt(wx * wx + wy * wy);
    return Math.acos(clamp((ux * wx + uy * wy) / (lu * lw), -1, 1)) * 180 / Math.PI;
  }
  function draw() {
    clear(gDyn);
    runs.pinned.forEach(function (r) {
      var a = runAttrs(r.k, 2.2), q = r.data.pts; a.points = q.map(function (v) { return PX(v) + "," + PY(v); }).join(" "); a["data-run"] = r.k;
      S("polygon", a, gDyn);
      var gx = (PX(q[0]) + PX(q[1]) + PX(q[2])) / 3, gy = (PY(q[0]) + PY(q[1]) + PY(q[2])) / 3;
      S("text", { x: gx, y: gy + 4 + 14 * r.k, "text-anchor": "middle", style: "fill:" + RUN_STYLE[r.k].color + ";font-weight:600" }, gDyn, runTag(r));
    });
    var A = pts[0], B = pts[1], C = pts[2];
    S("polygon", { points: pts.map(function (q) { return PX(q) + "," + PY(q); }).join(" "), fill: "#0066cc", "fill-opacity": 0.1, stroke: "#1d1d1f", "stroke-width": 2 }, gDyn);
    var sides = [dist(B, C), dist(C, A), dist(A, B)], area = Math.abs((B.x - A.x) * (C.y - A.y) - (C.x - A.x) * (B.y - A.y)) / 2;
    var flat = area < 1e-6;
    var angs = flat ? [0, 0, 0] : [angleAt(A, B, C), angleAt(B, C, A), angleAt(C, A, B)];
    var mids = [[B, C], [C, A], [A, B]];
    mids.forEach(function (m, k) {
      var mx = (PX(m[0]) + PX(m[1])) / 2, my = (PY(m[0]) + PY(m[1])) / 2;
      S("text", { x: mx, y: my - 6, "text-anchor": "middle", style: "font-weight:600" }, gDyn, ["a", "b", "c"][k] + " = " + nf(sides[k], 2));
    });
    if (showAng && !flat) pts.forEach(function (v, k) {
      var P = pts[(k + 1) % 3], Q = pts[(k + 2) % 3];
      var ux = PX(P) - PX(v), uy = PY(P) - PY(v), wx = PX(Q) - PX(v), wy = PY(Q) - PY(v), lu = Math.sqrt(ux * ux + uy * uy), lw = Math.sqrt(wx * wx + wy * wy);
      ux /= lu; uy /= lu; wx /= lw; wy /= lw;
      var r = 24, vx = PX(v), vy = PY(v);
      if (Math.abs(angs[k] - 90) < 0.5) {
        S("polyline", { points: [[vx + ux * 16, vy + uy * 16], [vx + ux * 16 + wx * 16, vy + uy * 16 + wy * 16], [vx + wx * 16, vy + wy * 16]].map(function (z) { return z[0] + "," + z[1]; }).join(" "), fill: "none", stroke: "#d62728", "stroke-width": 2 }, gDyn);
      } else {
        var cross = ux * wy - uy * wx;
        S("path", { d: "M" + (vx + ux * r) + " " + (vy + uy * r) + " A" + r + " " + r + " 0 0 " + (cross > 0 ? 1 : 0) + " " + (vx + wx * r) + " " + (vy + wy * r), fill: "none", stroke: "#d62728", "stroke-width": 2 }, gDyn);
      }
      var bx = ux + wx, by = uy + wy, bl = Math.sqrt(bx * bx + by * by) || 1;
      S("text", { x: vx + bx / bl * 44, y: vy + by / bl * 44 + 4, "text-anchor": "middle", style: "fill:#a1260d;font-weight:600" }, gDyn, nf(angs[k], 1) + "°");
    });
    vEls.forEach(function (g, i) {
      g.setAttribute("transform", "translate(" + PX(pts[i]) + "," + PY(pts[i]) + ")");
      g.setAttribute("aria-label", fill(T.geo_vertex, { name: NAMES[i] }) + " (" + nf(pts[i].x, 2) + " ; " + nf(pts[i].y, 2) + ")");
    });
    ["A", "B", "C"].forEach(function (n, k) { rAng[k](flat ? "-" : nf(angs[k], 1) + "°", flat ? "" : angs[k]); });
    rSumA(flat ? "-" : nf(angs[0] + angs[1] + angs[2], 1) + "°", flat ? "" : angs[0] + angs[1] + angs[2]);
    sides.forEach(function (s, k) { rSide[k](nf(s, 2), s); });
    var sq = sides.map(function (s) { return s * s; }), order = [0, 1, 2].sort(function (i, j) { return sq[i] - sq[j]; });
    var small = sq[order[0]] + sq[order[1]], big = sq[order[2]];
    var isRight = !flat && Math.abs(Math.max(angs[0], angs[1], angs[2]) - 90) < 0.5;
    if (showPy) {
      rSmall(nf(small, 2), small); rBig(nf(big, 2), big);
      clear(cmp);
      var mx = Math.max(small, big, 1), cols = [TAB[0], TAB[1], TAB[2]], lets = ["a", "b", "c"], X0 = 250, WB = 380;
      S("text", { x: 4, y: 24, style: "font-weight:600" }, cmp, T.geo_small);
      S("text", { x: 4, y: 64, style: "font-weight:600" }, cmp, T.geo_big);
      var x = X0;
      [order[0], order[1]].forEach(function (k) {
        var w = sq[k] / mx * WB; S("rect", { x: x, y: 8, width: w, height: 24, fill: cols[k] }, cmp);
        if (w > 26) S("text", { x: x + w / 2, y: 25, "text-anchor": "middle", style: "fill:#fff;font-weight:700" }, cmp, lets[k] + "\u00b2"); x += w;
      });
      var w2 = big / mx * WB;
      S("rect", { x: X0, y: 48, width: w2, height: 24, fill: cols[order[2]] }, cmp);
      if (w2 > 26) S("text", { x: X0 + w2 / 2, y: 65, "text-anchor": "middle", style: "fill:#fff;font-weight:700" }, cmp, lets[order[2]] + "\u00b2");
    }
    verdict.textContent = flat ? T.geo_flat : isRight ? T.geo_right : T.geo_notright;
    verdict.className = "msg " + (isRight ? "ok" : "");
    host.setAttribute("data-right", isRight ? "1" : "0");
    runs.update();
  }
  draw();
};

/* ================= WIDGET: projectile ================= */
W["projectile"] = function (host, p) {
  var body = el("div", "wbody"); host.appendChild(body);
  var ctl = el("div", "ctls"); body.appendChild(ctl);
  var sv = addSlider(ctl, { key: "v", label: T.pj_v, min: p.v.min, max: p.v.max, step: p.v.step, value: p.v.value, unit: "m/s" }, function () { draw(); });
  var sa = addSlider(ctl, { key: "angle", label: T.pj_angle, min: p.angle.min, max: p.angle.max, step: p.angle.step, value: p.angle.value, unit: "°" }, function () { draw(); });
  var sg = addSlider(ctl, { key: "g", label: T.pj_g, min: p.g.min, max: p.g.max, step: p.g.step, value: p.g.value, unit: "m/s²" }, function () { draw(); });
  var btns = el("div", "btns"); body.appendChild(btns);
  var bl = el("button", "primary", esc(T.pj_launch)); bl.type = "button"; bl.setAttribute("data-act", "launch"); btns.appendChild(bl);
  var VW = 640, VH = 360, ML = 48, MR = 14, MT = 12, MB = 34, pw = VW - ML - MR, ph = VH - MT - MB;
  var svg = S("svg", { viewBox: "0 0 " + VW + " " + VH, role: "img", "aria-label": T.pj_label }, body);
  body.appendChild(el("p", "muted", esc(T.pj_note)));
  var reads = addReads(body);
  var rR = addRead(reads, "range", T.pj_range), rH = addRead(reads, "hmax", T.pj_hmax), rT = addRead(reads, "time", T.pj_time);
  var last = null, active = null, k = 0, tw = null;
  var runs = addRuns(body, {
    snap: function () {
      var tr = traj();
      return { params: [[T.pj_short_v, nf(sv.get(), 1) + " m/s"], [T.pj_short_angle, nf(sa.get(), 1) + "°"], ["g", nf(sg.get(), 2) + " m/s²"]],
               outs: [["range", T.pj_range, tr.range, nf(tr.range, 2) + " m"], ["hmax", T.pj_hmax, tr.hmax, nf(tr.hmax, 2) + " m"], ["time", T.pj_time, tr.tf, nf(tr.tf, 2) + " s"]],
               data: { tr: tr } };
    },
    redraw: function () { draw(); },
    reset: function () { sv.set(p.v.value); sa.set(p.angle.value); sg.set(p.g.value); draw(); }
  });
  function traj() {
    var v = sv.get(), a = sa.get() * Math.PI / 180, g = sg.get(), h0 = p.h0, vx = v * Math.cos(a), vy = v * Math.sin(a);
    var tf = (vy + Math.sqrt(vy * vy + 2 * g * h0)) / g;
    return { vx: vx, vy: vy, g: g, h0: h0, tf: tf, hmax: h0 + vy * vy / (2 * g), range: vx * tf };
  }
  function pos(tr, t) { return [tr.vx * t, tr.h0 + tr.vy * t - 0.5 * tr.g * t * t]; }
  bl.addEventListener("click", function () {
    if (tw) tw.stop();
    if (active) last = active.tr;
    active = { tr: traj() };
    k = 0;
    var ms = clamp(active.tr.tf * 1000, 1200, 3500);
    tw = tween(0, 1, ms, function (v) { k = v; draw(); });
  });
  function draw() {
    clear(svg);
    var cur = traj(), all = [cur].concat(last ? [last] : []).concat(active ? [active.tr] : []).concat(runs.pinned.map(function (r) { return r.data.tr; }));
    var xmax = 1, ymax = 1;
    all.forEach(function (tr) { xmax = Math.max(xmax, tr.range); ymax = Math.max(ymax, tr.hmax); });
    xmax *= 1.08; ymax *= 1.15;
    var s = Math.min(pw / xmax, ph / ymax);
    function X(x) { return ML + x * s; } function Y(y) { return MT + ph - y * s; }
    S("rect", { x: ML, y: MT, width: pw, height: ph, fill: "#fff", stroke: "#c7c7cc" }, svg);
    ticksOf(0, pw / s, 8).forEach(function (v) {
      S("line", { x1: X(v), x2: X(v), y1: MT, y2: MT + ph, stroke: "#e5e5ea" }, svg);
      S("text", { x: X(v), y: VH - 16, "text-anchor": "middle" }, svg, nf(v, 3));
    });
    ticksOf(0, ph / s, 6).forEach(function (v) {
      S("line", { x1: ML, x2: ML + pw, y1: Y(v), y2: Y(v), stroke: "#e5e5ea" }, svg);
      S("text", { x: ML - 6, y: Y(v) + 4, "text-anchor": "end" }, svg, nf(v, 3));
    });
    S("text", { x: ML + pw, y: VH - 2, "text-anchor": "end" }, svg, "m");
    S("line", { x1: ML, x2: ML + pw, y1: Y(0), y2: Y(0), stroke: "#1d1d1f", "stroke-width": 2 }, svg);
    function path(tr, frac, attrs) {
      var d = "", N = 90, tmax = tr.tf * frac;
      for (var i = 0; i <= N; i++) { var q = pos(tr, tmax * i / N); d += (i ? "L" : "M") + X(q[0]).toFixed(1) + " " + Y(Math.max(0, q[1])).toFixed(1); }
      attrs.d = d; attrs.fill = "none"; S("path", attrs, svg);
    }
    runs.pinned.forEach(function (r) {
      var a = runAttrs(r.k, 2.2); a["data-run"] = r.k; path(r.data.tr, 1, a);
      S("text", { x: X(r.data.tr.range / 2), y: Y(r.data.tr.hmax) - 6, "text-anchor": "middle", style: "fill:" + RUN_STYLE[r.k].color + ";font-weight:600" }, svg, runTag(r));
    });
    if (last) path(last, 1, { stroke: "#8e8e93", "stroke-width": 2.5 });
    path(cur, 1, { stroke: TAB[0], "stroke-width": 2, "stroke-dasharray": "6 5" });
    if (active) {
      path(active.tr, k, { stroke: TAB[3], "stroke-width": 3 });
      var q = pos(active.tr, active.tr.tf * k);
      S("circle", { cx: X(q[0]), cy: Y(Math.max(0, q[1])), r: 8, fill: TAB[3], stroke: "#fff", "stroke-width": 2, "data-ball": "1" }, svg);
    }
    rR(nf(cur.range, 2) + " m", cur.range); rH(nf(cur.hmax, 2) + " m", cur.hmax); rT(nf(cur.tf, 2) + " s", cur.tf);
    svg.setAttribute("aria-label", T.pj_label + ": " + T.pj_range + " " + nf(cur.range, 1) + " m, " + T.pj_hmax + " " + nf(cur.hmax, 1) + " m");
    runs.update();
  }
  draw();
};

/* ================= WIDGET: pendulum ================= */
function pendTable(L, g, ampDeg) {
  var th0 = ampDeg * Math.PI / 180, w2 = g / L, T0 = 2 * Math.PI / Math.sqrt(w2), dt = T0 / 4000, th = th0, om = 0, t = 0, arr = [th0], tq = null, guard = 0;
  function acc(a) { return -w2 * Math.sin(a); }
  while (guard++ < 20000) {
    var k1t = om, k1o = acc(th);
    var k2t = om + dt / 2 * k1o, k2o = acc(th + dt / 2 * k1t);
    var k3t = om + dt / 2 * k2o, k3o = acc(th + dt / 2 * k2t);
    var k4t = om + dt * k3o, k4o = acc(th + dt * k3t);
    var nth = th + dt / 6 * (k1t + 2 * k2t + 2 * k3t + k4t), nom = om + dt / 6 * (k1o + 2 * k2o + 2 * k3o + k4o);
    if (nth <= 0) { tq = t + th / (th - nth) * dt; arr.push(0); break; }
    th = nth; om = nom; t += dt; arr.push(th);
  }
  if (tq === null) tq = T0 / 4;
  function thInt(tt) { var x = clamp(tt / dt, 0, arr.length - 1), i = Math.floor(x), f = x - i; return i >= arr.length - 1 ? arr[arr.length - 1] : arr[i] * (1 - f) + arr[i + 1] * f; }
  return {
    T: 4 * tq, T0: T0,
    theta: function (u) {
      u = u - Math.floor(u); var q = u * 4, seg = Math.floor(q), r = q - seg;
      if (seg === 0) return thInt(r * tq);
      if (seg === 1) return -thInt((1 - r) * tq);
      if (seg === 2) return -thInt(r * tq);
      return thInt((1 - r) * tq);
    }
  };
}
W["pendulum"] = function (host, p) {
  var body = el("div", "wbody"); host.appendChild(body);
  var ctl = el("div", "ctls"); body.appendChild(ctl);
  var tab = null, tt = 0, playing = !reduced(), raf = null, lastTs = null;
  var sl = addSlider(ctl, { key: "length", label: T.pd_length, min: p.length.min, max: p.length.max, step: p.length.step, value: p.length.value, unit: "m" }, recompute);
  var sg = addSlider(ctl, { key: "g", label: T.pd_g, min: p.g.min, max: p.g.max, step: p.g.step, value: p.g.value, unit: "m/s²" }, recompute);
  var sa = addSlider(ctl, { key: "amplitude", label: T.pd_amp, min: p.amplitude.min, max: p.amplitude.max, step: p.amplitude.step, value: p.amplitude.value, unit: "°" }, recompute);
  var sp = addSlider(ctl, { key: "phase", label: T.pd_phase, min: 0, max: 1, step: 0.005, value: 0 }, function (v) { playing = false; tt = v * tab.T; btn.textContent = T.pd_play; btn.setAttribute("aria-pressed", "false"); draw(); });
  var btns = el("div", "btns"); body.appendChild(btns);
  var btn = el("button", "", esc(playing ? T.pd_pause : T.pd_play)); btn.type = "button"; btn.setAttribute("aria-pressed", playing ? "true" : "false"); btn.setAttribute("data-act", "play"); btns.appendChild(btn);
  btn.addEventListener("click", function () {
    playing = !playing; btn.textContent = playing ? T.pd_pause : T.pd_play; btn.setAttribute("aria-pressed", playing ? "true" : "false");
    lastTs = null; if (playing) loop();
  });
  var VW = 640, VH = 340, PX0 = 320, PY0 = 30;
  var svg = S("svg", { viewBox: "0 0 " + VW + " " + VH, role: "img", "aria-label": T.pd_label }, body);
  var TW = 640, TH = 200, TL = 46, TR = 14, TT = 30, TB = 30;
  var trace = S("svg", { viewBox: "0 0 " + TW + " " + TH, role: "img", "aria-label": T.pd_trace, "data-trace": "1" }, body);
  var reads = addReads(body);
  var rM = addRead(reads, "period", T.pd_measured), rT = addRead(reads, "theory", T.pd_theory), rD = addRead(reads, "diff", T.pd_diff), rE = addRead(reads, "elapsed", T.pd_elapsed);
  var runs = addRuns(body, {
    snap: function () {
      var L = sl.get(), g = sg.get(), a = sa.get(), th = 2 * Math.PI * Math.sqrt(L / g);
      return { params: [["L", nf(L, 2) + " m"], ["g", nf(g, 2) + " m/s²"], ["θ0", nf(a, 0) + "°"]],
               outs: [["period", T.pd_period, tab.T, nf(tab.T, 2) + " s"], ["theory", T.pd_theory, th, nf(th, 2) + " s"]],
               data: { L: L, amp: a, tab: tab } };
    },
    redraw: function () { draw(); },
    reset: function () { sl.set(p.length.value); sg.set(p.g.value); sa.set(p.amplitude.value); recompute(); }
  });
  function recompute() { tab = pendTable(sl.get(), sg.get(), sa.get()); tt = 0; sp.set(0); draw(); }
  function drawTrace() {
    clear(trace);
    var all = [{ tab: tab, amp: sa.get(), L: sl.get(), k: -1 }].concat(runs.pinned.map(function (r) { return { tab: r.data.tab, amp: r.data.amp, L: r.data.L, k: r.k }; }));
    var span = 0, am = 1;
    all.forEach(function (c) { span = Math.max(span, c.tab.T); am = Math.max(am, c.amp); });
    span = Math.ceil(span * 2 * 2) / 2;
    var pw = TW - TL - TR, ph = TH - TT - TB;
    function X(s) { return TL + s / span * pw; }
    function Y(a) { return TT + ph / 2 - a / (am * 1.1) * ph / 2; }
    S("rect", { x: TL, y: TT, width: pw, height: ph, fill: "#fff", stroke: "#c7c7cc" }, trace);
    ticksOf(0, span, 8).forEach(function (v) {
      S("line", { x1: X(v), x2: X(v), y1: TT, y2: TT + ph, stroke: "#e5e5ea" }, trace);
      S("text", { x: X(v), y: TH - 14, "text-anchor": "middle" }, trace, nf(v, 2));
    });
    [-am, 0, am].forEach(function (v) {
      S("line", { x1: TL, x2: TL + pw, y1: Y(v), y2: Y(v), stroke: v === 0 ? "#8e8e93" : "#e5e5ea" }, trace);
      S("text", { x: TL - 6, y: Y(v) + 4, "text-anchor": "end" }, trace, nf(v, 0) + "°");
    });
    S("text", { x: TL + pw, y: TH - 1, "text-anchor": "end" }, trace, T.pd_time);
    function curve(c, attrs) {
      var d = "", N = 240;
      for (var i = 0; i <= N; i++) { var s = span * i / N, a = c.tab.theta(s / c.tab.T) * 180 / Math.PI; d += (i ? "L" : "M") + X(s).toFixed(1) + " " + Y(a).toFixed(1); }
      attrs.d = d; attrs.fill = "none"; S("path", attrs, trace);
    }
    var lx = TL;
    all.forEach(function (c) {
      var cur = c.k < 0, st = cur ? { color: TAB[0], dash: "" } : RUN_STYLE[c.k];
      var a = cur ? { stroke: TAB[0], "stroke-width": 2.5 } : runAttrs(c.k, 2.2);
      if (!cur) a["data-run"] = c.k;
      if (!cur) curve(c, a);
      var label = (cur ? T.run_now : fill(T.run_n, { n: c.k + 1 })) + (LANG === "fr" ? " : " : ": ") + "L = " + nf(c.L, 2) + " m";
      var ln = { x1: lx, x2: lx + 26, y1: 14, y2: 14, stroke: st.color, "stroke-width": 3 };
      if (st.dash) ln["stroke-dasharray"] = st.dash;
      S("line", ln, trace);
      S("text", { x: lx + 32, y: 18, style: "font-weight:600" }, trace, label);
      lx += 44 + label.length * 6.6;
    });
    curve(all[0], { stroke: TAB[0], "stroke-width": 2.5 });
    var tc = tt % span;
    S("line", { x1: X(tc), x2: X(tc), y1: TT, y2: TT + ph, stroke: "#1d1d1f", "stroke-dasharray": "3 3" }, trace);
  }
  function draw() {
    clear(svg);
    var L = sl.get(), amp = sa.get(), u = tt / tab.T, th = tab.theta(u), Lpx = 70 + (L / p.length.max) * 230;
    var theory = 2 * Math.PI * Math.sqrt(L / sg.get());
    S("line", { x1: PX0, x2: PX0, y1: PY0, y2: PY0 + Lpx + 20, stroke: "#c7c7cc", "stroke-dasharray": "4 4" }, svg);
    [-1, 1].forEach(function (sgn) {
      var a = sgn * amp * Math.PI / 180;
      S("line", { x1: PX0, y1: PY0, x2: PX0 + Math.sin(a) * Lpx, y2: PY0 + Math.cos(a) * Lpx, stroke: "#c7c7cc", "stroke-dasharray": "2 4" }, svg);
    });
    S("line", { x1: PX0 - 60, x2: PX0 + 60, y1: PY0, y2: PY0, stroke: "#1d1d1f", "stroke-width": 4 }, svg);
    runs.pinned.forEach(function (r) {
      var lp = 70 + (r.data.L / p.length.max) * 230, thr = r.data.tab.theta(tt / r.data.tab.T), st = RUN_STYLE[r.k];
      var gx = PX0 + Math.sin(thr) * lp, gy = PY0 + Math.cos(thr) * lp;
      S("line", { x1: PX0, y1: PY0, x2: gx, y2: gy, stroke: st.color, "stroke-width": 2, "stroke-dasharray": st.dash }, svg);
      S("circle", { cx: gx, cy: gy, r: 12, fill: "#fff", stroke: st.color, "stroke-width": 2.5, "stroke-dasharray": st.dash, "data-run": r.k }, svg);
      var left = gx < PX0 + Math.sin(th) * Lpx;
      S("text", { x: gx + (left ? -18 : 18), y: gy + 4, "text-anchor": left ? "end" : "start", style: "fill:" + st.color + ";font-weight:600" }, svg, runTag(r) + " · L = " + nf(r.data.L, 2) + " m");
    });
    var bx = PX0 + Math.sin(th) * Lpx, by = PY0 + Math.cos(th) * Lpx;
    S("line", { x1: PX0, y1: PY0, x2: bx, y2: by, stroke: "#1d1d1f", "stroke-width": 2 }, svg);
    S("circle", { cx: bx, cy: by, r: 16, fill: TAB[0], stroke: "#fff", "stroke-width": 2 }, svg);
    S("text", { x: (PX0 + bx) / 2 + 12, y: (PY0 + by) / 2, style: "font-weight:600" }, svg, "L = " + nf(L, 2) + " m");
    rM(nf(tab.T, 3) + " s", tab.T); rT(nf(theory, 3) + " s", theory);
    var diff = (tab.T - theory) / theory * 100; rD((diff >= 0 ? "+" : "") + nf(diff, 2) + " %", diff);
    rE(nf(tt, 1) + " s", tt);
    svg.setAttribute("aria-label", T.pd_label + ": " + T.pd_measured + " " + nf(tab.T, 2) + " s");
    drawTrace();
    runs.update();
  }
  function loop() {
    if (raf) cancelAnimationFrame(raf);
    function frame(ts) {
      if (!playing) { raf = null; return; }
      if (lastTs !== null) tt += Math.min(0.1, (ts - lastTs) / 1000);
      lastTs = ts;
      sp.set(((tt % tab.T) / tab.T).toFixed(3));
      draw();
      raf = requestAnimationFrame(frame);
    }
    raf = requestAnimationFrame(frame);
  }
  recompute();
  if (playing) loop();
};

/* ================= WIDGET: circuit-ohm ================= */
W["circuit-ohm"] = function (host, p) {
  var mode = p.mode, body = el("div", "wbody"); host.appendChild(body);
  var ctl = el("div", "ctls"); body.appendChild(ctl);
  var su = addSlider(ctl, { key: "u", label: T.ck_u, min: p.u.min, max: p.u.max, step: p.u.step, value: p.u.value, unit: "V" }, draw);
  var s1 = addSlider(ctl, { key: "r1", label: T.ck_r1, min: p.r1.min, max: p.r1.max, step: p.r1.step, value: p.r1.value, unit: "Ω" }, draw);
  var s2 = addSlider(ctl, { key: "r2", label: T.ck_r2, min: p.r2.min, max: p.r2.max, step: p.r2.step, value: p.r2.value, unit: "Ω" }, draw);
  var sel = null;
  if (p.mode_choice) {
    var mrow = el("div", "ctl"), ml = el("label", "", esc(T.ck_mode)), id = "c" + (++uid); ml.htmlFor = id;
    sel = document.createElement("select"); sel.id = id; sel.setAttribute("data-ctl", "mode");
    [["single", T.ck_single], ["series", T.ck_series], ["parallel", T.ck_parallel]].forEach(function (o) {
      var op = document.createElement("option"); op.value = o[0]; op.textContent = o[1]; if (o[0] === mode) op.selected = true; sel.appendChild(op);
    });
    sel.addEventListener("change", function () { mode = sel.value; draw(); });
    mrow.appendChild(ml); mrow.appendChild(sel); ctl.insertBefore(mrow, ctl.firstChild);
  }
  var VW = 640, VH = 320;
  var svg = S("svg", { viewBox: "0 0 " + VW + " " + VH, role: "img", "aria-label": T.ck_label }, body);
  var gStatic = S("g", null, svg), gDots = S("g", null, svg);
  var reads = addReads(body);
  var rReq = addRead(reads, "req", T.ck_req), rI = addRead(reads, "current", T.ck_i), rP = addRead(reads, "power", T.ck_p),
      rU1 = addRead(reads, "u1", T.ck_u1), rU2 = addRead(reads, "u2", T.ck_u2), rI1 = addRead(reads, "i1", T.ck_i1), rI2 = addRead(reads, "i2", T.ck_i2);
  body.appendChild(el("p", "muted", esc(T.ck_law)));
  var MODES = { single: T.ck_single, series: T.ck_series, parallel: T.ck_parallel };
  function calc() {
    var U = su.get(), R1 = s1.get(), R2 = s2.get(), req;
    if (mode === "single") req = R1; else if (mode === "series") req = R1 + R2; else req = R1 * R2 / (R1 + R2);
    return { U: U, R1: R1, R2: R2, req: req, I: U / req, P: U * U / req };
  }
  var runs = addRuns(body, {
    snap: function () {
      var c = calc();
      return { params: [[T.ck_mode, MODES[mode]], ["U", nf(c.U, 1) + " V"], ["R1", nf(c.R1, 1) + " Ω"], ["R2", mode === "single" ? "-" : nf(c.R2, 1) + " Ω"]],
               outs: [["req", T.ck_req, c.req, nf(c.req, 2) + " Ω"], ["current", T.ck_i, c.I, fmtI(c.I)], ["power", T.ck_p, c.P, nf(c.P, 2) + " W"]],
               data: {} };
    },
    redraw: function () { draw(); },
    reset: function () { su.set(p.u.value); s1.set(p.r1.value); s2.set(p.r2.value); mode = p.mode; if (sel) sel.value = p.mode; draw(); }
  });
  var paths = [], dotsOff = 0, raf = null, lastTs = null;
  function fmtI(i) { return i >= 1 ? nf(i, 3) + " A" : nf(i * 1000, 1) + " mA"; }
  function wire(pts) { S("polyline", { points: pts.map(function (q) { return q.join(","); }).join(" "), fill: "none", stroke: "#1d1d1f", "stroke-width": 2.5 }, gStatic); }
  function resistor(cx, cy, vert, label) {
    var w = vert ? 26 : 84, h = vert ? 84 : 26;
    S("rect", { x: cx - w / 2, y: cy - h / 2, width: w, height: h, fill: "#fff", stroke: "#1d1d1f", "stroke-width": 2.5 }, gStatic);
    S("text", vert ? { x: cx + 22, y: cy + 4 } : { x: cx, y: cy - 22, "text-anchor": "middle" }, gStatic, label).setAttribute("style", "font-weight:600");
  }
  function battery(label) {
    S("rect", { x: 56, y: 138, width: 48, height: 44, fill: "#fff" }, gStatic);
    S("line", { x1: 62, x2: 98, y1: 146, y2: 146, stroke: "#1d1d1f", "stroke-width": 4 }, gStatic);
    S("line", { x1: 70, x2: 90, y1: 172, y2: 172, stroke: "#1d1d1f", "stroke-width": 4 }, gStatic);
    S("text", { x: 108, y: 150 }, gStatic, "+");
    S("text", { x: 108, y: 180 }, gStatic, "-");
    S("text", { x: 124, y: 168, style: "font-weight:600" }, gStatic, label);
  }
  function lenOf(pts) { var l = 0; for (var i = 1; i < pts.length; i++) l += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); return l; }
  function at(pts, s, total) {
    s = ((s % total) + total) % total;
    for (var i = 1; i < pts.length; i++) {
      var l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
      if (s <= l) { var f = l ? s / l : 0; return [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f]; }
      s -= l;
    }
    return pts[pts.length - 1];
  }
  function drawDots() {
    clear(gDots);
    paths.forEach(function (pa) {
      var total = lenOf(pa.pts), n = Math.max(2, Math.round(total / 38)), off = reduced() ? 0 : pa.speedOff;
      for (var i = 0; i < n; i++) {
        var q = at(pa.pts, i * total / n + off, total);
        S("circle", { cx: q[0], cy: q[1], r: 4.5, fill: TAB[3], stroke: "#fff", "stroke-width": 1 }, gDots);
      }
    });
  }
  function frame(ts) {
    if (lastTs !== null) { var dt = Math.min(0.1, (ts - lastTs) / 1000); paths.forEach(function (pa) { pa.speedOff += pa.i * 40 * dt; }); }
    lastTs = ts; drawDots(); raf = requestAnimationFrame(frame);
  }
  function draw() {
    clear(gStatic);
    var U = su.get(), R1 = s1.get(), R2 = s2.get(), req, i1 = 0, i2 = 0, u1, u2;
    s2.row.style.display = mode === "single" ? "none" : "";
    if (mode === "single") req = R1; else if (mode === "series") req = R1 + R2; else req = R1 * R2 / (R1 + R2);
    var I = U / req;
    if (mode === "parallel") { u1 = U; u2 = U; i1 = U / R1; i2 = U / R2; } else { u1 = I * R1; u2 = I * R2; i1 = I; i2 = I; }
    var old = {}; paths.forEach(function (pa, k) { old[k] = pa.speedOff; });
    if (mode === "parallel") {
      wire([[80, 150], [80, 60], [560, 60], [560, 260], [80, 260], [80, 170]]); wire([[360, 60], [360, 260]]);
      resistor(360, 160, true, "R1 = " + nf(R1, 1) + " Ω"); resistor(560, 160, true, "R2 = " + nf(R2, 1) + " Ω");
      paths = [{ pts: [[80, 150], [80, 60], [360, 60]], i: I }, { pts: [[360, 60], [360, 260]], i: i1 }, { pts: [[360, 60], [560, 60], [560, 260], [360, 260]], i: i2 }, { pts: [[360, 260], [80, 260], [80, 170]], i: I }];
    } else {
      var loop = [[80, 150], [80, 60], [560, 60], [560, 260], [80, 260], [80, 170]];
      wire(loop);
      resistor(mode === "single" ? 560 : 320, mode === "single" ? 160 : 60, mode === "single", "R1 = " + nf(R1, 1) + " Ω");
      if (mode === "series") resistor(560, 160, true, "R2 = " + nf(R2, 1) + " Ω");
      paths = [{ pts: loop.concat([[80, 150]]), i: I }];
    }
    battery("U = " + nf(U, 1) + " V");
    paths.forEach(function (pa, k) { pa.speedOff = old[k] || 0; });
    rReq(nf(req, 2) + " Ω", req); rI(fmtI(I), I); rP(nf(U * I, 2) + " W", U * I);
    rU1(nf(u1, 2) + " V", u1); rI1(fmtI(i1), i1);
    s2.row.style.display = mode === "single" ? "none" : "";
    rU2(mode === "single" ? "-" : nf(u2, 2) + " V", mode === "single" ? "" : u2);
    rI2(mode === "single" ? "-" : fmtI(i2), mode === "single" ? "" : i2);
    svg.setAttribute("aria-label", T.ck_label + ": I = " + fmtI(I));
    drawDots();
    runs.update();
  }
  draw();
  if (!reduced()) raf = requestAnimationFrame(frame);
};

/* ================= WIDGET: logic-truth-table ================= */
W["logic-truth-table"] = function (host, p) {
  var parsed = parseBool(p.expr), ast = parsed.ast, vars = parsed.vars, env = {};
  vars.forEach(function (v) { env[v] = !!(p.initial && p.initial[v]); });
  var body = el("div", "wbody"); host.appendChild(body);
  body.appendChild(el("p", "", "<strong>" + esc(T.lg_inputs) + "</strong>"));
  var btns = el("div", "btns"); body.appendChild(btns);
  var bEls = {};
  vars.forEach(function (v) {
    var b = el("button", "", ""); b.type = "button"; b.setAttribute("data-var", v);
    b.addEventListener("click", function () { env[v] = !env[v]; draw(); });
    btns.appendChild(b); bEls[v] = b;
  });
  var reads = addReads(body), rRes = addRead(reads, "result", T.lg_output);
  body.appendChild(el("h3", "", esc(T.lg_gates)));
  var svg = S("svg", { viewBox: "0 0 10 10", role: "img", "aria-label": T.lg_label }, body);
  body.appendChild(el("h3", "", esc(T.lg_table)));
  var wrap = el("div", "tablewrap"); body.appendChild(wrap);
  var tbl = el("table", ""); wrap.appendChild(tbl);
  var thead = el("thead", ""), hr = el("tr", "");
  vars.concat([T.lg_col_out]).forEach(function (c) { hr.appendChild(el("th", "", esc(c))).scope = "col"; });
  thead.appendChild(hr); tbl.appendChild(thead);
  var tb = el("tbody", ""); tbl.appendChild(tb);
  var rows = [], n = vars.length;
  for (var r = 0; r < (1 << n); r++) {
    var e2 = {}, tr = el("tr", ""), vals = [];
    vars.forEach(function (v, j) { e2[v] = !!((r >> (n - 1 - j)) & 1); vals.push(e2[v]); });
    vals.forEach(function (b) { tr.appendChild(el("td", "", b ? "1" : "0")); });
    var o = evalBool(ast, e2); tr.appendChild(el("td", "", o ? "1" : "0"));
    tr.setAttribute("data-row", r); tb.appendChild(tr); rows.push(tr);
  }
  /* layout of the gate tree */
  var leafY = 0;
  function height(nd) { return nd.k === "var" || nd.k === "const" ? 0 : 1 + Math.max(height(nd.a), nd.b ? height(nd.b) : 0); }
  function layout(nd) {
    if (nd.k === "var" || nd.k === "const") { nd.y = 28 + leafY * 46; leafY++; nd.h = 0; }
    else { layout(nd.a); if (nd.b) layout(nd.b); nd.y = nd.b ? (nd.a.y + nd.b.y) / 2 : nd.a.y; nd.h = 1 + Math.max(nd.a.h, nd.b ? nd.b.h : 0); }
  }
  layout(ast);
  var maxH = ast.h, GW = 130, VWg = 50 + maxH * GW + 90, VHg = Math.max(60, 28 + leafY * 46);
  svg.setAttribute("viewBox", "0 0 " + VWg + " " + VHg);
  svg.style.maxWidth = Math.max(300, VWg) + "px";
  function nx(nd) { return 50 + nd.h * GW; }
  var GL = { and: "AND", or: "OR", not: "NOT", xor: "XOR", nand: "NAND", nor: "NOR" };
  function drawNode(nd, g) {
    var val = evalBool(nd, env);
    [nd.a, nd.b].forEach(function (c) {
      if (!c) return;
      S("line", { x1: nx(c) + (c.k === "var" || c.k === "const" ? 22 : 30), y1: c.y, x2: nx(nd) - 30, y2: nd.y, stroke: evalBool(c, env) ? "#0066cc" : "#767676", "stroke-width": evalBool(c, env) ? 3.5 : 2, "stroke-dasharray": evalBool(c, env) ? "" : "5 4" }, g);
      drawNode(c, g);
    });
    if (nd.k === "var" || nd.k === "const") {
      S("circle", { cx: nx(nd), cy: nd.y, r: 21, fill: val ? "#e6f0fb" : "#f5f5f7", stroke: "#1d1d1f", "stroke-width": 1.5 }, g);
      S("text", { x: nx(nd), y: nd.y + 4, "text-anchor": "middle", style: "font-weight:700" }, g, (nd.k === "var" ? nd.name + "=" : "") + (val ? 1 : 0));
    } else {
      S("rect", { x: nx(nd) - 30, y: nd.y - 17, width: 60, height: 34, rx: 8, fill: val ? "#e6f0fb" : "#f5f5f7", stroke: "#1d1d1f", "stroke-width": 1.5 }, g);
      S("text", { x: nx(nd), y: nd.y + 4, "text-anchor": "middle", style: "font-weight:700" }, g, GL[nd.k] + " " + (val ? 1 : 0));
    }
  }
  function draw() {
    var idx = 0; vars.forEach(function (v, j) { if (env[v]) idx |= 1 << (n - 1 - j); bEls[v].textContent = v + " = " + (env[v] ? 1 : 0); bEls[v].setAttribute("aria-pressed", env[v] ? "true" : "false"); });
    var out = evalBool(ast, env);
    rRes(out ? "1" : "0", out ? 1 : 0);
    rows.forEach(function (tr, r) {
      var cur = r === idx; tr.className = cur ? "now" : ""; if (cur) tr.setAttribute("aria-current", "true"); else tr.removeAttribute("aria-current");
      var last = tr.lastChild; last.textContent = last.textContent.replace(/ ◄.*$/, ""); if (cur) last.textContent += " ◄ " + T.lg_now;
    });
    clear(svg); var g = S("g", null, svg); drawNode(ast, g);
    S("text", { x: VWg - 6, y: 16, "text-anchor": "end", style: "font-weight:700" }, svg, T.lg_output + " = " + (out ? 1 : 0));
  }
  draw();
};

/* ================= WIDGET: algorithm-stepper ================= */
W["algorithm-stepper"] = function (host, p) {
  var names = Object.keys(p.variables), states = [JSON.parse(JSON.stringify(p.variables))], changedAt = [[]];
  p.steps.forEach(function (stp) {
    var prev = states[states.length - 1], nxt = JSON.parse(JSON.stringify(prev)), ch = [];
    if (stp.set) Object.keys(stp.set).forEach(function (k) {
      var env = Object.create(null); names.forEach(function (nm) { env[nm] = prev[nm]; });
      var v = parseExpr(stp.set[k], names).fn(env); nxt[k] = v;
    });
    if (stp.state) Object.keys(stp.state).forEach(function (k) { nxt[k] = stp.state[k]; });
    names.forEach(function (k) { if (nxt[k] !== prev[k]) ch.push(k); });
    states.push(nxt); changedAt.push(ch);
  });
  var cur = 0, auto = null, lastTs = null;
  var body = el("div", "wbody"); host.appendChild(body);
  var btns = el("div", "btns"); body.appendChild(btns);
  function mk(txt, act, fn) { var b = el("button", "", esc(txt)); b.type = "button"; b.setAttribute("data-act", act); b.addEventListener("click", fn); btns.appendChild(b); return b; }
  var bR = mk(T.al_reset, "reset", function () { stopAuto(); cur = 0; draw(); });
  var bP = mk(T.al_prev, "prev", function () { stopAuto(); if (cur > 0) cur--; draw(); });
  var bN = mk(T.al_next, "next", function () { stopAuto(); if (cur < p.steps.length) cur++; draw(); });
  var bA = reduced() ? null : mk(T.al_auto, "auto", function () { if (auto) stopAuto(); else startAuto(); });
  function stopAuto() { if (auto) { cancelAnimationFrame(auto); auto = null; if (bA) { bA.textContent = T.al_auto; bA.setAttribute("aria-pressed", "false"); } } }
  function startAuto() {
    if (cur >= p.steps.length) cur = 0;
    bA.textContent = T.al_stop; bA.setAttribute("aria-pressed", "true"); lastTs = null; var acc = 0;
    function frame(ts) {
      if (lastTs !== null) acc += ts - lastTs; lastTs = ts;
      if (acc >= 1300) { acc = 0; if (cur < p.steps.length) { cur++; draw(); } if (cur >= p.steps.length) { stopAuto(); return; } }
      auto = requestAnimationFrame(frame);
    }
    draw(); auto = requestAnimationFrame(frame);
  }
  var cols = el("div", "ctls"); body.appendChild(cols);
  var left = el("div", ""), right = el("div", ""); cols.appendChild(left); cols.appendChild(right);
  var ol = null;
  if (p.code && p.code.length) {
    left.appendChild(el("h3", "", esc(T.al_code)));
    ol = el("ol", "code"); p.code.forEach(function (ln) { ol.appendChild(el("li", "", esc(ln))); }); left.appendChild(ol);
  }
  right.appendChild(el("h3", "", esc(T.al_vars)));
  var tbl = el("table", ""), th = el("thead", "", "<tr><th scope=\"col\">" + esc(T.al_var) + "</th><th scope=\"col\">" + esc(T.al_value) + "</th></tr>"); tbl.appendChild(th);
  var tb = el("tbody", ""), cells = {}; tbl.appendChild(tb);
  names.forEach(function (nm) {
    var tr = el("tr", ""), td = el("td", "", ""), tv = el("td", "", ""), o = document.createElement("output");
    td.textContent = nm; o.setAttribute("data-out", "var_" + nm); tv.appendChild(o); tr.appendChild(td); tr.appendChild(tv); tb.appendChild(tr); cells[nm] = { tr: tr, o: o };
  });
  right.appendChild(tbl);
  var info = el("p", "box", ""); info.setAttribute("aria-live", "polite"); body.appendChild(info);
  var reads = addReads(body), rStep = addRead(reads, "step", "");
  function fmtV(v) { return typeof v === "number" ? nf(v, 6) : String(v); }
  function draw() {
    var stp = cur > 0 ? p.steps[cur - 1] : null;
    names.forEach(function (nm) {
      var v = states[cur][nm]; cells[nm].o.textContent = fmtV(v); cells[nm].o.setAttribute("data-val", String(v));
      cells[nm].tr.className = changedAt[cur].indexOf(nm) >= 0 ? "changed" : "";
    });
    if (ol) Array.prototype.forEach.call(ol.children, function (li, k) { if (stp && stp.line === k + 1) li.setAttribute("aria-current", "step"); else li.removeAttribute("aria-current"); });
    info.innerHTML = rich(stp ? stp.explain : T.al_start);
    rStep(fill(T.al_step, { n: cur, total: p.steps.length }), cur);
    bP.disabled = cur === 0; bN.disabled = cur >= p.steps.length;
  }
  draw();
};

/* ================= WIDGET: critical-path ================= */
W["critical-path"] = function (host, p) {
  var tasks = p.tasks, dur = Object.create(null);
  tasks.forEach(function (t) { dur[t.id] = t.duration; });
  var body = el("div", "wbody"); host.appendChild(body);
  var reads = addReads(body), rTot = addRead(reads, "duration", T.cp_total), rPath = addRead(reads, "path", T.cp_path);
  var VW = 640, rowH = 28, LAB = 150, CW = VW - LAB - 20;
  var svg = S("svg", { viewBox: "0 0 " + VW + " " + (tasks.length * rowH + 40), role: "img", "aria-label": T.cp_label }, body);
  var wrap = el("div", "tablewrap"); body.appendChild(wrap);
  var tbl = el("table", ""); wrap.appendChild(tbl);
  tbl.appendChild(el("caption", "muted", esc(T.cp_table))).style.textAlign = "left";
  var hr = el("tr", "");
  ["cp_task", "cp_name", "cp_dur", "cp_es", "cp_ef", "cp_ls", "cp_lf", "cp_float", "cp_crit"].forEach(function (k) { var h = el("th", "", esc(T[k])); h.scope = "col"; hr.appendChild(h); });
  var thead = el("thead", ""); thead.appendChild(hr); tbl.appendChild(thead);
  var tb = el("tbody", ""); tbl.appendChild(tb);
  var rowEls = {};
  tasks.forEach(function (t) {
    var tr = el("tr", ""), cells = [];
    for (var i = 0; i < 9; i++) cells.push(el("td", ""));
    cells[0].textContent = t.id; cells[1].textContent = t.name;
    var inp = document.createElement("input"); inp.type = "number"; inp.min = 0; inp.max = 999; inp.step = 1; inp.value = t.duration; inp.setAttribute("data-ctl", "dur_" + t.id);
    inp.setAttribute("aria-label", T.cp_dur + " " + t.id);
    inp.addEventListener("input", function () { var v = parseFloat(inp.value); dur[t.id] = isFinite(v) && v >= 0 ? v : 0; draw(); });
    cells[2].appendChild(inp);
    cells.forEach(function (c) { tr.appendChild(c); }); tb.appendChild(tr); rowEls[t.id] = cells;
  });
  var order = [], mark = Object.create(null), byId = Object.create(null);
  tasks.forEach(function (t) { byId[t.id] = t; });
  function visit(t) { if (mark[t.id]) return; mark[t.id] = 1; t.deps.forEach(function (d) { visit(byId[d]); }); order.push(t); }
  tasks.forEach(visit);
  function draw() {
    var ES = Object.create(null), EF = Object.create(null), LS = Object.create(null), LF = Object.create(null), succ = Object.create(null);
    order.forEach(function (t) {
      ES[t.id] = Math.max.apply(null, [0].concat(t.deps.map(function (d) { return EF[d]; })));
      EF[t.id] = ES[t.id] + dur[t.id];
      t.deps.forEach(function (d) { (succ[d] = succ[d] || []).push(t.id); });
    });
    var end = Math.max.apply(null, order.map(function (t) { return EF[t.id]; }));
    for (var i = order.length - 1; i >= 0; i--) {
      var t = order[i];
      LF[t.id] = succ[t.id] ? Math.min.apply(null, succ[t.id].map(function (s) { return LS[s]; })) : end;
      LS[t.id] = LF[t.id] - dur[t.id];
    }
    var crit = Object.create(null);
    tasks.forEach(function (t) { crit[t.id] = Math.abs(LS[t.id] - ES[t.id]) < 1e-9; });
    tasks.forEach(function (t) {
      var c = rowEls[t.id], fl = LS[t.id] - ES[t.id];
      c[3].textContent = nf(ES[t.id], 2); c[4].textContent = nf(EF[t.id], 2); c[5].textContent = nf(LS[t.id], 2); c[6].textContent = nf(LF[t.id], 2);
      c[7].textContent = nf(fl, 2); c[8].textContent = crit[t.id] ? T.cp_yes : T.cp_no; c[8].setAttribute("data-crit", crit[t.id] ? "1" : "0");
      c[0].style.fontWeight = crit[t.id] ? "700" : "400";
    });
    /* critical paths: chains of critical tasks linked by tight dependencies */
    var paths = [];
    function extend(cur, acc) {
      var nexts = (succ[cur] || []).filter(function (s) { return crit[s] && Math.abs(EF[cur] - ES[s]) < 1e-9; });
      if (!nexts.length) { paths.push(acc); return; }
      nexts.forEach(function (s) { if (paths.length < 6) extend(s, acc.concat([s])); });
    }
    order.filter(function (t) { return crit[t.id] && !t.deps.some(function (d) { return crit[d] && Math.abs(EF[d] - ES[t.id]) < 1e-9; }); })
      .forEach(function (t) { if (Math.abs(ES[t.id]) < 1e-9) extend(t.id, [t.id]); });
    var ptxt = paths.length ? paths[0].join(" → ") + (paths.length > 1 ? " " + fill(T.cp_alt, { n: paths.length - 1 }) : "") : "-";
    rTot(nf(end, 2) + " " + p.unit, end); rPath(ptxt, paths.length ? paths[0].join(">") : "");
    /* Gantt */
    clear(svg);
    var sc = CW / Math.max(end, 1);
    ticksOf(0, Math.max(end, 1), 8).forEach(function (v) {
      S("line", { x1: LAB + v * sc, x2: LAB + v * sc, y1: 6, y2: tasks.length * rowH + 14, stroke: "#e5e5ea" }, svg);
      S("text", { x: LAB + v * sc, y: tasks.length * rowH + 30, "text-anchor": "middle" }, svg, nf(v, 3));
    });
    tasks.forEach(function (t, k) {
      var y = 10 + k * rowH, color = crit[t.id] ? TAB[3] : TAB[0];
      S("text", { x: LAB - 8, y: y + 16, "text-anchor": "end", style: crit[t.id] ? "font-weight:700" : "" }, svg, t.id + " " + t.name + (crit[t.id] ? " (" + T.cp_crit_short + ")" : ""));
      var fl = LS[t.id] - ES[t.id];
      if (fl > 1e-9) S("rect", { x: LAB + EF[t.id] * sc, y: y + 5, width: fl * sc, height: 14, fill: "none", stroke: "#767676", "stroke-dasharray": "4 3" }, svg);
      S("rect", { x: LAB + ES[t.id] * sc, y: y + 3, width: Math.max(1, dur[t.id] * sc), height: 18, fill: color, rx: 3 }, svg);
    });
  }
  draw();
};

/* ================= WIDGET: sign-chart =================
   Zeros, forbidden values and signs are found numerically on the window only: dense sampling, then
   bisection for a sign change (a zero if |f| is small there, else a forbidden value), and a local
   minimum of |f| that reaches 0 for a zero where the sign does not change (double root). */
W["sign-chart"] = function (host, p) {
  var names = ["x"].concat(p.sliders.map(function (s) { return s.name; }));
  var f = parseExpr(p.expr, names).fn, env = Object.create(null), rel = p.relation;
  var X0 = p.view.xmin, X1 = p.view.xmax;
  var body = el("div", "wbody"); host.appendChild(body);
  var ctl = el("div", "ctls"); body.appendChild(ctl);
  var sls = {};
  p.sliders.forEach(function (s) {
    env[s.name] = s.value;
    sls[s.name] = addSlider(ctl, { key: s.name, label: (s.label || s.name), min: s.min, max: s.max, step: s.step, value: s.value }, function (v) { env[s.name] = v; draw(); });
  });
  var sel = null, RELS = [">", ">=", "<", "<="], SHOW = { ">": ">", ">=": "≥", "<": "<", "<=": "≤" };
  var exprCode = el("p", "", "");
  body.appendChild(exprCode);
  if (p.relation_choice) {
    var row = el("div", "ctl"), lab = el("label", "", esc(T.sc_rel)), id = "c" + (++uid); lab.htmlFor = id;
    sel = document.createElement("select"); sel.id = id; sel.setAttribute("data-ctl", "relation");
    RELS.forEach(function (r) { var o = document.createElement("option"); o.value = r; o.textContent = p.expr + " " + SHOW[r] + " 0"; if (r === rel) o.selected = true; sel.appendChild(o); });
    sel.addEventListener("change", function () { rel = sel.value; draw(); });
    row.appendChild(lab); row.appendChild(sel); ctl.insertBefore(row, ctl.firstChild);
  }
  var VW = 640, VH = 120, ML = 20, MR = 20, pw = VW - ML - MR, Y = 62;
  var svg = S("svg", { viewBox: "0 0 " + VW + " " + VH, role: "img", "aria-label": T.sc_label }, body);
  var g = S("g", null, svg);
  var tableWrap = el("div", "tablewrap"); body.appendChild(tableWrap);
  var reads = addReads(body);
  var rZ = addRead(reads, "zeros", T.sc_zeros), rP = addRead(reads, "poles", T.sc_poles), rS = addRead(reads, "solution", T.sc_solution);
  body.appendChild(el("p", "muted", esc(fill(T.sc_window, { a: nf(X0, 4), b: nf(X1, 4) }))));
  function sx(x) { return ML + (x - X0) / (X1 - X0) * pw; }
  function tidy(x) { var r = Math.round(x); if (Math.abs(x - r) < 1e-7) return r; var r2 = Math.round(x * 1e6) / 1e6; return Math.abs(x - r2) < 1e-9 ? r2 : x; }
  function analyse(e) {
    function F(x) { e.x = x; return f(e); }
    var N = 2000, h = (X1 - X0) / N, xs = [], ys = [], big = 0;
    for (var k = 0; k <= N; k++) { var x = X0 + h * k, y = F(x); xs.push(x); ys.push(y); if (isFinite(y)) big = Math.max(big, Math.abs(y)); }
    var tol = 1e-7 * (1 + big), pts = [];
    function add(x, kind) { x = tidy(x); for (var i = 0; i < pts.length; i++) if (Math.abs(pts[i].x - x) < h * 1.5) return; pts.push({ x: x, kind: kind }); }
    for (var k = 1; k <= N; k++) {
      var a = ys[k - 1], b = ys[k];
      if (!isFinite(a) || !isFinite(b)) {
        if (isFinite(a) !== isFinite(b) || (!isFinite(a) && !isFinite(b))) { if (!isFinite(b) && isFinite(a)) add(xs[k], "pole"); }
        continue;
      }
      if (a === 0) { add(xs[k - 1], "zero"); continue; }
      if (a * b < 0) {
        var lo = xs[k - 1], hi = xs[k], fl = a;
        for (var it = 0; it < 60; it++) { var mid = (lo + hi) / 2, fm = F(mid); if (!isFinite(fm)) break; if (fl * fm <= 0) hi = mid; else { lo = mid; fl = fm; } }
        var xm = (lo + hi) / 2, fx = F(xm);
        add(xm, isFinite(fx) && Math.abs(fx) <= Math.max(tol, 1e-6) ? "zero" : "pole");
      }
    }
    if (ys[N] === 0) add(xs[N], "zero");
    for (var k = 1; k < N; k++) {
      var m = Math.abs(ys[k]);
      if (!isFinite(m) || !(m <= Math.abs(ys[k - 1]) && m <= Math.abs(ys[k + 1]))) continue;
      if (ys[k - 1] * ys[k + 1] < 0) continue;
      var lo = xs[k - 1], hi = xs[k + 1];
      for (var it = 0; it < 80; it++) {
        var m1 = lo + (hi - lo) / 3, m2 = hi - (hi - lo) / 3;
        if (Math.abs(F(m1)) < Math.abs(F(m2))) hi = m2; else lo = m1;
      }
      var xr = (lo + hi) / 2;
      if (Math.abs(F(xr)) <= tol) add(xr, "zero");
    }
    pts.sort(function (u, v) { return u.x - v.x; });
    var cuts = [X0].concat(pts.map(function (q) { return q.x; })).concat([X1]), segs = [];
    for (var i = 0; i + 1 < cuts.length; i++) {
      if (cuts[i + 1] - cuts[i] < 1e-12) continue;
      var y = F((cuts[i] + cuts[i + 1]) / 2);
      segs.push({ a: cuts[i], b: cuts[i + 1], sign: !isFinite(y) ? 0 : y > 0 ? 1 : y < 0 ? -1 : 0 });
    }
    return { pts: pts, segs: segs };
  }
  function holds(sign) { return rel === ">" || rel === ">=" ? sign > 0 : sign < 0; }
  function solution(A) {
    var withEq = rel === ">=" || rel === "<=", iv = [];
    A.segs.forEach(function (sg) {
      if (!holds(sg.sign)) return;
      var last = iv[iv.length - 1];
      if (last && Math.abs(last.b - sg.a) < 1e-12 && last.bIn) { last.b = sg.b; last.bIn = false; }
      else iv.push({ a: sg.a, b: sg.b, aIn: false, bIn: false });
    });
    function ptAt(x) { for (var i = 0; i < A.pts.length; i++) if (Math.abs(A.pts[i].x - x) < 1e-12) return A.pts[i]; return null; }
    iv.forEach(function (v) {
      var pa = ptAt(v.a), pb = ptAt(v.b);
      v.aIn = v.a === X0 ? true : !!(withEq && pa && pa.kind === "zero");
      v.bIn = v.b === X1 ? true : !!(withEq && pb && pb.kind === "zero");
    });
    if (withEq) A.pts.forEach(function (q) {
      if (q.kind !== "zero") return;
      var inside = iv.some(function (v) { return q.x >= v.a - 1e-12 && q.x <= v.b + 1e-12; });
      if (!inside) iv.push({ a: q.x, b: q.x, aIn: true, bIn: true });
    });
    iv.sort(function (u, v) { return u.a - v.a; });
    for (var i = 1; i < iv.length; i++) if (Math.abs(iv[i].a - iv[i - 1].b) < 1e-12 && (iv[i].aIn || iv[i - 1].bIn)) {
      iv[i - 1].b = iv[i].b; iv[i - 1].bIn = iv[i].bIn; iv.splice(i, 1); i--;
    }
    return iv;
  }
  function ivText(iv) {
    if (!iv.length) return T.sc_empty;
    if (iv.length === 1 && iv[0].a === X0 && iv[0].b === X1) return T.sc_all + " " + ivText1(iv[0]);
    return iv.map(ivText1).join(" ∪ ");
  }
  function ivText1(v) {
    if (v.a === v.b) return "{" + nf(v.a, 3) + "}";
    var fr = LANG === "fr", sep = fr ? " ; " : ", ";
    var open = v.aIn ? "[" : (fr ? "]" : "("), close = v.bIn ? "]" : (fr ? "[" : ")");
    return open + nf(v.a, 3) + sep + nf(v.b, 3) + close;
  }
  function envCopy() { var e = Object.create(null); p.sliders.forEach(function (s) { e[s.name] = env[s.name]; }); return e; }
  var runs = addRuns(body, {
    snap: function () {
      var e = envCopy(), A = analyse(e), z = A.pts.filter(function (q) { return q.kind === "zero"; });
      var params = p.sliders.map(function (s) { return [s.label || s.name, nf(e[s.name], decimals(s.step))]; });
      return { params: params, outs: [["zeros", T.sc_zeros, z.length, z.length ? z.map(function (q) { return nf(q.x, 3); }).join(" ; ") : T.sc_none],
                                      ["solution", T.sc_solution, NaN, ivText(solution(A))]], data: { env: e } };
    },
    redraw: function () { draw(); },
    reset: function () { p.sliders.forEach(function (s) { env[s.name] = s.value; sls[s.name].set(s.value); }); if (sel) { rel = p.relation; sel.value = rel; } draw(); }
  });
  function draw() {
    var A = analyse(env), iv = solution(A);
    exprCode.innerHTML = "<code>" + esc(p.expr + " " + SHOW[rel] + " 0") + "</code>";
    clear(g);
    iv.forEach(function (v) {
      if (v.a === v.b) return;
      S("rect", { x: sx(v.a), y: Y - 9, width: Math.max(1, sx(v.b) - sx(v.a)), height: 18, fill: TAB[2], opacity: 0.28, "data-sol": "1" }, g);
    });
    S("line", { x1: ML, x2: ML + pw, y1: Y, y2: Y, stroke: "#1d1d1f", "stroke-width": 1.6 }, g);
    var ticks = ticksOf(X0, X1, 10);
    ticks.forEach(function (t) {
      S("line", { x1: sx(t), x2: sx(t), y1: Y - 4, y2: Y + 4, stroke: "#1d1d1f" }, g);
      S("text", { x: sx(t), y: Y + 22, "text-anchor": "middle" }, g, nf(t, 4));
    });
    A.segs.forEach(function (sg) {
      var w = sx(sg.b) - sx(sg.a); if (w < 14) return;
      S("text", { x: (sx(sg.a) + sx(sg.b)) / 2, y: Y - 16, "text-anchor": "middle", style: "font-size:20px;font-weight:700;fill:" + (sg.sign > 0 ? TAB[0] : sg.sign < 0 ? TAB[3] : "#6e6e73") }, g, sg.sign > 0 ? "+" : sg.sign < 0 ? "−" : "0");
    });
    var withEq = rel === ">=" || rel === "<=";
    A.pts.forEach(function (q) {
      if (q.kind === "pole") {
        S("line", { x1: sx(q.x) - 2, x2: sx(q.x) - 2, y1: Y - 14, y2: Y + 14, stroke: "#1d1d1f", "stroke-width": 1.5 }, g);
        S("line", { x1: sx(q.x) + 2, x2: sx(q.x) + 2, y1: Y - 14, y2: Y + 14, stroke: "#1d1d1f", "stroke-width": 1.5 }, g);
      } else {
        S("circle", { cx: sx(q.x), cy: Y, r: 6, fill: withEq ? "#1d1d1f" : "#fff", stroke: "#1d1d1f", "stroke-width": 2 }, g);
      }
      if (ticks.indexOf(q.x) < 0) S("text", { x: sx(q.x), y: Y + 40, "text-anchor": "middle", style: "font-weight:600" }, g, nf(q.x, 3));
    });
    // sign table: x row with the window ends and the special points, sign row with signs, 0 and ||
    var t = "<table><caption>" + esc(T.sc_table) + '</caption><thead><tr><th scope="row">x</th><td>' + esc(nf(X0, 4)) + "</td>";
    A.pts.forEach(function (q) { t += "<td></td><td>" + esc(nf(q.x, 3)) + "</td>"; });
    t += "<td></td><td>" + esc(nf(X1, 4)) + '</td></tr></thead><tbody><tr><th scope="row">' + esc(T.sc_sign) + "</th><td></td>";
    A.segs.forEach(function (sg, i) {
      t += '<td data-sign="' + sg.sign + '">' + (sg.sign > 0 ? "+" : sg.sign < 0 ? "−" : "0") + "</td>";
      if (i < A.pts.length) t += "<td>" + (A.pts[i].kind === "pole" ? "‖ " + esc(T.sc_pole_mark) : esc(T.sc_zero_mark)) + "</td>";
    });
    wrapTable(t + "<td></td></tr></tbody></table>");
    var z = A.pts.filter(function (q) { return q.kind === "zero"; }), po = A.pts.filter(function (q) { return q.kind === "pole"; });
    rZ(z.length ? z.map(function (q) { return nf(q.x, 3); }).join(" ; ") : T.sc_none, z.length);
    rP(po.length ? po.map(function (q) { return nf(q.x, 3); }).join(" ; ") : T.sc_none, po.length);
    rS(ivText(iv), iv.length);
    runs.update();
  }
  function wrapTable(html) { tableWrap.innerHTML = html; }
  draw();
};

/* ================= WIDGET: domain-partition ================= */
W["domain-partition"] = function (host, p) {
  var zones = [], assign = Object.create(null), nextZ = 1, focusKey = null, items = p.items;
  var itemBy = Object.create(null);
  items.forEach(function (it) { itemBy[it.id] = it; assign[it.id] = ""; });
  var body = el("div", "wbody"); host.appendChild(body);
  body.appendChild(el("p", "muted", esc(T.dp_hint)));
  var ctl = el("div", "ctls"); body.appendChild(ctl);
  var row = el("div", "ctl"), nid = "c" + (++uid), nl = el("label", "", esc(T.dp_name)); nl.htmlFor = nid;
  var inp = document.createElement("input"); inp.type = "text"; inp.id = nid; inp.maxLength = 40; inp.setAttribute("data-ctl", "zone_name");
  inp.style.cssText = "font:inherit;padding:7px 9px;border:1px solid #767676;border-radius:8px";
  row.appendChild(nl); row.appendChild(inp); ctl.appendChild(row);
  var btns = el("div", "btns"); body.appendChild(btns);
  var add = el("button", "primary", esc(T.dp_add)); add.type = "button"; add.setAttribute("data-act", "add-zone"); btns.appendChild(add);
  function addZone(name) {
    name = String(name).replace(/\s+/g, " ").trim();
    if (!name) { inp.focus(); return; }
    zones.push({ id: "z" + (nextZ++), name: name }); inp.value = ""; render();
  }
  add.addEventListener("click", function () { addZone(inp.value); });
  inp.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); addZone(inp.value); } });
  if (p.suggested_names && p.suggested_names.length) {
    btns.appendChild(el("span", "muted", esc(T.dp_suggest)));
    p.suggested_names.forEach(function (n) { var b = el("button", "", esc(n)); b.type = "button"; b.addEventListener("click", function () { addZone(n); }); btns.appendChild(b); });
  }
  var board = el("div", "", ""); body.appendChild(board);
  var cmpBtn = el("button", "primary", esc(T.dp_compare)); cmpBtn.type = "button"; cmpBtn.setAttribute("data-act", "compare-zones");
  var cbar = el("div", "actions"); cbar.appendChild(cmpBtn); body.appendChild(cbar);
  var msg = el("p", "msg", ""); msg.setAttribute("role", "status"); body.appendChild(msg);
  var result = el("div", "box"); result.hidden = true; result.setAttribute("aria-live", "polite"); body.appendChild(result);
  var reads = addReads(body), rPlaced = addRead(reads, "placed", T.dp_pool), rZones = addRead(reads, "zones", T.dp_zones), rAgree = addRead(reads, "agree", T.dp_agree.split(":")[0]);
  function zoneName(id) { for (var i = 0; i < zones.length; i++) if (zones[i].id === id) return zones[i].name; return ""; }
  function place(itemId, zid) { assign[itemId] = zid; render(); }
  function itemRow(it) {
    var li = el("li", ""); li.draggable = true; li.setAttribute("data-item", it.id);
    li.style.cssText = "display:flex;gap:10px;align-items:center;justify-content:space-between;flex-wrap:wrap;background:#fff;border:1px solid #c7c7cc;border-radius:8px;padding:6px 10px;margin:6px 0;list-style:none";
    var lab = el("span", "", esc(it.label) + (it.detail ? ' <span class="muted">(' + esc(it.detail) + ")</span>" : ""));
    li.appendChild(lab);
    var sid = "c" + (++uid), sel = document.createElement("select"); sel.id = sid; sel.setAttribute("data-ctl", "place_" + it.id); sel.setAttribute("data-focus", it.id);
    sel.setAttribute("aria-label", fill(T.dp_place, { item: it.label }));
    var o0 = document.createElement("option"); o0.value = ""; o0.textContent = T.dp_none; sel.appendChild(o0);
    zones.forEach(function (z) { var o = document.createElement("option"); o.value = z.id; o.textContent = z.name; sel.appendChild(o); });
    sel.value = assign[it.id];
    sel.addEventListener("change", function () { focusKey = it.id; place(it.id, sel.value); });
    li.appendChild(sel);
    li.addEventListener("dragstart", function (e) { if (isLocked(host)) { e.preventDefault(); return; } e.dataTransfer.setData("text/plain", it.id); });
    return li;
  }
  function dropTarget(node, zid) {
    node.addEventListener("dragover", function (e) { if (!isLocked(host)) e.preventDefault(); });
    node.addEventListener("drop", function (e) {
      e.preventDefault(); if (isLocked(host)) return;
      var id = e.dataTransfer.getData("text/plain"); if (has(itemBy, id)) { focusKey = id; place(id, zid); }
    });
  }
  function section(title, zid, delZone) {
    var box = el("div", "box"); box.setAttribute("role", "group"); box.setAttribute("aria-label", title); box.setAttribute("data-zone", zid || "pool");
    var h = el("div", "row", ""); h.style.cssText = "display:flex;justify-content:space-between;align-items:center;gap:8px";
    h.appendChild(el("strong", "", esc(title)));
    if (delZone) {
      var d = el("button", "", "×"); d.type = "button"; d.setAttribute("aria-label", fill(T.dp_del, { name: title })); d.setAttribute("data-act", "del-zone");
      d.addEventListener("click", function () { items.forEach(function (it) { if (assign[it.id] === zid) assign[it.id] = ""; }); zones = zones.filter(function (z) { return z.id !== zid; }); render(); });
      h.appendChild(d);
    }
    box.appendChild(h);
    var ul = el("ul", ""); ul.style.cssText = "margin:0;padding:0";
    var mine = items.filter(function (it) { return assign[it.id] === (zid || ""); });
    mine.forEach(function (it) { ul.appendChild(itemRow(it)); });
    if (!mine.length) { var e = el("li", "muted", esc(T.dp_empty)); e.style.listStyle = "none"; ul.appendChild(e); }
    box.appendChild(ul); dropTarget(box, zid || "");
    return box;
  }
  function render() {
    clear(board);
    board.appendChild(section(T.dp_pool, "", false));
    zones.forEach(function (z) { board.appendChild(section(z.name, z.id, true)); });
    var placed = items.filter(function (it) { return assign[it.id]; }).length;
    rPlaced(placed + " / " + items.length, placed); rZones(String(zones.length), zones.length);
    result.hidden = true; msg.textContent = "";
    if (focusKey) { var f = board.querySelector('[data-focus="' + focusKey + '"]'); if (f) f.focus(); focusKey = null; }
  }
  function names(ids) { return ids.map(function (i) { return itemBy[i].label; }).join(", "); }
  cmpBtn.addEventListener("click", function () {
    var left = items.filter(function (it) { return !assign[it.id]; }).length;
    if (!zones.length) { msg.textContent = T.dp_need_zone; msg.className = "msg bad"; return; }
    if (left) { msg.textContent = fill(T.dp_need_all, { n: left }); msg.className = "msg bad"; return; }
    msg.textContent = "";
    var ref = p.reference, refOf = Object.create(null);
    ref.zones.forEach(function (z, k) { z.items.forEach(function (i) { refOf[i] = k; }); });
    var agree = 0, total = 0;
    for (var a = 0; a < items.length; a++) for (var b = a + 1; b < items.length; b++) {
      total++;
      if ((refOf[items[a].id] === refOf[items[b].id]) === (assign[items[a].id] === assign[items[b].id])) agree++;
    }
    var h = "<h3>" + esc(T.dp_ref) + "</h3><ul>";
    ref.zones.forEach(function (z) {
      h += "<li><strong>" + esc(z.name) + "</strong> : " + esc(names(z.items)) + (z.why ? ". " + esc(z.why) : "");
      var learnerZ = []; z.items.forEach(function (i) { if (learnerZ.indexOf(assign[i]) < 0) learnerZ.push(assign[i]); });
      if (z.items.length > 1) {
        h += "<br>" + esc(learnerZ.length === 1 ? T.dp_you_together : fill(T.dp_you_apart, { where: learnerZ.map(function (id) { return fill(T.dp_in, { name: zoneName(id) }); }).join(" / ") }));
      }
      h += "</li>";
    });
    h += "</ul>";
    var any = false;
    zones.forEach(function (z) {
      var mine = items.filter(function (it) { return assign[it.id] === z.id; }).map(function (it) { return it.id; });
      if (!mine.length) return;
      var groups = Object.create(null), order = [];
      mine.forEach(function (i) { var k = refOf[i]; if (!groups[k]) { groups[k] = []; order.push(k); } groups[k].push(i); });
      if (order.length > 1) {
        any = true;
        h += "<p>" + esc(fill(T.dp_mixed, { name: z.name, groups: order.map(function (k) { return "[" + names(groups[k]) + "]"; }).join(" / ") })) + "</p>";
      } else {
        h += "<p>" + esc(fill(T.dp_ok, { name: z.name })) + "</p>";
      }
    });
    var notes = ref.notes || {}, nk = Object.keys(notes);
    if (nk.length) { h += "<h3>" + esc(T.dp_why) + "</h3><ul>"; nk.forEach(function (k) { if (has(itemBy, k)) h += "<li><strong>" + esc(itemBy[k].label) + "</strong> : " + esc(notes[k]) + "</li>"; }); h += "</ul>"; }
    if (ref.alternatives) h += "<h3>" + esc(T.dp_alt) + "</h3><p>" + esc(T.dp_notone) + "</p><p>" + esc(ref.alternatives) + "</p>";
    h += "<p><strong>" + esc(fill(T.dp_agree, { a: agree, t: total })) + "</strong></p>";
    result.innerHTML = h; result.hidden = false;
    rAgree(agree + " / " + total, agree); host.setAttribute("data-compared", "1");
    result.setAttribute("data-agree", agree); result.setAttribute("data-pairs", total);
  });
  render();
};

/* ================= page assembly ================= */
function buildSim(sim, idx, root) {
  var id = "s" + idx;
  var card = el("section", "card"); card.setAttribute("aria-labelledby", id + "-h"); card.setAttribute("data-sim", sim.id); card.setAttribute("data-widget", sim.widget);
  card.appendChild(el("div", "tag", esc(fill(T.sim_n, { n: idx + 1, total: sims.length }))));
  var h = el("h2", "", rich(sim.notion)); h.id = id + "-h"; card.appendChild(h);

  var s1 = el("div", "step");
  s1.appendChild(el("h3", "", esc(T.step1)));
  s1.appendChild(el("p", "", rich(sim.mission.predict)));
  var la = el("label", "", esc(T.predict_label)); la.htmlFor = id + "-pred"; s1.appendChild(la);
  var ta = document.createElement("textarea"); ta.id = id + "-pred"; ta.className = "pred"; ta.rows = 3; s1.appendChild(ta);
  var acts = el("div", "actions"); s1.appendChild(acts);
  var bp = el("button", "primary btn-predict", esc(T.predict_btn)); bp.type = "button"; acts.appendChild(bp);
  var pm = el("p", "msg", ""); pm.setAttribute("role", "status"); s1.appendChild(pm);
  card.appendChild(s1);

  var s2 = el("div", "step");
  s2.appendChild(el("h3", "", esc(T.step2)));
  s2.appendChild(el("p", "", rich(sim.mission.manipulate)));
  var fs = el("fieldset", "widget locked"); fs.disabled = true;
  var lg = el("legend", "", esc(fill(T.legend, { notion: sim.notion.replace(/\$/g, "") }))); fs.appendChild(lg);
  var note = el("p", "lock-note", esc(T.locked_note)); fs.appendChild(note);
  var host = el("div", "whost"); fs.appendChild(host);
  s2.appendChild(fs); card.appendChild(s2);
  W[sim.widget](host, sim.params);

  var s3 = el("div", "step");
  s3.appendChild(el("h3", "", esc(T.step3)));
  s3.appendChild(el("p", "", rich(sim.mission.explain)));
  var lb = el("label", "", esc(T.explain_label)); lb.htmlFor = id + "-expl"; s3.appendChild(lb);
  var tb = document.createElement("textarea"); tb.id = id + "-expl"; tb.className = "expl"; tb.rows = 4; s3.appendChild(tb);
  var acts3 = el("div", "actions"); s3.appendChild(acts3);
  var bc = el("button", "primary btn-compare", esc(T.compare_btn)); bc.type = "button"; acts3.appendChild(bc);
  var cm = el("p", "msg", ""); cm.setAttribute("role", "status"); s3.appendChild(cm);
  var cmp = el("div", "box expected"); cmp.hidden = true; cmp.setAttribute("aria-live", "polite"); s3.appendChild(cmp);
  card.appendChild(s3);
  root.appendChild(card);

  function enough(v) { return v.replace(/\s+/g, "").length >= 3; }
  var unlocked = false;
  bp.addEventListener("click", function () {
    if (!enough(ta.value)) { pm.textContent = T.predict_need; pm.className = "msg bad"; ta.focus(); return; }
    unlocked = true; ta.readOnly = true; bp.disabled = true;
    pm.textContent = T.predict_saved; pm.className = "msg ok";
    fs.disabled = false; fs.className = "widget"; note.textContent = T.unlocked_note;
    host.dispatchEvent(new Event("unlock"));
    card.setAttribute("data-unlocked", "1");
  });
  bc.addEventListener("click", function () {
    if (!enough(tb.value)) { cm.textContent = T.compare_need; cm.className = "msg bad"; tb.focus(); return; }
    cm.textContent = ""; cmp.hidden = false;
    var html = '<h3>' + esc(T.your_prediction) + '</h3><p>' + esc(ta.value) + '</p><h3>' + esc(T.your_explanation) + '</h3><p>' + esc(tb.value) + '</p><h3>' + esc(T.expected_title) + '</h3>';
    html += sim.mission.expected ? "<p>" + rich(sim.mission.expected) + "</p>" : '<p class="muted">' + esc(T.no_expected) + "</p>";
    cmp.innerHTML = html;
  });
}
function buildAll() {
  var root = document.getElementById("sims");
  clear(root); usedFallback = false;
  document.getElementById("intro").textContent = T.intro;
  sims.forEach(function (s, i) { buildSim(s, i, root); });
}
function init() { buildAll(); window.__sim = { parseExpr: parseExpr, parseBool: parseBool, ready: true }; }
window.addEventListener("load", function () { if (usedFallback && window.katex) { buildAll(); } });
if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
</script>
</body>
</html>
"""

# ------------------------------------------------------------ safe expressions

class ExprError(ValueError):
    pass


_FUNCS = ("sin", "cos", "tan", "exp", "log", "sqrt", "abs")
_CONSTS = ("pi", "e")
_RESERVED = set(_FUNCS) | set(_CONSTS) | {"x"}
_TOK = re.compile(
    r"\s*(?:(\d+(?:\.\d*)?(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?)|([A-Za-z_][A-Za-z_0-9]*)|([-+*/^()]))",
    re.ASCII,
)


def _tokenize(src):
    src = src.replace("\u2212", "-").replace("\u2013", "-").replace("\u00d7", "*").replace("\u00b7", "*")
    if len(src) > 200:
        raise ExprError("expression too long")
    toks, pos = [], 0
    while src[pos:].strip():
        m = _TOK.match(src, pos)
        if not m:
            raise ExprError("unexpected character at %d" % pos)
        if m.group(1) is not None:
            toks.append(("num", m.group(1)))
        elif m.group(2) is not None:
            toks.append(("id", m.group(2)))
        else:
            toks.append(("op", m.group(3)))
        pos = m.end()
    return toks


def check_expr(src, names):
    """Validate an arithmetic expression with the same grammar as the page parser.

    Raises ExprError when the expression is not accepted. `names` lists the
    allowed variable names (for example ["x", "a", "b"]).
    """
    if not isinstance(src, str) or not src.strip():
        raise ExprError("empty expression")
    toks = _tokenize(src)
    known = set(names)
    st = {"i": 0, "depth": 0, "prev": ""}

    def is_op(v):
        return st["i"] < len(toks) and toks[st["i"]] == ("op", v)

    def expect(v):
        if not is_op(v):
            raise ExprError("expected " + v)
        st["i"] += 1

    def expr():
        term()
        while is_op("+") or is_op("-"):
            st["i"] += 1
            term()

    def term():
        unary()
        while True:
            if is_op("*") or is_op("/"):
                st["i"] += 1
                unary()
            elif st["prev"] in ("num", "paren", "var") and st["i"] < len(toks) and (toks[st["i"]][0] == "id" or is_op("(")):
                power()
            else:
                break

    def unary():
        if is_op("-") or is_op("+"):
            st["i"] += 1
            unary()
        else:
            power()

    def power():
        primary()
        if is_op("^"):
            st["i"] += 1
            unary()

    def primary():
        st["depth"] += 1
        if st["depth"] > 60:
            raise ExprError("too deeply nested")
        if st["i"] >= len(toks):
            raise ExprError("unexpected end")
        kind, val = toks[st["i"]]
        st["i"] += 1
        if kind == "num":
            st["prev"] = "num"
        elif kind == "id":
            if val in _FUNCS and is_op("("):
                st["i"] += 1
                expr()
                expect(")")
                st["prev"] = "paren"
            elif val in known:
                st["prev"] = "var"
            elif val in _CONSTS:
                st["prev"] = "var"
            else:
                raise ExprError("unknown name: " + val)
        elif val == "(":
            expr()
            expect(")")
            st["prev"] = "paren"
        else:
            raise ExprError("unexpected symbol " + val)
        st["depth"] -= 1

    expr()
    if st["i"] < len(toks):
        raise ExprError("unexpected trailing input")


_BKEYS = {"and": "and", "or": "or", "not": "not", "xor": "xor", "nand": "nand", "nor": "nor",
          "et": "and", "ou": "or", "non": "not", "true": "1", "false": "0"}
_BTOK = re.compile(r"\s*(?:([A-Za-z][A-Za-z0-9]*)|(&&|\|\||[!~&|^()]|[01]))", re.ASCII)


def check_bool(src):
    """Validate a boolean expression; return its variable names in order of appearance."""
    if not isinstance(src, str) or not src.strip():
        raise ExprError("empty expression")
    if len(src) > 200:
        raise ExprError("expression too long")
    toks, pos = [], 0
    while src[pos:].strip():
        m = _BTOK.match(src, pos)
        if not m:
            raise ExprError("unexpected character at %d" % pos)
        pos = m.end()
        if m.group(1) is not None:
            low = m.group(1).lower()
            if low in _BKEYS:
                k = _BKEYS[low]
                toks.append(("const", k) if k in ("0", "1") else ("op", k))
            elif re.fullmatch(r"[A-Za-z][0-9]?", m.group(1)):
                toks.append(("var", m.group(1)))
            else:
                raise ExprError("unknown name: " + m.group(1))
        else:
            s = m.group(2)
            if s in ("0", "1"):
                toks.append(("const", s))
            else:
                toks.append(("op", {"&&": "and", "&": "and", "||": "or", "|": "or", "!": "not", "~": "not", "^": "xor"}.get(s, s)))
    st = {"i": 0, "depth": 0}
    names = []

    def is_op(*vals):
        return st["i"] < len(toks) and toks[st["i"]][0] == "op" and toks[st["i"]][1] in vals

    def or_e():
        xor_e()
        while is_op("or", "nor"):
            st["i"] += 1
            xor_e()

    def xor_e():
        and_e()
        while is_op("xor"):
            st["i"] += 1
            and_e()

    def and_e():
        not_e()
        while is_op("and", "nand"):
            st["i"] += 1
            not_e()

    def not_e():
        if is_op("not"):
            st["i"] += 1
            st["depth"] += 1
            if st["depth"] > 40:
                raise ExprError("too deep")
            not_e()
            st["depth"] -= 1
        else:
            prim()

    def prim():
        if st["i"] >= len(toks):
            raise ExprError("unexpected end")
        kind, val = toks[st["i"]]
        st["i"] += 1
        if kind == "const":
            return
        if kind == "var":
            if val not in names:
                names.append(val)
            return
        if kind == "op" and val == "(":
            st["depth"] += 1
            if st["depth"] > 40:
                raise ExprError("too deep")
            or_e()
            st["depth"] -= 1
            if not is_op(")"):
                raise ExprError("expected )")
            st["i"] += 1
            return
        raise ExprError("unexpected symbol")

    or_e()
    if st["i"] < len(toks):
        raise ExprError("unexpected trailing input")
    return names


# ------------------------------------------------------------ normalizers

def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and x == x and abs(x) != float("inf")


def _slider(where, spec, default, errs, require_name=False):
    """Merge a slider spec with defaults; return the merged dict."""
    out = dict(default)
    if spec is not None:
        if not isinstance(spec, dict):
            errs.append("%s: slider spec must be an object" % where)
            return out
        out.update(spec)
    for k in ("min", "max", "step", "value"):
        if not _num(out.get(k)):
            errs.append("%s: %s must be a number" % (where, k))
            return out
    if out["min"] >= out["max"]:
        errs.append("%s: min must be below max" % where)
    elif out["step"] <= 0:
        errs.append("%s: step must be positive" % where)
    elif not out["min"] <= out["value"] <= out["max"]:
        errs.append("%s: value %s is outside [%s, %s]" % (where, out["value"], out["min"], out["max"]))
    return out


def _check_keys(where, params, allowed, errs):
    if not isinstance(params, dict):
        errs.append("%s: params must be an object" % where)
        return False
    for k in params:
        if k not in allowed:
            errs.append("%s: unknown param %r (allowed: %s)" % (where, k, ", ".join(sorted(allowed))))
    return True


def _named_sliders(where, sliders, errs):
    """Sliders that name a parameter of an expression; return (sliders, names with x first)."""
    if not isinstance(sliders, list):
        errs.append("%s: sliders must be a list" % where)
        sliders = []
    names, out = ["x"], []
    for k, s in enumerate(sliders):
        w = "%s.sliders[%d]" % (where, k)
        if not isinstance(s, dict) or not isinstance(s.get("name"), str):
            errs.append("%s: needs a name" % w)
            continue
        nm = s["name"]
        if not re.fullmatch(r"[a-zA-Z][A-Za-z0-9]*", nm) or nm in _RESERVED or nm in names:
            errs.append("%s: invalid or reserved name %r" % (w, nm))
            continue
        merged = _slider(w, {kk: v for kk, v in s.items() if kk != "name"}, {"min": -10, "max": 10, "step": 0.5, "value": 1}, errs)
        merged["name"] = nm
        names.append(nm)
        out.append(merged)
    return out, names


def norm_function_plot(where, p, errs):
    if not _check_keys(where, p, {"functions", "sliders", "view", "track", "track_x", "zeros"}, errs):
        return p
    out = {}
    funcs = p.get("functions")
    out["sliders"], names = _named_sliders(where, p.get("sliders", []), errs)
    if not isinstance(funcs, list) or not 1 <= len(funcs) <= 2:
        errs.append("%s: functions must be a list of 1 or 2 items" % where)
        funcs = []
    out["functions"] = []
    for k, f in enumerate(funcs):
        if not isinstance(f, dict) or not isinstance(f.get("expr"), str):
            errs.append("%s.functions[%d]: needs an expr string" % (where, k))
            continue
        try:
            check_expr(f["expr"], names)
        except ExprError as exc:
            errs.append("%s.functions[%d]: %s (%r)" % (where, k, exc, f["expr"]))
        out["functions"].append({"expr": f["expr"], "label": str(f.get("label", "fg"[k]))})
    view = {"xmin": -10, "xmax": 10, "ymin": -10, "ymax": 10}
    view.update(p.get("view", {}) if isinstance(p.get("view", {}), dict) else {})
    if not all(_num(view[k]) for k in view) or view["xmin"] >= view["xmax"] or view["ymin"] >= view["ymax"]:
        errs.append("%s: view must have numeric xmin<xmax and ymin<ymax" % where)
    out["view"] = view
    out["track"] = bool(p.get("track", True))
    out["track_x"] = p.get("track_x", 1)
    if not _num(out["track_x"]):
        errs.append("%s: track_x must be a number" % where)
    out["zeros"] = bool(p.get("zeros", False))
    return out


def norm_fraction_bars(where, p, errs):
    if not _check_keys(where, p, {"a", "b", "max_den"}, errs):
        return p
    mx = p.get("max_den", 12)
    if not isinstance(mx, int) or isinstance(mx, bool) or not 2 <= mx <= 20:
        errs.append("%s: max_den must be an integer between 2 and 20" % where)
        mx = 12
    out = {"max_den": mx}
    for key, dflt in (("a", {"n": 1, "d": 2}), ("b", {"n": 1, "d": 3})):
        f = dict(dflt)
        f.update(p.get(key, {}) if isinstance(p.get(key, {}), dict) else {})
        n, d = f.get("n"), f.get("d")
        if not all(isinstance(v, int) and not isinstance(v, bool) for v in (n, d)) or d < 1 or d > mx or n < 0 or n > mx:
            errs.append("%s.%s: n and d must be integers with 1 <= d <= max_den and 0 <= n <= max_den" % (where, key))
        out[key] = {"n": n, "d": d}
    return out


def norm_geometry(where, p, errs):
    if not _check_keys(where, p, {"points", "snap", "show"}, errs):
        return p
    pts = p.get("points", [[2, 2], [10, 2], [2, 8]])
    if (not isinstance(pts, list) or len(pts) != 3
            or not all(isinstance(q, list) and len(q) == 2 and all(_num(c) for c in q) for q in pts)
            or not all(0.5 <= q[0] <= 15.5 and 0.5 <= q[1] <= 9.5 for q in pts if isinstance(q, list) and len(q) == 2 and all(_num(c) for c in q))):
        errs.append("%s: points must be three [x, y] pairs inside the 16 x 10 grid (0.5 to 15.5, 0.5 to 9.5)" % where)
        pts = [[2, 2], [10, 2], [2, 8]]
    snap = p.get("snap", 0.5)
    if not _num(snap) or not 0 <= snap <= 2:
        errs.append("%s: snap must be a number between 0 and 2" % where)
        snap = 0.5
    show = p.get("show", ["angles", "pythagoras"])
    if not isinstance(show, list) or any(s not in ("angles", "pythagoras") for s in show):
        errs.append("%s: show must be a list of 'angles' and/or 'pythagoras'" % where)
        show = ["angles", "pythagoras"]
    return {"points": pts, "snap": snap, "show": show}


def norm_projectile(where, p, errs):
    if not _check_keys(where, p, {"v", "angle", "g", "h0"}, errs):
        return p
    h0 = p.get("h0", 0)
    if not _num(h0) or not 0 <= h0 <= 100:
        errs.append("%s: h0 must be a number between 0 and 100" % where)
        h0 = 0
    return {
        "v": _slider(where + ".v", p.get("v"), {"min": 5, "max": 50, "step": 1, "value": 20}, errs),
        "angle": _slider(where + ".angle", p.get("angle"), {"min": 5, "max": 85, "step": 1, "value": 45}, errs),
        "g": _slider(where + ".g", p.get("g"), {"min": 1.6, "max": 25, "step": 0.1, "value": 9.8}, errs),
        "h0": h0,
    }


def norm_pendulum(where, p, errs):
    if not _check_keys(where, p, {"length", "g", "amplitude"}, errs):
        return p
    out = {
        "length": _slider(where + ".length", p.get("length"), {"min": 0.2, "max": 3, "step": 0.05, "value": 1}, errs),
        "g": _slider(where + ".g", p.get("g"), {"min": 1.6, "max": 25, "step": 0.1, "value": 9.8}, errs),
        "amplitude": _slider(where + ".amplitude", p.get("amplitude"), {"min": 2, "max": 60, "step": 1, "value": 15}, errs),
    }
    if out["length"]["min"] <= 0 or out["g"]["min"] <= 0 or out["amplitude"]["min"] <= 0 or out["amplitude"]["max"] >= 90:
        errs.append("%s: length and g must be positive, amplitude between 0 and 90 degrees" % where)
    return out


def norm_circuit(where, p, errs):
    if not _check_keys(where, p, {"u", "r1", "r2", "mode", "mode_choice"}, errs):
        return p
    mode = p.get("mode", "single")
    if mode not in ("single", "series", "parallel"):
        errs.append("%s: mode must be single, series or parallel" % where)
        mode = "single"
    out = {
        "u": _slider(where + ".u", p.get("u"), {"min": 0, "max": 24, "step": 0.5, "value": 12}, errs),
        "r1": _slider(where + ".r1", p.get("r1"), {"min": 1, "max": 100, "step": 1, "value": 10}, errs),
        "r2": _slider(where + ".r2", p.get("r2"), {"min": 1, "max": 100, "step": 1, "value": 20}, errs),
        "mode": mode,
        "mode_choice": bool(p.get("mode_choice", True)),
    }
    if out["r1"]["min"] <= 0 or out["r2"]["min"] <= 0 or out["u"]["min"] < 0:
        errs.append("%s: resistances must be positive and the voltage non-negative" % where)
    return out


def norm_logic(where, p, errs):
    if not _check_keys(where, p, {"expr", "initial"}, errs):
        return p
    names = []
    try:
        names = check_bool(p.get("expr"))
    except ExprError as exc:
        errs.append("%s: %s (%r)" % (where, exc, p.get("expr")))
    if len(names) > 4:
        errs.append("%s: at most 4 variables (found %d)" % (where, len(names)))
    ini = p.get("initial", {})
    if not isinstance(ini, dict) or any(k not in names or not isinstance(v, bool) for k, v in ini.items()):
        errs.append("%s: initial must map variables of the expression to true/false" % where)
        ini = {}
    return {"expr": p.get("expr"), "initial": ini}


def norm_stepper(where, p, errs):
    if not _check_keys(where, p, {"code", "variables", "steps"}, errs):
        return p
    code = p.get("code", [])
    if not isinstance(code, list) or not all(isinstance(c, str) for c in code):
        errs.append("%s: code must be a list of strings" % where)
        code = []
    variables = p.get("variables")
    if not isinstance(variables, dict) or not variables:
        errs.append("%s: variables must be a non-empty object" % where)
        variables = {}
    for k, v in variables.items():
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", k) or k in _RESERVED:
            errs.append("%s: invalid variable name %r" % (where, k))
        if not (_num(v) or isinstance(v, (str, bool))):
            errs.append("%s: variable %r must be a number, string or boolean" % (where, k))
    steps = p.get("steps")
    if not isinstance(steps, list) or not steps:
        errs.append("%s: steps must be a non-empty list" % where)
        steps = []
    out_steps = []
    for i, s in enumerate(steps):
        w = "%s.steps[%d]" % (where, i)
        if not isinstance(s, dict) or not isinstance(s.get("explain"), str):
            errs.append("%s: needs an explain string" % w)
            continue
        if "line" in s and (not isinstance(s["line"], int) or not 1 <= s["line"] <= max(len(code), 1)):
            errs.append("%s: line must be an integer from 1 to the number of code lines" % w)
        for key in ("set", "state"):
            if key in s:
                if not isinstance(s[key], dict) or any(k not in variables for k in s[key]):
                    errs.append("%s: %s must map known variables" % (w, key))
        for k, ex in (s.get("set") or {}).items() if isinstance(s.get("set"), dict) else []:
            try:
                check_expr(ex, list(variables))
            except ExprError as exc:
                errs.append("%s.set[%s]: %s (%r)" % (w, k, exc, ex))
        out_steps.append({k: v for k, v in s.items() if k in ("explain", "line", "set", "state")})
    return {"code": code, "variables": variables, "steps": out_steps}


def norm_critical_path(where, p, errs):
    if not _check_keys(where, p, {"tasks", "unit"}, errs):
        return p
    tasks = p.get("tasks")
    if not isinstance(tasks, list) or len(tasks) < 2:
        errs.append("%s: tasks must be a list of at least 2 tasks" % where)
        tasks = []
    ids, out = [], []
    for i, t in enumerate(tasks):
        w = "%s.tasks[%d]" % (where, i)
        if not isinstance(t, dict) or not isinstance(t.get("id"), str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", t["id"]):
            errs.append("%s: needs an id made of letters, digits, - or _" % w)
            continue
        if t["id"] in ids:
            errs.append("%s: duplicate id %r" % (w, t["id"]))
        ids.append(t["id"])
        d = t.get("duration")
        if not _num(d) or d < 0 or d > 999:
            errs.append("%s: duration must be a number between 0 and 999" % w)
        deps = t.get("deps", [])
        if not isinstance(deps, list) or not all(isinstance(x, str) for x in deps):
            errs.append("%s: deps must be a list of task ids" % w)
            deps = []
        out.append({"id": t["id"], "name": str(t.get("name", t["id"])), "duration": d if _num(d) else 0, "deps": deps})
    for t in out:
        for d in t["deps"]:
            if d not in ids:
                errs.append("%s: task %s depends on unknown task %r" % (where, t["id"], d))
            if d == t["id"]:
                errs.append("%s: task %s depends on itself" % (where, t["id"]))
    # cycle detection
    state, by = {}, {t["id"]: t for t in out}

    def visit(i):
        if state.get(i) == 1:
            return True
        if state.get(i) == 2:
            return False
        state[i] = 1
        for d in by[i]["deps"]:
            if d in by and visit(d):
                return True
        state[i] = 2
        return False
    if any(visit(i) for i in list(by)):
        errs.append("%s: the dependencies contain a cycle" % where)
    unit = p.get("unit")
    if unit is not None and not isinstance(unit, str):
        errs.append("%s: unit must be a string" % where)
    return {"tasks": out, "unit": unit}


def norm_domain_partition(where, p, errs):
    if not _check_keys(where, p, {"items", "suggested_names", "reference"}, errs):
        return p
    items = p.get("items")
    ids = []
    out_items = []
    if not isinstance(items, list) or not 3 <= len(items) <= 16:
        errs.append("%s: items must be a list of 3 to 16 items" % where)
        items = []
    for i, it in enumerate(items):
        w = "%s.items[%d]" % (where, i)
        if not isinstance(it, dict) or not isinstance(it.get("id"), str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", it["id"]) or not isinstance(it.get("label"), str) or not it["label"].strip():
            errs.append("%s: needs an id (letters, digits, - _) and a label" % w)
            continue
        if it["id"] in ids:
            errs.append("%s: duplicate id %r" % (w, it["id"]))
        ids.append(it["id"])
        d = {"id": it["id"], "label": it["label"]}
        if isinstance(it.get("detail"), str) and it["detail"].strip():
            d["detail"] = it["detail"]
        out_items.append(d)
    names = p.get("suggested_names", [])
    if not isinstance(names, list) or len(names) > 6 or not all(isinstance(n, str) and n.strip() and len(n) <= 40 for n in names):
        errs.append("%s: suggested_names must be a list of at most 6 short strings" % where)
        names = []
    ref = p.get("reference")
    out_ref = {"zones": []}
    if not isinstance(ref, dict) or not isinstance(ref.get("zones"), list) or not ref["zones"]:
        errs.append("%s: reference.zones must be a non-empty list" % where)
    else:
        seen = []
        for k, z in enumerate(ref["zones"]):
            w = "%s.reference.zones[%d]" % (where, k)
            if not isinstance(z, dict) or not isinstance(z.get("name"), str) or not isinstance(z.get("items"), list) or not z["items"]:
                errs.append("%s: needs a name and a non-empty items list" % w)
                continue
            for i in z["items"]:
                if i not in ids:
                    errs.append("%s: unknown item %r" % (w, i))
                elif i in seen:
                    errs.append("%s: item %r is in two reference zones" % (w, i))
                seen.append(i)
            zz = {"name": z["name"], "items": [i for i in z["items"] if i in ids]}
            if isinstance(z.get("why"), str) and z["why"].strip():
                zz["why"] = z["why"]
            out_ref["zones"].append(zz)
        missing = [i for i in ids if i not in seen]
        if missing:
            errs.append("%s: items missing from the reference partition: %s" % (where, ", ".join(missing)))
        if isinstance(ref.get("alternatives"), str) and ref["alternatives"].strip():
            out_ref["alternatives"] = ref["alternatives"]
        notes = ref.get("notes", {})
        if not isinstance(notes, dict) or any(k not in ids or not isinstance(v, str) for k, v in notes.items()):
            errs.append("%s: reference.notes must map item ids to strings" % where)
            notes = {}
        if notes:
            out_ref["notes"] = notes
    return {"items": out_items, "suggested_names": names, "reference": out_ref}


def norm_sign_chart(where, p, errs):
    if not _check_keys(where, p, {"expr", "sliders", "view", "relation", "relation_choice"}, errs):
        return p
    out = {}
    out["sliders"], names = _named_sliders(where, p.get("sliders", []), errs)
    expr = p.get("expr")
    if not isinstance(expr, str):
        errs.append("%s: expr must be a string" % where)
        expr = "x"
    else:
        try:
            check_expr(expr, names)
        except ExprError as exc:
            errs.append("%s.expr: %s (%r)" % (where, exc, expr))
    out["expr"] = expr
    view = {"xmin": -10, "xmax": 10}
    raw = p.get("view", {})
    if not isinstance(raw, dict) or set(raw) - {"xmin", "xmax"}:
        errs.append("%s: view takes xmin and xmax only" % where)
        raw = {}
    view.update(raw)
    if not all(_num(view[k]) for k in view) or view["xmin"] >= view["xmax"]:
        errs.append("%s: view must have numeric xmin < xmax" % where)
    out["view"] = view
    rel = p.get("relation", ">")
    if rel not in (">", ">=", "<", "<="):
        errs.append("%s: relation must be >, >=, < or <=" % where)
        rel = ">"
    out["relation"] = rel
    out["relation_choice"] = bool(p.get("relation_choice", True))
    return out


NORMALIZERS = {
    "function-plot": norm_function_plot,
    "fraction-bars": norm_fraction_bars,
    "geometry": norm_geometry,
    "projectile": norm_projectile,
    "pendulum": norm_pendulum,
    "circuit-ohm": norm_circuit,
    "logic-truth-table": norm_logic,
    "algorithm-stepper": norm_stepper,
    "critical-path": norm_critical_path,
    "domain-partition": norm_domain_partition,
    "sign-chart": norm_sign_chart,
}


def validate_spec(spec):
    """Return (errors, normalized_spec). The normalized spec has all defaults filled."""
    errs = []
    if not isinstance(spec, dict):
        return ["the spec must be a JSON object"], spec
    if not isinstance(spec.get("title"), str) or not spec["title"].strip():
        errs.append("title is required")
    if spec.get("lang") not in I18N:
        errs.append("lang must be 'fr' or 'en'")
    if spec.get("address") not in (None, "tu", "vous"):
        errs.append("address must be 'tu' or 'vous' (French only; 'vous' for an adult learner)")
    if "skin" in spec:
        try:
            skins.resolve(spec["skin"] if isinstance(spec["skin"], str) else "?")
        except skins.SkinError as exc:
            errs.append("skin: %s" % exc)
    sims = spec.get("simulations")
    if not isinstance(sims, list) or not sims:
        errs.append("simulations must be a non-empty list")
        return errs, spec
    seen, out_sims = set(), []
    for i, s in enumerate(sims):
        where = "simulations[%d]" % i
        if not isinstance(s, dict):
            errs.append("%s: must be an object" % where)
            continue
        sid = s.get("id")
        if not isinstance(sid, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", sid):
            errs.append("%s: id must be letters, digits, - or _" % where)
        elif sid in seen:
            errs.append("%s: duplicate id %r" % (where, sid))
        seen.add(sid)
        if not isinstance(s.get("notion"), str) or not s["notion"].strip():
            errs.append("%s: notion is required" % where)
        m = s.get("mission")
        if not isinstance(m, dict) or any(not isinstance(m.get(k), str) or not m[k].strip() for k in ("predict", "manipulate", "explain")):
            errs.append("%s: mission needs non-empty predict, manipulate and explain" % where)
            m = {}
        elif "expected" in m and not isinstance(m["expected"], str):
            errs.append("%s: mission.expected must be a string" % where)
        widget = s.get("widget")
        params = s.get("params", {})
        if widget not in NORMALIZERS:
            errs.append("%s: unknown widget %r (allowed: %s)" % (where, widget, ", ".join(WIDGET_NAMES)))
            continue
        norm = NORMALIZERS[widget]("%s(%s)" % (where, widget), params, errs)
        out_sims.append({"id": sid, "notion": s.get("notion", ""), "widget": widget, "params": norm,
                         "mission": {k: m.get(k) for k in ("predict", "manipulate", "explain", "expected") if m.get(k)}})
    out = dict(spec)
    out["simulations"] = out_sims
    return errs, out


# ------------------------------------------------------------ build

def guard_problems(template=None):
    """Forbidden constructs (randomness, network, AI service) in the page's own code.

    The JSON data and the pinned KaTeX tags are left out: a course about AI may name a service."""
    code = (template if template is not None else HTML_TEMPLATE).replace("__DATA__", "").replace("__KATEX_TAGS__", "")
    return page_guard.problems(code)


def build_html(spec, skin=None):
    lang = spec["lang"]
    i18n = labels(lang, spec.get("address"))
    sims = spec["simulations"]
    for s in sims:
        if s["widget"] == "critical-path" and not s["params"].get("unit"):
            s["params"]["unit"] = i18n["cp_unit"]
    data = {"lang": lang, "i18n": i18n, "simulations": sims}
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    title = spec["title"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    html = HTML_TEMPLATE
    for key, val in (("__LANG__", lang), ("__TITLE__", title)):
        html = html.replace(key, val)
    override = skins.html_override(skin or spec.get("skin"))
    if override:
        html = html.replace("</head>", override + "\n</head>", 1)
    return html.replace("__KATEX_TAGS__", cdn_assets.katex_tags(defer=True)).replace("__DATA__", blob)


def build(sim_path, out_path, skin=None):
    """Build the page; return (exit_code, message). skin (option) wins over the "skin" key."""
    guard = guard_problems()
    if guard:
        return 1, "refused: the page would not be deterministic and offline:\n  - " + "\n  - ".join(guard)
    try:
        spec = json.loads(Path(sim_path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return 2, "cannot read %s: %s" % (sim_path, exc)
    errs, norm = validate_spec(spec)
    if errs:
        return 1, "invalid sim.json:\n  - " + "\n  - ".join(errs)
    try:
        out = Path(out_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(build_html(norm, skin), encoding="utf-8")
    except OSError as exc:
        return 2, "cannot write %s: %s" % (out_path, exc)
    return 0, "wrote %s (%d simulations)" % (out_path, len(norm["simulations"]))


# ------------------------------------------------------------ autotest

def _mission(n):
    return {
        "predict": "Before touching anything, predict what will happen to the result for case %s." % n,
        "manipulate": "Move the controls and watch the numbers change.",
        "explain": "Explain in your own words why the result changed.",
        "expected": "The result follows the rule shown by the **readouts**, for example $y = ax + b$.",
    }


AUTOTEST_SPEC = {
    "title": "Simulation self-test",
    "lang": "en",
    "simulations": [
        {"id": "t-fp", "notion": "Linear functions", "widget": "function-plot", "mission": _mission(1),
         "params": {"functions": [{"expr": "a*x+b", "label": "f"}, {"expr": "-x+2", "label": "g"}],
                    "sliders": [{"name": "a", "min": -5, "max": 5, "step": 0.5, "value": 1},
                                {"name": "b", "min": -5, "max": 5, "step": 0.5, "value": 0}]}},
        {"id": "t-fb", "notion": "Adding fractions", "widget": "fraction-bars", "mission": _mission(2), "params": {}},
        {"id": "t-geo", "notion": "Triangle", "widget": "geometry", "mission": _mission(3), "params": {}},
        {"id": "t-pj", "notion": "Projectile", "widget": "projectile", "mission": _mission(4), "params": {}},
        {"id": "t-pd", "notion": "Pendulum", "widget": "pendulum", "mission": _mission(5),
         "params": {"length": {"min": 0.25, "max": 4, "step": 0.25, "value": 1}}},
        {"id": "t-ck", "notion": "Ohm's law", "widget": "circuit-ohm", "mission": _mission(6), "params": {}},
        {"id": "t-lg", "notion": "Logic", "widget": "logic-truth-table", "mission": _mission(7),
         "params": {"expr": "(A and B) or not C"}},
        {"id": "t-al", "notion": "Loops", "widget": "algorithm-stepper", "mission": _mission(8),
         "params": {"code": ["i = 0", "total = 0", "total = total + i", "i = i + 1"],
                    "variables": {"i": 0, "total": 0},
                    "steps": [{"line": 3, "explain": "Add i to the total.", "set": {"total": "total + i + 1"}},
                              {"line": 4, "explain": "Increase i.", "set": {"i": "i + 1"}},
                              {"line": 3, "explain": "Add again.", "set": {"total": "total + i + 1"}}]}},
        {"id": "t-cp", "notion": "Critical path", "widget": "critical-path", "mission": _mission(9),
         "params": {"tasks": [{"id": "A", "name": "Design", "duration": 3},
                              {"id": "B", "name": "Build", "duration": 2, "deps": ["A"]},
                              {"id": "C", "name": "Test", "duration": 4, "deps": ["A"]},
                              {"id": "D", "name": "Ship", "duration": 2, "deps": ["B", "C"]}]}},
        {"id": "t-dp", "notion": "Drawing boundaries", "widget": "domain-partition", "mission": _mission(10),
         "params": {"items": [{"id": "a", "label": "Billing"}, {"id": "b", "label": "Invoices"},
                              {"id": "c", "label": "Chat"}, {"id": "d", "label": "Tickets"}],
                    "suggested_names": ["core", "supporting"],
                    "reference": {"zones": [{"name": "Money", "items": ["a", "b"], "why": "Same data and actor."},
                                            {"name": "Help", "items": ["c", "d"]}],
                                  "alternatives": "Chat and Tickets could also be split.",
                                  "notes": {"a": "Billing and invoices share the amounts."}}}},
        {"id": "t-sc", "notion": "Second-degree inequality", "widget": "sign-chart", "mission": _mission(11),
         "params": {"expr": "a*x^2+b*x+c",
                    "sliders": [{"name": "a", "min": -3, "max": 3, "step": 1, "value": 1},
                                {"name": "b", "min": -6, "max": 6, "step": 1, "value": -2},
                                {"name": "c", "min": -9, "max": 9, "step": 1, "value": -3}],
                    "view": {"xmin": -6, "xmax": 6}, "relation": ">"}},
        {"id": "t-sr", "notion": "Rational inequality", "widget": "sign-chart", "mission": _mission(12),
         "params": {"expr": "(x-1)/(x+2)", "view": {"xmin": -5, "xmax": 5}, "relation": "<="}},
        {"id": "t-fz", "notion": "Zeros of one curve", "widget": "function-plot", "mission": _mission(13),
         "params": {"functions": [{"expr": "x^2-a", "label": "f"}],
                    "sliders": [{"name": "a", "min": 1, "max": 9, "step": 1, "value": 4}],
                    "view": {"xmin": 0.5, "xmax": 20.5, "ymin": -10, "ymax": 100}, "track_x": 4, "zeros": True}},
    ],
}

VALID_EXPRS = ["2*x+1", "sin(x)^2+cos(x)^2", "a*x^2 - 3/(x+1)", "exp(-x)*sqrt(abs(x))", "pi*e", "2x+1",
               "-x^2", "(x+1)(x-1)", "log(x)/log(2)", "2 sin(x)", "x^-1", "3.5e2*x", ".5*x", "a(x+1)"]
INVALID_EXPRS = ["alert(1)", "constructor", "__proto__", "x;1", "x**2", "sin x", "x.y", "this", "window.location",
                 "Math.sin(x)", "x=1", "", "(x", "x)", "x+", "1/", "sin()", "eval('1')", "toString", "x[0]", "`x`",
                 "a b", "q"]
BAD_BOOLS = ["alert(1)", "A and", "A B", "constructor", "__proto__", "A && ", "(A or B", "A ; B", "AB and C", "0 1"]


def static_checks(html_path, spec):
    problems = []
    html = Path(html_path).read_text(encoding="utf-8")
    # the inline copies of the pinned libraries (offline mode) are checked by hash, not scanned
    for url in re.findall(r"https?://[^\s\"'<>)]+", page_guard.strip_pinned(html)):
        if not url.startswith(CDN_PREFIX) and url != "http://www.w3.org/2000/svg":
            problems.append("external URL: " + url)
    if not cdn_assets.offline_dir():
        problems += cdn_assets.check_page_sri(html)
        if html.count('integrity="sha384-') != 2:
            problems.append("expected an integrity hash on the KaTeX stylesheet and script")
    if html.count("<html") != 1:
        problems.append("not a single HTML document")
    if re.search(r"<link[^>]+href=\"(?!https://cdn\.jsdelivr\.net)", html):
        problems.append("external stylesheet")
    if re.search(r"<script[^>]+src=\"(?!https://cdn\.jsdelivr\.net)", html):
        problems.append("external script")
    code = html.split('id="sim-data">', 1)[1].split("</script>", 1)[1]
    for bad in ("eval(", "new Function", "Function(", "localStorage", "sessionStorage", "indexedDB", "document.write"):
        if bad in code:
            problems.append("forbidden construct in page script: " + bad)
    problems += page_guard.problems(code)
    for name in WIDGET_NAMES:
        if not re.search(r'W\["%s"\]\s*=\s*function' % re.escape(name), html):
            problems.append("widget %s registered but missing from the page script" % name)
    if set(NORMALIZERS) != set(WIDGET_NAMES):
        problems.append("NORMALIZERS and WIDGET_NAMES differ")
    if 'id="sim-data"' not in html:
        problems.append("embedded JSON missing")
    else:
        blob = re.search(r'id="sim-data">(.*?)</script>', html, re.S).group(1)
        try:
            data = json.loads(blob.replace("<\\/", "</"))
            if [s["id"] for s in data["simulations"]] != [s["id"] for s in spec["simulations"]]:
                problems.append("embedded simulations differ from the spec")
        except ValueError:
            problems.append("embedded JSON is not valid")
    for lang in I18N:
        if set(I18N[lang]) != set(I18N["fr"]):
            problems.append("i18n keys differ between languages: " + lang)
    return problems


def python_checks():
    problems = []
    for ex in VALID_EXPRS:
        try:
            check_expr(ex, ["x", "a"])
        except ExprError as exc:
            problems.append("python parser rejected a valid expression %r: %s" % (ex, exc))
    for ex in INVALID_EXPRS:
        try:
            check_expr(ex, ["x", "a"])
            problems.append("python parser accepted %r" % ex)
        except ExprError:
            pass
    try:
        if check_bool("(A and B) or not C xor D") != ["A", "B", "C", "D"]:
            problems.append("check_bool returned wrong variables")
    except ExprError as exc:
        problems.append("check_bool rejected a valid expression: %s" % exc)
    for ex in BAD_BOOLS:
        try:
            check_bool(ex)
            problems.append("check_bool accepted %r" % ex)
        except ExprError:
            pass
    # the validator must report bad specs
    bad_specs = [
        {"title": "x", "lang": "fr", "simulations": []},
        {"title": "x", "lang": "xx", "simulations": [{}]},
        {"title": "x", "lang": "en", "simulations": [dict(AUTOTEST_SPEC["simulations"][0], params={"functions": [{"expr": "alert(1)"}]})]},
        {"title": "x", "lang": "en", "simulations": [dict(AUTOTEST_SPEC["simulations"][0], widget="nope")]},
        {"title": "x", "lang": "en", "simulations": [dict(AUTOTEST_SPEC["simulations"][7], params={"variables": {"i": 0}, "steps": [{"explain": "x", "set": {"i": "constructor"}}]})]},
        {"title": "x", "lang": "en", "simulations": [dict(AUTOTEST_SPEC["simulations"][8], params={"tasks": [{"id": "A", "duration": 1, "deps": ["B"]}, {"id": "B", "duration": 1, "deps": ["A"]}]})]},
        {"title": "x", "lang": "en", "simulations": [dict(AUTOTEST_SPEC["simulations"][6], params={"expr": "A and B and C and D and E"})]},
    ]
    for k, bad in enumerate(bad_specs):
        errs, _ = validate_spec(bad)
        if not errs:
            problems.append("validator accepted bad spec #%d" % k)
    errs, _ = validate_spec(json.loads(json.dumps(AUTOTEST_SPEC)))
    if errs:
        problems.append("validator rejected the built-in spec: %s" % errs[:3])
    return problems



def _chromium_path():
    """A Chromium that Playwright did not download itself (TC_CHROMIUM wins)."""
    import glob
    import os
    found = sorted(glob.glob(os.path.join(os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers"), "chromium-*", "chrome-*", "chrome")))
    return os.environ.get("TC_CHROMIUM") or (found[-1] if found else "/opt/pw-browsers/chromium")

def browser_checks(html_path, spec, shot_dir=None):
    """Drive the page with Playwright. Return (problems, note)."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return [], "Playwright not available: browser checks skipped"
    problems = []
    url = Path(html_path).resolve().as_uri()
    ids = [s["id"] for s in spec["simulations"]]
    with sync_playwright() as p:
        browser, exc = None, None
        for opts in ({"channel": "chrome"}, {}, {"executable_path": _chromium_path()}):
            try:
                browser = p.chromium.launch(**opts)
                break
            except Exception as err:  # noqa: PERF203
                exc = err
        if browser is None:
            return [], "no browser could be launched (%s): browser checks skipped" % str(exc).splitlines()[0]
        try:
            ctx = browser.new_context(viewport={"width": 900, "height": 1000})
            page = ctx.new_page()
            errors = []
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append("pageerror: %s" % e))
            page.goto(url, wait_until="load")
            page.wait_for_function("window.__sim && window.__sim.ready")

            # --- the safe parsers, inside the page
            res = page.evaluate(
                """([good, bad, badBool]) => {
                  const out = {good: [], bad: [], badBool: [], vals: {}};
                  for (const e of good) { try { window.__sim.parseExpr(e, ["x", "a"]); } catch (err) { out.good.push(e + " : " + err.message); } }
                  for (const e of bad) { try { window.__sim.parseExpr(e, ["x", "a"]); out.bad.push(e); } catch (err) {} }
                  for (const e of badBool) { try { window.__sim.parseBool(e); out.badBool.push(e); } catch (err) {} }
                  const env = {x: 3, a: 2};
                  const ev = (s) => window.__sim.parseExpr(s, ["x", "a"]).fn(env);
                  out.vals = {lin: ev("2*x+1"), imp: ev("2x+1"), pow: ev("-x^2"), prod: ev("(x+1)(x-1)"), trig: ev("sin(x)^2+cos(x)^2"), neg: ev("x^-1"), prec: ev("2+3*4^2/8")};
                  return out;
                }""", [VALID_EXPRS, INVALID_EXPRS, BAD_BOOLS])
            if res["good"]:
                problems.append("page parser rejected valid expressions: %s" % res["good"])
            if res["bad"]:
                problems.append("page parser accepted: %s" % res["bad"])
            if res["badBool"]:
                problems.append("page boolean parser accepted: %s" % res["badBool"])
            v = res["vals"]
            expect = {"lin": 7, "imp": 7, "pow": -9, "prod": 8, "trig": 1, "neg": 1 / 3, "prec": 8}
            for k, want in expect.items():
                if abs(v[k] - want) > 1e-9:
                    problems.append("expression value %s = %s, expected %s" % (k, v[k], want))

            card = lambda i: page.locator('section[data-sim="%s"]' % i)

            def setr(sim, key, val):
                page.evaluate("""([s, k, v]) => { const i = document.querySelector('section[data-sim="' + s + '"] [data-ctl="' + k + '"]');
                    i.value = v; i.dispatchEvent(new Event(i.tagName === 'SELECT' ? 'change' : 'input', {bubbles: true})); }""", [sim, key, str(val)])

            def val(sim, key):
                return float(card(sim).locator('[data-out="%s"]' % key).first.get_attribute("data-val"))

            def txt(sim, key):
                return card(sim).locator('[data-out="%s"]' % key).first.inner_text()

            # --- every simulation starts locked, unlocks only after a written prediction
            for sid in ids:
                c = card(sid)
                fs = c.locator("fieldset.widget")
                if not fs.evaluate("e => e.disabled"):
                    problems.append("%s: the simulation is not locked before the prediction" % sid)
                c.locator("button.btn-predict").click()
                if c.get_attribute("data-unlocked"):
                    problems.append("%s: an empty prediction unlocked the simulation" % sid)
                c.locator("textarea.pred").fill("I think it grows")
                c.locator("button.btn-predict").click()
                if c.get_attribute("data-unlocked") != "1" or fs.evaluate("e => e.disabled"):
                    problems.append("%s: a written prediction did not unlock the simulation" % sid)
                # explanation and comparison
                c.locator("textarea.expl").fill("Because the rule says so")
                c.locator("button.btn-compare").click()
                if "readouts" not in c.locator(".expected").inner_text():
                    problems.append("%s: the expected explanation was not shown" % sid)

            # --- function-plot: the tracked value changes with a slider
            y0 = val("t-fp", "y0")
            setr("t-fp", "a", 3)
            if abs(val("t-fp", "y0") - y0) < 1e-9:
                problems.append("function-plot: f(x0) did not change with the slider a")
            if abs(val("t-fp", "y0") - (3 * 1 + 0)) > 1e-9:
                problems.append("function-plot: f(1) with a=3, b=0 should be 3, got %s" % val("t-fp", "y0"))
            if abs(val("t-fp", "inter") - 0.5) > 1e-3:
                problems.append("function-plot: intersection of 3x and -x+2 should be x=0.5, got %s" % val("t-fp", "inter"))

            # --- fraction-bars: 1/2 + 1/3 = 5/6, then 1/2 + 2/3 = 7/6
            if abs(val("t-fb", "sum") - 5 / 6) > 1e-9:
                problems.append("fraction-bars: 1/2 + 1/3 should be 5/6, got %s" % val("t-fb", "sum"))
            card("t-fb").locator("button", has_text="common denominator").click()
            page.wait_for_timeout(1200)
            setr("t-fb", "n2", 2)
            if abs(val("t-fb", "sum") - 7 / 6) > 1e-9:
                problems.append("fraction-bars: 1/2 + 2/3 should be 7/6, got %s" % val("t-fb", "sum"))
            if txt("t-fb", "lcm") != "6":
                problems.append("fraction-bars: common denominator should be 6")

            # --- geometry: right angle at A, then move B with the keyboard
            if abs(val("t-geo", "angleA") - 90) > 1e-9:
                problems.append("geometry: angle A should start at 90")
            card("t-geo").locator('g.vertex[data-v="1"]').focus()
            page.keyboard.press("ArrowUp")
            a = val("t-geo", "angleA")
            if abs(a - 90) < 0.5:
                problems.append("geometry: moving a vertex with the keyboard did not change the angle")
            if abs(val("t-geo", "angleSum") - 180) > 1e-6:
                problems.append("geometry: the angles should sum to 180")

            # --- projectile: range v^2 sin(2a)/g, then the angle slider changes it
            r0 = val("t-pj", "range")
            if abs(r0 - 400 / 9.8) > 0.01:
                problems.append("projectile: range at 20 m/s, 45 deg should be %.2f, got %.2f" % (400 / 9.8, r0))
            setr("t-pj", "angle", 30)
            r1 = val("t-pj", "range")
            if abs(r1 - 400 * 0.8660254037844386 / 9.8) > 0.01 or abs(r1 - r0) < 1:
                problems.append("projectile: range at 30 deg wrong or unchanged (%.2f)" % r1)
            card("t-pj").locator('button[data-act="launch"]').click()
            page.wait_for_timeout(300)
            if card("t-pj").locator('circle[data-ball]').count() != 1:
                problems.append("projectile: no ball after launching")

            # --- pendulum: measured period close to 2 pi sqrt(L/g), changes with L
            T1 = val("t-pd", "period")
            th1 = val("t-pd", "theory")
            if abs(th1 - 2 * 3.141592653589793 * (1 / 9.8) ** 0.5) > 1e-6:
                problems.append("pendulum: theoretical period wrong")
            if not 0 < (T1 - th1) / th1 < 0.01:
                problems.append("pendulum: measured period %.4f not within 1%% above theory %.4f at 15 deg" % (T1, th1))
            setr("t-pd", "length", 2)
            T2 = val("t-pd", "period")
            if abs(T2 / T1 - 2 ** 0.5) > 0.01:
                problems.append("pendulum: doubling L should multiply T by sqrt(2), got %.4f" % (T2 / T1))
            setr("t-pd", "amplitude", 60)
            if (val("t-pd", "period") - val("t-pd", "theory")) / val("t-pd", "theory") < 0.05:
                problems.append("pendulum: at 60 deg the measured period should exceed theory by more than 5%")

            # --- compare runs on the pendulum: back to start, pin at L = 1, set L = 4: period +100 %
            pd = card("t-pd")

            def length_value():
                return float(pd.locator('[data-ctl="length"]').input_value())

            def rows():
                return pd.locator(".runs tbody tr").count()
            pd.locator('button[data-act="reset-start"]').click()
            if length_value() != 1 or abs(val("t-pd", "period") - T1) > 1e-9:
                problems.append("compare runs: Back to starting values did not restore L = 1 and its period")
            if rows() != 1 or pd.locator(".runs .delta li").count() != 0:
                problems.append("compare runs: before any pin the table should hold the current run only")
            pd.locator('button[data-act="pin-run"]').click()
            setr("t-pd", "length", 4)
            li = pd.locator('.runs .delta li[data-key="period"]')
            if li.count() != 1:
                problems.append("compare runs: no difference line for the period")
            else:
                text = li.inner_text().replace(" ", " ").replace("\xa0", " ")
                pct = float(li.get_attribute("data-pct"))
                if "(+100 %)" not in text or abs(pct - 100) > 0.05:
                    problems.append("compare runs: period L = 1 -> 4 should show +100 %%, got %r (%.4f)" % (text, pct))
            if rows() != 2:
                problems.append("compare runs: the table should have 2 rows (run 1 and current), got %d" % rows())
            if pd.locator('svg[data-trace] path[data-run="0"]').count() != 1 or pd.locator('circle[data-run="0"]').count() != 1:
                problems.append("compare runs: the pinned run is not drawn (trace and ghost pendulum)")
            if pd.locator(".runs table caption").count() != 1 or pd.locator('.runs th[scope="col"]').count() < 3:
                problems.append("compare runs: the runs table needs a caption and column headers")
            pd.locator('button[data-act="pin-run"]').click()
            setr("t-pd", "length", 2.25)
            if rows() != 3:
                problems.append("compare runs: two pinned runs plus current should make 3 rows")
            if shot_dir:
                setr("t-pd", "phase", 0.15)
                pd.screenshot(path=str(Path(shot_dir) / "pendulum_pins.png"))
            pd.locator('button[data-act="pin-run"]').click()
            pd.locator('button[data-act="pin-run"]').click()
            if rows() != 4:
                problems.append("compare runs: at most 3 pinned runs (4 rows with current), got %d" % rows())
            pd.locator('button[data-act="clear-runs"]').click()
            if rows() != 1 or pd.locator('[data-run]').count() != 0 or pd.locator(".runs .delta li").count() != 0:
                problems.append("compare runs: Clear runs should leave no pinned run, no drawing, no difference")
            setr("t-pd", "length", 3)
            pd.locator('button[data-act="reset-start"]').click()
            if length_value() != 1:
                problems.append("compare runs: Back to starting values should set L back to 1")

            # --- compare runs on the projectile and the circuit: a difference line appears
            pj = card("t-pj")
            pj.locator('button[data-act="pin-run"]').click()
            setr("t-pj", "angle", 45)
            if pj.locator('.runs .delta li[data-key="range"]').count() != 1:
                problems.append("compare runs: projectile shows no difference on the range")
            ck = card("t-ck")
            ck.locator('button[data-act="reset-start"]').click()
            ck.locator('button[data-act="pin-run"]').click()
            setr("t-ck", "u", 6)
            pc = ck.locator('.runs .delta li[data-key="current"]').get_attribute("data-pct") or "nan"
            if abs(float(pc) + 50) > 0.05:
                problems.append("compare runs: halving U should show -50 %% on the current, got %s" % pc)
            ck.locator('button[data-act="reset-start"]').click()
            if abs(val("t-ck", "current") - 1.2) > 1e-9:
                problems.append("compare runs: circuit Back to starting values should give 1.2 A again")

            # --- circuit: I = U / R in the three montages
            if abs(val("t-ck", "current") - 1.2) > 1e-9:
                problems.append("circuit-ohm: I at 12 V, 10 ohm should be 1.2 A")
            setr("t-ck", "u", 24)
            if abs(val("t-ck", "current") - 2.4) > 1e-9:
                problems.append("circuit-ohm: I at 24 V, 10 ohm should be 2.4 A")
            setr("t-ck", "mode", "series")
            if abs(val("t-ck", "req") - 30) > 1e-9:
                problems.append("circuit-ohm: series 10 + 20 should be 30 ohm")
            setr("t-ck", "mode", "parallel")
            if abs(val("t-ck", "req") - 20 / 3) > 1e-9 or abs(val("t-ck", "current") - 3.6) > 1e-9:
                problems.append("circuit-ohm: parallel 10 || 20 should be 6.67 ohm and 3.6 A at 24 V")

            # --- logic: toggling C flips the output of (A and B) or not C
            if val("t-lg", "result") != 1:
                problems.append("logic: (0 and 0) or not 0 should be 1")
            card("t-lg").locator('button[data-var="C"]').click()
            if val("t-lg", "result") != 0:
                problems.append("logic: after toggling C the output should be 0")
            card("t-lg").locator('button[data-var="A"]').click()
            card("t-lg").locator('button[data-var="B"]').click()
            if val("t-lg", "result") != 1:
                problems.append("logic: A and B true should give 1")
            if card("t-lg").locator("tr.now").count() != 1:
                problems.append("logic: exactly one table row should be current")

            # --- stepper
            card("t-al").locator('button[data-act="next"]').click()
            if val("t-al", "var_total") != 1:
                problems.append("algorithm-stepper: after step 1 total should be 1")
            card("t-al").locator('button[data-act="next"]').click()
            if val("t-al", "var_i") != 1:
                problems.append("algorithm-stepper: after step 2 i should be 1")
            card("t-al").locator('button[data-act="next"]').click()
            if val("t-al", "var_total") != 3:
                problems.append("algorithm-stepper: after step 3 total should be 3")
            card("t-al").locator('button[data-act="reset"]').click()
            if val("t-al", "var_total") != 0 or val("t-al", "step") != 0:
                problems.append("algorithm-stepper: reset did not restore the initial state")

            # --- critical path: 3 + 4 + 2 = 9, then lengthen B
            if abs(val("t-cp", "duration") - 9) > 1e-9:
                problems.append("critical-path: project duration should be 9")
            if "A" not in txt("t-cp", "path") or "C" not in txt("t-cp", "path") or "B" in txt("t-cp", "path"):
                problems.append("critical-path: the critical path should be A, C, D")
            setr("t-cp", "dur_B", 5)
            if abs(val("t-cp", "duration") - 10) > 1e-9 or "B" not in txt("t-cp", "path"):
                problems.append("critical-path: lengthening B to 5 should give 10 and put B on the path")

            # --- domain-partition: create zones, sort, compare
            dp = card("t-dp")
            dp.locator('button[data-act="compare-zones"]').click()
            if dp.locator(".expected, [data-compared]").count() and dp.locator('div.box[data-agree]').count():
                problems.append("domain-partition: compared with no zone")
            for nm in ("Z1", "Z2"):
                dp.locator('input[data-ctl="zone_name"]').fill(nm)
                dp.locator('button[data-act="add-zone"]').click()
            if val("t-dp", "zones") != 2:
                problems.append("domain-partition: two zones should exist")
            dp.locator('button', has_text="core").click()
            if val("t-dp", "zones") != 3:
                problems.append("domain-partition: a suggested name should create a zone")
            dp.locator('button[data-act="del-zone"]').last.click()
            for it, z in (("a", "z1"), ("b", "z1"), ("c", "z2"), ("d", "z2")):
                setr("t-dp", "place_" + it, z)
            if val("t-dp", "placed") != 4:
                problems.append("domain-partition: four items should be placed")
            dp.locator('button[data-act="compare-zones"]').click()
            if val("t-dp", "agree") != 6:
                problems.append("domain-partition: matching the reference should agree on 6 of 6 pairs")
            if "not the only right answer" not in dp.locator("div.box[data-agree]").inner_text():
                problems.append("domain-partition: the alternatives notice is missing")
            setr("t-dp", "place_b", "z2")
            dp.locator('button[data-act="compare-zones"]').click()
            if val("t-dp", "agree") != 3:
                problems.append("domain-partition: moving b should leave 3 of 6 pairs in agreement")
            if "keeps apart" not in dp.locator("div.box[data-agree]").inner_text():
                problems.append("domain-partition: a mixed zone should be reported")
            dp.locator('select[data-ctl="place_a"]').focus()
            page.keyboard.press("ArrowDown")

            # --- sign-chart: x^2-2x-3 > 0 on [-6, 6], then a double root, then >=, then a rational one
            if val("t-sc", "zeros") != 2 or txt("t-sc", "zeros") != "-1 ; 3":
                problems.append("sign-chart: zeros of x^2-2x-3 should be -1 ; 3, got %r" % txt("t-sc", "zeros"))
            if txt("t-sc", "solution") != "[-6, -1) \u222a (3, 6]":
                problems.append("sign-chart: solution of x^2-2x-3 > 0 is wrong: %r" % txt("t-sc", "solution"))
            setr("t-sc", "c", 1)
            if val("t-sc", "zeros") != 1 or txt("t-sc", "zeros") != "1":
                problems.append("sign-chart: the double root of x^2-2x+1 was not found: %r" % txt("t-sc", "zeros"))
            if val("t-sc", "solution") != 2:
                problems.append("sign-chart: x^2-2x+1 > 0 should be two intervals, got %r" % txt("t-sc", "solution"))
            setr("t-sc", "relation", ">=")
            if val("t-sc", "solution") != 1 or "whole window" not in txt("t-sc", "solution"):
                problems.append("sign-chart: x^2-2x+1 >= 0 should be the whole window, got %r" % txt("t-sc", "solution"))
            if txt("t-sr", "poles") != "-2" or txt("t-sr", "zeros") != "1":
                problems.append("sign-chart: (x-1)/(x+2) should have the forbidden value -2 and the zero 1, got %r, %r" % (txt("t-sr", "poles"), txt("t-sr", "zeros")))
            if txt("t-sr", "solution") != "(-2, 1]":
                problems.append("sign-chart: (x-1)/(x+2) <= 0 should be (-2, 1], got %r" % txt("t-sr", "solution"))

            # --- function-plot alone: its zeros, and the tracked point on track_x whatever xmin
            if abs(val("t-fz", "y0") - 12) > 1e-9:
                problems.append("function-plot: with xmin 0.5, the tracked point should be f(4) = 12, got %s" % val("t-fz", "y0"))
            if abs(val("t-fz", "zeros") - 2) > 1e-6 or txt("t-fz", "zeros") != "x = 2":
                problems.append("function-plot: the zero of x^2-4 in [0.5, 20.5] is 2, got %r" % txt("t-fz", "zeros"))
            setr("t-fz", "a", 9)
            if abs(val("t-fz", "zeros") - 3) > 1e-6:
                problems.append("function-plot: the zero did not follow the slider (x^2-9: 3), got %r" % txt("t-fz", "zeros"))

            real = [e for e in errors if "jsdelivr" not in e and "Failed to load resource" not in e and "ERR_" not in e]
            if real:
                problems.append("console errors: %s" % real[:3])
            if shot_dir:
                page.screenshot(path=str(Path(shot_dir) / "selftest.png"), full_page=True)

            # --- reduced motion: no animation, same results, no errors
            ctx2 = browser.new_context(viewport={"width": 900, "height": 1000}, reduced_motion="reduce")
            page2 = ctx2.new_page()
            errors2 = []
            page2.on("console", lambda m: errors2.append(m.text) if m.type == "error" else None)
            page2.on("pageerror", lambda e: errors2.append("pageerror: %s" % e))
            page2.goto(url, wait_until="load")
            c2 = page2.locator('section[data-sim="t-pj"]')
            c2.locator("textarea.pred").fill("It flies far")
            c2.locator("button.btn-predict").click()
            c2.locator('button[data-act="launch"]').click()
            if c2.locator("circle[data-ball]").count() != 1:
                problems.append("reduced motion: the launch should jump to its end state at once")
            c3 = page2.locator('section[data-sim="t-pd"]')
            if c3.locator('button[data-act="play"]').get_attribute("aria-pressed") != "false":
                problems.append("reduced motion: the pendulum should start paused")
            if page2.locator('section[data-sim="t-al"] button[data-act="auto"]').count() != 0:
                problems.append("reduced motion: auto-play should not be offered")
            real2 = [e for e in errors2 if "jsdelivr" not in e and "Failed to load resource" not in e and "ERR_" not in e]
            if real2:
                problems.append("reduced motion console errors: %s" % real2[:3])

            # --- no network request besides the CDN
            reqs = []
            ctx3 = browser.new_context()
            page3 = ctx3.new_page()
            page3.on("request", lambda r: reqs.append(r.url))
            page3.goto(url, wait_until="load")
            odd = [u for u in reqs if not u.startswith("file:") and CDN_PREFIX not in u and not u.startswith("data:")]
            if odd:
                problems.append("unexpected network requests: %s" % odd[:3])

            # --- readable without KaTeX
            page4 = ctx.new_page()
            page4.route(re.compile(r".*cdn\.jsdelivr\.net.*"), lambda r: r.abort())
            page4.goto(url, wait_until="load")
            if "\\" in page4.locator('section[data-sim="t-fp"] .step').first.inner_text() or "$" in page4.locator("#sims").inner_text():
                problems.append("fallback shows raw LaTeX when KaTeX is unavailable")
        finally:
            browser.close()
    return problems, "browser checks ran"


def determinism_checks(tmp, spec_path):
    """Trapped templates are refused; the same JSON gives the same page; skins apply and are checked."""
    global HTML_TEMPLATE
    problems = []
    if guard_problems():
        problems.append("the page template itself breaks the determinism rule: %s" % guard_problems())
    original = HTML_TEMPLATE
    for trap in ("var z = Math.random();", "fetch('data.json');"):
        HTML_TEMPLATE = original.replace("var W = {};", "var W = {}; " + trap, 1)
        try:
            code, _ = build(spec_path, Path(tmp) / "trap.html")
            if code != 1:
                problems.append("a page with %r was not refused" % trap)
        finally:
            HTML_TEMPLATE = original
    a, b = Path(tmp) / "same1.html", Path(tmp) / "same2.html"
    build(spec_path, a)
    build(spec_path, b)
    if a.read_bytes() != b.read_bytes():
        problems.append("two builds of the same JSON differ")
    if 'id="skin-%s"' % skins.DEFAULT not in a.read_text(encoding="utf-8"):
        problems.append("the default skin (%s) was not applied" % skins.DEFAULT)
    base = Path(tmp) / "base.html"
    build(spec_path, base, skins.HTML_BASE)
    if 'id="skin-' in base.read_text(encoding="utf-8"):
        problems.append("the base skin (clean) changed the page")
    for name in skins.available():
        if name == skins.HTML_BASE:
            continue
        out = Path(tmp) / ("skin-%s.html" % name)
        code, msg = build(spec_path, out, name)
        html = out.read_text(encoding="utf-8") if out.exists() else ""
        if code or 'id="skin-%s"' % name not in html:
            problems.append("skin %s not applied (%s)" % (name, msg))
        if page_guard.problems(html.split('id="sim-data">', 1)[-1].split("</script>", 1)[-1]):
            problems.append("skin %s: forbidden construct in the page" % name)
    bad = json.loads(spec_path.read_text(encoding="utf-8"))
    bad["skin"] = "nope"
    errs, _ = validate_spec(bad)
    if not any("clean" in e for e in errs):
        problems.append("an unknown skin key was accepted, or the error does not list the skins")
    return problems


def autotest(extra=None):
    problems = python_checks()
    with tempfile.TemporaryDirectory() as tmp:
        spec_path = Path(tmp) / "sim.json"
        spec_path.write_text(json.dumps(AUTOTEST_SPEC), encoding="utf-8")
        out = Path(tmp) / "sim.html"
        code, msg = build(spec_path, out)
        print(msg)
        if code:
            return code
        problems += determinism_checks(tmp, spec_path)
        errs, norm = validate_spec(json.loads(spec_path.read_text(encoding="utf-8")))
        problems += static_checks(out, norm)
        shot_dir = os.environ.get("SIM_SHOT_DIR")
        bp, note = browser_checks(out, norm, shot_dir)
        problems += bp
        print(note)
        if extra:
            out2 = Path(tmp) / "extra.html"
            code2, msg2 = build(extra, out2)
            print(msg2)
            if code2:
                return code2
            spec2 = validate_spec(json.loads(Path(extra).read_text(encoding="utf-8")))[1]
            problems += static_checks(out2, spec2)
    if problems:
        print("AUTOTEST FAILED:")
        for pr in problems:
            print("  - " + pr)
        return 1
    print("autotest ok")
    return 0


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Build a self-contained interactive-simulation HTML page from sim.json.")
    ap.add_argument("sim", nargs="?", help="sim.json")
    ap.add_argument("out", nargs="?", help="output .html")
    ap.add_argument("--autotest", action="store_true", help="test the generator on a built-in spec (and on sim.json when given)")
    ap.add_argument("--offline-assets", metavar="FOLDER",
                    help="local copies of KaTeX, inlined in the page (default: CDN with integrity hash); "
                         "env FLOW_TAILORED_COURSE_ASSETS does the same")
    ap.add_argument("--skin", metavar="NAME",
                    help="page colours and font: %s (default basic); wins over the \"skin\" key of sim.json"
                         % ", ".join(skins.available()))
    args = ap.parse_args(argv)
    if args.skin:
        try:
            skins.resolve(args.skin)
        except skins.SkinError as exc:
            print("error:", exc, file=sys.stderr)
            return 2
    if args.offline_assets:
        cdn_assets.set_offline(args.offline_assets)
    try:
        if cdn_assets.offline_dir() and not args.autotest:
            for note in cdn_assets.check_offline():
                print("note:", note)
    except cdn_assets.AssetError as exc:
        print("error:", exc, file=sys.stderr)
        return 2
    if args.autotest:
        return autotest(args.sim if args.sim else None)
    if not args.sim or not args.out:
        ap.print_usage(sys.stderr)
        return 2
    try:
        code, msg = build(args.sim, args.out, args.skin)
    except cdn_assets.AssetError as exc:
        print("error:", exc, file=sys.stderr)
        return 2
    print(msg, file=sys.stderr if code else sys.stdout)
    return code


if __name__ == "__main__":
    sys.exit(main())
