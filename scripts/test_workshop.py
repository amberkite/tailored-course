#!/usr/bin/env python3
"""test_workshop.py - end-to-end test of a built Atelier page: its engine, run in a real browser.

build_workshop.py assembles the page; this script opens what it built (dist/atelier/ by default) in
headless Chromium, from a local web server, and checks the five scenarios validated on 2026-12-15:

  1. Given a course and a style, when the page renders the PDF, then it does so with no other host
     and the bytes are those of render_typst.py on this machine (same source, same style).
  2. Given that PDF, then it is PDF/UA-1 (`pdfuaid:part` 1 in its metadata) with its boxes to tick
     and its answer zones as form fields (as many as render_typst.py reports).
  3. Given a formula mitex cannot read, when the page renders, then there is no PDF and the message
     names the command, as the command line does.
  4. Given a first load, when the engine starts, then it reports its progress (several steps,
     bytes growing, a last step `done`) and is ready in under 15 s on a local server.
  5. Given the style zone, when a setting changes, then the course renders again in about a second
     (under 3 s here: a shared CI runner is slower than a laptop).

The page itself (index.html) needs the claude.ai runtime; the test loads engine.js alone, through a
small page the server adds (/__e2e.html), the way atelier.js loads it. Nothing is written in DIR.

Usage:
    python3 scripts/test_workshop.py [DIR]        DIR: the output of build_workshop.py
    python3 scripts/test_workshop.py --autotest   the checks on a PDF made here; no browser, no Atelier

Needs: Playwright with Chromium, pypdf, and the skill's requirements (typst) for the reference PDF.
Exit codes: 0 every scenario passes, 1 a scenario failed, 2 usage error (no built Atelier in DIR).
"""
import base64
import contextlib
import functools
import http.server
import io
import json
import pathlib
import sys
import tempfile
import threading

REPO = pathlib.Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "flow-tailored-course"
sys.path.insert(0, str(SKILL / "scripts"))

COURSE = "examples/fractions-fr/Components/course.md"
# The fine settings (17/12) ride on the first style: the page renders them as render_typst.py does, byte for byte.
STYLE = ("basic", {"support": "paper", "size": "10.5", "density": "compact", "writing": "normal",
                  "margins": "narrow", "leading": "1.5", "accent": "green"})
STYLE2 = ("encyclo", {"support": "paper", "size": "12", "density": "standard", "writing": "normal"})
BAD_MACRO = "\\foo"
READY_LIMIT, RERENDER_LIMIT = 15.0, 3.0

HARNESS = """<!doctype html><meta charset="utf-8"><title>e2e</title>
<script type="module">
import { createEngine } from './engine.js';
const b64 = u8 => { let s = ''; for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode(...u8.subarray(i, i + 0x8000)); return btoa(s); };
window.E2E = (async () => {
  const events = [], t0 = performance.now();
  const eng = createEngine(p => events.push({ received: p.received, total: p.total, what: p.what, done: !!p.done }));
  await eng.ready;
  const ready = (performance.now() - t0) / 1000;
  const [skin, opts, skin2, opts2, course, bad] = window.E2E_ARGS;
  let t = performance.now();
  const r1 = await eng.render('/w/skill/' + course, skin, opts);
  const first = (performance.now() - t) / 1000;
  t = performance.now();
  const r2 = await eng.render('/w/skill/' + course, skin2, opts2);
  const again = (performance.now() - t) / 1000;
  const src = await eng.readText('/w/skill/' + course);
  await eng.writeFiles('/w/e2e', { 'bad.md': src.replace(/\\$[^$\\n]+\\$/, '$' + bad + '{x}$') });
  const r3 = await eng.render('/w/e2e/bad.md', skin, opts);
  return { events, ready, first, again,
           r1: { code: r1.code, out: r1.out, info: r1.info, pdf: r1.pdf ? b64(r1.pdf) : null },
           r2: { code: r2.code, pages: r2.info?.pages },
           r3: { code: r3.code, out: r3.out, pdf: !!r3.pdf } };
})().catch(e => ({ error: String(e && e.stack || e) }));
</script>"""


