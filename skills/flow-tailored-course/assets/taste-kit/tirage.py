#!/usr/bin/env python3
"""Le tirage Taste, semé : la variété d'une page à l'autre, la même page pour la même graine.

Dans Taste Skill, la variété ne vient pas du kit qui tourne dans la page, mais des tirages faits à la
construction : la palette (scripts/start.mjs), le héros (assets/layout/deal.mjs), les moments
(scripts/moments.mjs), le fond et l'arrondi. start.mjs et deal.mjs tirent avec Math.random, moments.mjs
avec un générateur semé. Ici, tout est tiré avec le générateur de moments.mjs (hachage de la graine
puis mulberry32), porté à l'identique : une graine donne toujours le même tirage, deux graines donnent
en général deux pages différentes. Graine par défaut : le titre et la date de la page.

    import tirage
    t = tirage.tirer(graine=tirage.graine("Le deuxième degré", "2026-12-13"), page="software")
    t["palette"]["css"]   # le bloc :root de la palette (jetons calculés comme start.mjs tokens())
    t["heros"]["id"], t["moments"], t["fond"], t["arrondi"]

    python3 tirage.py "<titre>" <date> [--page software] [--moments 1|2]
    python3 tirage.py --autotest
Polices : tirées parmi les paires intégrées au kit (fonts/<id>.css). Aujourd'hui une seule, funnel
(Funnel Display, Funnel Sans, DM Mono) : le tirage la choisit toujours ; une paire ajoutée dans fonts/
entre au tirage sans changer palette, héros, moments, fond ni arrondi.
Laissé de côté : l'historique des pages précédentes (start.mjs et moments.mjs évitent ce qui vient
d'être tiré ; ici chaque graine est indépendante).
"""
import json
import math
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parent
DIST = ICI / "dist"
CATALOGUES = json.loads((DIST / "catalogues.json").read_text(encoding="utf-8"))
PAGES = ("tech", "software", "gaming", "product", "service", "place")
FONDS = ("sand", "sky", "sage")
ARRONDIS = ("sharp", "soft", "round")
DANS_LE_KIT = set(json.loads((DIST / "MANIFEST.json").read_text(encoding="utf-8"))["moments"])


# ---------------------------------------------------------------- le générateur (moments.mjs rng)
def _imul(a, b):
    return ((a & 0xFFFFFFFF) * (b & 0xFFFFFFFF)) & 0xFFFFFFFF


def _s32(x):
    x &= 0xFFFFFFFF
    return x - 0x100000000 if x & 0x80000000 else x


def rng(graine):
    """Le générateur de moments.mjs : hachage de la chaîne, puis mulberry32. Renvoie f() -> [0, 1)."""
    s = str(graine)
    units = s.encode("utf-16-le")
    codes = [int.from_bytes(units[i:i + 2], "little") for i in range(0, len(units), 2)]
    h = (1779033703 ^ len(codes)) & 0xFFFFFFFF
    for c in codes:
        h = _imul(h ^ c, 3432918353)
        h = ((h << 13) | (h >> 19)) & 0xFFFFFFFF
    a = h or 1
    state = [_s32(a)]

    def f():
        a = _s32(state[0])
        a = _s32(a + 0x6D2B79F5)
        state[0] = a
        t = _imul(a ^ ((a & 0xFFFFFFFF) >> 15), 1 | a)
        t = _s32((_s32(t) + _s32(_imul(t ^ (t >> 7), 61 | t))) ^ t)
        return ((t ^ ((t & 0xFFFFFFFF) >> 14)) & 0xFFFFFFFF) / 4294967296
    return f


def graine(titre, date=""):
    """La graine par défaut d'une page : son titre et sa date."""
    return f"{titre}|{date}"


def _poids(r, items, w):
    pool = [x for x in items if w(x) > 0]
    tot = sum(w(x) for x in pool)
    x = r() * tot
    for it in pool:
        x -= w(it)
        if x <= 0:
            return it
    return pool[-1]


# ---------------------------------------------------------------- couleurs (assets/effects/fx.js color)
def _lin(v):
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def _gam(v):
    return v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055


def _clamp(v, lo, hi):
    return min(hi, max(lo, v))


