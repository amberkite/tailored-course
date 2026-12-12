#!/usr/bin/env python3
"""Output check for the HTML pages of the skill: self-contained and deterministic.

Self-contained helper (standard library only), imported by build_practice_html.py and
build_simulation_html.py. A page built by the skill runs without AI, without a key and without
network at run time (the pinned KaTeX from the CDN with an integrity hash stays allowed, or its
offline copy), and the same JSON always gives the same page, byte for byte.

`problems(code)` reads the page's own code (template and script, the JSON data and the pinned
libraries left out, so a course about AI may still name an AI service in its text) and returns
one line per forbidden construct:
    randomness   Math.random, crypto.getRandomValues  (use the seeded generator of the page)
    network      fetch(, XMLHttpRequest, WebSocket, sendBeacon, EventSource, dynamic import(
    AI services  anthropic, openai, claude.complete, window.claude

Usage:
    python3 page_guard.py --autotest
    python3 page_guard.py <page.html>     check a whole page (data included)

Exit codes: 0 clean, 1 forbidden construct found or failed autotest, 2 usage error.
"""
import pathlib
import re
import sys

FORBIDDEN = (
    ("Math.random", re.compile(r"\bMath\s*\.\s*random\b")),
    ("crypto.getRandomValues", re.compile(r"\bgetRandomValues\b")),
    ("fetch(", re.compile(r"\bfetch\s*\(")),
    ("XMLHttpRequest", re.compile(r"\bXMLHttpRequest\b")),
    ("WebSocket", re.compile(r"\bWebSocket\b")),
    ("sendBeacon", re.compile(r"\bsendBeacon\b")),
    ("EventSource", re.compile(r"\bEventSource\b")),
    ("dynamic import(", re.compile(r"\bimport\s*\(")),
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
                "claude.complete": "claude.complete(p)", "window.claude": "window.claude.x"}[name]
        if not problems(trap):
            bad.append(f"trap not caught: {name}")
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
    found = problems(pathlib.Path(args[0]).read_text(encoding="utf-8"))
    for line in found:
        print(line)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
