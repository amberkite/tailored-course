#!/usr/bin/env python3
"""Build the one Training page (one HTML file): the exercises and the simulations of a course, placed
notion by notion, an Anki-like rating on each, "I can do it alone" boxes per notion, and a summary
that ranks the notions by priority.

Standalone script (standard library, `latex2mathml`, and from the same folder `build_practice_html.py`,
`build_simulation_html.py`, `skins.py`, `page_guard.py`, `taste_kit.py`). It imports nothing from any other skill.

Usage:
    build_training_html.py <practice.json> <out.html> [--sim <simulation.json>] [--training <training.json>]
                           [--skin <name>] [--design taste|plain] [--seed <text>]
    build_training_html.py --autotest

How it is made. The two builders of the skill write their pages as before (every exercise type,
generators, the ten simulation widgets); this script takes their engines and styles, scopes each
style under its own class, and lays the cards they draw into the notions of one page. A short
script of its own adds the rating of each simulation, the "I can do it alone" boxes, the summary,
the progress and the frame: an application frame (the notions on the left, one step at a time on
the right, a step = a card, the last one = the "I can" boxes); above 1280 px its right pane scrolls
inside and hands the wheel back to the page at its end, below the page alone scrolls. The page
stands alone (page_guard.external: opened from file://, offline, no request): every formula of the
JSON files is MathML written at build time (latex2mathml), so the page works offline, on a tablet
included. A formula made in the page (numbers of a generator) shows as readable text.

Design: Taste by default (taste_kit.py: the kit of assets/taste-kit, a deal seeded by training.json
"seed", else "<title>|<date>"; --seed overrides it), or --design plain (the former look, with the
skin). Same input and seed, same bytes.

training.json (optional; the notions of practice.json are the notions of the page)
{
  "intro_steps": [{"t": "...", "p": "..."}],          optional, the default steps of the language
  "sim_notion": {"<simulation id>": "<notion id>"},   where each simulation goes; default: by order
  "address": "vous",                                  optional, French only: « vous » for an adult (default « tu »)
  "notions": {"<notion id>": {"retenir": "...", "sais": ["...", "...", "..."]}}
}
"sais" are the "I can do it alone" sentences (three, from the notion's "Remember" box); "retenir" is
that box, shown folded. Text may hold $...$ and **bold**.

Summary rule (shown in the page): Again 3, Hard 2, Good 1, Easy 0; an exercise checked wrong and
not rated counts 3. Per notion: the mean of its ratings, plus 1 when fewer than half of its "I can"
boxes are ticked. Priority 1 from 2 points, priority 2 from 1 point; equal points keep the course order.

Deterministic and private: no randomness, no network, no AI service (page_guard.py); answers,
ratings and boxes stay in the browser (localStorage). Exit codes: 0 success, 1 invalid input or
failed autotest, 2 usage or I/O error.
"""
import html
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_practice_html as practice  # noqa: E402
import build_simulation_html as simulation  # noqa: E402
import page_guard  # noqa: E402
import skins  # noqa: E402
import taste_kit  # noqa: E402

I18N = {
    "fr": {
        "suffix": "entraînement", "skip": "Aller aux exercices", "notions": "Notions", "rated": "notés",
        "synth_nav": "Ma synthèse", "h1": "Entraîne-toi, note-toi,", "h1b": "sache quoi revoir.",
        "lede": "Une page pour t'entraîner, notion par notion. À la fin, une synthèse te dit par où recommencer.",
        "privacy": "Tes réponses, tes notes et tes cases restent dans ce navigateur, sur cet appareil. Rien n'est envoyé.",
        "notion": "Notion", "retenir": "À retenir", "in_course": "Dans le cours :",
        "sais_t": "Je sais le faire seul", "sais_p": "Coche seulement ce que tu saurais refaire demain, sans le cours.",
        "sim_rate": "Ta note pour cette simulation",
        "synth_h": "Ma synthèse : quoi revoir d'abord",
        "synth_p": "Classement calculé avec tes notes et tes cases. Commence par la priorité 1, dans l'ordre affiché.",
        "method_s": "Comment le classement est calculé",
        "method": "Chaque note vaut des points : À revoir 3, Difficile 2, Correct 1, Facile 0. Un exercice vérifié faux et pas encore noté compte comme À revoir. Pour chaque notion : la moyenne de ses notes, plus 1 point si moins de la moitié de « Je sais le faire seul » est cochée. Priorité 1 à partir de 2 points, priorité 2 à partir de 1 point. À points égaux, la notion qui vient d'abord dans le cours passe devant : les suivantes s'appuient sur elle.",
        "copy": "Copier ma synthèse", "wipe": "Tout effacer", "wipe2": "Clique encore pour tout effacer",
        "copied": "Synthèse copiée. Colle-la dans un message ou une note.", "nocopy": "Copie impossible ici : sélectionne le texte de la synthèse à la main.",
        "footer": "Exercices et simulations du cours « {t} ». Les simulations illustrent un modèle : elles ne remplacent pas le cours ni le correctif.",
        "top": "Revenir en haut", "empty": "Ta synthèse apparaît ici dès ta première note. Commence par la notion 1.",
        "bands": {"p1": ["Priorité 1", "À revoir d'abord"], "p2": ["Priorité 2", "À consolider"],
                  "ok": ["Acquis", "Passe aux cartes Anki"], "nr": ["Pas encore évalué", "Fais au moins un exercice"]},
        "meta": "{r} / {t} notés · {k} / {s} « je sais » cochés", "pts": "point(s)", "reread": "Relis : {h}.",
        "redo": "Puis refais : ", "saved": "Note enregistrée : {n}.", "up": " Elle remonte dans ta synthèse.",
        "ratings": [["again", "À revoir", "faux, juste par hasard, ou bloqué au départ"],
                    ["hard", "Difficile", "juste, mais long, hésitant, ou avec l'indice"],
                    ["good", "Correct", "juste, après une réflexion normale"],
                    ["easy", "Facile", "juste tout de suite, et tu saurais l'expliquer"]],
        "steps": [["Réponds sans le cours", "Tape ta réponse, puis vérifie. Une erreur maintenant te montre où travailler."],
                  ["Note-toi comme dans Anki", "Quatre notes : À revoir, Difficile, Correct, Facile. Juste par hasard ou avec l'indice : ce n'est pas Correct."],
                  ["Coche ce que tu sais faire", "À la fin de chaque notion, coche seulement ce que tu saurais refaire seul, demain, sans regarder."],
                  ["Lis ta synthèse", "En bas de la page, tes notions sont classées : d'abord celles à revoir, ensuite celles à consolider."]],
        "more": "Pour explorer", "step_done": "J'ai fait cette étape",
        "prev": "Précédent", "next": "Suivant", "step": "Étape {k} / {n}", "to_ex": "Exercices", "steps_l": "Étapes de la notion",
    },
    "en": {
        "suffix": "training", "skip": "Go to the exercises", "notions": "Notions", "rated": "rated",
        "synth_nav": "My summary", "h1": "Practise, rate yourself,", "h1b": "know what to review.",
        "lede": "One page to practise, notion by notion. At the end, a summary tells you where to start again.",
        "privacy": "Your answers, ratings and boxes stay in this browser, on this device. Nothing is sent.",
        "notion": "Notion", "retenir": "Remember", "in_course": "In the course:",
        "sais_t": "I can do it alone", "sais_p": "Tick only what you could do again tomorrow, without the course.",
        "sim_rate": "Your rating for this simulation",
        "synth_h": "My summary: what to review first",
        "synth_p": "Ranked from your ratings and your boxes. Start with priority 1, in the order shown.",
        "method_s": "How the ranking is computed",
        "method": "Each rating is worth points: Again 3, Hard 2, Good 1, Easy 0. An exercise checked wrong and not yet rated counts as Again. For each notion: the mean of its ratings, plus 1 point when fewer than half of its \"I can do it alone\" boxes are ticked. Priority 1 from 2 points, priority 2 from 1 point. With equal points, the notion that comes first in the course goes first: the next ones build on it.",
        "copy": "Copy my summary", "wipe": "Erase everything", "wipe2": "Click again to erase everything",
        "copied": "Summary copied. Paste it in a message or a note.", "nocopy": "Copy is not possible here: select the summary text by hand.",
        "footer": "Exercises and simulations of the course \"{t}\". The simulations show a model: they do not replace the course or the answer key.",
        "top": "Back to the top", "empty": "Your summary shows here after your first rating. Start with notion 1.",
        "bands": {"p1": ["Priority 1", "Review first"], "p2": ["Priority 2", "Consolidate"],
                  "ok": ["Known", "Go on with the Anki cards"], "nr": ["Not rated yet", "Do at least one exercise"]},
        "meta": "{r} / {t} rated · {k} / {s} \"I can\" ticked", "pts": "point(s)", "reread": "Reread: {h}.",
        "redo": "Then redo: ", "saved": "Rating saved: {n}.", "up": " It moves up in your summary.",
        "ratings": [["again", "Again", "wrong, right by chance, or stuck at the start"],
                    ["hard", "Hard", "right, but slow, hesitant, or with the hint"],
                    ["good", "Good", "right, after normal thinking"],
                    ["easy", "Easy", "right at once, and you could explain it"]],
        "steps": [["Answer without the course", "Type your answer, then check it. A mistake now shows you where to work."],
                  ["Rate yourself as in Anki", "Four ratings: Again, Hard, Good, Easy. Right by chance or with the hint is not Good."],
                  ["Tick what you can do", "At the end of each notion, tick only what you could do again alone, tomorrow, without looking."],
                  ["Read your summary", "At the bottom of the page, your notions are ranked: first those to review, then those to consolidate."]],
        "more": "To explore", "step_done": "I did this step",
        "prev": "Previous", "next": "Next", "step": "Step {k} / {n}", "to_ex": "Exercises", "steps_l": "Steps of the notion",
    },
}


