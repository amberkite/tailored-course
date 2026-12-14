#!/usr/bin/env python3
"""Output check for the HTML pages of the skill: self-contained and deterministic.

Thin adapter over the pinned copy `assets/page-guard/page_guard.py` (the shared page-guard engine,
copied byte for byte; its sha256 is PINNED below and checked by the autotest), standard library and
cdn_assets.py. Imported by build_practice_html.py,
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
import hashlib
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cdn_assets  # noqa: E402  (the pinned hashes)

CORE_PATH = HERE.parent / "assets" / "page-guard" / "page_guard.py"
# sha256 of the pinned copy; to update it, copy the new engine file and its README line, then this value
PINNED = "3fb257fee0c9380e7cbb7ccc6f536246d9580fe30c07adb347c550da38034ebb"

_spec = importlib.util.spec_from_file_location("page_guard_core", CORE_PATH)
core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(core)

SCRIPT, FORBIDDEN, EXTERNAL = core.SCRIPT, core.FORBIDDEN, core.EXTERNAL


def strip_pinned(html):
    """The page without the inline copies of the libraries pinned in cdn_assets.py (see the docstring)."""
    return core.strip_pinned(html, {h for _, h, _ in cdn_assets.LIBS.values()})


def external(html):
    """One message per way a delivered page would reach outside itself (see the module docstring)."""
    # the engine's messages are in French; the skill speaks English
    return [m.replace("la page ne tient pas seule : ", "the page does not stand alone: ", 1)
             .replace(" ; une page livrée s'ouvre depuis le disque (file://), hors ligne, sans aucune requête",
                      "; a delivered page opens from the disk (file://), offline, with no request")
            for m in core.external(html)]


def problems(code):
    """One message per forbidden construct found in `code`."""
    return [f"forbidden in the page: {name} (pages must be deterministic, offline, without AI)"
            for name, rx in FORBIDDEN if rx.search(code)]


def autotest():
    bad = []
    got = hashlib.sha256(CORE_PATH.read_bytes()).hexdigest()
    if got != PINNED:
        bad.append(f"assets/page-guard/page_guard.py is not the pinned copy (sha256 {got[:12]}..., pinned {PINNED[:12]}...)")
    if core.autotest() != 0:
        bad.append("the engine's own autotest failed")
    if problems('var r = rng(seed); document.title = "ok";'):
        bad.append("a clean script was refused")
    if not problems("tab.scrollIntoView()") or not problems("x = Math.random();"):
        bad.append("a forbidden construct was not caught")
    # a library pinned in cdn_assets.py is left out; one byte changed and it is checked again
    lib = "var u = Math.random(); new XMLHttpRequest();"
    cdn_assets.LIBS["_test.js"] = ("x", cdn_assets.sri(lib.encode("utf-8")), "x.js")
    try:
        if problems(strip_pinned(f"<p>a</p><script>{lib}</script><script>ok()</script>")):
            bad.append("an inline pinned library was not left out")
        if not problems(strip_pinned(f"<script>{lib} </script>")):
            bad.append("an altered copy of a pinned library was left out")
    finally:
        del cdn_assets.LIBS["_test.js"]
    msg = external('<script src="kit.js"></script>')
    if len(msg) != 1 or not msg[0].startswith("the page does not stand alone: loaded file") or "livrée" in msg[0]:
        bad.append(f"external() message not in English: {msg}")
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
