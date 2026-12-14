#!/usr/bin/env python3
"""Contrôle d'une page HTML livrée en fichier : déterministe, hors ligne, autonome.

Brique transverse du vault (lot 1 de l'analyse DDD du 2026-12-13). Origine : `page_guard.py` de la
skill publique flow-tailored-course (dépôt amberkite/tailored-course, commit 2c355b6). Seule
différence : les bibliothèques épinglées ne viennent plus de `cdn_assets.py` de la skill, mais d'un
fichier de pins passé par `--pins` ; sans lui, aucune bibliothèque n'est épinglée.

Bibliothèque standard seule. Aucun chemin du vault : le script se copie tel quel dans un dépôt
public (copie épinglée : même fichier, même empreinte, voir README.md).

`problems(code)` lit le code propre de la page (gabarit et scripts ; données JSON et bibliothèques
épinglées exclues) et rend une ligne par construction interdite :
    hasard       Math.random, crypto.getRandomValues   (utiliser un générateur à graine)
    réseau       fetch(, XMLHttpRequest, WebSocket, sendBeacon, EventSource, import() dynamique
    défilement   scrollIntoView                         (fait sauter la page sous une barre collante)
    services IA  anthropic, openai, claude.complete, window.claude

`strip_pinned(html, pins)` retire chaque <script> en ligne dont le texte, octet pour octet, a l'une
des empreintes sha384 de `pins`. Une copie qui diffère d'un octet n'est pas retirée.

`external(html)` vérifie qu'une page livrée tient seule (ouverte en file://, hors ligne, aucune
requête). Une ligne par :
    module script   <script type="module"> (Chrome refuse les modules ES en file://)
    loaded file     <script src>, <link href> de feuille, police ou preload, <img src>, <iframe src>,
                    @import, url(...) CSS : tout sauf data:
    web fonts       fonts.googleapis.com, fonts.gstatic.com
Un lien que le lecteur clique (<a href>) reste permis. Le texte des scripts n'est pas lu.

Ne s'applique PAS à un Artifact claude.ai : il parle à la plateforme (window.claude, connecteurs)
par construction. Voir le Standard des artefacts web.

Usage :
    python3 page_guard.py <page.html> [--pins <pins.json>]
    python3 page_guard.py --sri <fichier.js>      empreinte sha384 d'une bibliothèque, à mettre dans pins
    python3 page_guard.py --autotest

pins.json : une liste d'empreintes ["sha384-...", ...], ou un objet {"nom": "sha384-..."}.

Codes de sortie : 0 propre, 1 construction interdite trouvée ou autotest en échec, 2 usage.
"""
import base64
import hashlib
import json
import pathlib
import re
import sys
import tempfile

SCRIPT = re.compile(r"(<script\b[^>]*>)(.*?)(</script\s*>)", re.S | re.I)


def sri(data):
    """Empreinte Subresource Integrity sha384 de `data` (octets)."""
    return "sha384-" + base64.b64encode(hashlib.sha384(data).digest()).decode("ascii")


def load_pins(path):
    """Les empreintes d'un fichier de pins (liste, ou objet nom -> empreinte)."""
    data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    values = data.values() if isinstance(data, dict) else data
    pins = {v for v in values if isinstance(v, str) and v.startswith("sha384-")}
    if not pins:
        raise ValueError(f"{path} : aucune empreinte sha384-")
    return pins


def strip_pinned(html, pins=()):
    """La page sans les copies en ligne des bibliothèques épinglées."""
    pins = set(pins)

    def drop(m):
        text = m.group(2).replace("<\\/script", "</script")
        if text and sri(text.encode("utf-8")) in pins:
            return m.group(1) + m.group(3)
        return m.group(0)
    return SCRIPT.sub(drop, html) if pins else html


FORBIDDEN = (
    ("Math.random", re.compile(r"\bMath\s*\.\s*random\b")),
    ("crypto.getRandomValues", re.compile(r"\bgetRandomValues\b")),
    ("fetch(", re.compile(r"\bfetch\s*\(")),
    ("XMLHttpRequest", re.compile(r"\bXMLHttpRequest\b")),
    ("WebSocket", re.compile(r"\bWebSocket\b")),
    ("sendBeacon", re.compile(r"\bsendBeacon\b")),
    ("EventSource", re.compile(r"\bEventSource\b")),
    ("dynamic import(", re.compile(r"\bimport\s*\(")),
    ("scrollIntoView", re.compile(r"\bscrollIntoView\b")),
    ("anthropic", re.compile(r"anthropic", re.I)),
    ("openai", re.compile(r"openai", re.I)),
    ("claude.complete", re.compile(r"\bclaude\s*\.\s*complete\b", re.I)),
    ("window.claude", re.compile(r"\bwindow\s*\.\s*claude\b", re.I)),
)

EXTERNAL = (
    ("module script", re.compile(r"<script\b[^>]*\btype\s*=\s*[\"']?module", re.I)),
    ("loaded file", re.compile(r"<(?:script|img|iframe|audio|video|source|embed)\b[^>]*\bsrc\s*=\s*[\"']?(?!data:|#)[^\s\"'>]", re.I)),
    ("loaded file", re.compile(r"<link\b(?=[^>]*\brel\s*=\s*[\"']?(?:stylesheet|preload|modulepreload|icon|manifest|prefetch|preconnect))[^>]*\bhref\s*=\s*[\"']?(?!data:)[^\s\"'>]", re.I)),
    ("loaded file", re.compile(r"@import\b", re.I)),
    ("loaded file", re.compile(r"\burl\(\s*[\"']?(?!data:|#)[a-z/.]", re.I)),
    ("web fonts", re.compile(r"fonts\.(?:googleapis|gstatic)\.com", re.I)),
)


