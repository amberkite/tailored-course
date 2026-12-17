#!/usr/bin/env python3
"""The ready-made styles of a course: one name for a skin and the four layout settings at once.

Self-contained helper (standard library and layout.py, skins.py). The same code runs in the agent's
shell and, under Pyodide, in the Atelier page (references/workshop.md), so both propose the same
style with the same words.

A style sets the skin and the four layout settings (support, size, density, writing) in one choice.
Four styles, labels in templates/<lang>.json, key `styles` (the maintainer's choice of 2026-12-13,
evening: one base style, three variations of it):

    standard         basic, A4, 10.5 pt (full width, small margins), standard spacing, normal zones
    aere             clean, A4, 12 pt, airy, normal zones: a little larger, more air
    nb-condense      encre (black and white), A4, 10 pt, compact, small zones: saves ink and paper
    encyclopedie     encyclo (a Times face, small-capital titles, dropped capitals), A4, 12 pt, standard

The tablet is a setting (support), not a style. Every style can be adjusted setting by setting; the
Atelier keeps the user's own styles (a name and the five values) in its database.

A style is written in the course header as `skin:`, the nearest `profile:` of layout.py, then each
setting that differs from that profile, so the renderers need nothing new.

The recommendation is layout.recommend(), named: the style whose values are closest is named, and when
the recommendation differs from it, the style is "custom, after <style>" with the settings that
differ, each with its reason. One exception: when nothing points elsewhere (layout's default, eco),
the recommendation is Standard itself, standard spacing. Changing a setting by hand gives the same
"custom, after <style>".

Usage:
    python3 styles.py --list [--lang fr]
    python3 styles.py --recommend "age=13,reading=paper" [--lang fr]
    python3 styles.py --header classique [--set size=13,density=standard]
    python3 styles.py header DOSSIER.json [--objet cours|interro]   the header lines of course.md (or of
                                                 the mock exam) for the style of a Dossier's plan
    python3 styles.py skin DOSSIER.json --objet cartes   the skin of one output (cartes: the "skin" key of cards.json)
    python3 styles.py --json [--lang fr]          every style with its values and labels (the Atelier)
    python3 styles.py --atelier                  styles.json of the Atelier: catalogue and recommendation
                                                 table (A2|D4|F2), French and English
    python3 styles.py --autotest

Exit codes: 0 success, 1 failed autotest, 2 usage error.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import layout  # noqa: E402

STYLES = {
    "standard": {"skin": "basic", "support": "paper", "size": "10.5", "density": "standard", "writing": "normal"},
    "aere": {"skin": "clean", "support": "paper", "size": "12", "density": "airy", "writing": "normal"},
    "nb-condense": {"skin": "encre", "support": "paper", "size": "10", "density": "compact", "writing": "small"},
    "encyclopedie": {"skin": "encyclo", "support": "paper", "size": "12", "density": "standard", "writing": "normal"},
}
DEFAULT = "standard"
# The settings in groups, in the order the Atelier shows them (labels: templates, styles.groups).
GROUPS = (("page", ("support", "margins")), ("text", ("skin", "size", "accent")),
          ("space", ("density", "leading", "writing")))
# The fine settings (layout.FINE: margins, leading, accent) are never part of a style: a style leaves
# them at their first value, which keeps the page as before them; changing one makes the choice custom.
FINE = {a: v[0] for a, v in layout.FINE.items()}
KEYS = ("skin",) + tuple(layout.AXES) + tuple(FINE)
MAIN = ("skin",) + tuple(layout.AXES)


class StyleError(Exception):
    """An unknown style, or an invalid value of a setting."""


def labels(lang="en"):
    return _load(lang)["styles"]


def _load(lang):
    p = layout.TEMPLATES / f"{lang}.json"
    if not p.is_file():
        p = layout.TEMPLATES / "en.json"
    return json.loads(p.read_text(encoding="utf-8"))


def values(name):
    """The skin, the four settings and the fine settings (at their first value) of a style."""
    if name not in STYLES:
        raise StyleError(f"unknown style '{name}'; admitted styles: {', '.join(STYLES)}")
    return dict(STYLES[name], **FINE)


def style_id(name):
    """The id of a style from its id or its shown name in any language ("Aéré", "N&B condensé"),
    case and accents ignored."""
    import unicodedata

    def key(s):
        s = unicodedata.normalize("NFD", str(s)).encode("ascii", "ignore").decode().lower()
        return "".join(c for c in s if c.isalnum())
    want = key(name)
    for sid in STYLES:
        shown = [labels(lg)["names"][sid] for lg in ("fr", "en")]
        if want in [key(sid)] + [key(n) for n in shown]:
            return sid
    raise StyleError(f"unknown style '{name}'; admitted styles: {', '.join(STYLES)}")


def profile_of(choice):
    """The profile of layout.py nearest to a full choice (fewest differences; ties: PROFILES order)."""
    return min(layout.PROFILES, key=lambda p: sum(1 for k in MAIN if layout.PROFILES[p][k] != choice[k]))


def check(choice):
    """Validate a dict of skin and settings (missing keys are not filled in)."""
    out = {}
    for k, v in choice.items():
        if k not in KEYS:
            raise StyleError(f"unknown setting '{k}'; admitted: {', '.join(KEYS)}")
        v = str(v).strip().lower().replace(",", ".") if k in FINE else str(v).strip().lower()
        admitted = layout.skins.available() if k == "skin" else (layout.AXES.get(k) or layout.FINE[k])
        if v not in admitted:
            raise StyleError(f"invalid {k} '{v}'; admitted values: {', '.join(admitted)}")
        out[k] = v
    return out


def nearest(choice):
    """The style closest to a full choice (fewest differences; ties go to the style with the same skin,
    then to the order of STYLES)."""
    return min(STYLES, key=lambda name: (sum(1 for k in KEYS if values(name)[k] != choice[k]),
                                         values(name)["skin"] != choice["skin"], list(STYLES).index(name)))


def describe(choice, lang="en", base=None):
    """Name a full choice: {"style", "base", "custom", "changes", "label", "values", "profile"}.
    base: the style the user started from (kept when they change a setting by hand)."""
    choice = dict(FINE, **check(choice))
    for name in STYLES:
        if values(name) == choice:
            return {"style": name, "base": name, "custom": False, "changes": {}, "values": choice,
                    "profile": profile_of(choice), "label": labels(lang)["names"][name]}
    base = base if base in STYLES else nearest(choice)
    changes = {k: choice[k] for k in KEYS if values(base)[k] != choice[k]}
    lab = labels(lang)
    return {"style": "custom", "base": base, "custom": True, "changes": changes, "values": choice,
            "profile": profile_of(choice), "label": lab["custom"].format(style=lab["names"][base])}


def recommend(learner=None, lang="en"):
    """layout.recommend(), named as a style. Adds {"style", "base", "custom", "changes", "label",
    "values"} to its result; the reasons stay those of layout.recommend()."""
    rec = layout.recommend(learner, lang)
    if rec["profile"] == layout.DEFAULT_PROFILE:  # nothing points elsewhere: Standard itself
        rec = dict(rec, skin=STYLES["standard"]["skin"],
                   settings={a: STYLES["standard"][a] for a in layout.AXES})
        rec["reasons"] = dict(rec["reasons"], density=layout.labels(lang)["reasons"]["density_standard"])
    choice = dict(rec["settings"], skin=rec["skin"])
    named = describe(choice, lang)
    out = dict(rec)
    out.update({k: v for k, v in named.items() if k != "profile"})
    return out


def header(choice, base=None):
    """The header lines of course.md for a full choice: skin, profile, then each setting that
    differs from the profile (render_pdf.py and render_typst.py read them; option > header > profile)."""
    choice = dict(FINE, **check(choice))
    named = describe(choice, "en", base)
    prof = layout.PROFILES[named["profile"]]
    lines = [f"skin: {choice['skin']}", f"profile: {named['profile']}"]
    lines += [f"{a}: {choice[a]}" for a in layout.AXES if choice[a] != prof[a]]
    lines += [f"{a}: {choice[a]}" for a in FINE if choice[a] != FINE[a]]
    return lines


OBJECTS = ("cours", "interro", "cartes")


def plan_choice(export, objet="cours"):
    """(values, base) of the style of one output, from a Dossier export: plan.objets[objet] when the
    user gave that output its own style in the Atelier, else the plan's style (plan.valeurs). The style
    is a choice of output, made once the content exists (ADR 0006): presentation reads the Dossier's
    plan, the Dossier knows nothing of styles."""
    if objet not in OBJECTS:
        raise StyleError(f"unknown output '{objet}'; admitted: {', '.join(OBJECTS)}")
    plan = export.get("plan") or {}
    own = (plan.get("objets") or {}).get(objet) if not plan.get("lie", True) else None
    if own and own.get("valeurs"):
        return own["valeurs"], own.get("base")
    if not plan.get("valeurs"):
        raise StyleError("the plan has no style yet: the user chooses it once the course is written (Mise en forme)")
    return plan["valeurs"], plan.get("base")


def plan_header(export, objet="cours"):
    """The header lines of course.md (objet cours) or of the mock-exam sources (objet interro) for the
    style the plan gives that output."""
    values, base = plan_choice(export, objet)
    return header(values, base)


def options(choice, base=None):
    """The render options for render_typst.render(md, pdf, skin, options): the same as header()."""
    choice = dict(FINE, **check(choice))
    named = describe(choice, "en", base)
    prof = layout.PROFILES[named["profile"]]
    opts = {"profile": named["profile"]}
    opts.update({a: choice[a] for a in layout.AXES if choice[a] != prof[a]})
    opts.update({a: choice[a] for a in FINE if choice[a] != FINE[a]})
    return choice["skin"], opts


# The intake answers that decide the recommendation (references/intake.md): A2 the age band, D4 the
# current level (never stored), F2 how the course is read.
AGE_OF = {"8-11": 10, "12-15": 13, "16-18": 17, "adult": 30}  # an age inside each A2 band, not measured: layout.recommend() only compares it with 16
A2 = ("", "8-11", "12-15", "16-18", "adult")
D4 = ("ease", "pass", "struggling")
F2 = ("", "printed", "printed-bw", "screen", "both")


def learner_of(a2="", d4="pass", f2=""):
    """The learner dict of layout.recommend() from the intake answers A2, D4 and F2."""
    learner = {}
    if a2 in AGE_OF:
        learner["age"] = AGE_OF[a2]
    if d4 == "struggling":
        learner["struggling"] = "yes"
    if f2 == "screen":
        learner["reading"] = "tablet"
    elif f2:
        learner["reading"] = "paper"
    if f2 == "printed-bw":
        learner["bw"] = "yes"
    return learner


def table(lang="en"):
    """The recommendation for every combination of A2, D4 and F2, keyed "A2|D4|F2" (the Atelier shows
    it before its Python engine has loaded)."""
    out = {}
    for a in A2:
        for d in D4:
            for f in F2:
                r = recommend(learner_of(a, d, f), lang)
                out[f"{a}|{d}|{f}"] = {k: r[k] for k in ("style", "base", "custom", "changes", "values", "label", "reasons", "profile")}
    return out


def catalogue(lang="en"):
    """Every style with its values, its labels and the admitted values of each setting (the Atelier)."""
    lab = labels(lang)
    lay = layout.labels(lang)
    return {
        "default": DEFAULT,
        "styles": [{"key": s, "values": values(s), "name": lab["names"][s],
                    "description": lab["descriptions"][s]} for s in STYLES],
        "settings": {k: (layout.skins.available() if k == "skin" else list(layout.AXES.get(k) or layout.FINE[k]))
                     for k in KEYS},
        "monochrome": list(layout.MONOCHROME_SKINS), "accents": layout.ACCENTS,
        "groups": [{"key": g, "settings": list(ks)} for g, ks in GROUPS],
        "labels": {"axes": dict(lay["axes"], skin=lab["skin"]), "values": lay["values"],
                   "custom": lab["custom"], "adjust": lab["adjust"], "question": lab["question"],
                   "groups": lab["groups"], "skins": lab["skins"]},
    }


def autotest():
    fails = []

    def ok(cond, what):
        if not cond:
            fails.append(what)

    for lang in ("en", "fr"):
        lab = labels(lang)
        for s in STYLES:
            ok(s in lab["names"] and s in lab["descriptions"], f"{lang}: labels of {s}")
        ok("{style}" in lab["custom"], f"{lang}: custom label")
    for s in STYLES:
        ok(check(values(s)) == values(s) and set(values(s)) == set(KEYS), f"{s}: valid values")
        ok(describe(values(s))["style"] == s, f"{s} names itself")
    plan = {"valeurs": {"skin": "basic", "support": "paper", "size": "12", "density": "standard", "writing": "normal"},
            "base": "classique"}
    good = {"dossier": {"lang": "fr"}, "plan": plan}
    ok(plan_header(good) == ["skin: basic", "profile: pupil", "size: 12"], f"plan header {plan_header(good)}")
    try:
        plan_header({"dossier": {}})
        fails.append("a plan without a style gave a header")
    except StyleError:
        pass
    own = dict(good, plan=dict(plan, lie=False, objets={"interro": {"valeurs": dict(plan["valeurs"], skin="encre", size="10"),
                                                                    "base": "nb-condense"}}))
    ok(plan_header(own, "interro")[0] == "skin: encre" and plan_header(own) == plan_header(good), "header per output")
    ok(plan_header(dict(own, plan=dict(own["plan"], lie=True)), "interro") == plan_header(good), "linked outputs share the style")
    ok(plan_choice(own, "cartes")[0] == plan["valeurs"], "an output without its own style takes the plan's")
    ok(len({json.dumps(values(s), sort_keys=True) for s in STYLES}) == len(STYLES), "styles are distinct")
    ok(values("standard")["size"] == "10.5" and values("standard")["density"] == "standard", "standard values")
    ok(sorted(k for _, ks in GROUPS for k in ks) == sorted(KEYS), "groups hold every setting once")
    # The recommendation is layout.recommend(), only named; nothing particular gives Standard itself.
    cases = [({}, "standard", False), ({"age": "40"}, "standard", False), ({"age": "13"}, "standard", True),
             ({"age": "9", "struggling": "yes"}, "aere", True), ({"dyslexia": "yes"}, "aere", True),
             ({"age": "40", "bw": "yes"}, "nb-condense", True)]
    for learner, base, custom in cases:
        r = recommend(learner, "fr")
        lr = layout.recommend(learner, "fr")
        ok(r["base"] == base and r["custom"] == custom, f"recommend {learner}: {r['base']} custom={r['custom']}")
        if lr["profile"] != layout.DEFAULT_PROFILE:
            ok(r["values"] == dict(lr["settings"], skin=lr["skin"], **FINE), f"recommend {learner}: values unchanged")
            ok(r["reasons"] == lr["reasons"], f"recommend {learner}: reasons unchanged")
    adult = recommend({"age": "40"}, "fr")
    ok(adult["values"] == values("standard") and adult["label"] == "Standard", f"adult {adult['label']}")
    pupil = recommend({"age": "13"}, "fr")
    ok(pupil["changes"].get("size") == "13", f"pupil changes {pupil['changes']}")
    ok(pupil["label"] == "Personnalisé, d'après Standard", f"pupil label {pupil['label']}")
    # A setting changed by hand keeps the base the user started from.
    c = dict(values("encyclopedie"), size="14")
    ok(describe(c, "en", "encyclopedie")["base"] == "encyclopedie", "hand change keeps its base")
    # The shown names are accepted as well as the ids.
    for shown, sid in (("Aéré", "aere"), ("N&B condensé", "nb-condense"), ("encyclopédie", "encyclopedie"), ("Standard", "standard")):
        ok(style_id(shown) == sid, f"style_id {shown}")
    # header() and options() round-trip through layout.resolve().
    for s in STYLES:
        for change in ({}, {"size": "13"}, {"skin": "encre", "writing": "large"}, {"support": "tablet"},
                       {"margins": "narrow", "leading": "1.5", "accent": "green"}):
            choice = dict(values(s), **change)
            meta = dict(line.split(": ", 1) for line in header(choice, s))
            lay = layout.resolve(meta, {}, quiet=True)
            ok(lay["skin"] == choice["skin"] and lay["settings"] == {a: choice[a] for a in layout.AXES},
               f"header {s} {change}")
            want_fine = dict({a: choice[a] for a in FINE},
                             **({"accent": "auto"} if choice["skin"] in layout.MONOCHROME_SKINS else {}))
            ok(lay["fine"] == want_fine, f"header {s} {change}: fine settings {lay['fine']}")
            skin, opts = options(choice, s)
            lay2 = layout.resolve({}, dict(opts, skin=skin), quiet=True)
            ok(lay2["skin"] == choice["skin"] and lay2["settings"] == lay["settings"] and lay2["fine"] == lay["fine"],
               f"options {s} {change}")
    # Scenario 5: a ready-made style writes no fine setting, so its PDF is the one before them.
    for s in STYLES:
        ok(not any(line.split(":")[0] in FINE for line in header(values(s), s)), f"{s}: no fine setting in its header")
        ok(describe(dict(values(s), leading="1.5"))["custom"], f"{s}: a fine setting makes the choice custom")
    for bad in ({"size": "11"}, {"skin": "pink"}, {"colour": "red"}):
        try:
            check(bad)
            fails.append(f"accepted {bad}")
        except StyleError:
            pass
    cat = catalogue("fr")
    ok(len(cat["styles"]) == 4 and cat["default"] == "standard", "catalogue")
    ok(set(cat["labels"]["groups"]) == {g for g, _ in GROUPS}, "catalogue: group labels")
    ok(set(cat["labels"]["skins"]) == set(layout.skins.available()), "catalogue: skin labels")
    for k in FINE:
        ok(k in cat["labels"]["axes"] and all(v in cat["labels"]["values"].get(k, {}) for v in layout.FINE[k]),
           f"catalogue: labels of {k}")
    json.dumps(cat)
    ok(learner_of("8-11", "struggling", "printed") == {"age": 10, "struggling": "yes", "reading": "paper"}, "learner_of")
    ok(learner_of("adult", "ease", "screen") == {"age": 30, "reading": "tablet"}, "learner_of screen")
    t = table("fr")
    ok(len(t) == len(A2) * len(D4) * len(F2), "table: every combination")
    ok(t["8-11|struggling|printed"]["base"] == "aere", "table: struggling child -> aere")
    ok(t["adult|pass|printed-bw"]["values"]["skin"] == "encre", "table: black and white -> encre")
    if fails:
        print("autotest: FAILED")
        for f in fails:
            print("  -", f)
        return 1
    print(f"autotest: ok ({len(STYLES)} styles, {len(cases)} recommendations, {len(t)} intake combinations)")
    return 0


def _lang(args):
    return args[args.index("--lang") + 1] if "--lang" in args and args.index("--lang") + 1 < len(args) else "en"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    try:
        if args == ["--autotest"]:
            return autotest()
        if args[:1] == ["--list"]:
            lab = labels(_lang(args))
            for s in STYLES:
                v = values(s)
                print(f"{s:15} {lab['names'][s]}: {lab['descriptions'][s]}")
                print(f"{'':15} skin {v['skin']}, " + ", ".join(f"{a} {v[a]}" for a in layout.AXES))
            return 0
        if args[:1] == ["--json"]:
            print(json.dumps(catalogue(_lang(args)), ensure_ascii=False, indent=1))
            return 0
        if args == ["--atelier"]:
            print(json.dumps({lg: dict(catalogue(lg), recommendations=table(lg)) for lg in ("fr", "en")},
                             ensure_ascii=False, sort_keys=True, separators=(",", ":")))
            return 0
        if args[:1] == ["--recommend"] and len(args) >= 2:
            print(json.dumps(recommend(layout.parse_learner(args[1]), _lang(args)), ensure_ascii=False, indent=1))
            return 0
        if args[:1] in (["header"], ["skin"]) and len(args) in (2, 4) and (len(args) == 2 or args[2] == "--objet"):
            export = json.loads(pathlib.Path(args[1]).read_text(encoding="utf-8"))
            objet = args[3] if len(args) == 4 else "cours"
            print("\n".join(plan_header(export, objet)) if args[0] == "header" else plan_choice(export, objet)[0]["skin"])
            return 0
        if args[:1] == ["--header"] and len(args) >= 2:
            sid = style_id(args[1])
            choice = values(sid)
            if "--set" in args:
                for pair in args[args.index("--set") + 1].split(","):
                    k, _, v = pair.partition("=")
                    choice[k.strip()] = v.strip()
            print("\n".join(header(choice, sid)))
            return 0
    except (StyleError, layout.LayoutError) as e:
        print(f"error: {e}")
        return 2
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
