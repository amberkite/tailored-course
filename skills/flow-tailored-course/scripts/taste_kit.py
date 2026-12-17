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
                 gives the white exercise cards the first dealt colour that reads on white; for a light
                 deal, a dark version of it for a system in dark mode (dark_tokens)
    p["script"]  the kit's script, to put last in <body>
    p["deal"]    the deal itself (palette id, ground, radius, ...)

    python3 taste_kit.py --autotest
Standard library only. It imports nothing from any other skill.
"""
import hashlib
import html
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
KIT = HERE.parent / "assets" / "taste-kit"
sys.path.insert(0, str(KIT))
import tirage  # noqa: E402
sys.path.insert(0, str(HERE))
import skill_files  # noqa: E402  (the built kit, read from the disk)


class KitError(RuntimeError):
    pass


def _read(name):
    return skill_files.kit_text(name)


def check():
    """The vendored files against their MANIFEST (a hand edit of dist/ is refused)."""
    man = json.loads(_read("MANIFEST.json"))
    bad = [f for f, v in man["files"].items()
           if hashlib.sha256(skill_files.kit_bytes(f)).hexdigest() != v["sha256"]]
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


def _oklch(hexa):
    """#rrggbb -> (L, C, h) in OKLCH."""
    h = hexa.lstrip("#")

    def lin(c):
        c = int(c, 16) / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(h[i:i + 2]) for i in (0, 2, 4))
    l_ = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m_ = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s_ = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    bb = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def _mix(a, b, t):
    """color-mix(in oklab, a t, b): a share t of a into b."""
    la, ca, ha = _oklch(a)
    lb, cb, hb = _oklch(b)
    xa, ya = ca * math.cos(math.radians(ha)), ca * math.sin(math.radians(ha))
    xb, yb = cb * math.cos(math.radians(hb)), cb * math.sin(math.radians(hb))
    x, y = t * xa + (1 - t) * xb, t * ya + (1 - t) * yb
    return _hex(t * la + (1 - t) * lb, math.hypot(x, y), math.degrees(math.atan2(y, x)) % 360)


def _hex(L, C, H):
    """(L, C, h) in OKLCH -> #rrggbb; the chroma shrinks until the colour fits in sRGB."""
    for _ in range(60):
        a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
        l_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
        m_ = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
        s_ = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
        rgb = (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
               -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
               -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_)
        if all(-1e-4 <= v <= 1 + 1e-4 for v in rgb):
            break
        C *= 0.92
    def enc(v):
        v = min(1.0, max(0.0, v))
        return round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))
    return "#" + "".join(f"{enc(v):02x}" for v in rgb)


def dark_tokens(tk):
    """A dark version of a light dealt palette, for a system in dark mode: same hues, the ground and
    surfaces dark, the text light, the accent and the action lightened until they read on the dark
    ground (WCAG 4.5:1). The inverted tokens (inv-*) and the lit grounds stay as dealt, as on the
    palettes dealt dark."""
    out = {}
    _, cb, hb = _oklch(tk["bg"])
    out["bg"] = _hex(0.19, min(cb, 0.02), hb)
    out["surface"] = _hex(0.245, min(cb, 0.022), hb)
    _, ci, hi = _oklch(tk["ink"])
    out["ink"] = _hex(0.95, min(ci, 0.015), hi)
    _, cm, hm = _oklch(tk["muted"])
    out["muted"] = _hex(0.78, min(cm, 0.03), hm)
    for k in ("accent", "action"):
        L, C, H = _oklch(tk[k])
        col = tk[k]
        while (_contrast(col, out["bg"]) < 4.5 or _contrast(col, out["surface"]) < 4.5) and L < 0.99:
            L += 0.01
            col = _hex(L, C, H)
        out[k] = col
        out[k + "-ink"] = out["bg"] if _contrast(col, out["bg"]) >= 4.5 else "#000000"
    return out


def readable(tk):
    """The dealt tokens that are text (muted, accent, action) moved, in lightness only, until they read on
    the ground and the surface (WCAG 4.5:1): darker on a light deal, lighter on a dark one. The ink on
    the accent and the action follows (black or white, whichever reads best). Returns only the tokens
    it changed; a deal that already reads is left as dealt."""
    out = {}
    dark = _luminance(tk["bg"]) < 0.18
    for k in ("accent", "action", "muted"):
        col = tk[k]
        # the grounds a text of this token stands on: the page, the surface, and for the muted text the
        # page's tint (16 % of the accent into the ground, as the page's --tint)
        grounds = [tk["bg"], tk["surface"]]
        if k == "muted":
            grounds.append(_mix(out.get("accent", tk["accent"]), tk["bg"], 0.16))
        if min(_contrast(col, g) for g in grounds) >= 4.5:
            continue
        L, C, H = _oklch(col)
        while min(_contrast(col, g) for g in grounds) < 4.5 and 0.0 < L < 1.0:
            L = min(1.0, L + 0.01) if dark else max(0.0, L - 0.01)
            col = _hex(L, C, H)
        out[k] = col
        if k != "muted":
            ink = tk.get(k + "-ink", "#ffffff")
            if _contrast(col, ink) < 4.5:
                out[k + "-ink"] = max(("#000000", "#ffffff"), key=lambda c: _contrast(col, c))
    return out