def external(html):
    """Une ligne par façon dont une page livrée sortirait d'elle-même."""
    page = SCRIPT.sub(lambda m: m.group(1) + m.group(3), html)
    page = re.sub(r"<!--.*?-->", "", page, flags=re.S)
    page = re.sub(r"(<style\b[^>]*>)(.*?)(</style\s*>)",
                  lambda m: m.group(1) + re.sub(r"/\*.*?\*/", "", m.group(2), flags=re.S) + m.group(3),
                  page, flags=re.S | re.I)
    seen, out = set(), []
    for name, rx in EXTERNAL:
        m = rx.search(page)
        if m and name not in seen:
            seen.add(name)
            out.append(f"la page ne tient pas seule : {name} ({m.group(0)[:60]!r}) ; une page livrée "
                       "s'ouvre depuis le disque (file://), hors ligne, sans aucune requête")
    return out


def problems(code):
    """Une ligne par construction interdite trouvée dans `code`."""
    return [f"interdit dans la page : {name} (page déterministe, hors ligne, sans IA)"
            for name, rx in FORBIDDEN if rx.search(code)]


def check(html, pins=()):
    """Toutes les lignes d'écart d'une page livrée."""
    return problems(strip_pinned(html, pins)) + external(html)


def autotest():
    bad = []
    if problems('var r = rng(seed); document.title = "ok";'):
        bad.append("un script propre a été refusé")
    traps = {"Math.random": "x = Math.random();", "crypto.getRandomValues": "crypto.getRandomValues(a);",
             "fetch(": "fetch('/x')", "XMLHttpRequest": "new XMLHttpRequest()", "WebSocket": "new WebSocket(u)",
             "sendBeacon": "navigator.sendBeacon(u)", "EventSource": "new EventSource(u)",
             "dynamic import(": "import('./m.js')", "anthropic": "Anthropic()", "openai": "OpenAI()",
             "claude.complete": "claude.complete(p)", "window.claude": "window.claude.x",
             "scrollIntoView": "tab.scrollIntoView({block: 'nearest'})"}
    for name, _ in FORBIDDEN:
        if not problems(traps[name]):
            bad.append(f"piège non détecté : {name}")
    lib = "var u = Math.random(); new XMLHttpRequest();"
    pins = {sri(lib.encode("utf-8"))}
    if problems(strip_pinned(f"<p>a</p><script>{lib}</script><script>ok()</script>", pins)):
        bad.append("une bibliothèque épinglée en ligne n'a pas été retirée")
    if not problems(strip_pinned(f"<script>{lib} </script>", pins)):
        bad.append("une copie altérée d'une bibliothèque épinglée a été retirée")
    if not problems(strip_pinned(f'<script type="text/plain">{lib}</script><script>fetch("/x")</script>', pins)):
        bad.append("le code propre de la page a été retiré avec la bibliothèque")
    if not problems(strip_pinned(f"<script>{lib}</script>")):
        bad.append("sans pins, une bibliothèque a été retirée")
    alone = ('<style>a{background:url(data:image/png;base64,AA)}</style><script>var x=1;</script>'
             '<a href="https://example.org/">source</a><img src="data:image/svg+xml;base64,AA" alt="">'
             '<script type="application/json">{"u": "https://example.org/x.css", "c": "url(http://x)"}</script>'
             '<script>el.innerHTML = \'<img src="..">\';</script><!-- <img src="a.png"> -->'
             '<style>/* <img src=".."> url(x.png) */ p{color:red}</style>')
    if external(alone):
        bad.append(f"une page autonome a été refusée : {external(alone)}")
    for trap in ('<script type="module">import "./a.js";</script>', '<script src="kit.js"></script>',
                 '<script src="https://cdn.jsdelivr.net/x.js"></script>', '<link rel="stylesheet" href="a.css">',
                 '<link href="https://fonts.googleapis.com/css2?family=X" rel="stylesheet">',
                 "<style>@import 'a.css';</style>", "<style>@font-face{src:url(f.woff2)}</style>",
                 "<style>b{background:url('https://x.org/i.png')}</style>", '<img src="fig.png" alt="">',
                 '<script type="module" src="data:text/javascript,1"></script>'):
        if not external(trap):
            bad.append(f"piège externe non détecté : {trap}")
    with tempfile.TemporaryDirectory() as t:  # jamais à côté du script : il vit dans le Dropbox
        for data, expect in (('["sha384-a"]', {"sha384-a"}), ('{"katex": "sha384-b", "n": 1}', {"sha384-b"})):
            p = pathlib.Path(t) / "pins.json"
            p.write_text(data, encoding="utf-8")
            if load_pins(p) != expect:
                bad.append(f"pins mal lus : {data}")
    if bad:
        print("AUTOTEST EN ÉCHEC :\n  " + "\n  ".join(bad))
        return 1
    print("autotest : ok")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    if args == ["--autotest"]:
        return autotest()
    if len(args) == 2 and args[0] == "--sri":
        print(sri(pathlib.Path(args[1]).read_bytes()))
        return 0
    pins = set()
    if "--pins" in args:
        i = args.index("--pins")
        if i + 1 >= len(args):
            print(__doc__)
            return 2
        try:
            pins = load_pins(args[i + 1])
        except (OSError, ValueError) as e:
            print(e)
            return 2
        del args[i:i + 2]
    if len(args) != 1 or args[0].startswith("-"):
        print(__doc__)
        return 2
    found = check(pathlib.Path(args[0]).read_text(encoding="utf-8-sig"), pins)
    for line in found:
        print(line)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