# French « vous » (an adult learner): only the strings that address the learner change.
FR_VOUS = {
    "h1": "Entraînez-vous, notez-vous,", "h1b": "sachez quoi revoir.",
    "lede": "Une page pour vous entraîner, notion par notion. À la fin, une synthèse vous dit par où recommencer.",
    "privacy": "Vos réponses, vos notes et vos cases restent dans ce navigateur, sur cet appareil. Rien n'est envoyé.",
    "sais_p": "Cochez seulement ce que vous sauriez refaire demain, sans le cours.",
    "sim_rate": "Votre note pour cette simulation",
    "synth_p": "Classement calculé avec vos notes et vos cases. Commencez par la priorité 1, dans l'ordre affiché.",
    "wipe2": "Cliquez encore pour tout effacer",
    "copied": "Synthèse copiée. Collez-la dans un message ou une note.",
    "nocopy": "Copie impossible ici : sélectionnez le texte de la synthèse à la main.",
    "empty": "Votre synthèse apparaît ici dès votre première note. Commencez par la notion 1.",
    "bands": {"p1": ["Priorité 1", "À revoir d'abord"], "p2": ["Priorité 2", "À consolider"],
              "ok": ["Acquis", "Passez aux cartes Anki"], "nr": ["Pas encore évalué", "Faites au moins un exercice"]},
    "reread": "Relisez : {h}.", "redo": "Puis refaites : ", "up": " Elle remonte dans votre synthèse.",
    "ratings": [["again", "À revoir", "faux, juste par hasard, ou bloqué au départ"],
                ["hard", "Difficile", "juste, mais long, hésitant, ou avec l'indice"],
                ["good", "Correct", "juste, après une réflexion normale"],
                ["easy", "Facile", "juste tout de suite, et vous sauriez l'expliquer"]],
    "steps": [["Répondez sans le cours", "Tapez votre réponse, puis vérifiez. Une erreur maintenant vous montre où travailler."],
              ["Notez-vous comme dans Anki", "Quatre notes : À revoir, Difficile, Correct, Facile. Juste par hasard ou avec l'indice : ce n'est pas Correct."],
              ["Cochez ce que vous savez faire", "À la fin de chaque notion, cochez seulement ce que vous sauriez refaire seul, demain, sans regarder."],
              ["Lisez votre synthèse", "En bas de la page, vos notions sont classées : d'abord celles à revoir, ensuite celles à consolider."]],
}


def labels(lang, address=None):
    """The interface strings: French « vous » when the spec says "address": "vous", else the default (« tu » in French)."""
    base = dict(I18N[lang])
    if lang == "fr" and address == "vous":
        base.update(FR_VOUS)
    return base

MATH = re.compile(r"\$\$([^$]+)\$\$|\$([^$]+)\$")
STYLE = re.compile(r"<style>(.*?)</style>", re.S)
SCRIPT = re.compile(r"<script>\n(.*?)</script>", re.S)


class TrainingError(Exception):
    pass


def mathml(tex, display):
    from latex2mathml.converter import convert
    try:
        return convert(tex, display="block" if display else "inline")
    except Exception:  # an unknown command: the page shows the readable text instead
        return None


def collect_math(texts):
    """{"I:tex" or "D:tex": MathML} for every formula of the texts, in a stable order."""
    out = {}
    for t in texts:
        for m in MATH.finditer(str(t or "")):
            tex, display = (m.group(1) or m.group(2)).strip(), bool(m.group(1))
            key = ("D:" if display else "I:") + tex
            if key not in out:
                mm = mathml(tex, display)
                if mm:
                    out[key] = mm
    return dict(sorted(out.items()))


def strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v)


def scope_css(css, scope):
    """Every rule of css under `.scope` (`:root`, `html` and `body` become `.scope` itself)."""
    out, i = [], 0
    while i < len(css):
        j = css.find("{", i)
        if j < 0:
            break
        head = css[i:j].strip()
        depth, k = 1, j + 1
        while k < len(css) and depth:
            depth += {"{": 1, "}": -1}.get(css[k], 0)
            k += 1
        body = css[j + 1:k - 1]
        if head.startswith("@media") or head.startswith("@supports") or head.startswith("@container"):
            out.append(f"{head}{{{scope_css(body, scope)}}}")
        elif head.startswith("@"):
            out.append(f"{head}{{{body}}}")
        else:
            sels = []
            for s in head.split(","):
                s = s.strip()
                s2 = re.sub(r"^(?::root|html|body)\b", "", s).strip()
                sels.append(f".{scope}" + (f" {s2}" if s2 else "") if s2 != s or not s2 else f".{scope} {s}")
            out.append(f"{', '.join(sels)}{{{body}}}")
        i = k
    return "\n".join(out)


THEME_VARS = "--paper:#fff;--on-blue:#fff;--muted2:#6e6e73;--field:#767676;--sel:#e6f0fb;--changed:#fff3c4"
# the plain design in a dark system scheme: the exercise and simulation cards turn dark too; the
# figures (svg) keep their white ground, since the simulations draw them in fixed colours
DARK_CARDS = ("@media (prefers-color-scheme:dark){html:not([data-scheme]) .slot :is(.tp-p,.tp-s){--ink:#eef0f4;--muted:#aab0bb;"
              "--blue:#8fb0ff;--box:#1b1d23;--line:#3a3e48;--ok:#7fe0ad;--bad:#ff8f84;--paper:#121317;--on-blue:#0d1220;"
              "--muted2:#9aa0ab;--field:#8a909b;--sel:#1a2544;--changed:#3a3212}}")


def themable(css, scope):
    """The fixed colours of an engine's scoped css as variables (THEME_VARS, light by default), so that
    the page can turn its cards dark; rules on svg keep their colours."""
    def rule(m):
        head, body = m.group(1), m.group(2)
        if "svg" in head:
            return m.group(0)
        body = re.sub(r"\bbackground:\s*(?:#fff|white)\b", "background:var(--paper)", body)
        body = re.sub(r"(?<![-\w])color:\s*(?:#fff|white)\b", "color:var(--on-blue)", body)
        body = re.sub(r"(?<![-\w])accent-color:\s*#0066cc\b", "accent-color:var(--blue)", body)
        body = re.sub(r"(outline:\s*\d+px solid )#1d1d1f\b", r"\1var(--ink)", body)
        for old, var in (("#6e6e73", "--muted2"), ("#767676", "--field"), ("#e6f0fb", "--sel"), ("#fff3c4", "--changed")):
            body = body.replace(old, f"var({var})")
        return f"{head}{{{body}}}"
    return re.sub(r"([^{}]+)\{([^{}]*)\}", rule, css) + f"\n.{scope}{{{THEME_VARS}}}"


def rich(text, table):
    """Text of a JSON file to HTML: formulas from the MathML table, **bold**, the rest escaped."""
    out, last = [], 0
    text = str(text or "")
    for m in MATH.finditer(text):
        out.append(re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html.escape(text[last:m.start()], quote=False)))
        tex, display = (m.group(1) or m.group(2)).strip(), bool(m.group(1))
        out.append(table.get(("D:" if display else "I:") + tex) or html.escape(tex))
        last = m.end()
    out.append(re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html.escape(text[last:], quote=False)))
    return "".join(out)


