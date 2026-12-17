#!/usr/bin/env python3
"""test_training_safari.py - the Training page (build_training_html.py) in a real Safari.

Builds the page of the fractions example in both designs (Taste and plain), opens each in Safari
through safaridriver (macOS only), and checks the five scenarios validated with the user:

  1. Given the page opened from the disk, with no network, when Safari loads it, then no script
     error shows and no request leaves for another host.
  2. Given the system colour scheme (light or dark: --scheme), when Safari shows the page, then the
     text keeps a contrast of at least 4.5:1 on its background, on the page and on the exercise
     cards; in dark, the plain design turns the page and the cards dark. (The Taste design has no
     dark mode: its seeded palette stays light, and only the contrast is checked.)
  3. Given a box "I can do it alone", when the learner ticks it and reloads the page, then the box
     is still ticked.
  4. Given a long page, when the learner scrolls with the keyboard (Page Down), then the page goes
     down to the summary.
  5. Given an exercise, when the learner checks an answer then clicks "See the solution", then the
     solution shows, with its formulas in MathML when it has some.

safaridriver opens file:// pages; if it refuses, the page is served from 127.0.0.1 and the report
says so. Script errors are caught by a listener the test adds after the load (Safari's driver gives
no console), plus a first load from a local server that adds the listener before the page's scripts.

Usage:
    python3 scripts/test_training_safari.py [--scheme light|dark] [--browser safari|chromium]
    python3 scripts/test_training_safari.py --autotest     the contrast and colour helpers; no browser

--browser chromium runs the same checks in Playwright's Chromium (a check of the test itself on a
machine without Safari). Needs: selenium (Safari) or playwright (Chromium).
Exit codes: 0 every scenario passes, 1 a scenario failed, 2 usage error or no browser.
"""
import contextlib
import functools
import http.server
import pathlib
import re
import sys
import tempfile
import threading

REPO = pathlib.Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "flow-tailored-course"
EX = SKILL / "examples" / "fractions-fr" / "Components"
sys.path.insert(0, str(SKILL / "scripts"))

MIN_CONTRAST = 4.5
DARK_SEED = "essai 0"  # a seed whose Taste deal is dark (the example's own deal is light)
CATCH = "<script>window.__errs=[];addEventListener('error',function(e){__errs.push(String(e.message))});</script>"


def rgb(css):
    """'rgb(1, 2, 3)' or 'rgba(1, 2, 3, 0.5)' -> (r, g, b, a); None for anything else."""
    m = re.match(r"rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:\s*[,/]\s*([\d.]+))?\s*\)", css or "")
    if not m:
        return None
    return (float(m[1]), float(m[2]), float(m[3]), float(m[4]) if m[4] is not None else 1.0)


