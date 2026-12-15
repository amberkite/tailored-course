#!/usr/bin/env python3
"""Build a self-contained practice page (one HTML file) from a practice.json.

Standalone script (standard library only, plus `cdn_assets.py` from the same
folder; Playwright is optional and used only by --autotest). It imports nothing
from any other skill or project.

Usage:
    build_practice_html.py <practice.json> <out.html> [--skin <name>] [--offline-assets <folder>]
    build_practice_html.py --autotest

--skin <name> (or a top-level "skin" key; the option wins) gives the page the colours and font of
a skin of ../skins/ (default basic; clean, the look the page is written in, leaves it as it is).
An unknown skin is an error.

Deterministic and self-contained: the page runs without AI, key or network (the pinned KaTeX
from the CDN with an integrity hash, or --offline-assets), and the same JSON gives the same file,
byte for byte. The build refuses a page whose code holds randomness, a network call or an AI
service (page_guard.py).

Exit codes: 0 success, 1 invalid spec or failed autotest, 2 usage or I/O error.

practice.json
-------------
{
  "title": "...", "lang": "fr" | "en",
  "notions": [{"id", "label", "anchor_hint"}],
  "items": [{
    "id", "notion", "type": "numeric" | "fraction" | "choice" | "text",
    "prompt", "answer", "hint", "solution",
    "choices": [...]          # choice items only; answer is one of them
    "tolerance": 0.01         # numeric items only (default 0)
    "simplify": true          # fraction items: a correct but unsimplified
                              # fraction gets a "simplify it" message
    "generator": {"kind": ..} # optional, see below
  }]
}

Text may use $...$ (inline) and $$...$$ (display) LaTeX, rendered by KaTeX
from the jsDelivr CDN with an integrity hash (SRI), or from local copies with
--offline-assets <folder>; if KaTeX does not load, a readable plain-text version
is shown. **bold** is supported. A "text" item whose answer is null or an
empty list is not auto-checked: the learner compares with the solution.
A text answer may be a list of accepted spellings (compared without case,
accents or extra spaces).

Generators (optional, vary the numbers from one set to the next)
---------------------------------------------------------------
The numbers come from a seeded generator (mulberry32), seeded with "course_id" (top-level
key, optional; the title's slug otherwise), the set number shown in the header and the item
id: the same page shows the same exercises at every opening, and "New set" / "Nouvelle série"
moves to the next set (kept in page memory, set 1 at each opening). Nothing is random.

A generator is a declarative object: {"kind": <name>, ...params}. No code
from the JSON is ever executed. It produces variables that replace
{name} placeholders in prompt, hint and solution, and it overrides "answer".
Kinds (variables, all LaTeX unless noted):
  fraction_add  den_max=12 den_min=2 same_den=false
                a b ans den(number) a_conv b_conv sum_raw
  fraction_sub  same parameters; a > b so the result is positive
  fraction_mul  den_max=9: a b ans prod_raw
  integer_range min=-10 max=10 op="add"|"sub"|"mul": a b op ans
                (negative operands come wrapped in parentheses)
  proportion    max=10: a b c ans (numbers; a kg cost b, c kg cost ans)
  discount      rate_min=2 rate_max=10 (percent) years_max=10 amount_max=10000 to="present"|"future":
                amount rate years factor ans (plain text in the page's language, not LaTeX:
                "1 687,30"); present: the value today of amount paid in `years` years at `rate` %;
                future: the value in `years` years of amount placed today. ans to the cent.
  npv_annuity   rate_min=2 rate_max=10 years_max=10 amount_max=10000: invest flow years rate
                factor (annuity factor, 6 decimals) ans (NPV to the cent; plain text): invest
                today, then the same flow at the end of each year; the NPV is near 0, either sign.
                Give the item a tolerance (0.05 or so): the learner rounds the factor.

To add a generator: (1) add an entry to GENERATORS below (name and allowed
parameters with their ranges); (2) add a function with the same name to the
GEN object in HTML_TEMPLATE, returning {vars: {...}, answer: "n/d" or number}.
--autotest checks that every registered kind exists in the page script.
"""

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cdn_assets  # noqa: E402  (pinned KaTeX, integrity hash, offline copies)
import page_guard  # noqa: E402  (deterministic, offline, no AI)
import skins  # noqa: E402  (colours and font of the chosen skin)

CDN_PREFIX = cdn_assets.CDN_PREFIX  # the only host a built page may load from

TYPES = ("numeric", "fraction", "choice", "text")

# name -> {param: (min, max)}; bool params are listed in BOOL_PARAMS.
GENERATORS = {
    "fraction_add": {"den_max": (3, 30), "den_min": (2, 29)},
    "fraction_sub": {"den_max": (3, 30), "den_min": (2, 29)},
    "fraction_mul": {"den_max": (3, 30), "den_min": (2, 29)},
    "integer_range": {"min": (-1000, 1000), "max": (-1000, 1000)},
    "proportion": {"max": (2, 50)},
    "discount": {"rate_min": (1, 30), "rate_max": (1, 30), "years_max": (1, 40), "amount_max": (100, 1000000)},
    "npv_annuity": {"rate_min": (1, 30), "rate_max": (1, 30), "years_max": (2, 40), "amount_max": (100, 1000000)},
}
BOOL_PARAMS = {"fraction_add": {"same_den"}, "fraction_sub": {"same_den"}}
ENUM_PARAMS = {"integer_range": {"op": ("add", "sub", "mul")}, "discount": {"to": ("present", "future")}}