MATHSPAN = "function mathSpan(tex, display) {\n"
MATHSPAN_NEW = ("function mathSpan(tex, display) {\n  var mm = window.TC_MATHML && window.TC_MATHML[(display ? \"D:\" : \"I:\") + tex];"
                " if (mm) return mm;\n")


def engine(page, scope, renames=()):
    """(scoped css, data script, engine script) of a page built by one of the two builders."""
    css = scope_css(STYLE.search(page).group(1), scope)
    data = re.search(r'<script type="application/json" id="[\w-]+">.*?</script>', page, re.S).group(0)
    code = SCRIPT.search(page).group(1)
    if MATHSPAN not in code:
        raise TrainingError(f"the {scope} engine has no mathSpan to give MathML to")
    code = code.replace(MATHSPAN, MATHSPAN_NEW, 1)
    for old, new in renames:
        code = code.replace(f'getElementById("{old}")', f'getElementById("{new}")')
    return css, data, code


def build_html(spec, sims=None, extra=None, skin=None, design="taste", seed=None):
    lang = spec.get("lang", "en")
    extra = extra or {}
    address = extra.get("address", spec.get("address"))  # training.json wins over practice.json
    T = labels(lang if lang in I18N else "en", address)
    notions = spec["notions"]
    nids = [n["id"] for n in notions]
    sim_list = (sims or {}).get("simulations", [])
    where = dict(extra.get("sim_notion", {}))
    for k, s in enumerate(sim_list):  # by default, the k-th simulation goes with the k-th notion
        where.setdefault(s["id"], nids[min(k, len(nids) - 1)])
    bad = [f"{s}: unknown notion {n}" for s, n in where.items() if n not in nids]
    if bad:
        raise TrainingError("; ".join(bad))
    table = collect_math(list(strings(spec)) + list(strings(sims or {})) + list(strings(extra)))

    spec = dict(spec, skin=None, address=address)
    ppage = practice.build_html(spec, skin)
    pcss, pdata, pcode = engine(ppage, "tp-p")
    pcss = themable(pcss, "tp-p")
    parts = [pdata]
    css = [pcss, ".tp-p.hold{display:none}"]
    codes = [pcode]
    if sim_list:
        spage = simulation.build_html(dict(sims, lang=lang, address=address), skin)
        scss, sdata, scode = engine(spage, "tp-s", (("intro", "s-intro"), ("page-title", "s-page-title"), ("sims", "s-sims")))
        css += [themable(scss, "tp-s"), ".tp-s.hold{display:none}"]
        parts.append(sdata)
        codes.append(scode)
    css.append(DARK_CARDS)

    title = spec["title"]
    sections, nav = [], []
    for k, n in enumerate(notions, 1):
        ex = extra.get("notions", {}).get(n["id"], {})
        retenir = (f'<details class="retenir"><summary>{T["retenir"]}</summary><p>{rich(ex["retenir"], table)}</p>'
                   f'<p class="muted small">{T["in_course"]} {html.escape(n.get("anchor_hint", ""))}.</p></details>'
                   if ex.get("retenir") else "")
        sais = "".join(f'<li><label class="ck"><input type="checkbox" data-check="{n["id"]}-s{i}"><span>{rich(t, table)}</span></label></li>'
                       for i, t in enumerate(ex.get("sais", []), 1))
        sais_box = (f'<div class="sais"><h3>{T["sais_t"]}</h3><p class="muted small">{T["sais_p"]}</p><ul>{sais}</ul></div>'
                    if sais else "")
        sections.append(f'''<section class="notion" id="n-{n["id"]}" aria-labelledby="h-{n["id"]}" data-nid="{n["id"]}">
  <header class="nh"><p class="nk">{T["notion"]} {k}</p><h2 id="h-{n["id"]}">{rich(n["label"], table)}</h2>{retenir}</header>
  <div class="np__body"><div class="slot" data-slot="{n["id"]}">{sais_box}</div></div>
  <div class="npf"><button type="button" class="b" data-prev>← {T["prev"]}</button>
    <ol class="sdots" data-dots aria-label="{T["steps_l"]}"></ol><span class="where" data-where aria-live="polite"></span>
    <button type="button" class="b" data-next>{T["next"]} →</button></div>
</section>''')
        nav.append(f'<li><button type="button" data-open="{n["id"]}" data-nav="{n["id"]}" aria-controls="n-{n["id"]}"><span class="dot" aria-hidden="true"></span>'
                   f'<span class="rl">{k}. {html.escape(re.sub(r"[$*]", "", n["label"]))}</span><span class="sr" data-navstate="{n["id"]}"></span></button></li>')
    steps = extra.get("intro_steps") or [{"t": a, "p": b} for a, b in T["steps"]]
    steps_html = "".join(f'<li class="istep"><span class="sn" aria-hidden="true">{i}</span><div><h3>{html.escape(s["t"])}</h3>'
                         f'<p>{html.escape(s["p"])}</p></div></li>' for i, s in enumerate(steps, 1))
    data = {"slug": practice.slugify(title), "lang": lang, "T": {k: T[k] for k in ("bands", "meta", "pts", "reread", "redo", "saved",
                                                                                   "up", "ratings", "sim_rate", "step_done", "empty", "copied", "nocopy", "wipe", "wipe2", "notion", "step")},
            "notions": [{"id": n["id"], "label": re.sub(r"[$*]", "", n["label"]), "hint": n.get("anchor_hint", ""),
                         "sais": len(extra.get("notions", {}).get(n["id"], {}).get("sais", []))} for n in notions],
            "items": [{"id": it["id"], "n": it["notion"]} for it in spec["items"]],
            "sims": [{"id": s["id"], "n": where[s["id"]]} for s in sim_list]}
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    mblob = json.dumps(table, ensure_ascii=False).replace("</", "<\\/")
    page = (SHELL.replace("__LANG__", lang).replace("__TITLE__", html.escape(title))
            .replace("__CSS__", "\n".join(css)).replace("__NAV__", "".join(nav)).replace("__STEPS__", steps_html)
            .replace("__NOTIONS__", "\n".join(sections)).replace("__TOTAL__", str(len(data["items"]) + len(data["sims"])))
            .replace("__ENGINES__", "\n".join(f"<script>\n{c}</script>" for c in codes))
            .replace("__DATAS__", "\n".join(parts)).replace("__MATHML__", mblob).replace("__DATA__", blob)
            .replace("__SKIN__", "" if design == "taste" else (skins.html_override(skin) or "")))
    tk = taste_kit.parts(seed or default_seed(spec, extra)) if design == "taste" else None
    page = (page.replace("__HTMLATTRS__", tk["attrs"] if tk else "").replace("__TASTE_HEAD__", tk["head"] if tk else "")
            .replace("__TASTE_MAP__", tk["map"] if tk else "").replace("__TASTE_JS__", tk["script"] if tk else ""))
    for key, val in T.items():
        if isinstance(val, str):
            page = page.replace(f"__T_{key}__", html.escape(val.replace("{t}", title), quote=False))
    return page


def default_seed(spec, extra):
    """The seed of the Taste deal: training.json "seed", else "<title>|<date>" (training.json "date",
    else practice.json "date", else the title alone). Never today's date: the same input, the same page."""
    extra = extra or {}
    if extra.get("seed"):
        return str(extra["seed"])
    date = extra.get("date") or spec.get("date") or ""
    return f"{spec['title']}|{date}" if date else spec["title"]


def build(practice_path, out_path, sim_path=None, training_path=None, skin=None, design="taste", seed=None):
    try:
        spec = json.loads(pathlib.Path(practice_path).read_text(encoding="utf-8"))
        sims = json.loads(pathlib.Path(sim_path).read_text(encoding="utf-8")) if sim_path else None
        extra = json.loads(pathlib.Path(training_path).read_text(encoding="utf-8")) if training_path else None
    except (OSError, ValueError) as e:
        return 2, f"cannot read the input: {e}"
    errs = practice.validate_spec(spec)
    if sims:
        serrs, sims = simulation.validate_spec(sims)
        errs += serrs
    if (extra or {}).get("address") not in (None, "tu", "vous"):
        errs.append("training.json address: must be 'tu' or 'vous'")
    if errs:
        return 1, "invalid input:\n  - " + "\n  - ".join(errs)
    try:
        skin = skins.resolve(skin or spec.get("skin"))
        if design not in ("taste", "plain"):
            raise TrainingError(f"design: taste or plain, not {design!r}")
        page = build_html(spec, sims, extra, skin, design, seed)
    except (TrainingError, skins.SkinError, taste_kit.KitError) as e:
        return 1, f"invalid input: {e}"
    guard = page_guard.problems(page) + page_guard.external(page)
    if guard:
        return 1, "page refused:\n  - " + "\n  - ".join(guard)
    try:
        pathlib.Path(out_path).write_text(page, encoding="utf-8")
    except OSError as e:
        return 2, f"cannot write {out_path}: {e}"
    return 0, (f"wrote {out_path} ({len(spec['items'])} exercises, {len((sims or {}).get('simulations', []))} simulations, "
               f"{len(spec['notions'])} notions)")


