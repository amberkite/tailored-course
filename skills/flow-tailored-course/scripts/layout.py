#!/usr/bin/env python3
"""The layout settings of a course PDF: support, size, density, writing, and the six profiles.

Self-contained helper (standard library only), imported by render_pdf.py and
build_layout_explorer.py. A layout setting is orthogonal to the skin (skins.py): the skin decides
the look (font, colours, boxes), the four settings decide how much fits on a page.

    support   paper (A4, default) | tablet (a 4:3 portrait screen page, 180 x 240 mm, thin margins,
              no print margins; links and contents unchanged)
    size      10 | 10.5 (default, profile eco) | 12 | 13 | 14   point size of the running text;
              headings follow. 10 and 10.5 are the paper-saving sizes: the text runs the full width
              between margins of 14 mm (16 mm at the bottom), and the small texts (tables, captions,
              notes, at or under the running size) keep their size. 12 to 14 keep the measure of 45 to 70
              characters per line. Under 12 pt is advised against, never refused, where the readability
              rules are required: the struggling-child profile, the lisible skin, a struggling or
              dyslexic learner (references/print.md §3): the render goes on, an `advice:` line on
              stderr; with the pupil profile, the same.
    density   airy | standard | compact (default, profile eco) | dense
              line height 1.5 / 1.4 / 1.3 / 1.2 and the space between blocks; in compact and dense
              the sections follow each other instead of each opening a new page (the cover and
              contents, the cheat sheet and the answer key keep their page break); dense also
              tightens the space between blocks further and widens the column to about 68
              characters per line, for a long course printed for a confident adult reader (a
              `advice:` on stderr when it meets a young, struggling or dyslexic reader's profile,
              the `lisible` skin or a learner under 16; the render goes on)
    writing   small | normal (default) | large
              answer zones (`<!-- zone: N -->`) 0.75 / 1 / 1.5 times as high, wider ruling

By default the margins follow from the size: at 12 to 14 pt the text column is computed from the size
and the support so that a line holds 45 to 70 characters (references/print.md §4, aiming at about 62);
at 10 and 10.5 pt it is the full width between the margins of the first prototype (14 mm, 16 mm at
the bottom; the tablet page keeps its thin margins). The fine settings margins, leading and accent
(FINE, below) adjust the page within these bounds.

Profiles set everything, skin included:
    eco               basic, paper, 10.5, compact, normal (the default: full width, small margins)
    struggling-child  lisible, paper, 14, airy, large
    pupil             basic, paper, 13, standard, normal
    adult-paper       encre, paper, 12, compact, normal
    adult-tablet      clean, tablet, 12, standard, small
    quick-review      basic, paper, 12, compact, small

Priority, axis by axis: command-line option > explicit key of the course header > profile >
default. Since 0.10.0 the default is the profile `eco` (sobriety on paper, the maintainer's
decision of 2026-12-13): a course that names no profile gets eco's values on every axis it does not
set. Where the readability rules are required (the `lisible` skin, a struggling or dyslexic learner)
there is no implicit eco: an axis nothing sets keeps the skin's own value (12 pt and its own
spacing; 13 pt in `lisible`), as before 0.10.0.
An invalid value is a usage error (exit 2) that lists the admitted values.

recommend(learner) proposes a profile, adjusted settings and one reason per setting, sourced in
references/print.md (labels in templates/<lang>.json, key `layout`).

Sources of the numbers (references/print.md, §5, table « The layout settings »): LINE_HEIGHT, the
line heights 1.5 / 1.4 / 1.3 / 1.2 of the densities (§4, Butterick and the BDA, grade C; Rello et
al. 2016, grade B); PAGE, A4 paper and the 180 x 240 mm tablet page (a design choice of the skill,
no study cited); ZONE_FACTOR, the answer zones x 0.75 / 1 / 1.5 (a design choice of the skill, no
study cited); SPACING, the space between blocks, and RULING, the ruling of the answer zones (settings
of the skill, not measured: §5, « Two numbers under the settings », gives the nearest references and
how to calibrate them); LEGACY_RULING is RULING's normal step, for a course written before `writing`.

Usage:
    python3 layout.py --list
    python3 layout.py --recommend "age=9,struggling=yes" [--lang fr]
    python3 layout.py --autotest

Exit codes: 0 success, 1 failed autotest, 2 usage error.
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import skins  # noqa: E402

TEMPLATES = HERE.parent / "templates"
AXES = {
    "support": ("paper", "tablet"),
    "size": ("10", "10.5", "12", "13", "14"),
    "density": ("airy", "standard", "compact", "dense"),
    "writing": ("small", "normal", "large"),
}
# The values of an axis nothing sets when no profile applies: the skin's own (source "default").
DEFAULTS = {"support": "paper", "size": "12", "density": "standard", "writing": "normal"}
DEFAULT_PROFILE = "eco"  # since 0.10.0: the profile of a course that names none (references/print.md §0)
PROFILES = {
    "eco": {"skin": "basic", "support": "paper", "size": "10.5", "density": "compact", "writing": "normal"},
    "struggling-child": {"skin": "lisible", "support": "paper", "size": "14", "density": "airy", "writing": "large"},
    "pupil": {"skin": "basic", "support": "paper", "size": "13", "density": "standard", "writing": "normal"},
    "adult-paper": {"skin": "encre", "support": "paper", "size": "12", "density": "compact", "writing": "normal"},
    "adult-tablet": {"skin": "clean", "support": "tablet", "size": "12", "density": "standard", "writing": "small"},
    "quick-review": {"skin": "basic", "support": "paper", "size": "12", "density": "compact", "writing": "small"},
}
LINE_HEIGHT = {"airy": 1.5, "standard": 1.4, "compact": 1.3, "dense": 1.2}
# Space between blocks: paragraph, list item, box, heading above (em of the running text).
SPACING = {"airy": (0.75, 0.35, 1.1, 1.6), "standard": (0.45, 0.22, 0.8, 1.3), "compact": (0.22, 0.1, 0.5, 0.9),
           "dense": (0.15, 0.06, 0.4, 0.75)}
ZONE_FACTOR = {"small": 0.75, "normal": 1.0, "large": 1.5}
RULING = {"small": 7.0, "normal": 7.8, "large": 9.6}  # mm between two writing lines
LEGACY_RULING = RULING["normal"]
PAGE = {"paper": (210.0, 297.0), "tablet": (180.0, 240.0)}
TABLET_MARGINS = (10.0, 10.0, 15.0)  # top, sides, bottom (the footer lives in the bottom one)
ECO_MARGINS = (14.0, 14.0, 16.0)  # top, sides, bottom at 10 and 10.5 pt: the first prototype's sheet
FULL_WIDTH_UNDER = 12.0  # a size under this runs the full width (no measure of 45 to 70 characters)
READABLE_FLOOR = 12.0  # references/print.md §3: the floor where the readability rules are required
TARGET_CHARS = 62  # references/print.md §4: 45 to 70, aim 60 to 65
DENSE_CHARS = 68  # density dense: about 68 characters per line, the long end of the range, fewer lines
CHAINED = ("compact", "dense")  # densities in which the sections follow each other
SOURCES = ("option", "header", "profile", "default")
# The fine settings (the maintainer's scenarios of 2026-12-17): never in a profile or a ready-made style,
# set only by an option or the course header. Their first value keeps the page as it was before them
# (a style that leaves them alone renders byte for byte as before).
#   margins  normal (the margins above) | narrow | wide. At 12 pt and more the column keeps its 45 to 70
#            characters: narrower margins only centre it, they never lengthen the line.
#   leading  auto (the density's line height) | 1.2 | 1.3 | 1.4 | 1.5: the space between lines only;
#            the density still sets the space between blocks and the page breaks.
#   accent   auto (the skin's own) | blue | green | brick | violet | charcoal: titles, rules, links.
#            Each keeps a contrast of 4.5:1 at least on the page (white) and on the screen background of
#            every skin (autotest). Ignored by a black-and-white skin (encre).
FINE = {
    "margins": ("normal", "narrow", "wide"),
    "leading": ("auto", "1.2", "1.3", "1.4", "1.5"),
    "accent": ("auto", "blue", "green", "brick", "violet", "charcoal"),
}
FINE_MARGINS = {  # top, sides, bottom (mm), by support
    ("paper", "narrow"): (10.0, 10.0, 12.0), ("paper", "wide"): (20.0, 24.0, 22.0),
    ("tablet", "narrow"): (6.0, 6.0, 12.0), ("tablet", "wide"): (14.0, 16.0, 18.0),
}
ACCENTS = {"blue": "#1f5fa8", "green": "#2e6b30", "brick": "#a63d2a", "violet": "#6a3d9a", "charcoal": "#3a3f44"}
MONOCHROME_SKINS = ("encre",)  # black and white: no accent colour


class LayoutError(Exception):
    """An unknown profile or an invalid value of a setting."""


def _norm(axis, value):
    v = str(value).strip().lower()
    if axis in FINE:
        v = v.replace(",", ".")
        if v not in FINE[axis]:
            raise LayoutError(f"invalid {axis} '{value}'; admitted values: {', '.join(FINE[axis])}")
        return v
    if axis == "size":
        v = re.sub(r"\s*pt$", "", v).replace(",", ".")
        v = {"10.0": "10", "10.50": "10.5", "12.0": "12", "13.0": "13", "14.0": "14"}.get(v, v)
    if v not in AXES[axis]:
        raise LayoutError(f"invalid {axis} '{value}'; admitted values: {', '.join(AXES[axis])}")
    return v


def check_profile(name):
    if not name:
        return None
    n = str(name).strip().lower()
    if n not in PROFILES:
        hint = (" (an unfilled template placeholder: ask the user the style, F4, and the layout, F5)"
                if "{{" in str(name) else "")
        raise LayoutError(f"unknown profile '{name}'; admitted profiles: {', '.join(PROFILES)}{hint}")
    return n


# Profiles meant for a young, struggling or dyslexic reader: `dense` is not recommended with them.
YOUNG_PROFILES = ("struggling-child", "pupil")


def dense_notes(lay, learner=None):
    """Why `density: dense` is not recommended for this layout and learner ([] when nothing speaks
    against it): a young or struggling reader's profile, the `lisible` skin, a learner under 16,
    struggling or dyslexic (references/print.md §5). One line naming every reason."""
    if not is_dense(lay):
        return []
    why = []
    if lay["profile"] in YOUNG_PROFILES:
        why.append(f"the profile {lay['profile']} is meant for a young or struggling reader")
    if lay["skin"] == "lisible":
        why.append("the skin lisible is meant for struggling or dyslexic readers")
    L = learner or {}
    try:
        age = int(float(str(L.get("age", "")).strip())) if str(L.get("age", "")).strip() else None
    except ValueError:
        age = None
    if age is not None and age < 16:
        why.append(f"the learner is {age}, under 16")
    if _yes(L.get("struggling", "")) or _yes(L.get("dyslexia", "")):
        why.append("the learner struggles with reading or is dyslexic")
    if not why:
        return []
    return [f"advice: density dense is not recommended here: {'; '.join(why)}. It is meant for a confident adult "
            "reader (references/print.md §5); the render goes on"]


def contrast(fg, bg):
    """The WCAG 2 contrast ratio of two #rrggbb colours (1 to 21)."""
    def lum(h):
        c = [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    a, b = sorted((lum(fg), lum(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)


# The backgrounds an accent colour is read on: the sheet, each skin's screen background, the tinted
# boxes of the themes whose titles take the accent (skins/*.typ).
ACCENT_BACKGROUNDS = ("#ffffff", "#eef5fb", "#e5edf6", "#eef5fc")


def leading(lay):
    """The line height: the fine setting `leading` when set, else None (the density's, or the skin's)."""
    v = (lay or {}).get("fine", {}).get("leading", "auto")
    return None if v == "auto" else float(v)


def accent(lay):
    """The accent colour (#rrggbb) chosen for titles, rules and links, or None (the skin's own)."""
    v = (lay or {}).get("fine", {}).get("accent", "auto")
    return None if v == "auto" or lay.get("skin") in MONOCHROME_SKINS else ACCENTS[v]


def leading_notes(lay, learner=None):
    """Why a line height under 1.4 is not recommended here ([] otherwise): the lisible skin, a learner under 16, struggling or dyslexic (references/print.md
    §4: 1.4 to 1.5 for these readers). Advice only: the render goes on."""
    lh = leading(lay)
    if lh is None or lh >= 1.4:
        return []
    why = []
    if lay["skin"] == "lisible":
        why.append("the skin lisible is meant for struggling or dyslexic readers")
    L = learner or {}
    try:
        age = int(float(str(L.get("age", "")).strip())) if str(L.get("age", "")).strip() else None
    except ValueError:
        age = None
    if age is not None and age < 16:
        why.append(f"the learner is {age}, under 16")
    if _yes(L.get("struggling", "")) or _yes(L.get("dyslexia", "")):
        why.append("the learner struggles with reading or is dyslexic")
    if not why:
        return []
    return [f"advice: a line height of {lay['fine']['leading']} is not recommended here: {'; '.join(why)}. "
            "1.4 or 1.5 for these readers (references/print.md §4); the render goes on"]


def needs_readability(profile, skin, learner=None):
    """Why the readability rules are required here ([] when they are advice only): the profile
    struggling-child, the skin lisible, a struggling or dyslexic (or low-vision) learner
    (references/print.md §0 and §3: 12 pt at least, 45 to 70 characters per line)."""
    why = []
    if profile == "struggling-child":
        why.append("the profile struggling-child")
    if skin == "lisible":
        why.append("the skin lisible")
    L = learner or {}
    if _yes(L.get("struggling", "")) or _yes(L.get("dyslexia", "")):
        why.append("a struggling or dyslexic learner")
    return why


def full_width(lay):
    """True when the text runs the full width between the margins (the sizes under 12 pt, chosen)."""
    return bool(lay) and lay["source"]["size"] != "default" and float(lay["settings"]["size"]) < FULL_WIDTH_UNDER


def margins(lay):
    """(top, sides, bottom) of the page in mm: the fine setting `margins` when narrow or wide; else the
    tablet's thin margins, the eco margins at 10 and 10.5 pt on paper, else the skin's own."""
    fine = lay.get("fine", {}).get("margins", "normal")
    if fine != "normal":
        return FINE_MARGINS[(lay["settings"]["support"], fine)]
    if lay["settings"]["support"] == "tablet":
        return TABLET_MARGINS
    if full_width(lay):
        return ECO_MARGINS
    return _skin_facts(lay["skin"])["margins"]


def scaled_size(x, ratio, target):
    """A font size of the skin's stylesheet under the layout: multiplied by the ratio; at the sizes
    under 12 pt, a text already at or under the running size (tables, captions, notes) keeps its size,
    and a larger one (headings) never goes under the running size. The layout explorer (JavaScript)
    and the Typst skins (`pt()` in _common.typ) apply the same rule."""
    if ratio < 1 and target < FULL_WIDTH_UNDER:
        return x if x <= target else max(target, x * ratio)
    return x * ratio


def small_notes(lay, learner=None):
    """Why a size under 12 pt is not recommended here, where it is still allowed ([] when nothing
    speaks against it): the pupil profile, a learner under 16 (references/print.md §3)."""
    if not full_width(lay):
        return []
    why = []
    L = learner or {}
    try:
        age = int(float(str(L.get("age", "")).strip())) if str(L.get("age", "")).strip() else None
    except ValueError:
        age = None
    if age is not None and age < 16:
        why.append(f"the learner is {age}, under 16")
    elif age is None and lay["profile"] == "pupil":
        # the profile name alone does not say who reads: name the reader it was chosen for (first real test)
        why.append("the profile pupil was chosen for a reader under 16")
    if not why:
        return []
    return [f"advice: size {lay['settings']['size']} pt is not recommended here: {'; '.join(why)}. 12 pt at least "
            "for a young reader (references/print.md §3); the render goes on"]


def readability_advice(lay, learner=None):
    """The advice for a size under 12 pt where the readability rules are required ([] otherwise):
    the skill never refuses a layout choice of the user, it advises (references/print.md §3)."""
    if not full_width(lay):
        return []
    why = needs_readability(lay["profile"], lay["skin"], learner)
    if not why:
        return []
    return [f"advice: {lay['settings']['size']} pt is under the {READABLE_FLOOR:g} pt recommended for "
            f"{' and '.join(why)}; print.md §3; keep it or choose 12, 13 or 14"]


def resolve(meta=None, cli=None, learner=None, quiet=False):
    """Settle the skin and the four settings, axis by axis.

    meta: the course header (dict); cli: the command-line choices (dict with any of profile, skin,
    support, size, density, writing). Returns {"profile", "skin", "settings", "source", "active"}:
    source[axis] is option, header, profile or default; `active` is False when nothing at all was
    set, so the renderer leaves the skin untouched (only where no profile applies: since 0.10.0 a course
    naming no profile gets eco, see needs_readability(); `implicit` is True then; the internal option
    `_base: skin` asks for the skin's own values, the default before 0.10.0, for the autotests' before
    and after). A size under 12 pt where the readability rules are required is advised against, not refused.
    learner: what is known of the reader (age,
    struggling, dyslexia, as in recommend()). `notes`: the advice (a size under 12 pt where the readability
    rules are required, `dense`, a small size for a young reader), each printed on stderr as an `advice:` line
    unless quiet; it never stops the render."""
    meta, cli = meta or {}, {k: v for k, v in (cli or {}).items() if v not in (None, "")}
    profile = check_profile(cli.get("profile") or meta.get("profile"))
    implicit = False
    if profile is None and cli.get("_base") != "skin":
        # The default profile, unless the readability rules are required (the skin chosen, the learner).
        chosen = cli.get("skin") or meta.get("skin")
        try:
            chosen = skins.resolve(chosen) if chosen else None
        except skins.SkinError as e:
            raise LayoutError(str(e))
        if not needs_readability(None, chosen, learner):
            profile, implicit = DEFAULT_PROFILE, True
    prof = PROFILES.get(profile, {})
    settings, source = {}, {}
    for axis in AXES:
        for origin, src in (("option", cli), ("header", meta), ("profile", prof)):
            if src.get(axis) not in (None, ""):
                settings[axis], source[axis] = _norm(axis, src[axis]), origin
                break
        else:
            settings[axis], source[axis] = DEFAULTS[axis], "default"
    for origin, src in (("option", cli), ("header", meta), ("profile", prof)):
        if src.get("skin"):
            try:
                skin, source["skin"] = skins.resolve(src["skin"]), origin
            except skins.SkinError as e:
                raise LayoutError(str(e))
            break
    else:
        skin, source["skin"] = skins.resolve(None), "default"
    active = any(source[a] != "default" for a in AXES)
    fine = {}
    for axis in FINE:
        v = next((src[axis] for src in (cli, meta) if src.get(axis) not in (None, "")), FINE[axis][0])
        fine[axis] = _norm(axis, v)
    if skin in MONOCHROME_SKINS:
        fine["accent"] = "auto"
    lay = {"profile": profile, "skin": skin, "settings": settings, "source": source, "active": active,
           "implicit": implicit, "fine": fine}
    small = readability_advice(lay, learner)
    lay["notes"] = (small + dense_notes(lay, learner) + ([] if small else small_notes(lay, learner))
                    + leading_notes(lay, learner))
    if not quiet:
        for n in lay["notes"]:
            print(n, file=sys.stderr)
    return lay


def pop_layout_args(argv):
    """Remove --profile, --support, --size, --density, --writing and the fine settings --margins,
    --leading, --accent (with a value, or `--x=value`)."""
    names = ("profile",) + tuple(AXES) + tuple(FINE)
    found, rest, i = {}, [], 0
    while i < len(argv):
        a = argv[i]
        key = a[2:].split("=", 1)[0] if a.startswith("--") else None
        if key in names:
            if "=" in a:
                found[key], i = a.split("=", 1)[1], i + 1
            else:
                if i + 1 >= len(argv):
                    raise LayoutError(f"--{key} needs a value")
                found[key], i = argv[i + 1], i + 2
            if key == "profile":
                check_profile(found[key])
            else:
                _norm(key, found[key])
            continue
        rest.append(a)
        i += 1
    return found, rest


# ---- what the settings do to the page -------------------------------------------------------------

def _skin_facts(skin):
    raw = skins._raw(skin)
    size = float(re.search(r"body\s*\{[^}]*?font-size:\s*([\d.]+)pt", raw).group(1))
    m = re.search(r"@page\s*\{[^}]*margin:\s*([\d.]+)mm\s+([\d.]+)mm(?:\s+([\d.]+)mm)?", raw)
    margins = (float(m.group(1)), float(m.group(2)), float(m.group(3) or m.group(1)))
    char = re.search(r"--layout-char\s*:\s*([\d.]+)", raw)
    width = re.search(r"\.sec > div:not\(\.cheat\):not\(\.marker\)\s*\{\s*max-width:\s*([\d.]+)mm", raw)
    zone = re.search(r"\.zone\s*\{[^}]*repeating-linear-gradient\((#[0-9a-fA-F]+) 0 [\d.]+mm, (#[0-9a-fA-F]+) ", raw)
    cover = re.search(r"\.cover\s*\{[^}]*min-height:\s*([\d.]+)mm", raw)
    return {"size": size, "margins": margins, "char": float(char.group(1)) if char else 0.178,
            "width": float(width.group(1)) if width else 134.0,
            "zone": zone.groups() if zone else ("#fff", "#e4e4e4"),
            "cover": float(cover.group(1)) if cover else 250.0}


def text_size(lay):
    """Point size of the running text under this layout."""
    f = _skin_facts(lay["skin"])
    return float(lay["settings"]["size"]) if lay["source"]["size"] != "default" else f["size"]


def column_mm(lay):
    """Width of the text column (mm) and the width available between the page margins."""
    f = _skin_facts(lay["skin"])
    support = lay["settings"]["support"]
    side = margins(lay)[1]
    avail = PAGE[support][0] - 2 * side
    if full_width(lay):
        return round(avail, 1), avail
    dense = is_dense(lay)
    if lay["source"]["size"] == "default" and support == "paper" and not dense:
        return f["width"], avail
    target = DENSE_CHARS if dense else TARGET_CHARS
    return round(min(avail, target * f["char"] * text_size(lay)), 1), avail


def is_dense(lay):
    """True when the density `dense` was chosen (by option, header or profile)."""
    return bool(lay) and lay["source"]["density"] != "default" and lay["settings"]["density"] == "dense"


def chained(lay):
    """True when the sections follow each other (density compact or dense, chosen)."""
    return bool(lay) and lay["source"]["density"] != "default" and lay["settings"]["density"] in CHAINED


def zone_mm(lines, lay):
    """Height (mm) of an answer zone of `lines` lines: a whole number of writing lines."""
    if not lay or lay["source"]["writing"] == "default":
        return int(lines) * LEGACY_RULING
    w = lay["settings"]["writing"]
    pitch = RULING[w]
    n = max(1, round(int(lines) * ZONE_FACTOR[w] * LEGACY_RULING / pitch))
    return round(n * pitch, 2)


def body_mm(lay):
    """Height (mm) of the page body, between the top and bottom margins."""
    top, _, bottom = margins(lay)
    return PAGE[lay["settings"]["support"]][1] - top - bottom


WIDE_FIGURE_HEIGHT = 0.85  # a wide figure (`<!-- figure: wide -->`) is at most this share of the body high


def footer_inset(lay):
    """Distance (pt) from the page side to the footer drawn by PyMuPDF."""
    return 28.0 if lay and lay["settings"]["support"] == "tablet" else 42.0


def _fixed2(x):
    """x with 2 decimals, a tie rounded up, as JavaScript's toFixed(2) does (the layout explorer
    rebuilds the stylesheet in the browser, byte for byte): 16.625 gives 16.63, not 16.62."""
    import decimal
    return str(decimal.Decimal(x).quantize(decimal.Decimal("0.01"), rounding=decimal.ROUND_HALF_UP))


def _scale_fonts(css_text, ratio, target=None):
    target = FULL_WIDTH_UNDER if target is None else target
    return re.sub(r"font-size:\s*([\d.]+)pt",
                  lambda m: f"font-size: {_fixed2(scaled_size(float(m.group(1)), ratio, target))}pt", css_text)


LAYOUT_MARK = "\n/* layout (scripts/layout.py) */\n"


def stylesheet(lay):
    """The skin's stylesheet with the layout applied (the skin alone when nothing is set)."""
    base = skins.css(lay["skin"])
    if not lay["active"]:
        return base
    ratio, out = rules(lay)
    if ratio is not None:
        base = _scale_fonts(base, ratio, text_size(lay))
    return base + LAYOUT_MARK + "\n".join(out) + "\n"


def rules(lay):
    """What a layout adds to the skin: (font ratio or None, the CSS lines appended).

    stylesheet() = the skin, its `font-size: Xpt` scaled by scaled_size() (2 decimals), then
    LAYOUT_MARK and these lines. The layout explorer rebuilds the stylesheet in the browser from
    these two parts; its autotest checks that it gets this function's text, byte for byte."""
    f, s, src = _skin_facts(lay["skin"]), lay["settings"], lay["source"]
    out = []
    ratio = float(s["size"]) / f["size"] if src["size"] != "default" else None
    if src["support"] != "default" and s["support"] == "tablet":
        w, h = PAGE["tablet"]
        top, side, bottom = TABLET_MARGINS
        out.append(f"@page {{ size: {w:g}mm {h:g}mm; margin: {top:g}mm {side:g}mm {bottom:g}mm; }}")
        out.append(f".cover {{ min-height: {h - top - bottom - 8:g}mm; }}")
        out.append(".cover img.hero { max-height: 52mm; } figure img { max-height: 70mm; }")
        # the browser's 8 px body margin would narrow a column as wide as the page body (Typst has none)
        out.append("body { margin: 0; }")
    if full_width(lay) and s["support"] == "paper":
        top, side, bottom = ECO_MARGINS
        out.append(f"@page {{ margin: {top:g}mm {side:g}mm {bottom:g}mm; }}")
        out.append("body { margin: 0; }")  # as on the tablet page: the column is the whole page body
    if src["size"] != "default" or src["support"] != "default" or is_dense(lay):
        col, avail = column_mm(lay)
        ext = max(0.0, round((avail - col) / 2, 1))
        out.append(".sec > .num, .sec > h1, .sec > .function, .sec > div:not(.cheat):not(.marker) {"
                   f" max-width: {col:g}mm; margin-left: auto; margin-right: auto; }}")
        out.append(f".cover .for {{ max-width: {col:g}mm; }}")
        out.append(f".sec > div:not(.cheat) > table {{ width: calc(100% + 2 * {ext:g}mm); margin-left: -{ext:g}mm;"
                   f" margin-right: -{ext:g}mm; }}")
    if src["density"] != "default":
        d = s["density"]
        p, li, box, head = SPACING[d]
        out.append(f"body {{ line-height: {LINE_HEIGHT[d]}; }}")
        out.append(f"p {{ margin: {p * 0.5:g}em 0 {p:g}em; }} li {{ margin: {li:g}em 0; }}")
        out.append(f".callout {{ margin: {box:g}em 0; }} h2 {{ margin-top: {head:g}em; }} h3 {{ margin-top: {head * 0.75:g}em; }}")
        if d in CHAINED:
            out.append("section.sec { break-before: auto; margin-top: 9mm; }"
                       " section.sec:first-of-type, section.sec.brk, section.sec.brk-after + section.sec"
                       " { break-before: page; margin-top: 0; }")
    if src["writing"] != "default":
        pitch = RULING[s["writing"]]
        paper, line = f["zone"]
        out.append(f".zone {{ background-image: repeating-linear-gradient({paper} 0 {pitch - 0.3:g}mm,"
                   f" {line} {pitch - 0.3:g}mm {pitch:g}mm); }}")
    return ratio, out


# ---- advice ---------------------------------------------------------------------------------------

def labels(lang):
    path = TEMPLATES / f"{lang}.json"
    if not path.is_file():
        path = TEMPLATES / "en.json"
    return json.loads(path.read_text(encoding="utf-8"))["layout"]


def _yes(v):
    return str(v).strip().lower() in ("1", "yes", "y", "true", "oui", "o")


def parse_learner(text):
    """'age=9,struggling=yes,reading=tablet' -> dict."""
    out = {}
    for part in filter(None, (p.strip() for p in (text or "").split(","))):
        if "=" not in part:
            raise LayoutError(f"learner field without '=': {part}")
        k, v = (x.strip() for x in part.split("=", 1))
        k = LEARNER_ALIASES.get(k.lower().replace("-", "_"), k.lower().replace("-", "_"))
        if k not in LEARNER_KEYS:
            # a typo or an unknown key would silently drop a need (a low-vision reader at 10.5 pt)
            raise LayoutError(f"unknown learner key '{k}'; admitted keys: {', '.join(sorted(LEARNER_KEYS))}"
                              f" (low vision: dyslexia=yes)")
        out[k] = v
    return out


LEARNER_KEYS = {"age", "struggling", "dyslexia", "reading", "bw", "review"}
LEARNER_ALIASES = {"low_vision": "dyslexia", "lowvision": "dyslexia", "visually_impaired": "dyslexia",
                   "dys": "dyslexia", "black_and_white": "bw", "difficulty": "struggling"}


def recommend(learner=None, lang="en"):
    """Propose a profile, the settings and one reason per setting for a learner: `eco` when nothing
    points elsewhere (since 0.10.0), `struggling-child` for a struggling child or a dyslexic reader,
    `adult-tablet` on a screen, `pupil` under 16, `quick-review` for a revision, `adult-paper` for a
    black-and-white print.

    learner keys (all optional): age (number), struggling (yes/no), dyslexia (yes/no, dyslexia or
    low vision), reading (paper | tablet), bw (yes/no: printed in black and white), review (yes/no:
    a quick revision of a course already followed).
    Returns {"profile", "skin", "settings", "reasons": {skin, support, size, density, writing}}."""
    L = (learner or {})
    lab = labels(lang)["reasons"]
    age = None
    if str(L.get("age", "")).strip():
        try:
            age = int(float(str(L["age"]).strip()))
        except ValueError:
            raise LayoutError(f"age must be a number: {L['age']}")
    struggling, dys = _yes(L.get("struggling", "")), _yes(L.get("dyslexia", ""))
    reading = str(L.get("reading", "paper")).strip().lower() or "paper"
    if reading not in AXES["support"]:
        raise LayoutError(f"invalid reading '{reading}'; admitted values: {', '.join(AXES['support'])}")
    bw, review = _yes(L.get("bw", "")), _yes(L.get("review", ""))
    child = age is not None and age < 16
    if dys or (struggling and (age is None or age <= 12)):
        profile = "struggling-child"
    elif reading == "tablet":
        profile = "adult-tablet"
    elif child:
        profile = "pupil"
    elif review:
        profile = "quick-review"
    elif bw or struggling:  # a struggling adult keeps 12 pt and the measure (references/print.md §0)
        profile = "adult-paper"
    else:
        profile = DEFAULT_PROFILE  # no particular need: eco, sobriety on paper (references/print.md §0)
    base = dict(PROFILES[profile])
    reasons = {}
    # adjustments, each with its reason
    if profile == "adult-tablet" and child:
        base.update(size="13", writing="normal")
    if profile == "pupil" and struggling:
        base.update(size="14", density="airy")
    if bw and base["skin"] not in ("encre", "lisible"):
        base["skin"] = "encre"
    if profile == "adult-paper" and not bw:
        base["skin"] = skins.DEFAULT
    # reasons
    reasons["skin"] = lab["skin_" + base["skin"]]
    reasons["support"] = lab["support_" + base["support"]]
    # a learner who only finds the subject hard is not described as dyslexic or low-vision (first real test)
    only_hard = struggling and not dys
    reasons["size"] = lab.get(f"size_{base['size']}_struggling") if only_hard and base["size"] == "14" else None
    reasons["size"] = reasons["size"] or lab["size_" + base["size"]]
    reasons["density"] = lab.get("density_airy_struggling") if only_hard and base["density"] == "airy" else None
    reasons["density"] = reasons["density"] or lab["density_" + base["density"]]
    reasons["writing"] = lab["writing_" + base["writing"]]
    settings = {a: base[a] for a in AXES}
    return {"profile": profile, "skin": base["skin"], "settings": settings, "reasons": reasons}


# ---- checks ---------------------------------------------------------------------------------------

def autotest():
    bad = []
    # priority: option > header > profile > default, axis by axis
    lay = resolve({"profile": "pupil", "density": "compact"}, {"size": "14"})
    want = {"support": ("paper", "profile"), "size": ("14", "option"), "density": ("compact", "header"),
            "writing": ("normal", "profile")}
    for a, (v, o) in want.items():
        if (lay["settings"][a], lay["source"][a]) != (v, o):
            bad.append(f"priority {a}: got {lay['settings'][a]} from {lay['source'][a]}, want {v} from {o}")
    if lay["skin"] != "basic" or lay["source"]["skin"] != "profile":
        bad.append("the profile must set the skin")
    if resolve({"profile": "pupil", "skin": "encre"})["skin"] != "encre":
        bad.append("an explicit skin must win over the profile")
    if resolve({"skin": "encre"}, {"skin": "lisible"})["skin"] != "lisible":
        bad.append("the option must win over the header skin")
    if resolve({"profile": "struggling-child"}, {"profile": "adult-tablet"})["settings"]["support"] != "tablet":
        bad.append("the option profile must win over the header profile")
    # nothing set: the profile eco (since 0.10.0); `_base: skin` gives the skin's own values (before)
    eco = resolve({}, {})
    want_eco = {a: PROFILES["eco"][a] for a in AXES}
    if eco["profile"] != "eco" or not eco["implicit"] or eco["skin"] != "basic" or eco["settings"] != want_eco:
        bad.append(f"nothing set: the profile eco expected, got {eco['profile']} {eco['settings']}")
    if not full_width(eco) or margins(eco) != ECO_MARGINS or column_mm(eco)[0] != 182.0 or body_mm(eco) != 267.0:
        bad.append(f"eco: full width between 14/14/16 mm margins expected, column {column_mm(eco)[0]} mm")
    eco_css = stylesheet(eco)
    for want in ("@page { margin: 14mm 14mm 16mm; }", "line-height: 1.3;", "break-before: auto",
                 "font-size: 10.50pt; line-height: 1.45", "font-size: 9.80pt", "font-size: 9.00pt"):
        if want not in eco_css:
            bad.append(f"eco stylesheet: {want!r} missing (10.5 pt text, small texts kept, eco margins)")
    if abs(scaled_size(19, 10.5 / 12, 10.5) - 16.625) > 1e-9 or abs(scaled_size(12, 10.5 / 12, 10.5) - 10.5) > 1e-9 \
            or scaled_size(9.8, 10.5 / 12, 10.5) != 9.8 or abs(scaled_size(9.8, 12 / 13, 12) - 9.8 * 12 / 13) > 1e-9:
        bad.append("scaled_size: headings scaled, small texts kept at 10 and 10.5 pt only")
    none = resolve({}, {"_base": "skin"})
    if none["active"] or none["skin"] != "basic" or none["settings"] != DEFAULTS or none["profile"]:
        bad.append("_base skin: inactive layout, skin basic and the defaults expected")
    if stylesheet(none) != skins.css("basic"):
        bad.append("_base skin must leave the skin's stylesheet untouched")
    own = resolve({"skin": "lisible"})
    if own["implicit"] or own["active"] or text_size(own) != 13:
        bad.append("the skin lisible alone: no implicit eco, the skin's own 13 pt")
    if resolve({}, {}, {"dyslexia": "yes"})["implicit"] or resolve({}, {}, {"struggling": "yes"})["implicit"]:
        bad.append("a dyslexic or struggling learner: no implicit eco")
    for meta, cli, learner in (({"skin": "lisible", "size": "10.5"}, {}, None), ({"profile": "struggling-child"}, {"size": "10"}, None),
                               ({"profile": "eco"}, {"skin": "lisible"}, None), ({"size": "10.5"}, {}, {"dyslexia": "yes"}),
                               ({}, {"profile": "eco"}, {"struggling": "yes"})):
        import contextlib
        import io
        with contextlib.redirect_stderr(io.StringIO()) as err:
            got = resolve(meta, cli, learner)
        lines = [x for x in err.getvalue().splitlines() if x.startswith("advice: ") and "recommended for" in x]
        if len(lines) != 1 or "print.md §3" not in lines[0] or "choose 12, 13 or 14" not in lines[0] \
                or float(got["settings"]["size"]) >= 12 or got["notes"][0] != lines[0]:
            bad.append(f"a size under 12 pt where the readability rules are required: one advice line and no refusal "
                       f"expected: {meta} {cli} {learner} -> {err.getvalue()!r}")
    if resolve({"size": "10,5"})["settings"]["size"] != "10.5" or resolve({"size": "10 pt"})["settings"]["size"] != "10":
        bad.append("size '10,5' or '10 pt' not accepted")
    if resolve({"size": "13 pt"})["settings"]["size"] != "13":
        bad.append("size '13 pt' not accepted")
    for meta, word in (({"size": "11"}, "12, 13, 14"), ({"density": "tight"}, "airy, standard, compact, dense"),
                       ({"support": "phone"}, "paper, tablet"), ({"writing": "huge"}, "small, normal, large"),
                       ({"profile": "kid"}, "struggling-child")):
        try:
            resolve(meta)
            bad.append(f"invalid value accepted: {meta}")
        except LayoutError as e:
            if word not in str(e):
                bad.append(f"the error on {meta} does not list the admitted values")
    found, rest = pop_layout_args(["a.md", "--size", "14", "--density=compact", "b.pdf"])
    if found != {"size": "14", "density": "compact"} or rest != ["a.md", "b.pdf"]:
        bad.append("pop_layout_args")
    try:
        pop_layout_args(["--writing", "huge"])
        bad.append("pop_layout_args accepted an invalid value")
    except LayoutError:
        pass
    # zones: same height as before when writing is not set; scaled otherwise
    if zone_mm(3, none) != 3 * 7.8 or zone_mm(4, resolve({"writing": "normal"})) != 4 * 7.8:
        bad.append("zone height changed for writing normal")
    if not zone_mm(4, resolve({"writing": "small"})) < 4 * 7.8 < zone_mm(4, resolve({"writing": "large"})):
        bad.append("zone heights do not follow small < normal < large")
    # column: inside the page, narrower than the available width at 12 pt
    for skin in skins.available():
        for sup in AXES["support"]:
            for size in AXES["size"]:
                lay = resolve({"skin": skin, "support": sup, "size": size}, quiet=True)
                col, avail = column_mm(lay)
                if not 80 <= col <= avail:
                    bad.append(f"column {skin}/{sup}/{size}: {col} mm outside 80-{avail}")
                if full_width(lay) != (float(size) < 12) or (full_width(lay) and col != avail):
                    bad.append(f"column {skin}/{sup}/{size}: full width at 10 and 10.5 pt only")
    tab = stylesheet(resolve({"support": "tablet"}))
    if "size: 180mm 240mm" not in tab or "margin: 10mm 10mm 15mm" not in tab:
        bad.append("tablet page size or margins")
    if "break-before: auto" not in stylesheet(resolve({"density": "compact"})):
        bad.append("compact must chain the sections")
    dense = resolve({"density": "dense"})
    if "break-before: auto" not in stylesheet(dense) or "line-height: 1.2;" not in stylesheet(dense):
        bad.append("dense must chain the sections, line height 1.2")
    for skin in skins.available():
        for sup in AXES["support"]:
            for size in AXES["size"]:
                d_col = column_mm(resolve({"skin": skin, "support": sup, "size": size, "density": "dense"}, quiet=True))[0]
                c_col = column_mm(resolve({"skin": skin, "support": sup, "size": size, "density": "compact"}, quiet=True))[0]
                if not c_col <= d_col:
                    bad.append(f"dense column {skin}/{sup}/{size}: {d_col} mm, narrower than compact {c_col}")
    import contextlib
    import io
    guards = (({"profile": "struggling-child", "density": "dense"}, None, "struggling-child"),
              ({"profile": "pupil", "density": "dense"}, None, "pupil"),
              ({"skin": "lisible", "density": "dense"}, None, "lisible"),
              ({"density": "dense"}, {"age": "12"}, "under 16"),
              ({"density": "dense"}, {"dyslexia": "yes"}, "dyslexic"))
    for meta, learner, word in guards:
        with contextlib.redirect_stderr(io.StringIO()) as err:
            got = resolve(meta, {}, learner)
        lines = [x for x in err.getvalue().splitlines() if x.startswith("advice: density dense")]
        if len(lines) != 1 or word not in lines[0] or got["settings"]["density"] != "dense":
            bad.append(f"dense guard {meta} {learner}: want one note naming {word}, got {err.getvalue()!r}")
    for meta, learner in (({"density": "dense"}, {"age": "30"}), ({"skin": "lisible", "density": "compact"}, {"age": "9"}),
                          ({"profile": "adult-paper", "density": "dense"}, None)):
        with contextlib.redirect_stderr(io.StringIO()) as err:
            resolve(meta, {}, learner)
        if err.getvalue():
            bad.append(f"dense guard {meta} {learner}: unexpected note {err.getvalue()!r}")
    with contextlib.redirect_stderr(io.StringIO()) as err:
        quiet = resolve({"skin": "lisible", "density": "dense"}, {}, None, quiet=True)
    if err.getvalue() or not quiet["notes"]:
        bad.append("quiet=True must keep the notes in the layout and print nothing")
    if not (chained(resolve({"density": "compact"})) and chained(dense) and not chained(resolve({"density": "airy"}))
            and not chained(none) and chained(eco) and is_dense(dense) and not is_dense(resolve({"density": "compact"}))):
        bad.append("chained() or is_dense()")
    with contextlib.redirect_stderr(io.StringIO()) as err:
        resolve({"profile": "pupil", "size": "10.5"})
    if "advice: size 10.5 pt is not recommended" not in err.getvalue() or "pupil" not in err.getvalue():
        bad.append(f"pupil at 10.5 pt: one note naming the profile expected, got {err.getvalue()!r}")
    big = stylesheet(resolve({"skin": "clean", "size": "14"}))
    if "font-size: 14.00pt" not in big or "font-size: 30.33pt" not in big:
        bad.append("size 14 must scale the running text and the headings")
    # advice
    for lang in ("fr", "en"):
        lab = labels(lang)
        for key in ("title", "profiles", "axes", "values", "reasons", "explorer"):
            if key not in lab:
                bad.append(f"{lang}.json: layout.{key} missing")
        for p in PROFILES:
            if p not in lab.get("profiles", {}):
                bad.append(f"{lang}.json: no label for profile {p}")
        for a, vals in AXES.items():
            for v in vals:
                if v not in lab.get("values", {}).get(a, {}):
                    bad.append(f"{lang}.json: no label for {a}={v}")
                if f"{a}_{v}" not in lab.get("reasons", {}):
                    bad.append(f"{lang}.json: no reason for {a}={v}")
        for s in skins.available():
            if f"skin_{s}" not in lab.get("reasons", {}):
                bad.append(f"{lang}.json: no reason for skin {s}")
    cases = [({"age": "9", "struggling": "yes"}, "struggling-child"), ({"dyslexia": "yes", "age": "35"}, "struggling-child"),
             ({"age": "13"}, "pupil"), ({"age": "40", "bw": "yes"}, "adult-paper"),
             ({"age": "40", "reading": "tablet"}, "adult-tablet"), ({"age": "30", "review": "yes"}, "quick-review"),
             ({}, "eco"), ({"age": "40"}, "eco"), ({"age": "40", "struggling": "yes"}, "adult-paper")]
    for learner, want_p in cases:
        r = recommend(learner, "fr")
        if r["profile"] != want_p:
            bad.append(f"recommend {learner}: {r['profile']}, want {want_p}")
        if set(r["reasons"]) != {"skin", *AXES} or not all(r["reasons"].values()):
            bad.append(f"recommend {learner}: one reason per setting expected")
        if any(x in "".join(r["reasons"].values()) for x in ("\u2014", "\u2013")):
            bad.append("a reason holds a long dash")
    r = recommend({"age": "14", "struggling": "yes"})
    if r["settings"]["size"] != "14" or r["settings"]["density"] != "airy":
        bad.append("a struggling teenager must get 14 pt, airy")
    if recommend({"age": "12", "reading": "paper", "bw": "yes"})["skin"] != "encre":
        bad.append("a black-and-white print must get encre")
    if recommend({})["settings"] != {a: PROFILES["eco"][a] for a in AXES} or recommend({})["skin"] != "basic":
        bad.append("no information: the profile eco")
    if recommend({"age": "40", "struggling": "yes"})["skin"] != "basic":
        bad.append("a struggling adult printing in colour: adult-paper in basic")
    # The fine settings (scenarios of 2026-12-17): left alone, nothing changes; each accent stays readable.
    base = resolve({"profile": "pupil"}, {}, quiet=True)
    if base["fine"] != {a: v[0] for a, v in FINE.items()} or leading(base) or accent(base):
        bad.append("fine settings left alone must keep the page as before")
    if margins(base) != margins(dict(base, fine=dict(base["fine"], margins="normal"))):
        bad.append("margins normal must be the margins before the fine settings")
    backs = set(ACCENT_BACKGROUNDS) | {skins.tokens(s)["page-bg"].lower() for s in skins.available()}
    for name, hexa in ACCENTS.items():
        worst = min(contrast(hexa, b) for b in backs)
        if worst < 4.5:
            bad.append(f"accent {name} {hexa}: contrast {worst:.2f} under 4.5:1")
    if resolve({"skin": "encre", "accent": "green"}, {}, quiet=True)["fine"]["accent"] != "auto":
        bad.append("encre is black and white: the accent must be ignored")
    for size in ("12", "13", "14"):
        for sup in AXES["support"]:
            w = {m: column_mm(resolve({}, {"size": size, "support": sup, "margins": m, "density": "standard"}, quiet=True))[0]
                 for m in FINE["margins"]}
            if w["narrow"] != w["normal"] and w["narrow"] > w["normal"]:
                bad.append(f"{size} pt {sup}: narrow margins lengthened the line ({w})")
    lay = resolve({"leading": "1,3"}, {}, quiet=True)
    if leading(lay) != 1.3 or lay["settings"]["density"] != PROFILES["eco"]["density"]:
        bad.append("leading must not change the density")
    if leading_notes(lay, {}) or not leading_notes(lay, {"age": "13"}) or not leading_notes(lay, {"struggling": "yes"}):
        bad.append("leading under 1.4: advice for a learner under 16 or struggling only")
    if leading_notes(resolve({"leading": "1.4"}, {}, quiet=True), {"age": "9"}):
        bad.append("leading 1.4: no advice")
    try:
        resolve({}, {"accent": "pink"}, quiet=True)
        bad.append("an unknown accent was accepted")
    except LayoutError:
        pass
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print(f"autotest: ok ({len(PROFILES)} profiles, {len(skins.available())} skins)")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    if args == ["--autotest"]:
        return autotest()
    if args == ["--list"]:
        for p, v in PROFILES.items():
            print(f"{p:17} " + ", ".join(f"{k} {x}" for k, x in v.items()))
        for a, vals in AXES.items():
            print(f"{a:8} {' | '.join(vals)} (default {PROFILES[DEFAULT_PROFILE][a]}, profile {DEFAULT_PROFILE})")
        print(f"default: the profile {DEFAULT_PROFILE}; where the readability rules are required (skin lisible, a "
              "struggling or dyslexic learner), the skin's own values")
        return 0
    if args and args[0] == "--recommend" and len(args) in (2, 4):
        lang = args[3] if len(args) == 4 and args[2] == "--lang" else "en"
        try:
            print(json.dumps(recommend(parse_learner(args[1]), lang), ensure_ascii=False, indent=1))
        except LayoutError as e:
            print(f"error: {e}")
            return 2
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