def _rgb(c):
    h = c.strip().lstrip("#")
    if len(h) in (3, 4):
        h = "".join(ch * 2 for ch in h)
    n = int(h[:6], 16)
    return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255]


def _hex(rgb):
    return "#" + "".join(f"{int(math.floor(_clamp(v, 0, 1) * 255 + 0.5)):02x}" for v in rgb[:3])


def _cbrt(x):
    return math.copysign(abs(x) ** (1 / 3), x)


def _lab(c):
    r, g, b = (_lin(v) for v in _rgb(c))
    l_ = _cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
    m_ = _cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
    s_ = _cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
    return [0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
            1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
            0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_]


def _lab_lin(L, a, b):
    l_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return [4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
            -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
            -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_]


def _from_lab(lab):
    ok = lambda lin: all(-1e-4 <= v <= 1 + 1e-4 for v in lin)
    lin = _lab_lin(*lab)
    if not ok(lin):
        L, a, b = _clamp(lab[0], 0, 1), lab[1], lab[2]
        lo, hi = 0.0, 1.0
        for _ in range(18):
            k = (lo + hi) / 2
            if ok(_lab_lin(L, a * k, b * k)):
                lo = k
            else:
                hi = k
        lin = _lab_lin(L, a * lo, b * lo)
    return _hex([_gam(_clamp(v, 0, 1)) for v in lin])


def mix(a, b, t=0.5):
    A, B = _lab(a), _lab(b)
    return _from_lab([v + (B[i] - v) * t for i, v in enumerate(A)])