def pdf_checks(pdf_bytes, info):
    """Scenario 2 on a PDF: PDF/UA-1 in the metadata, and the form fields of its boxes and zones."""
    from pypdf import PdfReader
    bad = []
    r = PdfReader(io.BytesIO(pdf_bytes))
    meta = r.trailer["/Root"].get("/Metadata")
    xmp = meta.get_object().get_data().decode("utf-8", "replace") if meta else ""
    if "pdfuaid:part" not in xmp or not any(s in xmp for s in ("<pdfuaid:part>1<", 'pdfuaid:part="1"')):
        bad.append("scenario 2: no PDF/UA-1 identification (pdfuaid:part 1) in the XMP metadata")
    fields = r.get_fields() or {}
    radios = [f for f in fields.values() if f.get("/FT") == "/Btn"]
    texts = [f for f in fields.values() if f.get("/FT") == "/Tx"]
    if info.get("zones") is not None and len(texts) != info["zones"]:
        bad.append(f"scenario 2: {len(texts)} text fields for {info['zones']} answer zones")
    if info.get("boxes") and not radios:
        bad.append(f"scenario 2: {info['boxes']} boxes to tick but no radio field")
    return bad


def reference(course_rel, skin, opts):
    """(bytes, info) of render_typst.py on this machine, for the course of the skill."""
    import render_typst
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
        out = pathlib.Path(d) / "ref.pdf"
        code, info = render_typst.render(SKILL / course_rel, out, skin, opts)
        return (out.read_bytes() if code == 0 else None), info


def progress_checks(events, ready):
    bad = []
    steps = [e for e in events if not e.get("done")]
    if len(steps) < 3 or len({e.get("what") for e in steps}) < 2:
        bad.append(f"scenario 4: {len(steps)} progress events, want several steps")
    got = [e["received"] for e in steps]
    if got != sorted(got):
        bad.append("scenario 4: the progress went backwards")
    if not events or not events[-1].get("done"):
        bad.append("scenario 4: no last progress event marked done")
    if ready > READY_LIMIT:
        bad.append(f"scenario 4: ready in {ready:.1f} s, want under {READY_LIMIT:.0f} s")
    return bad


class _Handler(http.server.SimpleHTTPRequestHandler):
    hosts = None  # the hosts the page asked for, other than this server

    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path.split("?")[0] == "/__e2e.html":
            body = HARNESS.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def guess_type(self, path):
        if str(path).endswith((".mjs", ".js")):
            return "text/javascript"
        if str(path).endswith(".wasm"):
            return "application/wasm"
        return super().guess_type(path)


def launch(p):
    """Playwright's Chromium, else Chrome, else a Chromium found on disk (TC_CHROMIUM, /opt/pw-browsers)."""
    import glob
    import os
    found = sorted(glob.glob(os.path.join(os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers"),
                                          "chromium-*", "chrome-*", "chrome")))
    exe = os.environ.get("TC_CHROMIUM") or (found[-1] if found else None)
    last = None
    for opts in ({}, {"channel": "chrome"}, {"executable_path": exe} if exe else None):
        if opts is None:
            continue
        try:
            return p.chromium.launch(**opts)
        except Exception as e:  # not installed here: try the next one
            last = e
    raise last


