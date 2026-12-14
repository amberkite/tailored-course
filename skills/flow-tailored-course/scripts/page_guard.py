#!/usr/bin/env python3
"""Output check for the HTML pages of the skill: self-contained and deterministic.

Self-contained helper (standard library and cdn_assets.py), imported by build_practice_html.py,
build_simulation_html.py and build_layout_explorer.py. A page built by the skill runs without AI,
without a key and without network at run time (the pinned libraries from the CDN with an integrity
hash stay allowed: KaTeX, marked, Paged.js; or their offline copies), and the same input always
gives the same page, byte for byte.

`problems(code)` reads the page's own code (template and script, the JSON data and the pinned
libraries left out, so a course about AI may still name an AI service in its text) and returns
one line per forbidden construct:
    randomness   Math.random, crypto.getRandomValues  (use the seeded generator of the page)
    network      fetch(, XMLHttpRequest, WebSocket, sendBeacon, EventSource, dynamic import(
    AI services  anthropic, openai, claude.complete, window.claude

The pinned libraries are not the page's own code: `strip_pinned(html)` removes every inline
<script> whose text is, byte for byte, one of the libraries pinned in cdn_assets.py (its sha384
equals the pinned hash). This is how a page built with --offline-assets passes: Paged.js (layout
explorer) holds Math.random (identifiers of its own elements, no effect on the layout) and an
XMLHttpRequest for stylesheets given by address, which the explorer never uses (it passes the
stylesheet text). A copy that differs by one byte is not removed, so it is checked like the rest.

`external(html)` checks that a delivered page stands alone (rule of 2026-12-13): it is opened from
the disk (file://, a Dropbox folder), offline, and makes no request at all. It returns one line per
    module script   <script type="module"> (Chrome refuses ES modules from file://: bundle as a classic script)
    loaded file     <script src>, <link href> of a stylesheet, font or preload, <img src>, <iframe src>,
                    @import, CSS url(...): anything but data: (a sibling file is lost when the page is sent alone)
    web fonts       fonts.googleapis.com, fonts.gstatic.com (embed the fonts in base64)
A link the reader clicks (<a href>) is not a request and stays allowed. The text of the scripts is not
read (a builder's test opens the page in a browser and counts the requests: there must be none).

Usage:
    python3 page_guard.py --autotest
    python3 page_guard.py <page.html>     check a delivered page: forbidden constructs (data included,
                                          pinned libraries left out) and external(html)

Exit codes: 0 clean, 1 forbidden construct found or failed autotest, 2 usage error.
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cdn_assets  # noqa: E402  (the pinned hashes)

SCRIPT = re.compile(r"(<script\b[^>]*>)(.*?)(</script\s*>)", re.S | re.I)


def strip_pinned(html):
    """The page without the inline copies of the pinned libraries (see the module docstring)."""
    pinned = {h for _, h, _ in cdn_assets.LIBS.values()}

    def drop(m):
        text = m.group(2).replace("<\\/script", "</script")
        if text and cdn_assets.sri(text.encode("utf-8")) in pinned:
            return m.group(1) + m.group(3)
        return m.group(0)
    return SCRIPT.sub(drop, html)

FORBIDDEN = (
    ("Math.random", re.compile(r"\bMath\s*\.\s*random\b")),
    ("crypto.getRandomValues", re.compile(r"\bgetRandomValues\b")),
    ("fetch(", re.compile(r"\bfetch\s*\(")),
    ("XMLHttpRequest", re.compile(r"\bXMLHttpRequest\b")),
    ("WebSocket", re.compile(r"\bWebSocket\b")),
    ("sendBeacon", re.compile(r"\bsendBeacon\b")),
    ("EventSource", re.compile(r"\bEventSource\b")),
    ("dynamic import(", re.compile(r"\bimport\s*\(")),
    # it scrolls the whole document from inside a sticky bar, and a page then jumps back while the
    # reader scrolls (bug of the Training prototype, 2026-12-13): scroll a bar with scrollLeft instead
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
    """One message per way a delivered page would reach outside itself (see the module docstring)."""
    # the markup and the CSS are read, the text of the scripts is not: a string of a script ("<img src=..>"
    # in a template) loads nothing, and what a script loads is caught by the 0-request test in a browser
    page = SCRIPT.sub(lambda m: m.group(1) + m.group(3), html)
    page = re.sub(r"<!--.*?-->", "", page, flags=re.S)  # comments load nothing
    page = re.sub(r"(<style\b[^>]*>)(.*?)(</style\s*>)",
                  lambda m: m.group(1) + re.sub(r"/\*.*?\*/", "", m.group(2), flags=re.S) + m.group(3), page, flags=re.S | re.I)
    seen, out = set(), []
    for name, rx in EXTERNAL:
        m = rx.search(page)
        if m and name not in seen:
            seen.add(name)
            out.append(f"the page does not stand alone: {name} ({m.group(0)[:60]!r}); a delivered page "
                       "opens from the disk (file://), offline, with no request")
    return out


def problems(code):
    """One message per forbidden construct found in `code`."""
    return [f"forbidden in the page: {name} (pages must be deterministic, offline, without AI)"
            for name, rx in FORBIDDEN if rx.search(code)]


def autotest():
    bad = []
    clean = 'var r = rng(seed); document.title = "ok";'
    if problems(clean):
        bad.append("a clean script was refused")
    for name, _ in FORBIDDEN:
        trap = {"Math.random": "x = Math.random();", "crypto.getRandomValues": "crypto.getRandomValues(a);",
                "fetch(": "fetch('/x')", "XMLHttpRequest": "new XMLHttpRequest()", "WebSocket": "new WebSocket(u)",
                "sendBeacon": "navigator.sendBeacon(u)", "EventSource": "new EventSource(u)",
                "dynamic import(": "import('./m.js')", "anthropic": "Anthropic()", "openai": "OpenAI()",
                "claude.complete": "claude.complete(p)", "window.claude": "window.claude.x", "scrollIntoView": "tab.scrollIntoView({block: 'nearest'})"}[name]
        if not problems(trap):
            bad.append(f"trap not caught: {name}")
    # a pinned library is left out; one byte changed and it is checked again
    lib = "var u = Math.random(); new XMLHttpRequest();"
    cdn_assets.LIBS["_test.js"] = ("x", cdn_assets.sri(lib.encode("utf-8")), "x.js")
    try:
        if problems(strip_pinned(f"<p>a</p><script>{lib}</script><script>ok()</script>")):
            bad.append("an inline pinned library was not left out")
        if not problems(strip_pinned(f"<script>{lib} </script>")):
            bad.append("an altered copy of a pinned library was left out")
        if not problems(strip_pinned(f'<script type="text/plain">{lib}</script><script>fetch("/x")</script>')):
            bad.append("the page's own code was left out with the library")
    finally:
        del cdn_assets.LIBS["_test.js"]
    # a delivered page stands alone
    alone = ('<style>a{background:url(data:image/png;base64,AA)}</style><script>var x=1;</script>'
             '<a href="https://example.org/">source</a><img src="data:image/svg+xml;base64,AA" alt="">'
             '<script type="application/json">{"u": "https://example.org/x.css", "c": "url(http://x)"}</script>'
             '<script>el.innerHTML = \'<img src="..">\';</script><!-- <img src="a.png"> -->'
             '<style>/* <img src=".."> url(x.png) */ p{color:red}</style>')
    if external(alone):
        bad.append(f"a page that stands alone was refused: {external(alone)}")
    for trap in ('<script type="module">import "./a.js";</script>', '<script src="kit.js"></script>',
                 '<script src="https://cdn.jsdelivr.net/x.js"></script>', '<link rel="stylesheet" href="a.css">',
                 '<link href="https://fonts.googleapis.com/css2?family=X" rel="stylesheet">',
                 "<style>@import 'a.css';</style>", "<style>@font-face{src:url(f.woff2)}</style>",
                 "<style>b{background:url('https://x.org/i.png')}</style>", '<img src="fig.png" alt="">',
                 '<script type="module" src="data:text/javascript,1"></script>'):
        if not external(trap):
            bad.append(f"external trap not caught: {trap}")
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print("autotest: ok")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    if args == ["--autotest"]:
        return autotest()
    if len(args) != 1 or args[0].startswith("-"):
        print(__doc__)
        return 2
    page = pathlib.Path(args[0]).read_text(encoding="utf-8-sig")
    found = problems(strip_pinned(page)) + external(page)
    for line in found:
        print(line)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