SHELL = r"""<!DOCTYPE html>
<html lang="__LANG__"__HTMLATTRS__>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>__TITLE__ · __T_suffix__</title>
__TASTE_HEAD__
<style>
__CSS__
</style>
<style>
:root{color-scheme:light dark;--r:10px;--ease:cubic-bezier(.16,1,.3,1);--nav:56px;--bg:#ffffff;--raise:#f4f5f7;--ink:#16181d;--soft:#4f5560;--rule:#d5d9e0;--accent:#1d5bd8;--accent-ink:#ffffff;--tint:#e9f0fe;--ok:#137a49;--ok-bg:#e6f4ec;--err:#b42318;--err-bg:#fdecea;--warn:#8a5300;--warn-bg:#fff4e0}
@supports (color:light-dark(#000,#fff)){:root{--bg:light-dark(#ffffff,#121317);--raise:light-dark(#f4f5f7,#1b1d23);--ink:light-dark(#16181d,#eef0f4);--soft:light-dark(#4f5560,#aab0bb);--rule:light-dark(#d5d9e0,#33363f);--accent:light-dark(#1d5bd8,#8fb0ff);--accent-ink:light-dark(#ffffff,#0d1220);--tint:light-dark(#e9f0fe,#1a2544);--ok:light-dark(#137a49,#7fe0ad);--ok-bg:light-dark(#e6f4ec,#12301f);--err:light-dark(#b42318,#ff8f84);--err-bg:light-dark(#fdecea,#3a1512);--warn:light-dark(#8a5300,#ffc36b);--warn-bg:light-dark(#fff4e0,#352610)}}
/* Safari before 17.5 has no light-dark(): the same colours by the system's scheme; on a dealt Taste palette
   (data-scheme) only the status colours, since the palette gives the rest, and its cards stay light */
@supports not (color:light-dark(#000,#fff)){html[data-scheme=dark]{--ok:#7fe0ad;--ok-bg:#12301f;--err:#ff8f84;--err-bg:#3a1512;--warn:#ffc36b;--warn-bg:#352610}@media (prefers-color-scheme:dark){html:not([data-scheme]){--bg:#121317;--raise:#1b1d23;--ink:#eef0f4;--soft:#aab0bb;--rule:#33363f;--accent:#8fb0ff;--accent-ink:#0d1220;--tint:#1a2544;--ok:#7fe0ad;--ok-bg:#12301f;--err:#ff8f84;--err-bg:#3a1512;--warn:#ffc36b;--warn-bg:#352610}}html[data-scheme] .slot :is(.tp-p,.tp-s){--bg:#ffffff;--raise:#f4f5f7;--ink:#16181d;--soft:#4f5560;--rule:#d5d9e0;--accent:#1d5bd8;--accent-ink:#ffffff;--tint:#e9f0fe;--ok:#137a49;--ok-bg:#e6f4ec;--err:#b42318;--err-bg:#fdecea;--warn:#8a5300;--warn-bg:#fff4e0}}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:calc(var(--nav) + 16px);-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:1.0625rem/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;overflow-x:clip}
.shell h1,.shell h2,.shell h3{line-height:1.15;margin:0;text-wrap:balance;letter-spacing:-.01em}
.shell p{margin:0;text-wrap:pretty}
:focus-visible{outline:3px solid var(--accent);outline-offset:2px;border-radius:4px}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.muted{color:var(--soft)}.small{font-size:.9rem}
math{font-size:1.08em}
.skip{position:absolute;left:12px;top:-60px;background:var(--accent);color:var(--accent-ink);padding:8px 12px;border-radius:6px;z-index:50}
.skip:focus{top:8px}
.tbar{position:sticky;top:0;z-index:20;background:var(--bg);background:color-mix(in srgb,var(--bg) 92%,transparent);-webkit-backdrop-filter:saturate(1.4) blur(8px);backdrop-filter:saturate(1.4) blur(8px);border-bottom:1px solid var(--rule)}
.tbar .in{max-width:1180px;margin:0 auto;padding:0 20px;display:flex;align-items:center;gap:12px 16px;min-height:var(--nav);flex-wrap:wrap}
.brand{font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.prog{margin-left:auto;display:flex;align-items:center;gap:10px;font-size:.9rem;color:var(--soft);font-variant-numeric:tabular-nums}
.prog .pbar{width:120px;height:8px;border-radius:4px;background:var(--raise);border:1px solid var(--rule);overflow:hidden}
.prog .pbar i{display:block;height:100%;width:0;background:var(--accent);transition:width .25s var(--ease)}
.tabs{display:flex;gap:4px}
.tabs a{display:flex;align-items:center;white-space:nowrap;padding:6px 10px;border-radius:999px;color:var(--soft);text-decoration:none;font-size:.88rem;border:1px solid transparent}
.tabs a:hover{color:var(--ink);background:var(--raise)}
.dot{width:9px;height:9px;border-radius:50%;border:2px solid var(--rule);flex:none}
.dot[data-s=p1]{background:var(--err);border-color:var(--err)}.dot[data-s=p2]{background:var(--warn);border-color:var(--warn)}.dot[data-s=ok]{background:var(--ok);border-color:var(--ok)}
@media (max-width:560px){.brand{display:none}.prog .pbar{width:60px}}
main.shell{max-width:820px;margin:0 auto;padding:0 20px 96px}
.hero{padding:56px 0 24px}
.hero h1{font-size:clamp(2rem,1.4rem + 3vw,3.25rem);font-weight:750}
.hero h1 span{color:var(--accent)}
.hero .lede{margin-top:16px;font-size:1.15rem;max-width:56ch;color:var(--soft)}
.isteps{list-style:none;padding:0;margin:32px 0 8px;display:grid;gap:12px}
.istep{display:flex;gap:16px;align-items:flex-start;padding:18px;border:1px solid var(--rule);border-radius:var(--r);background:var(--raise)}
.istep .sn{flex:none;width:36px;height:36px;border-radius:50%;display:grid;place-items:center;background:var(--accent);color:var(--accent-ink);font-weight:700}
.istep h3{font-size:1.05rem;margin-bottom:4px}.istep p{color:var(--soft)}
@media (prefers-reduced-motion:no-preference){@supports (animation-timeline:view()){.istep{animation:rise both var(--ease);animation-timeline:view();animation-range:entry 10% cover 32%}@keyframes rise{from{opacity:0;transform:translateY(28px) scale(.98);filter:blur(4px)}to{opacity:1;transform:none;filter:none}}}}
.privacy{margin-top:16px;font-size:.9rem;color:var(--soft)}
/* the frame of a tool (not a showcase page): the notions on the left, one step at a time on the
   right; above 1280 px the frame fits the screen and its right pane scrolls inside, then hands the
   wheel back to the page at its end (overscroll-behavior:auto); below, the page alone scrolls */
.ex{margin-top:32px;width:min(1180px,calc(100vw - 40px));margin-inline:calc(50% - min(590px,50vw - 20px))}
.app{display:grid;grid-template-columns:minmax(0,17rem) minmax(0,1fr);border:1px solid var(--rule);border-radius:14px;background:var(--bg);box-shadow:0 24px 60px -36px rgba(0,0,0,.35)}
.rail{border-right:1px solid var(--rule);padding:12px;background:var(--raise);border-radius:14px 0 0 14px}
.rail ol{list-style:none;margin:0;padding:0;display:grid;gap:4px}
.rail button{position:relative;display:flex;gap:10px;align-items:flex-start;width:100%;min-height:44px;text-align:left;padding:10px 12px;border-radius:8px;border:1px solid transparent;background:none;color:var(--soft);font:inherit;font-size:.95rem;line-height:1.35;cursor:pointer}
.rail button:hover{color:var(--ink);background:var(--bg)}
.rail button[aria-current=true]{color:var(--ink);background:var(--bg);border-color:var(--rule);font-weight:650}
.rail .dot{margin-top:.4em}
.notion{display:flex;flex-direction:column;min-height:0;padding:22px 26px}
.notion[hidden]{display:none}
.np__body{flex:1;min-height:0;margin-top:4px}
.app.js .slot>*:not(.on){display:none}
.npf{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:16px;padding-top:14px;border-top:1px solid var(--rule)}
.npf .b:disabled{opacity:.45;cursor:default}
.npf [data-next]{margin-left:auto}
.sdots{display:flex;flex-wrap:wrap;gap:6px;list-style:none;margin:0;padding:0}
.sdots button{width:36px;height:36px;border-radius:50%;border:1.5px solid var(--rule);background:var(--bg);color:var(--soft);font:inherit;font-size:.85rem;font-variant-numeric:tabular-nums;cursor:pointer}
.sdots button[aria-current=step]{background:var(--accent);border-color:var(--accent);color:var(--accent-ink);font-weight:700}
.where{font-size:.9rem;color:var(--soft);font-variant-numeric:tabular-nums}
@media (min-width:761px) and (max-width:1279.98px){.rail ol{position:sticky;top:calc(var(--nav) + 12px)}}
@media (min-width:1280px){.app{height:calc(100dvh - var(--nav) - 24px);min-height:520px}.rail{overflow:auto}.panes{height:100%;min-height:0}.notion{height:100%;min-height:0}
  .np__body{overflow:auto;overscroll-behavior:auto;padding-right:6px}}
@media (max-width:760px){.app{grid-template-columns:minmax(0,1fr)}.rail{border-right:0;border-bottom:1px solid var(--rule);border-radius:14px 14px 0 0;padding:8px}
  .rail ol{display:flex;overflow-x:auto;scrollbar-width:thin}.rail li{flex:none}.rail button{white-space:nowrap;max-width:15rem}.rail .rl{overflow:hidden;text-overflow:ellipsis}
  .notion{padding:16px 14px}.where{display:none}}
.nk{font-size:.9rem;font-weight:700;color:var(--accent);margin-bottom:4px}
.nh h2{font-size:1.6rem}
.retenir{margin-top:14px;border:1px solid var(--rule);border-radius:var(--r);background:var(--tint)}
.retenir summary{cursor:pointer;padding:10px 14px;font-weight:700}.retenir p{padding:0 14px 10px}
.slot>.tp-p,.slot>.tp-s{margin-top:20px}
.slot .tp-p>.card>.tag:first-child,.slot .tp-s>.card>.tag:first-child{display:none}
.slot .tp-p,.slot .tp-s{color-scheme:light}
.slot table{display:block;max-width:100%;overflow-x:auto}
.rate2{border:0;padding:16px 0 0;margin:12px 0 0;border-top:1px dashed var(--rule)}
.rate2 legend{font-weight:700;padding:0;margin-bottom:8px}
.rts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}
@media (max-width:620px){.rts{grid-template-columns:repeat(2,minmax(0,1fr))}}
.rt{position:relative;display:block;cursor:pointer}
.rt input{position:absolute;opacity:0;inset:0;margin:0;cursor:pointer}
.rt span{display:block;height:100%;padding:10px 12px;border:1.5px solid var(--rule);border-radius:8px;background:var(--bg)}
.rt b{display:block}.rt small{display:block;font-size:.8rem;color:var(--soft);margin-top:2px;line-height:1.3}
.rt input:focus-visible+span{outline:3px solid var(--accent);outline-offset:2px}
.rt-again input:checked+span{border-color:var(--err);background:var(--err-bg)}.rt-hard input:checked+span{border-color:var(--warn);background:var(--warn-bg)}
.rt-good input:checked+span{border-color:var(--accent);background:var(--tint)}.rt-easy input:checked+span{border-color:var(--ok);background:var(--ok-bg)}
.rt input:checked+span b::before{content:"✓ "}
.rated{font-size:.9rem;color:var(--soft);margin-top:8px}.rated:empty{display:none}
.ck{display:flex;gap:12px;align-items:flex-start;cursor:pointer;padding:8px 0}
.ck input{flex:none;width:22px;height:22px;margin:2px 0 0;accent-color:var(--ok)}
.ck:has(input:checked) span{color:var(--soft)}
.slot .tp-s label.stepck{display:flex;gap:10px;align-items:center;margin-top:10px;padding-top:8px;border-top:1px dashed var(--line);color:var(--ink);font-size:.95rem;font-weight:400}
.slot .tp-s label.stepck input{width:22px;height:22px;margin:0;flex:none;accent-color:var(--ok)}
.slot .tp-s .rate2{color:var(--ink)}
.sais{margin-top:24px;padding:18px 20px;border-radius:var(--r);border:1.5px solid var(--rule);background:var(--raise)}
.sais h3{font-size:1.05rem}.sais ul{list-style:none;padding:0;margin:8px 0 0}
.synth{padding-top:56px;margin-top:40px;border-top:2px solid var(--ink)}
.synth h2{font-size:1.9rem}.synth .lede{margin-top:8px;color:var(--soft);max-width:60ch}
.empty{margin-top:20px;padding:18px;border:1.5px dashed var(--rule);border-radius:var(--r);color:var(--soft)}
.band{margin-top:28px}.band h3{font-size:1.15rem;display:flex;align-items:center;gap:10px}
.pill{display:inline-flex;align-items:center;font-size:.8rem;font-weight:700;padding:3px 9px;border-radius:999px}
.pill.b-p1{background:var(--err-bg);color:var(--err)}.pill.b-p2{background:var(--warn-bg);color:var(--warn)}.pill.b-ok{background:var(--ok-bg);color:var(--ok)}.pill.b-nr{background:var(--raise);color:var(--soft)}
.rows{list-style:none;padding:0;margin:10px 0 0;display:grid;gap:10px}
.srow{padding:14px 16px;border:1px solid var(--rule);border-radius:var(--r)}
.srow a{color:var(--ink);font-weight:700;text-underline-offset:3px}
.srow .meta{font-size:.9rem;color:var(--soft);margin-top:4px;font-variant-numeric:tabular-nums}.srow .todo{margin-top:6px;font-size:.95rem}
.method{margin-top:28px;font-size:.92rem;color:var(--soft)}.method summary{cursor:pointer;font-weight:600}
.tools{display:flex;gap:10px;flex-wrap:wrap;margin-top:24px}
.b{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:8px 14px;border-radius:8px;border:1.5px solid var(--rule);background:var(--bg);color:var(--ink);cursor:pointer;font:inherit;font-weight:600}
.b:hover{background:var(--raise)}.b.danger[data-armed]{background:var(--err);border-color:var(--err);color:#fff}
footer.shell{max-width:820px;margin:0 auto;padding:24px 20px 48px;color:var(--soft);font-size:.88rem;border-top:1px solid var(--rule)}
.totop{position:fixed;right:16px;bottom:16px;z-index:10;width:48px;height:48px;border-radius:50%;display:grid;place-items:center;background:var(--bg);border:1.5px solid var(--rule);color:var(--ink);text-decoration:none;box-shadow:0 6px 18px -8px rgba(0,0,0,.35)}
@media (forced-colors:active){.dot,.prog .pbar i{forced-color-adjust:none}.rt input:checked+span{outline:3px solid Highlight}}
@media print{.tbar,.totop,.tools,.rate2,.rail,.npf{display:none}.app.js .slot>*{display:block!important}.notion[hidden]{display:flex!important}.app{display:block;height:auto}}
</style>
__TASTE_MAP__
__SKIN__
</head>
<body>
<a class="skip" href="#main">__T_skip__</a>
<header class="tbar">
  <div class="in"><span class="brand">__TITLE__</span>
    <nav class="tabs" aria-label="__T_suffix__"><a href="#exercices">__T_to_ex__</a><a href="#synthese">__T_synth_nav__</a></nav>
    <div class="prog" aria-live="polite"><span><b data-done>0</b> / __TOTAL__ __T_rated__</span><span class="pbar" aria-hidden="true"><i data-bar></i></span></div></div>
</header>
<main id="main" class="shell">
  <section class="hero" aria-labelledby="titre">
    <h1 id="titre">__T_h1__<br><span>__T_h1b__</span></h1>
    <p class="lede">__T_lede__</p>
    <ol class="isteps">__STEPS__</ol>
    <p class="privacy">__T_privacy__</p>
  </section>
  <section class="ex" id="exercices" aria-label="__T_notions__">
    <div class="app">
      <nav class="rail" aria-label="__T_notions__"><ol>__NAV__</ol></nav>
      <div class="panes">
__NOTIONS__
      </div>
    </div>
  </section>
  <section class="synth" id="synthese" aria-labelledby="h-synth">
    <h2 id="h-synth">__T_synth_h__</h2>
    <p class="lede">__T_synth_p__</p>
    <div data-synth aria-live="polite"></div>
    <details class="method"><summary>__T_method_s__</summary><p>__T_method__</p></details>
    <div class="tools"><button type="button" class="b" data-copy>__T_copy__</button>
      <button type="button" class="b danger" data-wipe><span>__T_wipe__</span></button></div>
    <p class="muted small" data-toolmsg aria-live="polite"></p>
  </section>
</main>
<footer class="shell">__T_footer__</footer>
<a class="totop" href="#titre" aria-label="__T_top__">↑</a>
<div class="tp-p hold" aria-hidden="true"><header class="top"><h1 id="page-title"></h1><span id="setno"></span><button type="button" id="newset"></button><button type="button" id="restart"></button><div id="progress-text"></div><div id="progressbar"><div id="progressfill"></div></div></header><p id="intro"></p><div id="items"></div><section><h2 id="gap-title"></h2><p id="gap-intro"></p><table id="gapmap"><thead><tr><th id="col-notion"></th><th id="col-worst"></th><th id="col-action"></th></tr></thead><tbody></tbody></table></section></div>
<div class="tp-s hold" aria-hidden="true"><h1 id="s-page-title"></h1><p id="s-intro"></p><div id="s-sims"></div></div>
<script type="application/json" id="tc-mathml">__MATHML__</script>
<script>window.TC_MATHML = JSON.parse(document.getElementById("tc-mathml").textContent);</script>
__DATAS__
__ENGINES__
<script type="application/json" id="tc-data">__DATA__</script>
<script>
(function () {
"use strict";
var D = JSON.parse(document.getElementById("tc-data").textContent), T = D.T;
var KEY = "training-v1:" + D.slug, PKEY = "practice-v1:" + D.slug;
var W = {again: 3, hard: 2, good: 1, easy: 0}, BY = ["", "again", "hard", "good", "easy"];
var S = {r: {}, c: {}, o: null, p: {}};
try { var raw = localStorage.getItem(KEY); if (raw) { var o = JSON.parse(raw); S.r = o.r || {}; S.c = o.c || {}; S.o = o.o || null; S.p = o.p || {}; } } catch (e) {}
function save() { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} }
function $(s, r) { return (r || document).querySelector(s); }
function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]; }); }
var notionOf = {}; D.items.forEach(function (i) { notionOf[i.id] = i.n; });
var simNotion = {}; D.sims.forEach(function (s) { simNotion[s.id] = s.n; });
function slot(n) { return $('[data-slot="' + n + '"]'); }
function wrap(node, scope) { var w = document.createElement("div"); w.className = scope; w.appendChild(node); return w; }
/* the cards the two engines draw go to their notions */
function place() {
  $$("#items > section.card").forEach(function (c) { var n = notionOf[c.dataset.id]; if (n && slot(n)) slot(n).insertBefore(wrap(c, "tp-p"), $(".sais", slot(n))); });
  $$("#s-sims > section.card").forEach(function (c) {
    var id = c.getAttribute("data-sim"), n = simNotion[id]; if (!n || !slot(n)) return;
    var w = wrap(c, "tp-s"); w.id = "sim-" + id;
    $$(".step", c).forEach(function (st, k) {
      var l = document.createElement("label"); l.className = "ck stepck";
      l.innerHTML = '<input type="checkbox" data-check="' + esc(id) + "-e" + (k + 1) + '"><span>' + esc(T.step_done) + "</span>";
      st.appendChild(l); bind($("input", l));
    });
    c.appendChild(rateBox(id)); slot(n).insertBefore(w, $(".sais", slot(n)));
  });
  show(S.o, S.p[S.o]);
}
/* the frame: one notion, one step at a time (a step = a card, the last one = "I can do it alone") */
function stepsOf(n) { var s = slot(n); return s ? Array.prototype.slice.call(s.children) : []; }
function stepTitle(e) { var h = $("h2, h3", e); return h ? h.textContent.trim() : ""; }
function show(n, k) {
  if (!n || !$("#n-" + n)) n = D.notions[0].id;
  var st = stepsOf(n); k = Math.max(0, Math.min(st.length - 1, k | 0));
  $$(".notion").forEach(function (p) { p.hidden = p.dataset.nid !== n; });
  st.forEach(function (e, i) { e.classList.toggle("on", i === k); });
  var pane = $("#n-" + n), lab = function (i) { return T.step.replace("{k}", i + 1).replace("{n}", st.length); };
  $("[data-dots]", pane).innerHTML = st.map(function (e, i) { return '<li><button type="button" data-go="' + i + '"' + (i === k ? ' aria-current="step"' : "") +
    ' aria-label="' + esc(lab(i) + " : " + stepTitle(e)) + '">' + (i + 1) + "</button></li>"; }).join("");
  $("[data-where]", pane).textContent = st.length ? lab(k) : "";
  $("[data-prev]", pane).disabled = k <= 0; $("[data-next]", pane).disabled = k >= st.length - 1;
  $$(".rail [data-open]").forEach(function (b) { if (b.dataset.open === n) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current"); });
  var body = $(".np__body", pane); if (body.scrollTop) body.scrollTop = 0;
  S.o = n; S.p[n] = k; save();
}
/* a link to a notion, an exercise or a simulation opens its step first; the browser then goes to it */
function reveal(id) {
  var el = id && document.getElementById(id), p = el && el.closest(".notion"); if (!p) return;
  var st = el.closest(".slot > *"), n = p.dataset.nid;
  show(n, st ? stepsOf(n).indexOf(st) : S.p[n]);
}
$(".app").classList.add("js");
document.addEventListener("click", function (e) {
  var b = e.target.closest && e.target.closest("[data-open], [data-go], [data-prev], [data-next]");
  if (b) {
    if (b.dataset.open) { show(b.dataset.open, S.p[b.dataset.open]); return; }
    var n = b.closest(".notion").dataset.nid, k = S.p[n] || 0, dot = b.hasAttribute("data-go");
    k = dot ? +b.dataset.go : b.hasAttribute("data-prev") ? k - 1 : k + 1;
    show(n, k);
    if (dot) { var f = $('#n-' + n + ' [data-go="' + S.p[n] + '"]'); if (f) f.focus({preventScroll: true}); }
    else if (b.disabled) { var o = $("#n-" + n + (b.hasAttribute("data-prev") ? " [data-next]" : " [data-prev]")); if (o) o.focus({preventScroll: true}); }
    return;
  }
  var a = e.target.closest && e.target.closest('a[href^="#"]'); if (a) reveal(a.getAttribute("href").slice(1));
}, true);
window.addEventListener("hashchange", function () { reveal(decodeURIComponent(location.hash.slice(1))); });
function bind(c) { var k = c.dataset.check; c.checked = !!S.c[k]; c.addEventListener("change", function () { S.c[k] = c.checked; save(); refresh(); }); }
function rateBox(id) {
  var fs = document.createElement("fieldset"); fs.className = "rate2";
  var html = "<legend>" + esc(T.sim_rate) + '</legend><div class="rts">';
  T.ratings.forEach(function (r) { html += '<label class="rt rt-' + r[0] + '"><input type="radio" name="r-' + esc(id) + '" value="' + r[0] + '"' + (S.r[id] === r[0] ? " checked" : "") + "><span><b>" + esc(r[1]) + "</b><small>" + esc(r[2]) + "</small></span></label>"; });
  fs.innerHTML = html + '</div><p class="rated" aria-live="polite"></p>';
  $$("input", fs).forEach(function (i) { i.addEventListener("change", function () { S.r[id] = i.value; save(); say(fs, i.value); refresh(); }); });
  if (S.r[id]) say(fs, S.r[id]);
  return fs;
}
function say(fs, v) { var r = T.ratings.filter(function (x) { return x[0] === v; })[0]; $(".rated", fs).textContent = T.saved.replace("{n}", r[1]) + (v === "again" || v === "hard" ? T.up : ""); }
place();
new MutationObserver(place).observe($("#items"), {childList: true});
if ($("#s-sims")) new MutationObserver(place).observe($("#s-sims"), {childList: true});
$$(".sais input[data-check]").forEach(bind);
/* summary */
function pstate() { try { return (JSON.parse(localStorage.getItem(PKEY)) || {}).items || {}; } catch (e) { return {}; } }
function weight(id, ps) {
  if (S.r[id]) return W[S.r[id]];
  var st = ps[id]; if (!st) return null;
  if (st.rating) return W[BY[st.rating]];
  if (st.status === "wrong" || st.status === "partial") return 3;
  return null;
}
function score(n, k, ps) {
  var ids = D.items.filter(function (i) { return i.n === n.id; }).map(function (i) { return i.id; })
    .concat(D.sims.filter(function (s) { return s.n === n.id; }).map(function (s) { return s.id; }));
  var vals = [], todo = [];
  ids.forEach(function (id) { var w = weight(id, ps); if (w !== null) { vals.push(w); if (w >= 2) todo.push(id); } });
  var ticked = 0; for (var i = 1; i <= n.sais; i++) if (S.c[n.id + "-s" + i]) ticked++;
  var out = {n: n, k: k, rated: vals.length, total: ids.length, ticked: ticked, todo: todo, band: "nr", pts: -1};
  if (!vals.length) return out;
  out.pts = vals.reduce(function (a, b) { return a + b; }, 0) / vals.length + (n.sais && ticked < n.sais / 2 ? 1 : 0);
  out.band = out.pts >= 2 ? "p1" : out.pts >= 1 ? "p2" : "ok";
  return out;
}
function num(x) { return D.lang === "fr" ? x.toFixed(1).replace(".", ",") : x.toFixed(1); }
function name(id) { var c = $('[data-id="' + id + '"] h3') || $("#sim-" + id + " h2"); return c ? c.textContent : id; }
function anchor(id) { var c = $('[data-id="' + id + '"]'); if (c && !c.id) c.id = "x-" + id; return c ? c.id : "sim-" + id; }
function ranked() { var ps = pstate(); return D.notions.map(function (n, k) { return score(n, k, ps); }); }
function refresh() {
  var sc = ranked(), ps = pstate(), done = 0;
  D.items.forEach(function (i) { if (weight(i.id, ps) !== null) done++; }); D.sims.forEach(function (s) { if (S.r[s.id]) done++; });
  $("[data-done]").textContent = done; $("[data-bar]").style.width = (100 * done / Math.max(1, D.items.length + D.sims.length)) + "%";
  sc.forEach(function (s) { var a = $('[data-nav="' + s.n.id + '"] .dot'); if (a) a.dataset.s = s.band; var t = $('[data-navstate="' + s.n.id + '"]'); if (t) t.textContent = " : " + T.bands[s.band][0]; });
  var box = $("[data-synth]");
  if (!sc.some(function (s) { return s.rated; })) { box.innerHTML = '<p class="empty">' + esc(T.empty) + "</p>"; return; }
  box.innerHTML = "";
  ["p1", "p2", "ok", "nr"].forEach(function (b) {
    var rows = sc.filter(function (s) { return s.band === b; }).sort(function (x, y) { return y.pts - x.pts || x.k - y.k; });
    if (!rows.length) return;
    var sec = document.createElement("div"); sec.className = "band";
    var h = '<h3><span class="pill b-' + b + '">' + esc(T.bands[b][0]) + "</span>" + esc(T.bands[b][1]) + '</h3><ol class="rows">';
    rows.forEach(function (s) {
      h += '<li class="srow"><a href="#n-' + esc(s.n.id) + '">' + esc(T.notion) + " " + (s.k + 1) + ". " + esc(s.n.label) + "</a>" +
        '<p class="meta">' + esc(T.meta.replace("{r}", s.rated).replace("{t}", s.total).replace("{k}", s.ticked).replace("{s}", s.n.sais)) +
        (s.pts >= 0 ? " · " + num(s.pts) + " " + esc(T.pts) : "") + "</p>";
      if (b === "p1" || b === "p2") h += '<p class="todo">' + esc(T.reread.replace("{h}", s.n.hint)) + (s.todo.length ? " " + esc(T.redo) +
        s.todo.map(function (id) { return '<a href="#' + esc(anchor(id)) + '">' + esc(name(id)) + "</a>"; }).join(", ") + "." : "") + "</p>";
      h += "</li>";
    });
    sec.innerHTML = h + "</ol>"; box.appendChild(sec);
  });
}
function text() {
  var lines = [document.title, ""], sc = ranked();
  ["p1", "p2", "ok", "nr"].forEach(function (b) {
    var rows = sc.filter(function (s) { return s.band === b; }).sort(function (x, y) { return y.pts - x.pts || x.k - y.k; });
    if (!rows.length) return; lines.push(T.bands[b][0] + " : " + T.bands[b][1]);
    rows.forEach(function (s) { lines.push("- " + T.notion + " " + (s.k + 1) + ". " + s.n.label + " (" + T.meta.replace("{r}", s.rated).replace("{t}", s.total).replace("{k}", s.ticked).replace("{s}", s.n.sais) + ")"); });
    lines.push("");
  });
  return lines.join("\n");
}
$("[data-copy]").addEventListener("click", function () {
  var msg = $("[data-toolmsg]"), t = text();
  function fallback() { var a = document.createElement("textarea"); a.value = t; document.body.appendChild(a); a.select(); try { document.execCommand("copy"); msg.textContent = T.copied; } catch (e) { msg.textContent = T.nocopy; } a.remove(); }
  if (navigator.clipboard) navigator.clipboard.writeText(t).then(function () { msg.textContent = T.copied; }, fallback); else fallback();
});
var wipe = $("[data-wipe]"), armT;
wipe.addEventListener("click", function () {
  if (!wipe.dataset.armed) { wipe.dataset.armed = "1"; wipe.firstChild.textContent = T.wipe2; armT = setTimeout(function () { delete wipe.dataset.armed; wipe.firstChild.textContent = T.wipe; }, 4000); return; }
  clearTimeout(armT); try { localStorage.removeItem(KEY); localStorage.removeItem(PKEY); } catch (e) {} location.reload();
});
document.addEventListener("click", function () { setTimeout(refresh, 0); });
document.addEventListener("change", function () { setTimeout(refresh, 0); });
if (location.hash) reveal(decodeURIComponent(location.hash.slice(1)));
refresh();
})();
</script>
__TASTE_JS__
</body>
</html>
"""


