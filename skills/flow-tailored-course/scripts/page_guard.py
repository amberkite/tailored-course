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

Usage:
    python3 page_guard.py --autotest
    python3 page_guard.py <page.html>     check a whole page (data included, pinned libraries left out)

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
    found = problems(strip_pinned(pathlib.Path(args[0]).read_text(encoding="utf-8-sig")))
    for line in found:
        print(line)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