def parts(seed, page="software"):
    check()
    d = tirage.tirer(seed, page=page, moments=1)
    tk = dict(d["palette"]["jetons"])
    fix = readable(tk)
    tk.update(fix)
    scheme = "dark" if _luminance(tk["bg"]) < 0.18 else "light"
    attrs = {"data-type": page, "data-radius": d["arrondi"], "data-ground": d["fond"],
             "data-tirage": d["graine"], "data-motion": "", "data-scheme": scheme}
    head = (f"<style>\n{_read('fonts-funnel.css')}</style>\n"
            f"<style>\n@layer taste {{\n{_read('taste-kit.css')}\n}}\n</style>\n"
            f"<style>\n{d['palette']['css']}\n{(d['police'] or {}).get('css', '')}\n"
            + (":root{" + ";".join(f"--p-{k}:{v}" for k, v in fix.items()) + "}\n" if fix else "")
            + "</style>")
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
    if scheme == "light":
        # a system in dark mode turns a light deal dark (its dark tokens, the cards included); a deal
        # dealt dark stays as it is in both modes
        dk = dark_tokens(tk)
        p = ";".join(f"--p-{k}:{v}" for k, v in dk.items())
        cards = (f"--ink:{dk['ink']};--muted:{dk['muted']};--blue:{dk['accent']};--box:{dk['surface']};"
                 f"--line:color-mix(in oklab,{dk['ink']} 22%,{dk['bg']});--ok:#7fe0ad;--bad:#ff8f84;--paper:{dk['bg']};"
                 f"--on-blue:{dk['accent-ink']};--muted2:{dk['muted']};--field:color-mix(in oklab,{dk['ink']} 45%,{dk['bg']});"
                 f"--sel:color-mix(in oklab,{dk['accent']} 22%,{dk['bg']});--changed:#3a3212;"
                 f"--bg:{dk['bg']};--raise:{dk['surface']};--soft:{dk['muted']};--accent:{dk['accent']};"
                 f"--accent-ink:{dk['accent-ink']};--rule:color-mix(in oklab,{dk['ink']} 18%,{dk['bg']});"
                 f"--tint:color-mix(in oklab,{dk['accent']} 16%,{dk['bg']})")
        mapping = mapping.replace("</style>", (
            f"@media (prefers-color-scheme:dark){{html[data-tirage][data-scheme=light]{{color-scheme:dark;{p}}}"
            f"html[data-tirage][data-scheme=light] .slot :is(.tp-p,.tp-s){{{cards}}}}}\n</style>"))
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
    # the dark version of every light palette of the catalogue reads: text, muted text and accent on
    # the ground and the surface, and the accent's own ink on it (WCAG 4.5:1); only light deals get it
    lights = 0
    for pal in json.loads(_read("catalogues.json"))["palettes"]:
        tk = {"bg": pal["bg"], "surface": pal["surface"], "ink": pal["ink"], "muted": pal["muted"],
              "accent": pal["accent"], "action": pal.get("action", pal["accent"])}
        if _luminance(tk["bg"]) < 0.18:
            continue
        lights += 1
        dk = dark_tokens(tk)
        low = [f"{k} on {g}" for k in ("ink", "muted", "accent", "action") for g in ("bg", "surface")
               if _contrast(dk[k], dk[g]) < 4.5] + [k for k in ("accent", "action") if _contrast(dk[k], dk[k + "-ink"]) < 4.5]
        if low or _luminance(dk["bg"]) > 0.05:
            bad.append(f"dark version of {pal['id']}: {low or 'ground not dark'}")
    for sd in (f"course {i}|2026-12-13" for i in range(20)):
        q = parts(sd)
        if ('data-scheme="light"' in q["attrs"]) != ("prefers-color-scheme:dark" in q["map"]):
            bad.append(f"{sd}: the dark-mode rule and the dealt scheme disagree")
    # every palette of the catalogue, once made readable: its text tokens read on its ground and surface
    for pal in json.loads(_read("catalogues.json"))["palettes"]:
        tk = {"bg": pal["bg"], "surface": pal["surface"], "ink": pal["ink"], "muted": pal["muted"],
              "accent": pal["accent"], "accent-ink": pal["accentInk"], "action": pal.get("action", pal["accent"]),
              "action-ink": pal.get("actionInk", pal["accentInk"])}
        tk.update(readable(tk))
        tk["tint"] = _mix(tk["accent"], tk["bg"], 0.16)
        low = [f"{k} on {g}" for k in ("ink", "muted", "accent", "action") for g in ("bg", "surface")
               if _contrast(tk[k], tk[g]) < 4.5] + [k for k in ("accent", "action") if _contrast(tk[k], tk[k + "-ink"]) < 4.5]
        low += ["muted on tint"] if _contrast(tk["muted"], tk["tint"]) < 4.5 else []
        if low:
            bad.append(f"readable {pal['id']}: {low}")
    if "@layer taste" not in a["head"]:
        bad.append("the kit's style sheet is not in its cascade layer")
    if bad:
        print("autotest: FAILED\n  - " + "\n  - ".join(bad))
        return 1
    print(f"autotest: ok (kit {man['taste_skill']}, same seed same parts, {len(seen)} palettes for 20 seeds, dark versions of {lights} light palettes read)")
    return 0


if __name__ == "__main__":
    sys.exit(autotest() if sys.argv[1:] == ["--autotest"] else (print(__doc__) or 2))