def run(directory):
    directory = pathlib.Path(directory).resolve()
    if not (directory / "engine.js").is_file() or not (directory / "assets.json").is_file():
        print(f"error: {directory} holds no built Atelier (engine.js, assets.json): run build_workshop.py first")
        return 2
    from playwright.sync_api import sync_playwright
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Handler, directory=str(directory)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    origin = f"http://127.0.0.1:{server.server_address[1]}"
    others = []
    bad = []
    try:
        with sync_playwright() as p:
            browser = launch(p)
            page = browser.new_page()
            page.on("request", lambda req: None if req.url.startswith((origin, "blob:", "data:")) else others.append(req.url))
            page.add_init_script(f"window.E2E_ARGS = {json.dumps([STYLE[0], STYLE[1], STYLE2[0], STYLE2[1], COURSE, BAD_MACRO])};")
            page.goto(origin + "/__e2e.html")
            page.wait_for_function("window.E2E !== undefined", timeout=30000)
            res = page.evaluate("window.E2E", None)
            browser.close()
    finally:
        server.shutdown()
    if res.get("error"):
        print("E2E FAILED: the engine did not start or render:\n  " + res["error"][:1500])
        return 1
    # 1: no other host, same bytes as here
    if others:
        bad.append(f"scenario 1: the page asked another host: {others[:3]}")
    r1 = res["r1"]
    if r1["code"] != 0 or not r1["pdf"]:
        bad.append(f"scenario 1: render failed (exit {r1['code']}): {(r1['out'] or '')[-400:]}")
    else:
        pdf = base64.b64decode(r1["pdf"])
        ref, info = reference(COURSE, *STYLE)
        if ref is None:
            bad.append("scenario 1: render_typst.py failed here on the same course")
        elif pdf != ref:
            bad.append(f"scenario 1: the page's PDF ({len(pdf)} bytes) differs from render_typst.py's ({len(ref)} bytes)")
        bad += pdf_checks(pdf, r1.get("info") or {})
    # 3: the unknown macro is named, no PDF
    r3 = res["r3"]
    if r3["code"] == 0 or r3["pdf"] or BAD_MACRO not in (r3["out"] or ""):
        bad.append(f"scenario 3: exit {r3['code']}, PDF {r3['pdf']}, message {(r3['out'] or '')[-200:]!r}")
    # 4 and 5
    bad += progress_checks(res["events"], res["ready"])
    if res["r2"]["code"] != 0:
        bad.append(f"scenario 5: the second style did not render (exit {res['r2']['code']})")
    elif res["again"] > RERENDER_LIMIT:
        bad.append(f"scenario 5: the new style took {res['again']:.1f} s, want under {RERENDER_LIMIT:.0f} s")
    print(f"ready {res['ready']:.1f} s ({len(res['events'])} progress events); first render {res['first']:.2f} s; "
          f"new style {res['again']:.2f} s ({res['r2'].get('pages')} pages)")
    if bad:
        print("E2E FAILED:\n  " + "\n  ".join(bad))
        return 1
    print("e2e: ok (5 scenarios: same PDF as render_typst.py, PDF/UA-1 with its fields, unknown macro named, "
          "progress and start under 15 s, new style under 3 s)")
    return 0


def autotest():
    bad = []
    pdf, info = reference(COURSE, *STYLE)
    if pdf is None:
        print("AUTOTEST FAILED:\n  render_typst.py could not render the reference course")
        return 1
    bad += [f"reference PDF: {b}" for b in pdf_checks(pdf, info)]
    if not pdf_checks(b"%PDF-1.7\n" + pdf[9:].replace(b"pdfuaid:part", b"pdfuaid:nope"), info):
        bad.append("a PDF without pdfuaid:part passed scenario 2")
    ok_events = [{"received": 1, "what": "a"}, {"received": 5, "what": "b"}, {"received": 9, "what": "b"},
                 {"received": 9, "what": "prêt", "done": True}]
    if progress_checks(ok_events, 3.0):
        bad.append("a good progress was refused")
    if not progress_checks(ok_events[:2], 3.0) or not progress_checks(ok_events, 20.0) \
            or not progress_checks(list(reversed(ok_events[:3])) + ok_events[3:], 3.0):
        bad.append("a short, slow or backwards progress passed scenario 4")
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
        if run(d) != 2:
            bad.append("a folder without a built Atelier was not a usage error")
    if "./engine.js" not in HARNESS or "createEngine" not in HARNESS:
        bad.append("the harness does not load engine.js")
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print("autotest: ok (PDF/UA-1 and fields on a reference PDF, progress rules, usage error)")
    return 0


def main(argv):
    if argv == ["--autotest"]:
        return autotest()
    if len(argv) > 1 or (argv and argv[0].startswith("-")):
        print(__doc__)
        return 2
    return run(argv[0] if argv else REPO / "dist" / "atelier")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