def luminance(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# the colours of an element: its text, and the first opaque background going up the tree
COLOURS = """return (function (sel) {
  var e = document.querySelector(sel); if (!e) return null;
  var fg = getComputedStyle(e).color, p = e, bg = null;
  for (; p; p = p.parentElement) { var b = getComputedStyle(p).backgroundColor;
    if (b && !/rgba\\(.*,\\s*0\\)$/.test(b) && b !== 'transparent') { bg = b; break; } }
  // any colour syntax (oklch, color(), ...) to rgb, through a canvas pixel
  var cx = document.createElement('canvas').getContext('2d', {willReadFrequently: true});
  function px(c) { cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#fff'; cx.fillRect(0, 0, 1, 1); cx.fillStyle = c; cx.fillRect(0, 0, 1, 1);
    var d = cx.getImageData(0, 0, 1, 1).data; return 'rgb(' + d[0] + ', ' + d[1] + ', ' + d[2] + ')'; }
  return [px(fg), px(bg || 'rgb(255, 255, 255)'), fg, bg];
})(arguments[0]);"""


# every visible element with its own text (not in a figure, not hidden): its contrast on the first
# opaque background above it, both through a canvas pixel (any colour syntax); those under the minimum
SWEEP = """
var cx = document.createElement('canvas').getContext('2d', {willReadFrequently: true});
function px(c) { cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#fff'; cx.fillRect(0, 0, 1, 1); cx.fillStyle = c; cx.fillRect(0, 0, 1, 1);
  var d = cx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2]]; }
function lum(c) { return c.map(function (v) { v /= 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); })
  .reduce(function (s, v, i) { return s + v * [0.2126, 0.7152, 0.0722][i]; }, 0); }
function ratio(a, b) { var x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
var out = [];
document.querySelectorAll('body *').forEach(function (e) {
  if (e.closest('svg, math, script, style, [hidden], .sr-only') || !e.getClientRects().length) return;
  var own = [].some.call(e.childNodes, function (n) { return n.nodeType === 3 && n.textContent.trim(); });
  if (!own) return;
  var st = getComputedStyle(e); if (st.visibility === 'hidden' || +st.opacity === 0) return;
  // the backgrounds above it down to the first opaque one, painted in order (a translucent bar over
  // the page is measured as it shows, not over white)
  var p = e, layers = [], img = false;
  for (; p; p = p.parentElement) { var b = getComputedStyle(p); if (b.backgroundImage !== 'none') { img = true; break; }
    var c = b.backgroundColor; if (!c || c === 'transparent' || /,\\s*0\\)$/.test(c)) continue;
    layers.push(c); cx.fillStyle = '#000'; cx.fillRect(0, 0, 1, 1); cx.fillStyle = c; cx.fillRect(0, 0, 1, 1);
    var w = cx.getImageData(0, 0, 1, 1).data; cx.fillStyle = '#fff'; cx.fillRect(0, 0, 1, 1); cx.fillStyle = c; cx.fillRect(0, 0, 1, 1);
    var k = cx.getImageData(0, 0, 1, 1).data; if (w[0] === k[0] && w[1] === k[1] && w[2] === k[2]) break; }
  if (img) return;  // text on an image or a gradient: not measured
  cx.fillStyle = '#fff'; cx.fillRect(0, 0, 1, 1);
  for (var i = layers.length - 1; i >= 0; i--) { cx.fillStyle = layers[i]; cx.fillRect(0, 0, 1, 1); }
  var g = cx.getImageData(0, 0, 1, 1).data, ground = [g[0], g[1], g[2]];
  var r = ratio(px(st.color), ground);
  if (r < MIN) out.push(e.tagName.toLowerCase() + '.' + (e.className || '') + ' ' + r.toFixed(2) + ' "' + e.textContent.trim().slice(0, 30) + '"');
});
return out;
""".replace("MIN", str(MIN_CONTRAST))


class Safari:
    name = "Safari"

    def __init__(self):
        from selenium import webdriver
        self.d = webdriver.Safari()
        self.d.set_window_size(1100, 900)

    def goto(self, url):
        self.d.get(url)

    def js(self, script, *args):
        return self.d.execute_script(script, *args)

    def click(self, css):
        from selenium.webdriver.common.by import By
        self.d.find_element(By.CSS_SELECTOR, css).click()

    def type(self, css, text):
        from selenium.webdriver.common.by import By
        self.d.find_element(By.CSS_SELECTOR, css).send_keys(text)

    def page_down(self):
        from selenium.webdriver.common.action_chains import ActionChains
        from selenium.webdriver.common.keys import Keys
        ActionChains(self.d).send_keys(Keys.PAGE_DOWN).perform()

    def reload(self):
        self.d.refresh()

    def close(self):
        self.d.quit()


class Chromium:
    name = "Chromium"

    def __init__(self, scheme):
        import glob
        import os
        from playwright.sync_api import sync_playwright
        self.p = sync_playwright().start()
        found = sorted(glob.glob(os.path.join(os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers"), "chromium-*", "chrome-*", "chrome")))
        b = None
        for opts in ({}, {"channel": "chrome"}, {"executable_path": os.environ.get("TC_CHROMIUM") or (found[-1] if found else "")}):
            with contextlib.suppress(Exception):
                b = self.p.chromium.launch(**opts)
                break
        if b is None:
            raise RuntimeError("no Chromium could be launched")
        self.b = b
        self.pg = b.new_page(color_scheme=scheme, viewport={"width": 1100, "height": 900})

    def goto(self, url):
        self.pg.goto(url)

    def js(self, script, *args):
        return self.pg.evaluate("(args) => (function () {" + script + "}).apply(null, args)", list(args))

    def click(self, css):
        self.pg.locator(css).first.click(timeout=5000)

    def type(self, css, text):
        self.pg.locator(css).first.fill(text)

    def page_down(self):
        self.pg.keyboard.press("PageDown")

    def reload(self):
        self.pg.reload()

    def close(self):
        self.b.close()
        self.p.stop()


@contextlib.contextmanager
def server(root):
    """A local server for root; any .html gets the error listener first in its <head>."""
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            path = pathlib.Path(root) / self.path.split("?")[0].lstrip("/")
            if path.suffix == ".html" and path.is_file():
                body = path.read_text(encoding="utf-8").replace("<head>", "<head>" + CATCH, 1).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            super().do_GET()
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(root)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{httpd.server_address[1]}"
    finally:
        httpd.shutdown()


def wait(drv, test, tries=40):
    import time
    for _ in range(tries):
        if drv.js("return " + test):
            return True
        time.sleep(0.1)
    return False


def check_page(drv, path, design, scheme, base):
    bad, notes = [], []
    tag = f"{design}/{scheme}"
    # 1a: the first load from the local server, the error listener before the page's scripts
    drv.goto(f"{base}/{path.name}")
    wait(drv, "document.readyState === 'complete'")
    errs = drv.js("return window.__errs || []") or []
    if errs:
        bad.append(f"{tag} 1: script errors at load: {errs[:3]}")
    # 1b: from the disk
    drv.goto(path.as_uri())
    if not wait(drv, "document.readyState === 'complete' && location.protocol === 'file:'"):
        notes.append(f"{tag}: the driver did not open file://; the checks below use the local server")
        drv.goto(f"{base}/{path.name}")
        wait(drv, "document.readyState === 'complete'")
    drv.js("try { localStorage.clear(); } catch (e) {} return 0")  # both designs share the example's storage key
    drv.reload()
    wait(drv, "document.readyState === 'complete'")
    drv.js("window.__errs = []; addEventListener('error', function (e) { __errs.push(String(e.message)); }); return 0")
    hosts = drv.js("""return performance.getEntriesByType('resource').map(function (r) { return r.name; })
        .filter(function (u) { return /^https?:/.test(u) && u.indexOf('http://127.0.0.1') !== 0; });""")
    if hosts:
        bad.append(f"{tag} 1: requests to other hosts: {hosts[:3]}")
    # 2: the colours
    dark = drv.js("return matchMedia('(prefers-color-scheme: dark)').matches")
    if dark != (scheme == "dark"):
        bad.append(f"{tag} 2: test setup: the browser reports dark={dark}, expected {scheme}")
    els = {"page": "main p, body p", "card": ".slot .tp-p .card p, .slot .tp-p .card", "simulation": ".slot .tp-s p, .slot .tp-s"}
    for what, sel in els.items():
        first = next((s.strip() for s in sel.split(",") if drv.js("return !!document.querySelector(arguments[0])", s.strip())), None)
        pair = first and drv.js(COLOURS, first)
        if not pair:
            bad.append(f"{tag} 2: no element for {what} ({sel})")
            continue
        fg, bg = rgb(pair[0]), rgb(pair[1])
        c = contrast(fg, bg)
        if c < MIN_CONTRAST:
            bad.append(f"{tag} 2: {what}: contrast {c:.2f} ({pair[2]} on {pair[3]})")
        if design == "plain" and scheme == "dark" and luminance(bg) > 0.2:
            bad.append(f"{tag} 2: {what}: a light background in dark mode ({pair[3]})")
    # 2 (all the text): every element with its own text, outside figures, reads on its background
    sweep = drv.js(SWEEP)
    if sweep:
        bad.append(f"{tag} 2: {len(sweep)} texts under {MIN_CONTRAST}:1, e.g. {sweep[:3]}")
    if scheme == "dark":
        ground = drv.js(COLOURS, "main") or drv.js(COLOURS, "body")
        if ground and luminance(rgb(ground[1])) > 0.2:
            bad.append(f"{tag} 2: a light page in dark mode ({ground[3]})")
        figs = drv.js("""return [...document.querySelectorAll('.tp-s svg')].map(function (s) {
            return getComputedStyle(s).backgroundColor; });""")
        if figs and any(f not in ("rgb(255, 255, 255)",) for f in figs):
            bad.append(f"{tag} 2: a figure without its white ground in dark mode: {sorted(set(figs))[:3]}")
    # 3: a box "I can do it alone", ticked, survives a reload
    key = drv.js("""var c = document.querySelector('.sais input[type=checkbox]'); if (!c) return null;
        var n = c.closest('.notion').dataset.nid; location.hash = ''; location.hash = '#n-' + n;
        var s = c.closest('.slot > *'), dots = c.closest('.notion').querySelectorAll('[data-go]');
        if (dots.length) dots[dots.length - 1].click();
        c.scrollIntoView({block: 'center'}); return c.dataset.check;""")
    if not key:
        bad.append(f"{tag} 3: no box 'I can do it alone'")
    else:
        sel = f'input[data-check="{key}"]'
        try:
            drv.click(sel)
        except Exception as e:
            bad.append(f"{tag} 3: the box could not be clicked ({type(e).__name__})")
        if not drv.js("return document.querySelector(arguments[0]).checked", sel):
            bad.append(f"{tag} 3: the box is not ticked after the click")
        drv.reload()
        wait(drv, "document.readyState === 'complete'")
        if not drv.js("var c = document.querySelector(arguments[0]); return !!(c && c.checked)", sel):
            store = drv.js("try { localStorage.setItem('t', 1); return 'ok'; } catch (e) { return String(e); }")
            bad.append(f"{tag} 3: the box is not ticked after a reload (storage: {store})")
    # 4: Page Down, from the top, down to the summary
    drv.js("location.hash = ''; window.scrollTo(0, 0); document.activeElement && document.activeElement.blur(); return 0")
    drv.js("document.body.focus && document.body.focus(); return 0")
    import time
    last, still = -1, 0
    for _ in range(80):  # smooth scrolling: the page has stopped when three readings agree
        drv.page_down()
        time.sleep(0.3)
        y = drv.js("return window.scrollY")
        still = still + 1 if y == last else 0
        if still >= 2:
            break
        last = y
    seen = drv.js("var s = document.getElementById('synthese'); if (!s) return null; var r = s.getBoundingClientRect(); return r.top < innerHeight && r.bottom > 0;")
    if not seen:
        bad.append(f"{tag} 4: Page Down stopped at {last} px, the summary not in view")
    # 5: check an answer, then see the solution
    card = drv.js("""var c = document.querySelector('.slot .tp-p .card'); if (!c) return null;
        var st = c.closest('.slot > *'), n = c.closest('.notion'), k = Array.prototype.indexOf.call(st.parentNode.children, st);
        location.hash = ''; location.hash = '#' + n.id; var d = n.querySelector('[data-go="' + k + '"]'); if (d) d.click();
        c.scrollIntoView({block: 'center'}); return c.dataset.id;""")
    if not card:
        bad.append(f"{tag} 5: no exercise card")
    else:
        try:
            # an answer typed (any answer: an empty one is not an attempt), then Check
            drv.type(f"[data-id='{card}'] input, [data-id='{card}'] textarea", "1")
            drv.click(f"[data-id='{card}'] button.check")
            wait(drv, f"!document.querySelector('[data-id=\"{card}\"] button.solbtn').disabled", 20)
            drv.click(f"[data-id='{card}'] button.solbtn")
        except Exception as e:
            bad.append(f"{tag} 5: a button could not be clicked ({type(e).__name__}: {str(e)[:120]})")
        sol = drv.js(f"""var b = document.querySelector("[data-id='{card}'] .solbox"); return b ? [!b.hidden && b.getBoundingClientRect().height > 0,
            b.textContent.trim().length, b.querySelectorAll('math').length, /\\$|\\\\\\(/.test(b.textContent)] : null;""")
        if not sol or not sol[0] or sol[1] < 10:
            bad.append(f"{tag} 5: the solution does not show ({sol})")
        elif sol[3]:
            bad.append(f"{tag} 5: raw TeX in the solution, not MathML")
    errs = drv.js("return window.__errs || []") or []
    if errs:
        bad.append(f"{tag}: script errors while used: {errs[:3]}")
    return bad, notes


def autotest():
    bad = []
    if round(contrast((0, 0, 0), (255, 255, 255)), 1) != 21.0:
        bad.append("black on white is not 21:1")
    if rgb("rgba(1, 2, 3, 0)") != (1, 2, 3, 0) or rgb("rgb(255 128 0)") != (255, 128, 0, 1.0) or rgb("red") is not None:
        bad.append("rgb() parsing")
    if not 4.4 < contrast((118, 118, 118), (255, 255, 255)) < 4.6:
        bad.append("#767676 on white is not ~4.54:1")
    with tempfile.TemporaryDirectory() as tmp, server(tmp) as base:
        (pathlib.Path(tmp) / "a.html").write_text("<html><head></head><body>x</body></html>", encoding="utf-8")
        import urllib.request
        if CATCH not in urllib.request.urlopen(base + "/a.html").read().decode("utf-8"):
            bad.append("the server does not add the error listener")
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print("autotest: ok (contrast, colour parsing, error listener)")
    return 0


def main(argv):
    if argv[:1] == ["--autotest"]:
        return autotest()
    scheme = argv[argv.index("--scheme") + 1] if "--scheme" in argv else "light"
    browser = argv[argv.index("--browser") + 1] if "--browser" in argv else "safari"
    if scheme not in ("light", "dark") or browser not in ("safari", "chromium"):
        print(__doc__)
        return 2
    import build_training_html as bt
    bad, notes = [], []
    with tempfile.TemporaryDirectory() as tmp:
        pages = {}
        for design, seed in (("taste", None), ("taste-dark", DARK_SEED), ("plain", None)):
            out = pathlib.Path(tmp) / f"training-{design}.html"
            code, msg = bt.build(EX / "practice.json", out, EX / "simulation.json", EX / "training.json",
                                 design=design.split("-")[0], seed=seed)
            if code:
                print(f"build failed ({design}): {msg}")
                return 1
            pages[design] = out
        try:
            drv = Safari() if browser == "safari" else Chromium(scheme)
        except Exception as e:
            print(f"no browser: {type(e).__name__}: {e}")
            return 2
        try:
            with server(tmp) as base:
                for design, path in pages.items():
                    b, n = check_page(drv, path, design, scheme, base)
                    bad += b
                    notes += n
        finally:
            drv.close()
    for n in notes:
        print("note: " + n)
    if bad:
        print(f"FAILED in {drv.name} ({scheme}):\n  " + "\n  ".join(bad))
        return 1
    print(f"training page in {drv.name} ({scheme}): ok (5 scenarios, designs taste and plain)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