I18N = {
    "fr": {
        "progress": "{done} sur {total} items notés",
        "progress_label": "Progression",
        "restart": "Recommencer",
        "set_no": "Série {n}",
        "new_set": "Nouvelle série",
        "restart_confirm": "Cliquer encore pour tout effacer",
        "item": "Item {n} sur {total}",
        "your_answer": "Ta réponse",
        "check": "Vérifier",
        "hint": "Indice",
        "solution": "Voir la solution",
        "solution_title": "Solution",
        "hint_title": "Indice",
        "fb_ok": "Juste.",
        "fb_partial": "La valeur est juste. Simplifie encore la fraction, puis revérifie.",
        "fb_wrong": "Pas encore. Ce n'est pas la valeur attendue : relis l'énoncé, demande l'indice ou essaie à nouveau.",
        "fb_empty": "Écris ou choisis une réponse, puis clique sur Vérifier.",
        "fb_manual": "Pas de correction automatique pour cette question : compare avec la solution, puis note-toi.",
        "fb_unreadable": "Cette réponse n'est pas lisible comme un nombre ou une fraction (exemples : 3/4, 1,5).",
        "rate_title": "Comment l'as-tu trouvé ? Note-toi honnêtement.",
        "rate_group": "Ta note, comme les quatre boutons d'Anki",
        "ratings": ["À revoir", "Difficile", "Correct", "Facile"],
        "criteria": [
            "ta réponse est fausse, ou juste par hasard, ou tu n'as pas su démarrer",
            "ta réponse est juste, mais après un long effort, une hésitation ou en regardant un indice",
            "ta réponse est juste, après un temps de réflexion normal",
            "ta réponse est juste tout de suite, et tu saurais l'expliquer",
        ],
        "rated": "Note choisie : {rating}",
        "gap_title": "Carte des lacunes",
        "gap_intro": "Pour chaque notion, la pire note obtenue. À revoir ou Difficile : relis le passage indiqué.",
        "col_notion": "Notion",
        "col_worst": "Pire note",
        "col_action": "Quoi faire",
        "gap_none": "pas encore noté",
        "gap_ok": "rien à relire",
        "gap_reread": "à relire : {hint}",
        "intro": "Réponds, clique sur Vérifier, puis note-toi avec les quatre notes. Avec « Nouvelle série », les nombres de certains items changent ; la même série revient à chaque ouverture. Tes réponses restent dans ce navigateur, sur cet appareil.",
        "notion": "Notion",
        "choose": "Choisis une réponse",
    },
    "en": {
        "progress": "{done} of {total} items rated",
        "progress_label": "Progress",
        "restart": "Start over",
        "set_no": "Set {n}",
        "new_set": "New set",
        "restart_confirm": "Click again to erase everything",
        "item": "Item {n} of {total}",
        "your_answer": "Your answer",
        "check": "Check",
        "hint": "Hint",
        "solution": "Show solution",
        "solution_title": "Solution",
        "hint_title": "Hint",
        "fb_ok": "Correct.",
        "fb_partial": "The value is right. Simplify the fraction further, then check again.",
        "fb_wrong": "Not yet. That is not the expected value: reread the question, ask for the hint or try again.",
        "fb_empty": "Type or choose an answer, then click Check.",
        "fb_manual": "No automatic checking for this question: compare with the solution, then rate yourself.",
        "fb_unreadable": "This answer cannot be read as a number or a fraction (examples: 3/4, 1.5).",
        "rate_title": "How did it go? Rate yourself honestly.",
        "rate_group": "Your rating, like Anki's four buttons",
        "ratings": ["Again", "Hard", "Good", "Easy"],
        "criteria": [
            "your answer is wrong, or right by luck, or you could not start",
            "your answer is right, but after a long effort, hesitation or looking at a hint",
            "your answer is right, after a normal amount of thinking",
            "your answer is right straight away, and you could explain it to someone",
        ],
        "rated": "Rating chosen: {rating}",
        "gap_title": "Gap map",
        "gap_intro": "For each topic, the worst rating you gave. Again or Hard: reread the passage shown.",
        "col_notion": "Topic",
        "col_worst": "Worst rating",
        "col_action": "What to do",
        "gap_none": "not rated yet",
        "gap_ok": "nothing to reread",
        "gap_reread": "reread: {hint}",
        "intro": "Answer, click Check, then rate yourself with the four ratings. With New set, some items change their numbers; the same set comes back at every opening. Your answers stay in this browser, on this device.",
        "notion": "Topic",
        "choose": "Choose an answer",
    },
}