def autotest():
    import tempfile
    bad = []
    ex = HERE.parent / "examples" / "fractions-fr" / "Components"
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "t.html"
        code, msg = build(ex / "practice.json", out, ex / "simulation.json", ex / "training.json")
        if code:
            return print(f"AUTOTEST FAILED:\n  {msg}") or 1
        page = out.read_text(encoding="utf-8")
        again = pathlib.Path(tmp) / "t2.html"
        build(ex / "practice.json", again, ex / "simulation.json", ex / "training.json")
        if again.read_bytes() != out.read_bytes():
            bad.append("two builds differ")
        if re.search(r"<(?:script|link)\b[^>]*(?:src|href)=\"https?:", page):
            bad.append("the page loads something from the network")
        if "<math" not in page:
            bad.append("no MathML in the page")
        guard = page_guard.problems(page_guard.strip_pinned(page)) + page_guard.external(page)
        if guard:
            bad.append(f"page guard: {guard}")
        if page.count('class="notion"') != len(json.loads((ex / "practice.json").read_text(encoding="utf-8"))["notions"]):
            bad.append("not one section per notion")
        if "<script\n" in page:
            bad.append("a script tag was broken")
        # the Taste design (default): the kit in the page, a seeded deal; another seed, another page;
        # the plain design has no kit
        if "data-tirage=" not in page or "@layer taste" not in page:
            bad.append("the Taste design is missing from the default page")
        other = pathlib.Path(tmp) / "t3.html"
        build(ex / "practice.json", other, ex / "simulation.json", ex / "training.json", seed="another seed")
        if re.search(r'data-tirage="[^"]*"', other.read_text(encoding="utf-8")).group(0) == re.search(r'data-tirage="[^"]*"', page).group(0):
            bad.append("the seed does not reach the deal")
        plain = pathlib.Path(tmp) / "t4.html"
        vous_extra = pathlib.Path(tmp) / "training-vous.json"
        vous_extra.write_text(json.dumps(dict(json.loads((ex / "training.json").read_text(encoding="utf-8")), address="vous"), ensure_ascii=False), encoding="utf-8")
        vous = pathlib.Path(tmp) / "vous.html"
        if build(ex / "practice.json", vous, ex / "simulation.json", vous_extra)[0]:
            bad.append("the « vous » page was not built")
        else:
            vtext = vous.read_text(encoding="utf-8")
            for want in ("Entraînez-vous", "Votre réponse", "Votre prédiction"):
                if want not in vtext:
                    bad.append(f"« vous » page: {want!r} missing")
            for tu in ("Entraîne-toi", "Ta réponse", "Ta prédiction"):
                if tu in vtext:
                    bad.append(f"« vous » page: {tu!r} still there")
        code, msg = build(ex / "practice.json", plain, ex / "simulation.json", ex / "training.json", design="plain")
        ptext = plain.read_text(encoding="utf-8") if not code else ""
        if code or "data-tirage" in ptext or "@layer taste" in ptext or "__" + "TASTE" in ptext:
            bad.append(f"the plain design: {msg if code else 'holds the kit'}")
        if not bad:
            bad += browser_check(out)
            bad += [f"plain: {x}" for x in browser_check(plain)]
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print("autotest: ok (one page, cards in their notions, ratings, summary, MathML, no network, same bytes twice)")
    return 0