def _lum(c):
    r, g, b = (_lin(v) for v in _rgb(c))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    x, y = _lum(a), _lum(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


def _lch(c):
    L, a, b = _lab(c)
    return [L, math.hypot(a, b), (math.degrees(math.atan2(b, a)) + 360) % 360]


def _is_dark(c):
    return _lab(c)[0] < 0.6


def _hue_dist(a, b):
    A, B = _lch(a), _lch(b)
    if A[1] < 0.03 or B[1] < 0.03:
        return 0
    d = abs(A[2] - B[2]) % 360
    return 360 - d if d > 180 else d


def _readable(bg, *cands):
    best = cands[0]
    for c in cands[1:]:
        if contrast(bg, c) > contrast(bg, best):
            best = c
    return best


def _muted(m, ink, grounds):
    for _ in range(40):
        if not any(contrast(m, g) < 4.6 for g in grounds):
            break
        m = mix(m, ink, 0.08)
    return m


def jetons(p):
    """Les jetons d'une palette, calculés comme tokens() de start.mjs."""
    hx = lambda c: _hex(_rgb(c))
    bg, ink = hx(p["bg"]), hx(p["ink"])
    surface = hx(p.get("surface") or mix(bg, ink, 0.05))
    muted = _muted(hx(p.get("muted") or mix(ink, bg, 0.45)), ink, [bg, surface])
    accent = hx(p.get("accent") or ink)
    ai = p.get("accentInk") or bg
    accent_ink = hx(ai) if contrast(accent, ai) >= 4.5 else _readable(accent, "#ffffff", "#111111", ink, bg)
    dark = _is_dark(bg)
    field = next((f["bg"] for f in p.get("fields", []) if (not _is_dark(f["bg"]) if dark else _lab(f["bg"])[0] < 0.4)), None)
    inv_bg = hx(field or ink)
    inv_ink = bg if contrast(inv_bg, bg) >= 7 else _readable(inv_bg, "#ffffff", "#111111")
    inv_surface = mix(inv_bg, inv_ink, 0.07)
    inv_muted = _muted(mix(inv_ink, inv_bg, 0.38), inv_ink, [inv_bg, inv_surface])
    inv_accent = accent if contrast(accent, inv_bg) >= 3 and (_lch(inv_bg)[1] < 0.03 or _hue_dist(accent, inv_bg) > 20) else inv_ink
    inv_accent_ink = accent_ink if inv_accent == accent else inv_bg
    action = accent if contrast(accent, bg) >= 2.2 else ink
    action_ink = accent_ink if action == accent else bg
    inv_action = inv_accent if contrast(inv_accent, inv_bg) >= 2.2 else inv_ink
    inv_action_ink = inv_accent_ink if inv_action == inv_accent else inv_bg
    return {"bg": bg, "surface": surface, "ink": ink, "muted": muted, "accent": accent, "accent-ink": accent_ink,
            "action": action, "action-ink": action_ink, "inv-bg": inv_bg, "inv-surface": inv_surface, "inv-ink": inv_ink,
            "inv-muted": inv_muted, "inv-accent": inv_accent, "inv-accent-ink": inv_accent_ink, "inv-action": inv_action,
            "inv-action-ink": inv_action_ink}


# ---------------------------------------------------------------- moments (moments.mjs deal, sans historique)
def _moments(r, page, count, fits=None):
    idx = CATALOGUES["moments"]["moments"]
    pool = [m for m in idx if m.get("weight", 1) > 0 and not m.get("retired") and page in (m.get("pages") or [])
            and not (m.get("needs") or {}).get("photo") and not m.get("webgl") and m["id"] in DANS_LE_KIT]
    if fits:
        pool = [m for m in pool if any(f in fits for f in m["fits"])]
    other = page in ("place", "product", "service")
    group = lambda m: "pointer" if m["kind"] in ("hover", "liquid") else m["kind"]
    statement = lambda m: "statement" in m["fits"]

    def together(m, p):
        return ((statement(m) != statement(p) or m["kind"] != p["kind"]) if other else group(m) != group(p)) \
            and m["id"] not in (p.get("avoidWith") or []) and p["id"] not in (m.get("avoidWith") or []) \
            and not (len(m["fits"]) == 1 and len(p["fits"]) == 1 and m["fits"][0] == p["fits"][0])
    picks = []
    for _ in range(count):
        cands = [m for m in pool if m not in picks and all(together(m, p) for p in picks)]
        if not cands:
            break
        picks.append(_poids(r, cands, lambda m: m.get("weight", 1)))
    return [m["id"] for m in picks]


# ---------------------------------------------------------------- le tirage
TECH = ("tech", "software", "gaming")
DEFAULT_MONO = '"JetBrains Mono", ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace'


def police(page="software", id_=None):
    """Les jetons de type que start.mjs (typeVars, block) écrit dans :root, pour une paire intégrée.
    Sans eux, les polices intégrées ne servent pas : le kit retombe sur system-ui."""
    paires = {x["id"]: x for x in CATALOGUES["polices"]}
    t = paires[id_ or sorted(paires)[0]]
    if page == "place" and not t.get("place"):
        raise ValueError(f"{t['id']} n'est pas sur la liste place de Taste (start.mjs la refuse)")
    tech, place = page in TECH, page == "place"
    serif = t.get("class") in ("serif", "slab")
    d = t["display"]
    clamp = lambda v: max(-0.045, min(0, v))  # noqa: E731
    w = max(400, min(500 if tech else 400, d.get("tech", 400) if tech else 400))
    pile = lambda f, s: f'"{f["family"]}", ' + ("Georgia, serif" if s else "system-ui, sans-serif")  # noqa: E731
    mono = t.get("mono") if (not place and tech) else None
    lignes = [f"--font-display: {pile(d, serif)};", f"--font-text: {pile(t['text'], False)};"]
    if mono:
        lignes.append(f'--font-mono: "{mono["family"]}", ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace;')
    lignes += [f"--display-weight: {w};", f"--display-tracking: {_num(clamp(d['tracking']))}em;"]
    if not place:
        lignes.append(f"--display-tracking-xl: {_num(clamp(d.get('trackingXl', d['tracking'])))}em;")
    st = "100%" if place else d.get("stretch", "100%")
    if st != "100%":
        lignes.append(f"--display-stretch: {st};")
    if d.get("axes"):
        lignes.append(f"--display-axes: {d['axes']};")
    sc = 1 if place else d.get("scale", 1)
    if sc != 1:
        lignes.append(f"--ly-scale: {_num(sc)};")
    return {"id": t["id"], "css": ":root {\n  " + "\n  ".join(lignes) + "\n}"}


def _num(v):
    return format(v, "g")


def tirer(graine, page="software", moments=2, fits=None, has=None):
    """Le tirage d'une page. Même graine, même résultat ; ordre fixe des tirages (palette, héros,
    moments, fond, arrondi, police), donc ajouter un tirage à la fin ne change pas les précédents."""
    if page not in PAGES:
        raise ValueError(f"page : une de {', '.join(PAGES)}")
    r = rng(graine)
    pal = CATALOGUES["palettes"]
    p = pal[int(r() * len(pal))]
    tk = jetons(p)
    css = ":root {\n  " + "\n  ".join(f"--p-{k}: {v};" for k, v in tk.items()) + "\n}"
    heroes = CATALOGUES["heroes"]["heroes"]
    key = "software" if page in ("tech", "gaming") else page
    has = set(has or {"software": ["ui", "ground"], "product": ["photo", "ground"], "place": ["photo", "ground"],
                      "service": ["photo", "ground"]}[key])
    ok = [h for h in heroes if h["id"] != "place" and (h.get("types") or {}).get(key, 0) > 0
          and all(any(k in has for k in n.split("|")) for n in h.get("needs", []))
          and not any(k in has for k in h.get("avoid", []))]
    h = _poids(r, ok, lambda x: x["types"][key]) if ok else None
    ms = _moments(r, page, moments, fits)
    return {"graine": str(graine), "page": page,
            "palette": {"id": p["id"], "nom": p["name"], "jetons": tk, "css": css},
            "heros": {"id": h["id"], "nom": h["name"], "demo": h.get("demo")} if h else None,
            "moments": ms, "fond": FONDS[int(r() * len(FONDS))], "arrondi": ARRONDIS[int(r() * len(ARRONDIS))],
            # tirée en dernier, parmi les paires intégrées (pondérées par le type de page, comme start.mjs)
            "police": _police_tiree(r, page)}


def _police_tiree(r, page):
    ok = sorted((x for x in CATALOGUES["polices"] if page != "place" or x.get("place")), key=lambda x: x["id"])
    if not ok:
        r()  # le tirage consomme toujours un nombre : l'ordre des tirages suivants ne dépend pas du catalogue
        return None
    return police(page, _poids(r, ok, lambda x: (x.get("kinds") or {}).get(page, 1))["id"])


def autotest():
    bad = []
    # le générateur, contre des valeurs de moments.mjs rng() mesurées dans Node (2026-12-13)
    ref = {"abc": [0.8397557286, 0.3706473350, 0.2002363349], "Le deuxième degré|2026-12-13": [0.5756361873, 0.5815044479, 0.0968740543]}
    for s, want in ref.items():
        f = rng(s)
        got = [round(f(), 10) for _ in range(3)]
        if got != want:
            bad.append(f"générateur ({s}) : {got} au lieu de {want}")
    a, b = tirer("x|1"), tirer("x|1")
    if a != b:
        bad.append("même graine, tirages différents")
    vus = {json.dumps(tirer(f"cours {i}|2026-12-13"), sort_keys=True) for i in range(40)}
    pals = {json.loads(v)["palette"]["id"] for v in vus}
    if len(vus) < 35 or len(pals) < 15:
        bad.append(f"peu de variété : {len(vus)} tirages distincts, {len(pals)} palettes sur 40 graines")
    for v in vus:
        t = json.loads(v)
        if any(m not in DANS_LE_KIT for m in t["moments"]):
            bad.append(f"moment hors du kit : {t['moments']}")
    if bad:
        print("AUTOTEST ÉCHOUÉ :\n  " + "\n  ".join(bad))
        return 1
    print(f"autotest : ok (générateur identique à moments.mjs, même graine = même tirage, 40 graines : {len(vus)} tirages, {len(pals)} palettes)")
    return 0


def main(argv):
    if argv == ["--autotest"]:
        return autotest()
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    titre, date = argv[0], (argv[1] if len(argv) > 1 and not argv[1].startswith("-") else "")
    page = argv[argv.index("--page") + 1] if "--page" in argv else "software"
    n = int(argv[argv.index("--moments") + 1]) if "--moments" in argv else 2
    print(json.dumps(tirer(graine(titre, date), page, n), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
