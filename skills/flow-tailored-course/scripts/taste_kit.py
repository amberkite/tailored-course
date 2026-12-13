#!/usr/bin/env python3
"""The Taste design of a delivered HTML page: the parts that put the taste-kit into a page.

The kit is vendored in ../assets/taste-kit (built from the vault engine taste-kit, itself built from
Taste Skill v2.5.1, MIT, (c) 2026 Leonxlnx; fonts under the SIL OFL). It is one classic script, one
style sheet and the fonts in base64: the page still opens from file://, offline, with no request.

The variety of Taste comes from a deal (palette, hero, moments, ground, radius, font pair). Here it is
dealt with a seeded generator (assets/taste-kit/tirage.py, a port of Taste's moments.mjs generator):
the same seed gives the same page, another seed gives another page. Default seed: "<title>|<date>".

    import taste_kit
    p = taste_kit.parts(seed="Second-degree equations|2026-12-13")
    p["attrs"]   attributes of <html> (data-type, data-radius, data-ground, data-tirage, data-motion)
    p["head"]    the fonts, the kit's style sheet (in a cascade layer: the page's own rules win) and
                 the dealt palette and type tokens
    p["map"]     a style that maps the page's own tokens (--bg, --ink, --soft, ...) to the dealt ones, and
                 gives the white exercise cards the first dealt colour that reads on white
    p["script"]  the kit's script, to put last in <body>
    p["deal"]    the deal itself (palette id, ground, radius, ...)

    python3 taste_kit.py --autotest
Standard library only. It imports nothing from any other skill.
"""
import hashlib
import html
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
KIT = HERE.parent / "assets" / "taste-kit"
sys.path.insert(0, str(KIT))
import tirage  # noqa: E402


class KitError(RuntimeError):
    pass


def _read(name):
    return (KIT / "dist" / name).read_text(encoding="utf-8")


def check():
    """The vendored files against their MANIFEST (a hand edit of dist/ is refused)."""
    man = json.loads(_read("MANIFEST.json"))
    bad = [f for f, v in man["files"].items()
           if hashlib.sha256((KIT / "dist" / f).read_bytes()).hexdigest() != v["sha256"]]
    if bad:
        raise KitError("taste-kit files changed by hand: " + ", ".join(bad))
    return man


def _luminance(hexa):
    def ch(c):
        c = int(c, 16) / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    h = hexa.lstrip("#")
    r, g, b = (ch(h[i:i + 2]) for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(a, b):
    la, lb = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def parts(seed, page="software"):
    check()
    d = tirage.tirer(seed, page=page, moments=1)
    tk = d["palette"]["jetons"]
    scheme = "dark" if _luminance(tk["bg"]) < 0.18 else "light"
    attrs = {"data-type": page, "data-radius": d["arrondi"], "data-ground": d["fond"],
             "data-tirage": d["graine"], "data-motion": "", "data-scheme": scheme}
    head = (f"<style>\n{_read('fonts-funnel.css')}</style>\n"
            f"<style>\n@layer taste {{\n{_read('taste-kit.css')}\n}}\n</style>\n"
            f"<style>\n{d['palette']['css']}\n{(d['police'] or {}).get('css', '')}\n</style>")
    # the page's own tokens take the dealt ones; color-scheme follows the palette, so the page's
    # light-dark() colours (right, wrong, warning) pick the side that reads on it
    mapping = (
        "<style>\n"
        f"html[data-tirage]{{color-scheme:{scheme};--bg:var(--p-bg);--raise:var(--p-surface);--ink:var(--p-ink);"
        "--soft:var(--p-muted);--accent:var(--p-accent);--accent-ink:var(--p-accent-ink);"
        "--rule:color-mix(in oklab,var(--p-ink) 18%,var(--p-bg));--tint:color-mix(in oklab,var(--p-accent) 16%,var(--p-bg));"
        "--r:var(--r-md)}\n"
        "html[data-tirage] body{font-family:var(--font-text)}\n"
        "html[data-tirage] :is(h1,h2){font-family:var(--font-display);font-weight:var(--display-weight);"
        "letter-spacing:var(--display-tracking)}\n"
        "</style>")
    # the exercise and simulation cards stay white (their engines draw them so): their one colour is the
    # first dealt colour that reads on white (WCAG 4.5:1), the accent when it can
    on_white = next(tk[k] for k in ("accent", "action", "inv-bg", "ink") if _contrast(tk[k], "#ffffff") >= 4.5) \
        if any(_contrast(tk[k], "#ffffff") >= 4.5 for k in ("accent", "action", "inv-bg", "ink")) else "#1d1d1f"
    mapping = mapping.replace("</style>", (
        f":is(.tp-p,.tp-s){{--blue:{on_white};--r:var(--r-md);font-family:var(--font-text)}}\n"
        ":is(.tp-p,.tp-s) :is(h1,h2,h3){font-family:var(--font-display);font-weight:var(--display-weight)}\n</style>"))
    js = _read("taste-kit.js").replace("</script", "<\\/script")
    return {"attrs": "".join(f' {k}="{html.escape(v)}"' if v else f" {k}" for k, v in attrs.items()),
            "head": "<!-- Taste design: taste-kit (Taste Skill v2.5.1, github.com/Leonxlnx/taste-skill, MIT licence, "
                    "(c) 2026 Leonxlnx); fonts under the SIL Open Font License. -->\n" + head,
            "map": mapping, "script": f"<script>\n{js}\n</script>", "deal": d}


def autotest():
    bad = []
    try:
        man = check()
    except KitError as e:
        return print(f"autotest: FAILED\n  - {e}") or 1
    a, b = parts("Equations|2026-12-13"), parts("Equations|2026-12-13")
    if a != b:
        bad.append("same seed, different parts")
    seen = {parts(f"course {i}|2026-12-13")["deal"]["palette"]["id"] for i in range(20)}
    if len(seen) < 8:
        bad.append(f"little variety: {len(seen)} palettes for 20 seeds")
    for k in ("<script type=\"module\"", "fonts.googleapis", "Math.random"):
        if k in a["head"] + a["script"]:
            bad.append(f"kit holds {k}")
    if "@layer taste" not in a["head"]:
        bad.append("the kit's style sheet is not in its cascade layer")
    if bad:
        print("autotest: FAILED\n  - " + "\n  - ".join(bad))
        return 1
    print(f"autotest: ok (kit {man['taste_skill']}, same seed same parts, {len(seen)} palettes for 20 seeds)")
    return 0


if __name__ == "__main__":
    sys.exit(autotest() if sys.argv[1:] == ["--autotest"] else (print(__doc__) or 2))