def browser_check(path):
    """In Chromium (skipped without Playwright): every card in a notion, a rating moves a notion to priority 1."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return []
    bad = []
    import os
    with sync_playwright() as p:
        b = None
        import glob
        found = sorted(glob.glob(os.path.join(os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers"), "chromium-*", "chrome-*", "chrome")))
        exe = os.environ.get("TC_CHROMIUM") or (found[-1] if found else "/opt/pw-browsers/chromium")
        for opts in ({"channel": "chrome"}, {}, {"executable_path": exe}):
            try:
                b = p.chromium.launch(**opts)
                break
            except Exception:
                continue
        if b is None:
            print("no browser could be launched: browser checks skipped")
            return []
        pg = b.new_page()
        errs, net = [], []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("request", lambda r: net.append(r.url) if not r.url.startswith(("file:", "data:", "blob:")) else None)
        pg.goto(path.as_uri())
        pg.wait_for_timeout(300)
        ft = pg.evaluate("""async () => { await document.fonts.ready; return [!!document.documentElement.dataset.tirage,
            getComputedStyle(document.body).fontFamily, getComputedStyle(document.querySelector('h1')).fontFamily]; }""")
        if ft[0] and not (ft[1].startswith('"Funnel Sans"') and ft[2].startswith('"Funnel Display"')):
            bad.append(f"Taste fonts not applied: {ft[1:]}")
        left = pg.evaluate("document.querySelectorAll('#items > *, #s-sims > *').length")
        placed = pg.evaluate("document.querySelectorAll('.slot .card').length")
        if left or not placed:
            bad.append(f"{left} cards not placed, {placed} placed")
        # the last step of every notion is "I can do it alone", after its exercises and simulations
        order = pg.evaluate("""[...document.querySelectorAll('.slot')].map(s => [...s.children].map(c =>
            c.classList.contains('sais') ? 'sais' : c.classList.contains('tp-s') ? 'sim' : 'ex').join(','))""")
        if any(o and (o.split(",")[-1] != "sais" if "sais" in o else False) for o in order):
            bad.append(f"'I can do it alone' is not the last step of its notion: {order}")
        # a link opens the step that holds its target (the frame shows one step at a time)
        sim = pg.evaluate("document.querySelector('.slot .tp-s').id")
        pg.evaluate(f"location.hash = '#{sim}'")
        pg.wait_for_timeout(100)
        if not pg.locator(f"#{sim}").is_visible():
            bad.append("a link to a simulation did not open its step")
        pg.locator(f"#{sim} .rt-again").first.click()
        pg.wait_for_timeout(100)
        if not pg.locator(".band .pill.b-p1").count():
            bad.append("an Again rating of a simulation did not put a notion in priority 1")
        first = pg.evaluate("document.querySelector('.slot .tp-p .card').dataset.id")
        pg.evaluate("(a) => localStorage.setItem(a[0], JSON.stringify({items: {[a[1]]: {status: 'wrong'}}}))",
                    ["practice-v1:" + pg.evaluate("JSON.parse(document.getElementById('tc-data').textContent).slug"), first])
        pg.reload()
        pg.wait_for_timeout(300)
        if pg.locator(".band .pill.b-p1").count() < 1 or pg.evaluate("document.querySelector('[data-done]').textContent") != "2":
            bad.append("an exercise checked wrong and not rated is not counted as Again")
        # the wheel, below 1280 px: the page alone scrolls, by exactly the wheel step, never back (a
        # scroll call during the scroll would pull it back)
        pg.set_viewport_size({"width": 1100, "height": 800})
        pg.evaluate("location.hash = ''")  # the same hash twice fires no hashchange
        pg.wait_for_timeout(50)
        pg.evaluate(f"location.hash = '#{sim}'")
        pg.wait_for_timeout(100)
        if pg.evaluate("getComputedStyle(document.querySelector('.notion:not([hidden]) .np__body')).overflowY") != "visible":
            bad.append("the frame scrolls inside below 1280 px")
        moves = wheel(pg, 640, 400)
        if any(m != 300 for m in moves[:-1]) or moves[-1] < 0:
            bad.append(f"below 1280 px, wheel steps of 300 px moved the page by {moves}")
        # above 1280 px: the right pane scrolls inside, then hands the wheel back to the page
        body = "document.querySelector('.notion:not([hidden]) .np__body')"
        for height in (560, 460):  # fonts differ between machines: a lower window when the step fits
            pg.set_viewport_size({"width": 1400, "height": height})
            pg.evaluate("location.hash = ''")  # the same hash twice fires no hashchange
            pg.wait_for_timeout(50)
            pg.evaluate(f"location.hash = '#{sim}'")
            pg.wait_for_timeout(100)
            sizes = pg.evaluate(f"[{body}.scrollHeight, {body}.clientHeight]")
            if sizes[0] > sizes[1] + 20:
                break
        if sizes[0] <= sizes[1] + 20:
            bad.append(f"test case: the simulation step fits in the frame (scroll and client heights {sizes}), the inner scroll is not exercised")
        else:
            moves = wheel(pg, 900, 420, inner=body, start="document.querySelector('.app').getBoundingClientRect().top + scrollY - 60")
            end = pg.evaluate(f"[window.scrollY, document.documentElement.scrollHeight - innerHeight, {body}.scrollTop]")
            # at the end of the inner pane, macOS Chrome keeps the gesture on it for one more tick
            # (scroll latching): one step that moves nothing is allowed there, never two
            if min(moves) < 0 or moves[:-1].count(0) > 1 or end[0] < end[1] - 1 or not end[2]:
                bad.append(f"above 1280 px, the frame did not scroll inside then hand back to the page: moves {moves}, end {end}")
        pg.set_viewport_size({"width": 320, "height": 800})
        if pg.evaluate("document.documentElement.scrollWidth") > 330:
            wide = pg.evaluate("""[...document.querySelectorAll('body *')].filter(e => {
                for (let p = e.parentElement; p; p = p.parentElement) { const o = getComputedStyle(p).overflowX; if (o !== 'visible' && o !== 'clip') return false; }
                return e.getBoundingClientRect().right > 330; }).slice(0, 4).map(e => e.tagName + '.' + e.className + ' ' + Math.round(e.getBoundingClientRect().right))""")
            bad.append(f"horizontal scrolling at 320 px ({pg.evaluate('document.documentElement.scrollWidth')} px: {wide})")
        if errs or net:
            bad.append(f"errors {errs[:3]}, network {net[:3]}")
        b.close()
    return bad


def wheel(pg, x, y, inner=None, steps=60, start="0"):
    """Wheel steps of 300 px from `start` (a script: the page's scroll position), the mouse at (x, y):
    the moves of the page (plus the inner scroll of `inner`), until the bottom of the page. The pause
    before the first step ends any earlier scroll gesture (Chrome keeps a gesture on its first scroller)."""
    pos = f"window.scrollY + ({inner} ? {inner}.scrollTop : 0)" if inner else "window.scrollY"
    pg.evaluate(f"window.scrollTo(0, {start})")
    if inner:
        pg.evaluate(f"{inner}.scrollTop = 0")
    pg.mouse.move(x, y)
    pg.wait_for_timeout(600)
    moves, top = [], pg.evaluate("document.documentElement.scrollHeight - innerHeight")
    for _ in range(steps):
        y0 = pg.evaluate(pos)
        pg.mouse.wheel(0, 300)
        # the scroll lands when it lands (a loaded CI runner can apply one tick late, which read as
        # moves of 0 then 600): wait for the position to move, then to hold still, up to 1.5 s
        y, still = y0, 0
        for _ in range(30):
            pg.wait_for_timeout(50)
            now = pg.evaluate(pos)
            still = still + 1 if now == y and now != y0 else 0
            y = now
            if still >= 2:
                break
        moves.append(y - y0)
        if pg.evaluate("window.scrollY") >= top - 1:
            break
    return moves


def main(argv):
    if argv[:1] == ["--autotest"]:
        return autotest()
    args, opts = [], {}
    it = iter(argv)
    for a in it:
        if a in ("--sim", "--training", "--skin", "--design", "--seed"):
            opts[a[2:]] = next(it, None)
        else:
            args.append(a)
    if len(args) != 2:
        print(__doc__)
        return 2
    code, msg = build(args[0], args[1], opts.get("sim"), opts.get("training"), opts.get("skin"),
                      opts.get("design") or "taste", opts.get("seed"))
    print(msg)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