# French « vous » (an adult learner): only the strings that address the learner change.
FR_VOUS = {
    "your_answer": "Votre réponse",
    "fb_partial": "La valeur est juste. Simplifiez encore la fraction, puis revérifiez.",
    "fb_wrong": "Pas encore. Ce n'est pas la valeur attendue : relisez l'énoncé, demandez l'indice ou essayez à nouveau.",
    "fb_empty": "Écrivez ou choisissez une réponse, puis cliquez sur Vérifier.",
    "fb_manual": "Pas de correction automatique pour cette question : comparez avec la solution, puis notez-vous.",
    "rate_title": "Comment l'avez-vous trouvé ? Notez-vous honnêtement.",
    "rate_group": "Votre note, comme les quatre boutons d'Anki",
    "criteria": ["votre réponse est fausse, ou juste par hasard, ou vous n'avez pas su démarrer",
                 "votre réponse est juste, mais après un long effort, une hésitation ou en regardant un indice",
                 "votre réponse est juste, après un temps de réflexion normal",
                 "votre réponse est juste tout de suite, et vous sauriez l'expliquer"],
    "gap_intro": "Pour chaque notion, la pire note obtenue. À revoir ou Difficile : relisez le passage indiqué.",
    "intro": "Répondez, cliquez sur Vérifier, puis notez-vous avec les quatre notes. Avec « Nouvelle série », les nombres de certains items changent ; la même série revient à chaque ouverture. Vos réponses restent dans ce navigateur, sur cet appareil.",
    "choose": "Choisissez une réponse",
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
main { max-width:760px; margin:0 auto; padding:24px 20px 64px; }
h1 { font-size:1.7rem; line-height:1.25; margin:0 0 8px; }
h2 { font-size:1.3rem; margin:40px 0 8px; }
h3 { font-size:1.05rem; margin:0 0 6px; }
p { margin:0 0 12px; }
.muted { color:var(--muted); }
.top { position:sticky; top:0; background:#fff; padding:12px 0; border-bottom:1px solid var(--line); z-index:5; }
.bar { height:10px; background:var(--box); border:1px solid var(--line); border-radius:6px; overflow:hidden; margin-top:6px; }
.bar > div { height:100%; background:var(--blue); width:0; transition:width .2s; }
.row { display:flex; gap:12px; align-items:center; justify-content:space-between; flex-wrap:wrap; }
.card { background:var(--box); border-radius:var(--r); padding:18px 20px; margin:20px 0; }
.tag { display:inline-block; font-size:.82rem; color:var(--muted); margin-bottom:6px; }
input[type=text] { font:inherit; width:100%; max-width:320px; padding:9px 11px; border:1px solid #767676; border-radius:8px; background:#fff; color:var(--ink); }
fieldset { border:0; margin:0 0 8px; padding:0; }
legend { padding:0; font-weight:600; }
.choice { display:flex; gap:10px; align-items:flex-start; padding:6px 0; }
.choice input { margin-top:6px; width:18px; height:18px; }
button { font:inherit; cursor:pointer; border-radius:8px; border:1px solid var(--blue); background:#fff; color:var(--blue); padding:8px 14px; }
button.primary { background:var(--blue); color:#fff; }
button[disabled] { border-color:var(--line); color:#6e6e73; cursor:not-allowed; }
button:focus-visible, input:focus-visible { outline:3px solid #1d1d1f; outline-offset:2px; }
.actions { display:flex; gap:10px; flex-wrap:wrap; margin:10px 0; }
.feedback { margin:8px 0; font-weight:600; min-height:1.2em; }
.feedback.ok { color:var(--ok); }
.feedback.bad { color:var(--bad); }
.feedback.neutral { color:var(--ink); }
.box { background:#fff; border:1px solid var(--line); border-radius:var(--r); padding:10px 14px; margin:8px 0; }
.rate { margin-top:14px; border-top:1px solid var(--line); padding-top:12px; }
.rates { display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:10px; margin-top:8px; }
.rates button { text-align:left; display:block; height:100%; }
.rates button b { display:block; }
.rates button span { display:block; font-size:.85rem; color:var(--muted); margin-top:2px; }
.rates button[aria-pressed=true] { background:var(--blue); color:#fff; }
.rates button[aria-pressed=true] span { color:#fff; }
table { border-collapse:collapse; width:100%; background:#fff; border-radius:var(--r); }
th, td { text-align:left; border-bottom:1px solid var(--line); padding:8px 10px; vertical-align:top; }
th { background:var(--box); }
.setbox { display:flex; gap:8px; align-items:center; flex-wrap:wrap; }
.mfallback { font-family:ui-monospace, Menlo, Consolas, monospace; font-size:.95em; }
@media (prefers-reduced-motion: reduce) { .bar > div { transition:none; } }
</style>
</head>
<body>
<main>
<header class="top">
  <div class="row">
    <h1 id="page-title">__TITLE__</h1>
    <span class="setbox"><span id="setno" class="muted" aria-live="polite"></span>
    <button type="button" id="newset"></button>
    <button type="button" id="restart"></button></span>
  </div>
  <div id="progress-text" class="muted" aria-live="polite"></div>
  <div class="bar" role="progressbar" id="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><div id="progressfill"></div></div>
</header>
<p class="muted" id="intro" style="margin-top:14px"></p>
<div id="items"></div>
<section aria-labelledby="gap-title">
  <h2 id="gap-title"></h2>
  <p class="muted" id="gap-intro"></p>
  <table id="gapmap"><thead><tr><th scope="col" id="col-notion"></th><th scope="col" id="col-worst"></th><th scope="col" id="col-action"></th></tr></thead><tbody></tbody></table>
</section>
</main>
<script type="application/json" id="practice-data">__DATA__</script>
<script>
(function () {
"use strict";
var DATA = JSON.parse(document.getElementById("practice-data").textContent);
var T = DATA.i18n, items = DATA.items, notions = DATA.notions;
var KEY = "practice-v1:" + DATA.slug;
var state = loadState();

/* ---------- storage ---------- */
function loadState() {
  try { var s = JSON.parse(localStorage.getItem(KEY)); if (s && s.items) return s; } catch (e) {}
  return { items: {} };
}
function saveState() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} }

/* ---------- math helpers ---------- */
function gcd(a, b) { a = Math.abs(a); b = Math.abs(b); while (b) { var t = a % b; a = b; b = t; } return a || 1; }
function lcm(a, b) { return a / gcd(a, b) * b; }
/* Seeded generator: the numbers depend only on the course, the set number and the item, so the same
   page shows the same exercises at every opening; "New set" moves to the next set. No randomness. */
var SET = 1;
function hash32(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
function mulberry32(a) { return function () { a = (a + 0x6D2B79F5) | 0; var t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
var draw01 = mulberry32(1);
function seedFor(id) { draw01 = mulberry32(hash32(DATA.seed + "|" + SET + "|" + id)); }
function rnd(lo, hi) { return lo + Math.floor(draw01() * (hi - lo + 1)); }
function frac(n, d) {
  if (d === 1) return String(n);
  return (n < 0 ? "-" : "") + "\\dfrac{" + Math.abs(n) + "}{" + d + "}";
}
function par(n) { return n < 0 ? "(" + n + ")" : String(n); }

/* ---------- generators (declarative, no code from the JSON) ---------- */
function twoDens(p) {
  var dmax = p.den_max || 12, dmin = Math.min(p.den_min || 2, dmax - 1);
  var d1 = rnd(dmin, dmax), d2 = d1;
  if (!p.same_den) { var guard = 0; while (d2 === d1 && guard++ < 50) d2 = rnd(dmin, dmax); }
  return [d1, d2];
}
var GEN = {
  fraction_add: function (p) {
    var ds = twoDens(p), d1 = ds[0], d2 = ds[1], n1 = rnd(1, d1 - 1), n2 = rnd(1, d2 - 1);
    var L = lcm(d1, d2), a2 = n1 * (L / d1), b2 = n2 * (L / d2), s = a2 + b2, g = gcd(s, L);
    return { vars: { a: frac(n1, d1), b: frac(n2, d2), ans: frac(s / g, L / g), den: String(L),
                     a_conv: frac(a2, L), b_conv: frac(b2, L), sum_raw: frac(s, L) },
             answer: (s / g) + "/" + (L / g) };
  },
  fraction_sub: function (p) {
    var ds = twoDens(p), d1 = ds[0], d2 = ds[1], n1, n2, L, a2, b2, tries = 0;
    do { n1 = rnd(1, d1 - 1); n2 = rnd(1, d2 - 1); L = lcm(d1, d2); a2 = n1 * (L / d1); b2 = n2 * (L / d2); tries++; }
    while (a2 === b2 && tries < 50);
    if (a2 < b2) { var t = n1; n1 = n2; n2 = t; t = d1; d1 = d2; d2 = t; t = a2; a2 = b2; b2 = t; }
    var s = a2 - b2, g = gcd(s, L);
    return { vars: { a: frac(n1, d1), b: frac(n2, d2), ans: frac(s / g, L / g), den: String(L),
                     a_conv: frac(a2, L), b_conv: frac(b2, L), sum_raw: frac(s, L) },
             answer: (s / g) + "/" + (L / g) };
  },
  fraction_mul: function (p) {
    var dmax = p.den_max || 9, dmin = Math.min(p.den_min || 2, dmax - 1);
    var d1 = rnd(dmin, dmax), d2 = rnd(dmin, dmax), n1 = rnd(1, d1 - 1), n2 = rnd(1, d2 - 1);
    var n = n1 * n2, d = d1 * d2, g = gcd(n, d);
    return { vars: { a: frac(n1, d1), b: frac(n2, d2), ans: frac(n / g, d / g), prod_raw: frac(n, d) },
             answer: (n / g) + "/" + (d / g) };
  },
  integer_range: function (p) {
    var lo = p.min === undefined ? -10 : p.min, hi = p.max === undefined ? 10 : p.max, op = p.op || "add";
    var a = rnd(lo, hi), b = rnd(lo, hi), ans, sym;
    if (op === "mul") { var g = 0; while (b === 0 && g++ < 20) b = rnd(lo, hi); ans = a * b; sym = "\\times"; }
    else if (op === "sub") { ans = a - b; sym = "-"; }
    else { ans = a + b; sym = "+"; }
    return { vars: { a: par(a), b: par(b), op: sym, ans: String(ans) }, answer: ans };
  },
  proportion: function (p) {
    var mx = p.max || 10, a = rnd(2, mx), k = rnd(2, 5), b = rnd(2, 12);
    return { vars: { a: String(a), b: String(b), c: String(a * k), ans: String(b * k) }, answer: b * k };
  },
  discount: function (p) {
    var r = rnd(p.rate_min || 2, Math.max(p.rate_min || 2, p.rate_max || 10)), n = rnd(1, p.years_max || 10);
    var A = rnd(10, Math.max(10, Math.floor((p.amount_max || 10000) / 10))) * 10, f = Math.pow(1 + r / 100, n);
    var ans = cents(p.to === "future" ? A * f : A / f);
    return { vars: { amount: money(A, 0), rate: String(r), years: String(n), factor: money(f, 6), ans: money(ans, 2) }, answer: ans };
  },
  npv_annuity: function (p) {
    var r = rnd(p.rate_min || 2, Math.max(p.rate_min || 2, p.rate_max || 10)), n = rnd(2, p.years_max || 10);
    var I = rnd(10, Math.max(10, Math.floor((p.amount_max || 10000) / 10))) * 10;
    var a = (1 - Math.pow(1 + r / 100, -n)) / (r / 100);
    var C = Math.max(10, Math.round(I / a * (1 + rnd(-15, 15) / 100) / 10) * 10);
    var ans = cents(-I + C * a);
    return { vars: { invest: money(I, 0), flow: money(C, 0), years: String(n), rate: String(r), factor: money(a, 6), ans: money(ans, 2) }, answer: ans };
  }
};
function cents(x) { return Math.round(x * 100) / 100; }
/* A number written in the page's language: "1 687,30" in French, "1,687.30" in English. */
function money(x, d) {
  var s = Math.abs(x).toFixed(d), parts = s.split("."), fr = DATA.lang === "fr";
  var whole = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, fr ? "\u202f" : ",");
  return (x < 0 ? "\u2212" : "") + whole + (parts[1] ? (fr ? "," : ".") + parts[1] : "");
}
function fill(text, vars) {
  return String(text).replace(/\{([a-z_0-9]+)\}/gi, function (m, k) { return vars && vars[k] !== undefined ? vars[k] : m; });
}

/* ---------- rich text and math ---------- */
var usedFallback = false;
function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
function plain(tex) {
  var s = tex, prev;
  do { prev = s; s = s.replace(/\\d?frac\{([^{}]*)\}\{([^{}]*)\}/g, "$1/$2"); } while (s !== prev);
  return s.replace(/\\times/g, "\u00d7").replace(/\\neq/g, "\u2260").replace(/\\approx/g, "\u2248")
    .replace(/\\cdot/g, "\u00b7").replace(/\\leq?/g, "\u2264").replace(/\\geq?/g, "\u2265")
    .replace(/\\boxed\{[^{}]*\}/g, "[ ]").replace(/\\(left|right|,|;|!|phantom\{0\})/g, "")
    .replace(/\{,\}/g, ",").replace(/[{}]/g, "");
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

/* ---------- answer checking ---------- */
function parseNum(raw) {
  var s = String(raw).replace(/\u2212/g, "-").replace(/\s+/g, " ").trim(), m;
  s = s.replace(/^[\u20ac$\u00a3] ?| ?(?:[\u20ac$\u00a3%]|EUR)$/g, "");  /* "12 %", "1 687,30 \u20ac" */
  if (/^[+-]?\d{1,3}(?: \d{3})+(?:[.,]\d+)?$/.test(s)) s = s.replace(/ /g, "");  /* thousands: "1 687,30" */
  if (!s) return null;
  if ((m = /^([+-]?)(\d+) (\d+) ?\/ ?(\d+)$/.exec(s))) {
    var w = +m[2], n = +m[3], d = +m[4]; if (!d) return null;
    var sg = m[1] === "-" ? -1 : 1;
    return { n: sg * (w * d + n), d: d, lit: true, simple: gcd(n, d) === 1 };
  }
  if ((m = /^([+-]?\d+) ?\/ ?(\d+)$/.exec(s))) {
    var nn = +m[1], dd = +m[2]; if (!dd) return null;
    return { n: nn, d: dd, lit: true, simple: gcd(nn, dd) === 1 };
  }
  if ((m = /^([+-]?)(\d+)(?:[.,](\d+))?$/.exec(s))) {
    var dec = m[3] || "", den = Math.pow(10, dec.length), num = +(m[2] + dec);
    return { n: (m[1] === "-" ? -1 : 1) * num, d: den, lit: false, simple: true };
  }
  return null;
}
function norm(s) {
  return String(s).normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/\s+/g, " ").trim();
}
function check(it, st, raw) {
  var ans = st.answer;
  if (it.type === "choice") {
    if (raw === "" || raw === null) return "empty";
    return it.choices[+raw] === ans ? "correct" : "wrong";
  }
  if (it.type === "text") {
    if (String(raw).trim() === "") return "empty";
    var list = Array.isArray(ans) ? ans : (ans === null || ans === undefined || ans === "" ? [] : [ans]);
    if (!list.length) return "manual";
    var r = norm(raw);
    for (var i = 0; i < list.length; i++) { if (norm(list[i]) === r) return "correct"; }
    return "wrong";
  }
  if (String(raw).trim() === "") return "empty";
  var got = parseNum(raw), want = parseNum(ans);
  if (!got || !want) return "unreadable";
  if (it.type === "numeric") {
    var tol = it.tolerance || 0;
    return Math.abs(got.n / got.d - want.n / want.d) <= tol + 1e-9 ? "correct" : "wrong";
  }
  if (got.n * want.d !== want.n * got.d) return "wrong";
  if (it.simplify && got.lit && !got.simple) return "partial";
  return "correct";
}

/* ---------- state per item ---------- */
function ensure(it) {
  var st = state.items[it.id];
  if (!st) {
    st = { attempts: 0, input: "", status: "", hint: false, solution: false, rating: 0 };
    state.items[it.id] = st;
  }
  if (it.generator) {
    if (st.set !== SET) {  /* another set was answered before: start this item afresh */
      st.attempts = 0; st.input = ""; st.status = ""; st.hint = false; st.solution = false; st.set = SET;
    }
    seedFor(it.id);
    var g = GEN[it.generator.kind](it.generator);
    st.vars = g.vars; st.answer = g.answer;
  } else { st.vars = {}; st.answer = it.answer; }
  return st;
}

/* ---------- build the page ---------- */
var restartTimer = null;
function el(tag, cls, html) {
  var e = document.createElement(tag);
  if (cls) e.className = cls;
  if (html !== undefined) e.innerHTML = html;
  return e;
}
function notionOf(id) { for (var i = 0; i < notions.length; i++) if (notions[i].id === id) return notions[i]; return null; }
function t(key, vars) { return fill(T[key], vars); }

function buildCard(it, idx) {
  var st = ensure(it), nt = notionOf(it.notion), id = it.id;
  var card = el("section", "card"); card.dataset.id = id; card.setAttribute("aria-labelledby", "h-" + id);
  card.appendChild(el("div", "tag", esc(T.notion) + " : " + esc(nt ? nt.label : it.notion)));
  var h = el("h3", "", esc(t("item", { n: idx + 1, total: items.length }))); h.id = "h-" + id; card.appendChild(h);
  var prompt = el("p", "", rich(fill(it.prompt, st.vars))); prompt.id = "p-" + id; card.appendChild(prompt);

  var input = null, radios = [];
  if (it.type === "choice") {
    var fs = el("fieldset"); var lg = el("legend", "muted", esc(T.choose)); fs.appendChild(lg);
    it.choices.forEach(function (c, k) {
      var lab = el("label", "choice"), r = document.createElement("input");
      r.type = "radio"; r.name = "c-" + id; r.value = String(k);
      if (String(st.input) === String(k) && st.input !== "") r.checked = true;
      lab.appendChild(r); lab.appendChild(el("span", "", rich(fill(c, st.vars))));
      fs.appendChild(lab); radios.push(r);
    });
    card.appendChild(fs);
  } else {
    var wrap = el("div"); var lab2 = el("label", "muted", esc(T.your_answer));
    input = document.createElement("input"); input.type = "text"; input.className = "answer";
    input.id = "a-" + id; lab2.htmlFor = input.id; input.autocomplete = "off"; input.spellcheck = false;
    input.setAttribute("aria-describedby", "p-" + id); input.value = st.input || "";
    wrap.appendChild(lab2); wrap.appendChild(el("br")); wrap.appendChild(input); card.appendChild(wrap);
  }

  var actions = el("div", "actions");
  var bCheck = el("button", "primary check", esc(T.check)); bCheck.type = "button";
  var bHint = el("button", "hintbtn", esc(T.hint)); bHint.type = "button";
  var bSol = el("button", "solbtn", esc(T.solution)); bSol.type = "button";
  actions.appendChild(bCheck); actions.appendChild(bHint); actions.appendChild(bSol); card.appendChild(actions);

  var fb = el("div", "feedback"); fb.setAttribute("role", "status"); fb.setAttribute("aria-live", "polite"); card.appendChild(fb);
  var hintBox = el("div", "box hintbox"); card.appendChild(hintBox);
  var solBox = el("div", "box solbox"); card.appendChild(solBox);

  var rate = el("div", "rate"); rate.appendChild(el("p", "", "<strong>" + esc(T.rate_title) + "</strong>"));
  var grp = el("div", "rates"); grp.setAttribute("role", "group"); grp.setAttribute("aria-label", T.rate_group);
  var rbtns = [];
  for (var k = 1; k <= 4; k++) {
    var b = el("button", "rate-btn", "<b>" + esc(T.ratings[k - 1]) + "</b><span>" + esc(T.criteria[k - 1]) + "</span>");
    b.type = "button"; b.dataset.rating = String(k); grp.appendChild(b); rbtns.push(b);
  }
  rate.appendChild(grp); card.appendChild(rate);

  function refresh() {
    var s = state.items[id];
    bSol.disabled = s.attempts < 1;
    bSol.setAttribute("aria-disabled", s.attempts < 1 ? "true" : "false");
    hintBox.hidden = !s.hint; solBox.hidden = !s.solution;
    hintBox.innerHTML = "<strong>" + esc(T.hint_title) + ".</strong> " + rich(fill(it.hint, s.vars));
    solBox.innerHTML = "<strong>" + esc(T.solution_title) + ".</strong> " + rich(fill(it.solution, s.vars));
    var map = { correct: ["ok", "fb_ok"], partial: ["neutral", "fb_partial"], wrong: ["bad", "fb_wrong"],
                empty: ["neutral", "fb_empty"], manual: ["neutral", "fb_manual"], unreadable: ["neutral", "fb_unreadable"] };
    var m = map[s.status];
    fb.className = "feedback " + (m ? m[0] : "");
    fb.textContent = m ? (m[0] === "ok" ? "\u2713 " : m[0] === "bad" ? "\u2717 " : "") + T[m[1]] : "";
    rate.hidden = s.attempts < 1;
    rbtns.forEach(function (b) { b.setAttribute("aria-pressed", String(+b.dataset.rating === s.rating)); });
  }
  function currentRaw() {
    if (it.type === "choice") { for (var q = 0; q < radios.length; q++) if (radios[q].checked) return radios[q].value; return ""; }
    return input.value;
  }
  function doCheck() {
    var s = state.items[id], raw = currentRaw();
    s.input = raw; s.status = check(it, s, raw);
    if (s.status !== "empty") s.attempts += 1;
    saveState(); refresh(); updateSummary();
  }
  bCheck.addEventListener("click", doCheck);
  if (input) input.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); doCheck(); } });
  bHint.addEventListener("click", function () { var s = state.items[id]; s.hint = !s.hint; saveState(); refresh(); });
  bSol.addEventListener("click", function () { var s = state.items[id]; if (s.attempts < 1) return; s.solution = !s.solution; saveState(); refresh(); });
  rbtns.forEach(function (b) {
    b.addEventListener("click", function () { var s = state.items[id]; s.rating = +b.dataset.rating; saveState(); refresh(); updateSummary(); });
  });
  refresh();
  return card;
}

function updateSummary() {
  var done = 0;
  items.forEach(function (it) { if (state.items[it.id] && state.items[it.id].rating) done++; });
  var pct = Math.round(100 * done / items.length);
  document.getElementById("progress-text").textContent = t("progress", { done: done, total: items.length });
  var bar = document.getElementById("progressbar");
  bar.setAttribute("aria-valuenow", String(pct)); bar.setAttribute("aria-label", T.progress_label);
  document.getElementById("progressfill").style.width = pct + "%";
  var tb = document.querySelector("#gapmap tbody"); tb.innerHTML = "";
  notions.forEach(function (n) {
    var worst = 0;
    items.forEach(function (it) {
      if (it.notion !== n.id) return;
      var r = state.items[it.id] ? state.items[it.id].rating : 0;
      if (r && (!worst || r < worst)) worst = r;
    });
    var tr = document.createElement("tr"); tr.dataset.notion = n.id;
    var c1 = el("td", "", esc(n.label)), c2 = el("td", "gap-note"), c3 = el("td", "gap-action");
    c2.dataset.worst = String(worst);
    if (!worst) { c2.textContent = T.gap_none; c3.textContent = ""; }
    else {
      c2.textContent = T.ratings[worst - 1];
      c3.textContent = worst <= 2 ? t("gap_reread", { hint: n.anchor_hint }) : T.gap_ok;
    }
    tr.appendChild(c1); tr.appendChild(c2); tr.appendChild(c3); tb.appendChild(tr);
  });
}

function buildAll() {
  usedFallback = false;
  var box = document.getElementById("items"); box.innerHTML = "";
  items.forEach(function (it, i) { box.appendChild(buildCard(it, i)); });
  updateSummary();
}

function init() {
  document.getElementById("intro").textContent = T.intro;
  document.getElementById("gap-title").textContent = T.gap_title;
  document.getElementById("gap-intro").textContent = T.gap_intro;
  document.getElementById("col-notion").textContent = T.col_notion;
  document.getElementById("col-worst").textContent = T.col_worst;
  document.getElementById("col-action").textContent = T.col_action;
  var sn = document.getElementById("setno"), nb = document.getElementById("newset");
  function showSet() { sn.textContent = fill(T.set_no, { n: SET }); }
  nb.textContent = T.new_set; showSet();
  nb.addEventListener("click", function () { SET += 1; showSet(); buildAll(); });
  var rb = document.getElementById("restart"); rb.textContent = T.restart;
  rb.addEventListener("click", function () {
    if (!restartTimer) {
      rb.textContent = T.restart_confirm;
      restartTimer = setTimeout(function () { restartTimer = null; rb.textContent = T.restart; }, 4000);
      return;
    }
    clearTimeout(restartTimer); restartTimer = null; rb.textContent = T.restart;
    state = { items: {} }; saveState(); buildAll(); window.scrollTo(0, 0);
  });
  buildAll();
  window.addEventListener("load", function () { if (usedFallback && window.katex) buildAll(); });
}
if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
</script>
</body>
</html>
"""


def slugify(text):
    text = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return text or "practice"


def validate_spec(spec):
    """Return a list of error strings (empty when the spec is valid)."""
    errs = []
    if not isinstance(spec, dict):
        return ["the JSON root must be an object"]
    if not isinstance(spec.get("title"), str) or not spec["title"].strip():
        errs.append("title: non-empty string required")
    if spec.get("lang") not in I18N:
        errs.append("lang: must be 'fr' or 'en'")
    if spec.get("address") not in (None, "tu", "vous"):
        errs.append("address: must be 'tu' or 'vous' (French only; 'vous' for an adult learner)")
    notions = spec.get("notions")
    ids = set()
    if not isinstance(notions, list) or not notions:
        errs.append("notions: non-empty list required")
        notions = []
    for n in notions:
        if not isinstance(n, dict) or not all(isinstance(n.get(k), str) and n.get(k) for k in ("id", "label", "anchor_hint")):
            errs.append("notion needs non-empty id, label, anchor_hint: %r" % (n,))
            continue
        if n["id"] in ids:
            errs.append("duplicate notion id: " + n["id"])
        ids.add(n["id"])
    items = spec.get("items")
    if not isinstance(items, list) or not items:
        errs.append("items: non-empty list required")
        items = []
    seen = set()
    for it in items:
        if not isinstance(it, dict):
            errs.append("item must be an object: %r" % (it,))
            continue
        iid = it.get("id")
        where = "item %s" % iid
        if not isinstance(iid, str) or not iid:
            errs.append("item without id")
            continue
        if iid in seen:
            errs.append("duplicate item id: " + iid)
        seen.add(iid)
        if it.get("notion") not in ids:
            errs.append("%s: unknown notion %r" % (where, it.get("notion")))
        if it.get("type") not in TYPES:
            errs.append("%s: type must be one of %s" % (where, "/".join(TYPES)))
        for k in ("prompt", "hint", "solution"):
            if not isinstance(it.get(k), str) or not it[k].strip():
                errs.append("%s: %s must be a non-empty string" % (where, k))
        gen = it.get("generator")
        if gen is not None:
            errs.extend(validate_generator(where, gen, it.get("type")))
        ans = it.get("answer")
        if it.get("type") == "choice":
            ch = it.get("choices")
            if not isinstance(ch, list) or len(ch) < 2 or not all(isinstance(c, str) for c in ch):
                errs.append("%s: choices must be a list of at least 2 strings" % where)
            elif ans not in ch:
                errs.append("%s: answer must be one of the choices" % where)
            if gen is not None:
                errs.append("%s: generators are not supported on choice items" % where)
        elif gen is None:
            if it.get("type") in ("numeric", "fraction"):
                if not isinstance(ans, (str, int, float)) or isinstance(ans, bool) or not parse_number(ans):
                    errs.append("%s: answer must be a number or an 'n/d' fraction, got %r" % (where, ans))
            elif it.get("type") == "text":
                ok = ans is None or isinstance(ans, str) or (isinstance(ans, list) and all(isinstance(a, str) for a in ans))
                if not ok:
                    errs.append("%s: text answer must be a string, a list of strings or null" % where)
        if "tolerance" in it and not isinstance(it["tolerance"], (int, float)):
            errs.append("%s: tolerance must be a number" % where)
    return errs


def parse_number(value):
    """True when value reads as an integer, decimal or fraction (mirrors the page)."""
    s = str(value).replace(",", ".").strip()
    return bool(re.fullmatch(r"[+-]?\d+(\.\d+)?", s) or re.fullmatch(r"[+-]?\d+\s*/\s*[1-9]\d*", s))


def validate_generator(where, gen, item_type):
    errs = []
    if not isinstance(gen, dict) or gen.get("kind") not in GENERATORS:
        return ["%s: generator.kind must be one of %s" % (where, ", ".join(sorted(GENERATORS)))]
    kind = gen["kind"]
    if item_type not in ("fraction", "numeric"):
        errs.append("%s: generators need a fraction or numeric item" % where)
    allowed = dict(GENERATORS[kind])
    for k, v in gen.items():
        if k == "kind":
            continue
        if k in BOOL_PARAMS.get(kind, ()):
            if not isinstance(v, bool):
                errs.append("%s: generator.%s must be true or false" % (where, k))
        elif k in ENUM_PARAMS.get(kind, {}):
            if v not in ENUM_PARAMS[kind][k]:
                errs.append("%s: generator.%s must be one of %s" % (where, k, ENUM_PARAMS[kind][k]))
        elif k in allowed:
            lo, hi = allowed[k]
            if not isinstance(v, int) or isinstance(v, bool) or not lo <= v <= hi:
                errs.append("%s: generator.%s must be an integer in [%d, %d]" % (where, k, lo, hi))
        else:
            errs.append("%s: unknown generator parameter %r for %s" % (where, k, kind))
    if kind == "integer_range" and gen.get("min", -10) > gen.get("max", 10):
        errs.append("%s: generator.min must not exceed max" % where)
    if "den_min" in gen and "den_max" in gen and gen["den_min"] >= gen["den_max"]:
        errs.append("%s: generator.den_min must be below den_max" % where)
    return errs


def page_code(spec, template=None):
    """The page's own code, without the JSON data and the pinned library: what page_guard reads."""
    html = (template or HTML_TEMPLATE).replace("__LANG__", spec["lang"]).replace("__TITLE__", "")
    return html.replace("__KATEX_TAGS__", "").replace("__DATA__", "")


def build_html(spec, skin=None, template=None):
    lang = spec["lang"]
    data = {
        "slug": slugify(spec["title"]),
        "seed": str(spec.get("course_id") or slugify(spec["title"])),
        "lang": lang,
        "i18n": labels(lang, spec.get("address")),
        "notions": spec["notions"],
        "items": spec["items"],
    }
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    title = (spec["title"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
    html = template or HTML_TEMPLATE
    for key, val in (("__LANG__", lang), ("__TITLE__", title)):
        html = html.replace(key, val)
    html = html.replace("</head>", skins.html_override(skin) + ("\n" if skins.html_override(skin) else "") + "</head>", 1)
    return html.replace("__KATEX_TAGS__", cdn_assets.katex_tags(defer=True)).replace("__DATA__", blob)


def build(practice_path, out_path, skin=None, template=None):
    """Build the page; return (exit_code, message)."""
    try:
        spec = json.loads(Path(practice_path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return 2, "cannot read %s: %s" % (practice_path, exc)
    errs = validate_spec(spec)
    if errs:
        return 1, "invalid practice.json:\n  - " + "\n  - ".join(errs)
    try:
        skin = skins.resolve(skin or spec.get("skin"))
    except skins.SkinError as exc:
        return 1, "invalid practice.json: %s" % exc
    guard = page_guard.problems(page_code(spec, template))
    if guard:
        return 1, "page refused:\n  - " + "\n  - ".join(guard)
    try:
        out = Path(out_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(build_html(spec, skin, template), encoding="utf-8")
    except OSError as exc:
        return 2, "cannot write %s: %s" % (out_path, exc)
    return 0, "wrote %s (%d items, %d notions)" % (out_path, len(spec["items"]), len(spec["notions"]))


# ---------------------------------------------------------------- autotest

def static_checks(html_path, spec):
    problems = []
    html = Path(html_path).read_text(encoding="utf-8")
    # the inline copies of the pinned libraries (offline mode) are checked by hash, not scanned
    for url in re.findall(r"https?://[^\s\"'<>)]+", page_guard.strip_pinned(html)):
        if not url.startswith(CDN_PREFIX):
            problems.append("external URL: " + url)
    if not cdn_assets.offline_dir():
        problems += cdn_assets.check_page_sri(html)
        if html.count('integrity="sha384-') != 2:
            problems.append("expected an integrity hash on the KaTeX stylesheet and script")
    if html.count("<html") != 1:
        problems.append("not a single HTML document")
    if re.search(r"<link[^>]+href=\"(?!https://cdn\.jsdelivr\.net)[^\"]*\.css", html):
        problems.append("external stylesheet")
    if re.search(r"<script[^>]+src=\"(?!https://cdn\.jsdelivr\.net)", html):
        problems.append("external script")
    for label in I18N[spec["lang"]]["ratings"]:
        if "<b>" not in html or label not in html:
            problems.append("rating label missing: " + label)
    if 'id="practice-data"' not in html:
        problems.append("embedded JSON missing")
    else:
        blob = re.search(r'id="practice-data">(.*?)</script>', html, re.S).group(1)
        try:
            data = json.loads(blob.replace("<\\/", "</"))
            if [i["id"] for i in data["items"]] != [i["id"] for i in spec["items"]]:
                problems.append("embedded items differ from the spec")
        except ValueError:
            problems.append("embedded JSON is not valid")
    for kind in GENERATORS:
        if not re.search(r"\b%s:\s*function" % kind, html):
            problems.append("generator %s registered but missing from the page script" % kind)
    return problems




def finance_checks(tmp):
    """The finance generators: the numbers shown agree with the answer, in French writing."""
    spec = {"title": "Finance", "lang": "fr", "course_id": "finance-test",
            "notions": [{"id": "n1", "label": "Actualiser", "anchor_hint": "notion 1"}],
            "items": [{"id": "d%d" % k, "notion": "n1", "type": "numeric", "tolerance": 0.01,
                       "prompt": "{amount}|{rate}|{years}|{ans}", "answer": 0, "hint": "h", "solution": "{ans}",
                       "generator": {"kind": "discount", "to": to, "amount_max": 100000}}
                      for k, to in enumerate(("present", "future", "present"))]
            + [{"id": "v%d" % k, "notion": "n1", "type": "numeric", "tolerance": 0.05,
                "prompt": "{invest}|{flow}|{years}|{rate}|{ans}", "answer": 0, "hint": "h", "solution": "{ans}",
                "generator": {"kind": "npv_annuity", "amount_max": 50000}} for k in range(3)]}
    errs = validate_spec(spec)
    if errs:
        return ["finance spec refused: %s" % errs]
    src, out = tmp / "finance.json", tmp / "finance.html"
    src.write_text(json.dumps(spec), encoding="utf-8")
    code, msg = build(src, out)
    if code:
        return ["finance page: %s" % msg]
    from playwright.sync_api import sync_playwright

    def num(s):
        return float(s.replace("\u202f", "").replace("\u2212", "-").replace(",", "."))
    problems = []
    with sync_playwright() as p:
        browser = None
        for opts in ({"channel": "chrome"}, {}, {"executable_path": _chromium_path()}):
            try:
                browser = p.chromium.launch(**opts)
                break
            except Exception:  # noqa: PERF203
                continue
        if browser is None:
            return []
        page = browser.new_page()
        page.goto(out.resolve().as_uri(), wait_until="load")
        for it in spec["items"]:
            parts = page.locator("#p-" + it["id"]).inner_text().split("|")
            if it["id"][0] == "d":
                amount, r, n, ans = num(parts[0]), int(parts[1]), int(parts[2]), num(parts[3])
                f = (1 + r / 100) ** n
                want = amount * f if it["generator"]["to"] == "future" else amount / f
                if "\u202f" not in parts[0] and amount >= 1000 or "." in parts[3]:
                    problems.append("discount: not written the French way: %r" % parts)
            else:
                invest, flow, n, r, ans = num(parts[0]), num(parts[1]), int(parts[2]), int(parts[3]), num(parts[4])
                want = -invest + flow * (1 - (1 + r / 100) ** -n) / (r / 100)
            if abs(ans - round(want, 2)) > 0.006:
                problems.append("%s: %s shows %s, the computation gives %.2f" % (it["generator"]["kind"], it["id"], parts, want))
            card = page.locator('section.card[data-id="%s"]' % it["id"])
            card.locator("input.answer").fill(parts[-1])
            card.locator("button.check").click()
            if "\u2713" not in card.locator(".feedback").inner_text():
                problems.append("%s: its own answer %r was not accepted" % (it["id"], parts[-1]))
        browser.close()
    return problems


def _js_function(name):
    """The source of one top-level function of the page script (the page wraps them, so a test cannot call them)."""
    import re
    one_line = re.search(r"\nfunction %s\(.*}\n" % name, HTML_TEMPLATE)
    return (one_line or re.search(r"\nfunction %s\(.*?\n}\n" % name, HTML_TEMPLATE, re.S)).group(0)

def _chromium_path():
    """A Chromium that Playwright did not download itself (TC_CHROMIUM wins)."""
    import glob
    import os
    found = sorted(glob.glob(os.path.join(os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers"), "chromium-*", "chrome-*", "chrome")))
    return os.environ.get("TC_CHROMIUM") or (found[-1] if found else "/opt/pw-browsers/chromium")

def browser_checks(html_path, spec):
    """Drive the page with Playwright. Return (problems, note)."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return [], "Playwright not available: browser checks skipped"
    problems = []
    url = Path(html_path).resolve().as_uri()
    rate_labels = I18N[spec["lang"]]["ratings"]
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
            for raw, want in (("1 687,30", 168730), ("1\u00a0687,30 \u20ac", 168730), ("12 %", 12), ("2 3/4", 11)):
                got = page.evaluate("(r) => { %s %s var x = parseNum(r); return x && x.n; }" % (_js_function("gcd"), _js_function("parseNum")), raw)
                if got != want:
                    problems.append("parseNum(%r) gave %r, not %r" % (raw, got, want))
            card = lambda i: page.locator('section.card[data-id="%s"]' % i)

            # right answer on the first fraction item
            first = spec["items"][0]
            card(first["id"]).locator("input.answer").fill(str(first["answer"]))
            card(first["id"]).locator("button.check").click()
            if "\u2713" not in card(first["id"]).locator(".feedback").inner_text():
                problems.append("a right answer was not accepted on " + first["id"])
            card(first["id"]).locator('button.rate-btn[data-rating="3"]').click()

            # wrong answer on the first choice item
            ch = next(i for i in spec["items"] if i["type"] == "choice")
            wrong = next(k for k, c in enumerate(ch["choices"]) if c != ch["answer"])
            card(ch["id"]).locator('input[type=radio][value="%d"]' % wrong).check()
            card(ch["id"]).locator("button.check").click()
            if "\u2717" not in card(ch["id"]).locator(".feedback").inner_text():
                problems.append("a wrong answer was not flagged on " + ch["id"])
            card(ch["id"]).locator('button.rate-btn[data-rating="1"]').click()

            # gap map: worst rating per notion
            def gap(nid):
                return page.locator('#gapmap tr[data-notion="%s"]' % nid)
            if gap(first["notion"]).locator(".gap-note").inner_text() != rate_labels[2]:
                problems.append("gap map: expected %s for %s" % (rate_labels[2], first["notion"]))
            if gap(ch["notion"]).locator(".gap-note").inner_text() != rate_labels[0]:
                problems.append("gap map: expected %s for %s" % (rate_labels[0], ch["notion"]))
            hint = next(n["anchor_hint"] for n in spec["notions"] if n["id"] == ch["notion"])
            if hint not in gap(ch["notion"]).locator(".gap-action").inner_text():
                problems.append("gap map: anchor_hint not shown for " + ch["notion"])
            if "2" not in page.locator("#progress-text").inner_text():
                problems.append("progress not updated")

            # generated item: right answer, then an unsimplified form
            gen_item = next((i for i in spec["items"] if i.get("generator")), None)
            if gen_item:
                st = page.evaluate("JSON.parse(localStorage.getItem(Object.keys(localStorage)[0])).items[%s]" % json.dumps(gen_item["id"]))
                n, d = [int(x) for x in str(st["answer"]).split("/")]
                if d != 1 and gen_item.get("simplify"):
                    card(gen_item["id"]).locator("input.answer").fill("%d/%d" % (n * 2, d * 2))
                    card(gen_item["id"]).locator("button.check").click()
                    if "implif" not in card(gen_item["id"]).locator(".feedback").inner_text():
                        problems.append("unsimplified fraction did not trigger the simplify message")
                card(gen_item["id"]).locator("input.answer").fill("%d/%d" % (n, d))
                card(gen_item["id"]).locator("button.check").click()
                if "\u2713" not in card(gen_item["id"]).locator(".feedback").inner_text():
                    problems.append("generated item: right answer not accepted")

            # persistence
            page.reload(wait_until="load")
            pressed = card(first["id"]).locator('button.rate-btn[data-rating="3"]').get_attribute("aria-pressed")
            if pressed != "true":
                problems.append("rating not restored after reload")

            # seeded sets: same numbers at every opening, "New set" changes them, set 2 is stable too
            if gen_item:
                prompt = lambda: card(gen_item["id"]).locator("#p-" + gen_item["id"]).inner_text()
                set1 = prompt()
                page.reload(wait_until="load")
                if prompt() != set1:
                    problems.append("a generated item changed on reopening (set 1)")
                page.locator("#newset").click()
                set2 = prompt()
                if "2" not in page.locator("#setno").inner_text():
                    problems.append("New set did not show set 2")
                if set2 == set1:
                    problems.append("New set did not change the generated numbers")
                page.reload(wait_until="load")
                page.locator("#newset").click()
                if prompt() != set2:
                    problems.append("set 2 is not the same at every opening")

            # fallback rendering without KaTeX (online pages only: offline, KaTeX is in the page)
            if not cdn_assets.offline_dir():
                page2 = ctx.new_page()
                page2.route(re.compile(r".*cdn\.jsdelivr\.net.*"), lambda r: r.abort())
                page2.goto(url, wait_until="load")
                text = page2.locator("#items").inner_text()
                if "\\dfrac" in text or "\\frac" in text:
                    problems.append("fallback shows raw LaTeX when KaTeX is unavailable")
                if "/" not in text:
                    problems.append("fallback shows no readable fractions")

            real = [e for e in errors if "jsdelivr" not in e and "Failed to load resource" not in e and "ERR_" not in e]
            if real:
                problems.append("console errors: %s" % real[:3])
            page.screenshot(path=str(Path(html_path).with_suffix(".png")), full_page=True)
        finally:
            browser.close()
    return problems, "browser checks ran"


def autotest():
    example = Path(__file__).resolve().parent.parent / "examples" / "fractions-fr" / "Components" / "practice.json"
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "practice.html"
        code, msg = build(example, out)
        print(msg)
        if code:
            return code
        spec = json.loads(example.read_text(encoding="utf-8"))
        problems = static_checks(out, spec)
        # Deterministic: same JSON, same file; a trapped template is refused; skins apply.
        again = Path(tmp) / "again.html"
        build(example, again)
        if again.read_bytes() != out.read_bytes():
            problems.append("two builds of the same JSON differ")
        for trap in ("var x = Math.random();", "fetch('https://example.org/');", "window.claude.complete('x');"):
            code_t, msg_t = build(example, Path(tmp) / "trap.html", template=HTML_TEMPLATE.replace("</script>\n</body>", trap + "\n</script>\n</body>"))
            if code_t != 1 or "refused" not in msg_t:
                problems.append("a page holding %r was not refused" % trap)
        if "Math.random" in HTML_TEMPLATE or "mulberry32" not in HTML_TEMPLATE:
            problems.append("the page must use its seeded generator, not Math.random")
        for name in skins.available():
            sk = Path(tmp) / ("skin-%s.html" % name)
            code_s, msg_s = build(example, sk, name)
            if code_s:
                problems.append("skin %s: %s" % (name, msg_s))
            elif name != skins.HTML_BASE and ('id="skin-%s"' % name) not in sk.read_text(encoding="utf-8"):
                problems.append("skin %s: not applied" % name)
        if build(example, Path(tmp) / "nope.html", "nope")[0] != 1:
            problems.append("an unknown skin was accepted")
        for bad in ({"title": "x", "lang": "fr", "notions": [], "items": []},):
            if not validate_spec(bad):
                problems.append("validator accepted an empty spec")
        bp, note = browser_checks(out, spec)
        problems += bp
        if "ran" in note:
            problems += finance_checks(Path(tmp))
        print(note)
        shot = out.with_suffix(".png")
        if shot.exists():
            import os
            keep = os.environ.get("PRACTICE_SHOT")
            if keep:
                Path(keep).write_bytes(shot.read_bytes())
    if problems:
        print("AUTOTEST FAILED:")
        for p in problems:
            print("  - " + p)
        return 1
    print("autotest ok")
    return 0


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Build a self-contained practice HTML page from practice.json.")
    ap.add_argument("practice", nargs="?", help="practice.json")
    ap.add_argument("out", nargs="?", help="output .html")
    ap.add_argument("--autotest", action="store_true", help="build the bundled example and check it")
    ap.add_argument("--skin", metavar="NAME", help="skin of ../skins/ (wins over the \"skin\" key; default basic)")
    ap.add_argument("--offline-assets", metavar="FOLDER",
                    help="local copies of KaTeX, inlined in the page (default: CDN with integrity hash); "
                         "env FLOW_TAILORED_COURSE_ASSETS does the same")
    args = ap.parse_args(argv)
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
        return autotest()
    if not args.practice or not args.out:
        ap.print_usage(sys.stderr)
        return 2
    if args.skin:
        try:
            skins.resolve(args.skin)
        except skins.SkinError as exc:
            print("error:", exc, file=sys.stderr)
            return 2
    try:
        code, msg = build(args.practice, args.out, args.skin)
    except cdn_assets.AssetError as exc:
        print("error:", exc, file=sys.stderr)
        return 2
    print(msg, file=sys.stderr if code else sys.stdout)
    return code


if __name__ == "__main__":
    sys.exit(main())
