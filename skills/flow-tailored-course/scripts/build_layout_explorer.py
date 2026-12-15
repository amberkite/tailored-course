#!/usr/bin/env python3
"""Layout explorer: one HTML page that paginates a course live, in the browser, at each change.

Self-contained script: standard library only to build the page (Playwright and PyMuPDF for the
autotest), plus render_pdf.py (with the automatic links of autolinks.py), layout.py, skins.py,
cdn_assets.py and page_guard.py from the same skill. Nothing is rendered when the page is built: no PDF, no browser.

The page holds:
- the HTML of the course exactly as render_pdf.py builds it (its page_html function: cover and
  contents, typed boxes, answer zones, question blocks, cheat sheet, KaTeX maths, figures embedded
  as data), with the answer zones marked with their number of lines;
- the five skins (their stylesheets, fonts embedded) and, for each of the 552 admitted combinations
  of skin, support, size, density and writing (600, less the sizes under 12 pt with the `lisible`
  skin, advised against by layout.py), the lines layout.py adds (layout.rules), so the browser
  rebuilds the very stylesheet render_pdf.py would use (the autotest checks it byte for byte);
- the profiles, the recommendation, the advice and their sources (layout.py, templates/<lang>.json).
In the browser, each change of profile, skin or setting rebuilds that stylesheet and paginates the
course again with Paged.js (MIT licence, pinned 0.4.3 with an integrity hash through cdn_assets.py,
or embedded with --offline-assets): same @page rules, same computed margins and column, same
section breaks as the PDF. The recalculation waits 300 ms after the last change, shows an
indicator, and keeps the previous pages on screen until the new ones are ready.
Shown: every page as a clickable thumbnail, the chosen page enlarged, "N pages (+k compared with
eco)" (the reference, computed once at loading, is the default profile eco in the recommended skin,
or in basic when that skin is lisible), the advice of each setting, the recommended combination
starred, and the lines to write in the course header (always `profile:` or `skin:`, which the
renderers require). A setting the chosen skin advises against (under 12 pt with lisible) is greyed out.
Keyboard: Tab between groups, arrows inside a group.

The page count is an estimate: Paged.js lays the pages out in the browser window, while the PDF
comes from Typst (render_pdf.py's default engine) or Chrome (`--engine chromium`). The estimate
does not depend on the engine; the autotest measures its gap to both PDFs on five combinations
(the Typst engine keeps within 10 % of Chrome: render_typst.py --parity); the PDF is the reference.

Deterministic: no AI, no randomness in the page's own code, no network but the pinned CDN; the
same course gives the same file, byte for byte (checked by page_guard.py and by the autotest).

Usage:
    python3 build_layout_explorer.py <course.md> <out.html>
        [--learner "age=13,struggling=no,dyslexia=no,reading=paper,bw=no,review=no"]
        [--offline-assets <folder>]
    python3 build_layout_explorer.py --autotest

--learner   the learner, for the recommendation (layout.recommend), when the course header has
            neither `skin:` nor `profile:`; a header that has one wins (the intake's choice, starred),
            otherwise the defaults.

Exit codes: 0 success, 1 build or check failure, 2 usage error.
"""
import argparse
import base64
import contextlib
import io
import itertools
import json
import os
import pathlib
import re
import sys
import tempfile
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cdn_assets  # noqa: E402
import layout  # noqa: E402
import page_guard  # noqa: E402
import render_pdf  # noqa: E402
import skins  # noqa: E402

AXES = tuple(layout.AXES)
LIB_NAMES = ("katex.css", "katex.js", "marked.js", "paged.js")
MIME = {".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
        ".gif": "image/gif", ".webp": "image/webp"}
ZONE = re.compile(r'class=(\\?)"zone\1" style=\1"height:([\d.]+)mm\1"')
FIDELITY = (  # the five combinations the autotest compares with render_pdf.py
    ("basic", "paper", "10.5", "compact", "normal"),  # eco, the default
    ("basic", "paper", "12", "standard", "normal"),
    ("lisible", "paper", "14", "airy", "large"),
    ("encre", "paper", "12", "compact", "normal"),
    ("clean", "tablet", "12", "standard", "small"),
)


def combo_key(c):
    return "|".join(c)


@contextlib.contextmanager
def online_tags():
    """Build with the CDN tags whatever the offline choice (the page swaps them itself)."""
    saved, env = cdn_assets._offline, os.environ.pop(cdn_assets.ENV_VAR, None)
    cdn_assets.set_offline(None)
    try:
        yield
    finally:
        cdn_assets._offline = saved
        if env is not None:
            os.environ[cdn_assets.ENV_VAR] = env


def data_uri(uri):
    """A file:// address of a figure as a data: address (unchanged when the file is missing)."""
    path = pathlib.Path(urllib.request.url2pathname(urllib.parse.urlparse(uri).path))
    if not path.is_file():
        return uri
    mime = MIME.get(path.suffix.lower(), "application/octet-stream")
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def course_page(meta, sections, base, labels, skin):
    """render_pdf.page_html for the course, made portable: figures embedded, the layout
    stylesheet taken out (the explorer adds its own), zones marked with their number of lines.
    Returns (html, the line counts of the zones)."""
    lay = layout.resolve({}, {"skin": skin, "support": "paper", "size": "12", "density": "standard",
                              "writing": "normal"})
    with online_tags():
        html = render_pdf.page_html(meta, sections, base, labels, skin, lay)
    sheet = "<style>" + layout.stylesheet(lay) + "</style>"
    if html.count(sheet) != 1:
        raise RuntimeError("the course page does not hold its stylesheet once")
    html = html.replace(sheet, "<style></style>")
    counts = set()

    def mark(m):
        q, n = m.group(1), round(float(m.group(2)) / layout.LEGACY_RULING)
        counts.add(n)
        return f'class={q}"zone{q}" data-lines={q}"{n}{q}" style={q}"height:{m.group(2)}mm{q}"'
    html = ZONE.sub(mark, html)
    html = re.sub(r'file://[^"\\\s]+', lambda m: data_uri(m.group(0)), html)
    return html, sorted(counts)


def recommendation(meta, learner, lang):
    """The recommended combination: the course header when it says `skin:` or `profile:` (the style the
    user chose in the intake: one recommendation, never two), else from the learner, else defaults."""
    if learner is not None and not (meta.get("skin") or meta.get("profile")):
        rec = layout.recommend(layout.parse_learner(learner), lang)
        return rec["profile"], rec["skin"], rec["settings"]
    lay = layout.resolve(meta)
    return lay["profile"], lay["skin"], lay["settings"]


def combos():
    """Every admitted combination (skin, support, size, density, writing): those layout.resolve()
    advises against (a size under 12 pt with the lisible skin) are left out."""
    out = []
    for c in itertools.product(skins.available(), *(layout.AXES[a] for a in AXES)):
        opts = dict(zip(("skin",) + AXES, c))
        # The explorer offers only what layout.py does not advise against (a size under 12 pt with lisible):
        # the renderers still accept it, with an advice line.
        if layout.readability_advice(layout.resolve({}, opts, quiet=True)):
            continue
        out.append(c)
    return out


def reference(skin):
    """The combination the page counts are compared with: the profile eco in this skin, or in basic
    when this skin advises against it (lisible)."""
    eco = layout.PROFILES[layout.DEFAULT_PROFILE]
    c = (skin,) + tuple(eco[a] for a in AXES)
    return dict(zip(("skin",) + AXES, c if c in combos() else (eco["skin"],) + c[1:]))


def style_data():
    """The skins and, per admitted combination, the indices of the lines layout.rules() appends."""
    lines, index, rules = [], {}, {}
    for c in combos():
        lay = layout.resolve({}, dict(zip(("skin",) + AXES, c)), quiet=True)
        _, out = layout.rules(lay)
        ids = []
        for line in out:
            if line not in index:
                index[line] = len(lines)
                lines.append(line)
            ids.append(index[line])
        rules[combo_key(c)] = ids
    sk = {s: {"css": skins.css(s), "size": layout._skin_facts(s)["size"], "bg": skins.tokens(s)["page-bg"]}
          for s in skins.available()}
    return sk, lines, rules


def offline_libs():
    """The pinned libraries as text elements (offline mode), or '' online."""
    if not cdn_assets.offline_dir():
        return ""
    cdn_assets.check_offline(names=LIB_NAMES)
    out = []
    for name in LIB_NAMES:
        t = cdn_assets.tag(name)
        inner = re.sub(r"^<(style|script)>|</(style|script)>$", "", t)
        out.append(f'<script type="text/plain" data-lib="{name}">{inner}</script>')
    return "\n".join(out)


PAGE = r"""<!doctype html>
<html lang="__LANG__"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
:root { --ink:#1d1d1f; --muted:#515154; --accent:#0058b0; --line:#d2d2d7; --panel:#f5f5f7; --mark:#9a5b00; }
* { box-sizing: border-box; }
body { margin: 0; font: 15px/1.45 -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; color: var(--ink); background: #fff; }
header { padding: 14px 22px 10px; border-bottom: 1px solid var(--line); }
header h1 { font-size: 20px; margin: 0 0 2px; }
header p { margin: 0; color: var(--muted); max-width: 980px; }
main { display: grid; grid-template-columns: minmax(300px, 370px) 1fr; gap: 22px; padding: 14px 22px 26px; }
aside h2, .view h2 { font-size: 13px; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); margin: 14px 0 6px; }
button { font: inherit; color: inherit; cursor: pointer; }
.profiles { display: grid; gap: 6px; }
.profiles button { text-align: left; padding: 7px 10px; border: 1px solid var(--line); border-radius: 9px; background: #fff; }
.profiles button[aria-pressed="true"] { border-color: var(--accent); background: #eaf2fb; box-shadow: inset 3px 0 0 var(--accent); }
.seg { display: flex; border: 1px solid var(--line); border-radius: 9px; overflow: hidden; }
.seg button { flex: 1; padding: 7px 4px; border: 0; border-right: 1px solid var(--line); background: #fff; }
.seg button:last-child { border-right: 0; }
.seg button[aria-checked="true"] { background: var(--accent); color: #fff; font-weight: 600; }
button:focus-visible { outline: 3px solid #ffb000; outline-offset: 1px; z-index: 1; position: relative; }
.advice { margin: 5px 0 0; font-size: 13px; color: var(--muted); }
.advice b { color: var(--ink); }
.goldi { font-size: 13px; color: var(--muted); background: var(--panel); border-radius: 9px; padding: 8px 10px; margin-top: 16px; }
pre { background: var(--panel); border-radius: 8px; padding: 8px 10px; font-size: 13px; margin: 4px 0 6px; white-space: pre-wrap; }
.copy { border: 1px solid var(--line); background: #fff; border-radius: 7px; padding: 3px 10px; font-size: 13px; }
.summary { display: flex; flex-wrap: wrap; align-items: baseline; gap: 6px 16px; min-height: 40px; }
.count { font-size: 26px; font-weight: 700; }
.delta { color: var(--muted); }
.badge { display: inline-block; border: 1.5px solid var(--mark); color: var(--mark); border-radius: 99px; padding: 0 8px; font-size: 12px; font-weight: 700; }
.status { font-size: 13px; color: var(--muted); }
.status.busy::before { content: ""; display: inline-block; width: 11px; height: 11px; margin-right: 6px; vertical-align: -1px;
  border: 2px solid var(--line); border-top-color: var(--accent); border-radius: 50%; animation: spin .8s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) { .status.busy::before { animation: none; border-top-color: var(--line); } }
.std { font-size: 13px; color: var(--muted); margin: 2px 0 8px; }
.panes { display: grid; grid-template-columns: minmax(280px, 1fr) minmax(220px, 1fr); gap: 16px; }
.nav { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; font-size: 14px; }
.nav button { border: 1px solid var(--line); background: #fff; border-radius: 7px; padding: 2px 10px; }
.bigwrap, .thumbwrap { position: relative; height: 76vh; min-height: 420px; border: 1px solid var(--line); border-radius: 9px; background: #e9e9ee; overflow: hidden; }
.busy-on .bigwrap, .busy-on .thumbwrap { opacity: .55; transition: opacity .2s; }
iframe.pf, iframe.big { position: absolute; inset: 0; width: 100%; height: 100%; border: 0; background: transparent; }
iframe.pf.pending { opacity: 0; pointer-events: none; }
iframe.srcframe { position: absolute; left: 0; top: 0; width: 900px; height: 600px; opacity: 0; pointer-events: none; border: 0; }
@media (max-width: 980px) { main, .panes { grid-template-columns: 1fr; } }
</style></head>
<body>
<header><h1 id="h"></h1><p id="intro"></p></header>
<main>
<aside>
  <h2 id="ph"></h2>
  <div class="profiles" id="profiles" role="group" aria-labelledby="ph"></div>
  <div id="axes"></div>
  <p class="goldi" id="goldi"></p>
  <h2 id="cmdh"></h2><pre id="cmd"></pre><button type="button" class="copy" id="copy"></button>
</aside>
<section class="view" id="view">
  <div class="summary"><span class="count" id="count"></span><span class="delta" id="delta"></span><span id="recmark"></span>
    <span class="status" id="status" role="status" aria-live="polite"></span></div>
  <p class="std" id="std"></p>
  <div class="panes">
    <div><div class="nav"><button type="button" id="prev">&lsaquo;</button><span id="pageno"></span><button type="button" id="next">&rsaquo;</button></div>
      <div class="bigwrap" id="bigwrap"></div></div>
    <div><h2 id="allh" style="margin-top:4px"></h2><div class="thumbwrap" id="thumbwrap"></div></div>
  </div>
</section>
</main>
__LIBS__
<script id="layout-data" type="application/json">__DATA__</script>
<script>
const D = JSON.parse(document.getElementById("layout-data").textContent);
const L = D.labels, X = L.explorer, AX = D.axes, GROUPS = ["skin"].concat(AX);
const st = Object.assign({}, D.start);
const $ = id => document.getElementById(id);
const fmt = (t, o) => t.replace(/\{(\w+)\}/g, (_, k) => o[k]);
const esc = s => String(s).replace(/[&<>"]/g, ch => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"})[ch]);
const key = c => [c.skin].concat(AX.map(a => c[a])).join("|");
const same = (a, b) => GROUPS.every(x => a[x] === b[x]);
const PX = 96 / 25.4;
function el(tag, attrs, text) { const e = document.createElement(tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (text !== undefined) e.textContent = text; return e; }
function profileCombo(p) { const v = D.profiles[p], c = {skin: v.skin}; AX.forEach(a => c[a] = v[a]); return c; }

// ---- the stylesheet of a combination: the skin scaled, then the lines of layout.rules() ----
// layout.scaled_size: at 10 and 10.5 pt, small texts keep their size and headings stay above the running text
function sized(x, r, t) { return r < 1 && t < 12 ? (x <= t ? x : Math.max(t, x * r)) : x * r; }
function scale(css, r, t) { return css.replace(/font-size:\s*([\d.]+)pt/g, (_, x) => "font-size: " + sized(parseFloat(x), r, t).toFixed(2) + "pt"); }
function cssFor(c) {
  const s = D.skins[c.skin];
  return scale(s.css, Number(c.size) / s.size, Number(c.size)) + D.mark + D.rules[key(c)].map(i => D.lines[i]).join("\n") + "\n";
}
const allowed = c => D.rules[key(c)] !== undefined;
// Paged.js 0.4.3 fails ("item doesn't belong to list") on a selector list that holds :first-of-type
// in a rule with a break; the same rules, one selector each, mean the same thing.
function forPaged(css) {
  return css.replace(/(?<=^|[{}])(\s*)([^{}@]+?)\s*\{([^{}]*\bbreak-(?:before|after)[^{}]*)\}/g, (m, sp, sel, body) =>
    sel.indexOf(",") < 0 ? m : sp + sel.split(",").map(s => s.trim() + " {" + body + "}").join(" "));
}
function libTag(name) {
  if (!D.offline) return D.libs[name];
  const t = document.querySelector('script[data-lib="' + name + '"]').textContent;
  return name.endsWith(".css") ? "<style>" + t + "</style>" : "<script>" + t + "<\/script>";
}

// ---- the course, built once by render_pdf's own page in a hidden frame ----
let CONTENT = "", KATEX = "";
function prepare() {
  return new Promise((resolve, reject) => {
    let src = D.src;
    ["katex.css", "katex.js", "marked.js"].forEach(n => { src = src.split(D.libs[n]).join(libTag(n)); });
    const f = el("iframe", {class: "srcframe", "aria-hidden": "true", tabindex: "-1", title: "source"});
    f.srcdoc = src;
    document.body.appendChild(f);
    const t0 = performance.now();
    const iv = setInterval(() => {
      const w = f.contentWindow;
      if (w && w.ready === true) {
        clearInterval(iv);
        const d = f.contentDocument, body = d.body.cloneNode(true);
        body.querySelectorAll("script").forEach(s => s.remove());
        CONTENT = body.innerHTML;
        const k = d.head.querySelector('link[rel="stylesheet"], style');
        KATEX = k ? k.outerHTML : "";
        const warn = (w.err ? w.err + " formula(s) in error. " : "") + (w.broken.length ? "links without target: " + w.broken.join(" ") + ". " : "") + (w.images.length ? w.images.length + " image(s) missing." : "");
        f.remove();
        resolve(warn);
      } else if (performance.now() - t0 > 60000) { clearInterval(iv); reject(new Error("the course page did not load (network or library)")); }
    }, 40);
  });
}
function contentFor(c) {
  const z = D.zoneMm[c.writing];
  return CONTENT.replace(/data-lines="(\d+)" style="height:[\d.]+mm"/g, (m, n) => 'data-lines="' + n + '" style="height:' + z[n] + 'mm"');
}
const SCREEN = "html,body{margin:0}body{background:#e9e9ee}.pagedjs_page{background:__BG__}" +
  "html.thumbs .pagedjs_pages{display:flex;flex-wrap:wrap;gap:40px;padding:40px;zoom:.2}" +
  "html.thumbs .pagedjs_page{cursor:pointer;box-shadow:0 2px 10px rgba(0,0,0,.25);outline-offset:6px}" +
  "html.thumbs .pagedjs_page.sel{outline:14px solid #0058b0}html.thumbs .pagedjs_page:focus-visible{outline:14px solid #ffb000}" +
  "html.big .pagedjs_page{display:none;margin:0 auto}html.big .pagedjs_page.sel{display:block}html.big body{background:transparent}";
const RUN = "try{new PagedModule.Previewer().preview(document.getElementById('t').content,[{[location.href]:CSS}],document.body).then(function(){parent.postMessage({tok:TOK,pages:document.querySelectorAll('.pagedjs_page').length},'*');},function(e){parent.postMessage({tok:TOK,error:String(e)},'*');});}catch(e){parent.postMessage({tok:TOK,error:String(e)},'*');}";
function pageDoc(c, tok) {
  const js = "const TOK=" + tok + ",CSS=" + JSON.stringify(forPaged(cssFor(c))).replace(/</g, "\\u003c") + ";" + RUN;
  return '<!doctype html><html lang="' + D.lang + '"><head><meta charset="utf-8">' + KATEX +
    '<style data-pagedjs-ignore>' + SCREEN.replace("__BG__", D.skins[c.skin].bg) + "</style>" + libTag("paged.js") +
    '</head><body><template id="t">' + contentFor(c) + "</template><script>" + js + "<\/script></body></html>";
}

// ---- pagination: one frame per run; the previous pages stay until the new ones are ready ----
let seq = 0;
const waiting = {};
window.addEventListener("message", e => { const m = e.data; if (m && waiting[m.tok]) { const f = waiting[m.tok]; delete waiting[m.tok]; f(m); } });
function paginate(c) {
  const tok = ++seq, t0 = performance.now();
  const frame = el("iframe", {class: "pf pending", title: X.all_pages, tabindex: "-1"});
  const done = new Promise((resolve, reject) => {
    waiting[tok] = m => m.error ? reject(new Error(m.error)) : resolve({pages: m.pages, ms: performance.now() - t0});
  });
  frame.srcdoc = pageDoc(c, tok);
  $("thumbwrap").appendChild(frame);
  return {tok, frame, done};
}
function cancel(job) { if (job) { delete waiting[job.tok]; job.frame.remove(); } }

const cache = {};
let std = null, shown = null, inflight = null, timer = null, runs = 0, sel = 0, bigFrame = null;
const API = window.EXPLORER = {ready: false, busy: true, lastMs: null, pages: null, state: st,
  cssFor, measure: async c => { const j = paginate(c); try { return (await j.done).pages; } finally { cancel(j); } }};

function setBusy(on, text) {
  API.busy = on;
  $("view").classList.toggle("busy-on", on);
  $("view").setAttribute("aria-busy", String(on));
  $("status").className = "status" + (on ? " busy" : "");
  $("status").textContent = text || "";
}
function schedule() { clearTimeout(timer); setBusy(true, X.computing); timer = setTimeout(run, 300); }
async function run() {
  const my = ++runs, c = Object.assign({}, st);
  cancel(inflight);
  setBusy(true, X.computing);
  const job = inflight = paginate(c);
  let r;
  try { r = await job.done; } catch (e) { if (my === runs) { cancel(job); inflight = null; setBusy(false, fmt(X.failed, {e: e.message})); } return; }
  if (my !== runs) return;
  inflight = null;
  cache[key(c)] = r.pages;
  API.lastMs = Math.round(r.ms); API.pages = r.pages;
  show(job.frame, c);
  setBusy(false, fmt(X.computed, {s: (r.ms / 1000).toFixed(1)}));
  counts();
}
function show(frame, c) {
  if (shown) shown.remove();
  shown = frame;
  frame.classList.remove("pending");
  frame.removeAttribute("tabindex");
  const d = frame.contentDocument;
  d.documentElement.classList.add("thumbs");
  d.querySelectorAll("template, script").forEach(s => s.remove());
  const pages = [...d.querySelectorAll(".pagedjs_page")];
  pages.forEach((p, i) => {
    p.setAttribute("tabindex", "0"); p.setAttribute("role", "button");
    p.setAttribute("aria-label", fmt(X.page, {i: i + 1, n: pages.length}));
    p.addEventListener("click", () => select(i));
    p.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); select(i); } });
  });
  const h = d.documentElement.cloneNode(true);
  h.classList.remove("thumbs"); h.classList.add("big");
  if (bigFrame) bigFrame.remove();
  bigFrame = el("iframe", {class: "big", title: X.page.replace("{i}", "").replace("{n}", "")});
  bigFrame.addEventListener("load", () => select(Math.min(sel, pages.length - 1)));
  bigFrame.srcdoc = "<!doctype html>" + h.outerHTML;
  $("bigwrap").appendChild(bigFrame);
  API.support = c.support;
}
function select(i) {
  if (!shown) return;
  const n = shown.contentDocument.querySelectorAll(".pagedjs_page").length;
  sel = Math.max(0, Math.min(i, n - 1));
  shown.contentDocument.querySelectorAll(".pagedjs_page").forEach((p, j) => p.classList.toggle("sel", j === sel));
  const t = shown.contentDocument.querySelectorAll(".pagedjs_page")[sel];
  if (t) {  // "nearest", by hand: only the thumbnails' own frame scrolls, never the page around it
    const se = shown.contentDocument.scrollingElement, r = t.getBoundingClientRect();
    const vh = shown.contentWindow.innerHeight;
    if (r.top < 0) se.scrollTop += r.top;
    else if (r.bottom > vh) se.scrollTop += Math.min(r.bottom - vh, r.top);
  }
  if (bigFrame && bigFrame.contentDocument) {
    const bd = bigFrame.contentDocument;
    bd.querySelectorAll(".pagedjs_page").forEach((p, j) => p.classList.toggle("sel", j === sel));
    const w = API.support === "tablet" ? 180 : 210, hgt = API.support === "tablet" ? 240 : 297;
    const box = $("bigwrap");
    bd.documentElement.style.zoom = String(Math.min((box.clientWidth - 16) / (w * PX), (box.clientHeight - 16) / (hgt * PX)));
  }
  $("pageno").textContent = fmt(X.page, {i: sel + 1, n: n});
}

// ---- the controls ----
function build() {
  $("h").textContent = X.heading + " - " + D.title;
  $("intro").textContent = X.intro;
  $("ph").textContent = X.profiles;
  $("goldi").textContent = L.goldilocks;
  $("cmdh").textContent = X.command;
  $("copy").textContent = X.copy;
  $("allh").textContent = X.all_pages;
  $("prev").setAttribute("aria-label", X.previous); $("next").setAttribute("aria-label", X.next);
  $("prev").addEventListener("click", () => select(sel - 1));
  $("next").addEventListener("click", () => select(sel + 1));
  $("copy").addEventListener("click", () => { if (navigator.clipboard) navigator.clipboard.writeText($("cmd").textContent).then(() => { $("copy").textContent = X.copied; setTimeout(() => { $("copy").textContent = X.copy; }, 1500); }); });
  D.profileOrder.forEach(p => {
    const b = el("button", {type: "button", "data-profile": p, "aria-pressed": "false"});
    b.textContent = L.profiles[p] + (p === D.recProfile ? "  ★" : "");
    b.addEventListener("click", () => { Object.assign(st, profileCombo(p)); changed(); });
    $("profiles").appendChild(b);
  });
  GROUPS.forEach(a => {
    $("axes").appendChild(el("h2", {id: "ax-" + a}, a === "skin" ? X.skin : L.axes[a]));
    const g = el("div", {class: "seg", role: "radiogroup", "aria-labelledby": "ax-" + a});
    D.values[a].forEach(v => {
      const b = el("button", {type: "button", role: "radio", "data-axis": a, "data-value": v, "aria-checked": "false"});
      b.textContent = (a === "skin" ? v : L.values[a][v]) + (D.rec[a] === v ? " ★" : "");
      b.addEventListener("click", () => { pick(a, v); });
      b.addEventListener("keydown", e => {
        const step = {ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1}[e.key];
        if (!step) return;
        e.preventDefault();
        const vals = D.values[a];
        let i = vals.indexOf(st[a]);
        do { i = (i + step + vals.length) % vals.length; } while (!allowed(Object.assign({}, st, {[a]: vals[i]})) && vals[i] !== st[a]);
        pick(a, vals[i]);
        g.querySelector('[data-value="' + vals[i] + '"]').focus();
      });
      g.appendChild(b);
    });
    $("axes").appendChild(g);
    $("axes").appendChild(el("p", {class: "advice", id: "adv-" + a}));
  });
}
// A choice the skin advises against (under 12 pt with lisible) is greyed out; choosing lisible lifts the size to 12 pt.
function pick(a, v) {
  const next = Object.assign({}, st, {[a]: v});
  if (!allowed(next)) {
    if (a !== "skin") return;
    next.size = "12";
  }
  Object.assign(st, next); changed();
}
function counts() {
  const n = cache[key(st)];
  $("count").textContent = n === undefined ? "" : fmt(X.pages, {n: n});
  if (n === undefined || std === null) { $("delta").textContent = ""; }
  else { const k = n - std; $("delta").textContent = "(" + (k === 0 ? X.same : fmt(X.delta, {k: (k > 0 ? "+" : "") + k})) + ")"; }
  $("recmark").innerHTML = same(st, D.start) ? '<span class="badge">★ ' + esc(X.recommended) + "</span>" : "";
  $("std").textContent = std === null ? "" : fmt(X.standard_is, {skin: D.base.skin, n: std});
}
function ui() {
  document.querySelectorAll("[data-profile]").forEach(b => b.setAttribute("aria-pressed", String(same(profileCombo(b.dataset.profile), st))));
  document.querySelectorAll("[data-axis]").forEach(b => {
    const on = st[b.dataset.axis] === b.dataset.value;
    b.setAttribute("aria-checked", String(on)); b.setAttribute("tabindex", on ? "0" : "-1");
    const ok = b.dataset.axis === "skin" || allowed(Object.assign({}, st, {[b.dataset.axis]: b.dataset.value}));
    b.disabled = !ok; b.setAttribute("aria-disabled", String(!ok));
  });
  AX.forEach(a => { $("adv-" + a).innerHTML = esc(L.describe[a][st[a]]) + "<br><b>" + esc(X.advice) + "</b> " + esc(L.reasons[a + "_" + st[a]]); });
  $("adv-skin").innerHTML = "<b>" + esc(X.advice) + "</b> " + esc(L.reasons["skin_" + st.skin]);
  const prof = D.profileOrder.find(p => same(profileCombo(p), st));
  $("cmd").textContent = prof ? "profile: " + prof : "skin: " + st.skin + "\n" + AX.map(a => a + ": " + st[a]).join("\n");
  counts();
}
function changed() { ui(); schedule(); }

async function start() {
  build(); ui(); setBusy(true, X.loading);
  try {
    const warn = await prepare();
    if (warn) $("std").textContent = warn;
    const base = D.base;
    setBusy(true, X.computing);
    std = await API.measure(base);
    cache[key(base)] = std;
    await run();
    API.ready = true;
  } catch (e) { setBusy(false, fmt(X.failed, {e: e.message})); }
}
start();
</script>
</body></html>
"""


def build(course, out, learner=None):
    course, out = pathlib.Path(course), pathlib.Path(out)
    if not course.is_file():
        print(f"error: course not found: {course}")
        return 2
    meta, sections = render_pdf.read_course(course)
    if not sections:
        print("error: no section found in the course")
        return 2
    code, sections = render_pdf.link_course(meta, sections)  # the links the PDF will have
    if code:
        return code
    lang = meta.get("lang", "en")
    try:
        profile, skin, settings = recommendation(meta, learner, lang)
    except (skins.SkinError, layout.LayoutError) as e:
        print(f"error: {e}")
        return 2
    try:
        libs = offline_libs()
    except cdn_assets.AssetError as e:
        print(f"error: {e}")
        return 2
    labels = render_pdf.load_labels(lang)
    src, zone_counts = course_page(meta, sections, course.resolve().parent, labels, skin)
    sk, lines, rules = style_data()
    zone_mm = {w: {str(n): layout.zone_mm(n, layout.resolve({}, {"writing": w})) for n in zone_counts}
               for w in layout.AXES["writing"]}
    with online_tags():
        tags = {n: cdn_assets.tag(n) for n in LIB_NAMES}
    start = dict(skin=skin, **settings)
    payload = {
        "title": meta.get("title", course.stem), "lang": lang, "labels": layout.labels(lang), "axes": list(AXES),
        "values": dict({a: list(v) for a, v in layout.AXES.items()}, skin=skins.available()),
        "profiles": layout.PROFILES, "profileOrder": list(layout.PROFILES), "recProfile": profile,
        "rec": start, "start": start, "base": reference(skin), "skins": sk, "lines": lines, "rules": rules, "mark": layout.LAYOUT_MARK,
        "zoneMm": zone_mm, "src": src, "libs": tags, "offline": bool(libs),
    }
    blob = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).replace("</", "<\\/")
    own = PAGE + re.sub(r"const D = .*?, S = D\.S", "", src)  # the page's own code, data left out
    found = page_guard.problems(own) + page_guard.problems(page_guard.strip_pinned(libs))
    if found:
        print("refused: " + "; ".join(found))
        return 1
    title = f"{payload['labels']['explorer']['heading']} - {meta.get('title', '')}"
    esc = title.replace("&", "&amp;").replace("<", "&lt;")
    html = (PAGE.replace("__LANG__", lang).replace("__TITLE__", esc).replace("__LIBS__", libs)
            .replace("__DATA__", blob))
    out.write_text(html, encoding="utf-8")
    print(f"written: {out.name} - {out.stat().st_size // 1024} KB, {len(sections)} sections, "
          f"{len(rules)} combinations; recommended {combo_key((skin,) + tuple(settings[a] for a in AXES))}"
          + (" (offline)" if libs else ""))
    if not libs:
        print(f"note: the page loads {', '.join(LIB_NAMES)} from {cdn_assets.CDN_PREFIX.split('/')[2]} when it opens;"
              " with no network there, build with --offline-assets <folder> (cdn_assets.py)")
    return 0


AUTOTEST_COURSE = """title: Explorer test
lang: en
footer: Explorer test
---
# Notion
*Function*

## A figure
Some running text that is long enough to wrap over several lines in every layout of the test, with a formula $a^2 + b^2 = c^2$.

![A square](figures/square.svg)

# Check
*Question*

### Question 1 - One part (2 points)
- **(a) Compute** it (2 points)
<!-- zone: 3 -->
"""


def tolerance(real):
    """Gap admitted between the estimate and the PDF: 1 page, or 10 % on a long course."""
    return max(1, int(real * 0.10)) if real >= 20 else 1


def fidelity(page_path, course, combos, browser):
    """[(combo, Paged.js pages, Chromium PDF pages, Typst PDF pages)] for the given combinations."""
    import render_typst
    pg = browser.new_page(viewport={"width": 1400, "height": 900})
    try:
        pg.goto(pathlib.Path(page_path).resolve().as_uri())
        pg.wait_for_function("window.EXPLORER && window.EXPLORER.ready", timeout=180000)
        out = []
        with tempfile.TemporaryDirectory() as d:
            for c in combos:
                est = pg.evaluate("c => EXPLORER.measure(c).catch(e => 'error: ' + e.message)",
                                  dict(zip(("skin",) + AXES, c)))
                opts = dict(zip(AXES, c[1:]))
                with contextlib.redirect_stdout(io.StringIO()):
                    code, info = render_pdf.render(course, pathlib.Path(d) / "f.pdf", c[0], opts, browser)
                    tcode, tinfo = render_typst.render(course, pathlib.Path(d) / "t.pdf", c[0], opts)
                out.append((c, est, info.get("pages") if code == 0 else None,
                            tinfo.get("pages") if tcode == 0 else None))
        return out
    finally:
        pg.close()


def autotest():
    bad = []
    # the header's style wins over a learner: one recommendation
    head = {"skin": "basic", "profile": "eco", "density": "standard"}
    got = recommendation(head, "age=10,struggling=yes", "fr")
    if got[1] != "basic" or got[2]["density"] != "standard":
        bad.append(f"a learner overrode the style of the header: {got}")
    if recommendation({}, "age=10,struggling=yes", "fr")[0] != "struggling-child":
        bad.append("without a style in the header, the learner is not used")
    example = HERE.parent / "examples" / "layout" / "showcase.md"
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "figures").mkdir()
        (d / "figures" / "square.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40"><rect width="40" height="40"/></svg>',
            encoding="utf-8")
        src = d / "c.md"
        src.write_text(AUTOTEST_COURSE, encoding="utf-8")
        out, out2 = d / "x.html", d / "y.html"
        with contextlib.redirect_stdout(io.StringIO()):
            code = build(src, out, "age=13")
            build(src, out2, "age=13")
        html = out.read_text(encoding="utf-8") if out.is_file() else ""
        if code != 0:
            bad.append(f"build failed with code {code}")
            html = ""
        if html:
            if out2.read_bytes() != out.read_bytes():
                bad.append("two builds of the same course differ")
            if page_guard.problems(page_guard.strip_pinned(html)):
                bad.append("the page holds a forbidden construct: " + "; ".join(page_guard.problems(html)))
            if cdn_assets.check_page_sri(html) or "file://" in page_guard.strip_pinned(html) or "data:image/svg+xml;base64," not in html:
                bad.append("CDN tag without integrity, a local address left, or the figure not embedded")
            data = json.loads(html.split('type="application/json">', 1)[1].split("</script>", 1)[0].replace("<\\/", "</"))
            if len(data["rules"]) != 552 or data["zoneMm"]["normal"] != {"3": 23.4}:
                bad.append(f"the page needs the 552 admitted combinations and the zone heights ({len(data['rules'])})")
            if any(k.startswith("lisible|") and k.split("|")[2] in ("10", "10.5") for k in data["rules"]):
                bad.append("a size under 12 pt with lisible is offered")
            if data["base"] != {"skin": "basic", "support": "paper", "size": "10.5", "density": "compact", "writing": "normal"}:
                bad.append(f"the page counts must be compared with eco, got {data['base']}")
            if data["profileOrder"][0] != "eco":
                bad.append("the profile eco, the default, must come first")
            if 'data-lines=\\"3\\"' not in data["src"] or "pagedjs@" + cdn_assets.PAGED_VERSION not in data["libs"]["paged.js"]:
                bad.append("zones not marked, or Paged.js not pinned")
        with contextlib.redirect_stdout(io.StringIO()):
            if build(src, d / "e.html", "age=x") != 2:
                bad.append("a wrong learner did not stop with exit code 2")
        # offline: only when a folder of the pinned copies is given for the tests
        test_assets = os.environ.get("FLOW_TAILORED_COURSE_TEST_ASSETS")
        if test_assets:
            cdn_assets.set_offline(test_assets)
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    code = build(src, d / "off.html", "age=13")
                off = (d / "off.html").read_text(encoding="utf-8")
                if code or "cdn.jsdelivr.net" in off.split('id="layout-data"')[0] or page_guard.problems(page_guard.strip_pinned(off)):
                    bad.append("offline page: CDN left, or a forbidden construct outside the pinned libraries")
            finally:
                cdn_assets.set_offline(None)
        if html and not cdn_assets.offline_dir():
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                browser = render_pdf.launch_browser(p)
                try:
                    # the stylesheet rebuilt in the browser is render_pdf's, byte for byte
                    pg = browser.new_page()
                    pg.goto(out.resolve().as_uri())
                    pg.wait_for_function("window.EXPLORER && window.EXPLORER.ready", timeout=120000)
                    diff = 0
                    for c in combos():
                        want = layout.stylesheet(layout.resolve({}, dict(zip(("skin",) + AXES, c)), quiet=True))
                        if pg.evaluate("c => EXPLORER.cssFor(c)", dict(zip(("skin",) + AXES, c))) != want:
                            diff += 1
                    if diff:
                        bad.append(f"stylesheet rebuilt in the browser differs from layout.stylesheet in {diff} combination(s)")
                    if not pg.evaluate("document.querySelector('#thumbwrap iframe.pf:not(.pending)') !== null && EXPLORER.pages > 1"):
                        bad.append("no pages shown after loading")
                    pg.close()
                    # fidelity: the estimate against the real PDF, four combinations of the fictional course
                    xo = d / "showcase.html"
                    with contextlib.redirect_stdout(io.StringIO()):
                        build(example, xo, "age=13")
                    for c, est, real, typ in fidelity(xo, example, FIDELITY, browser):
                        tag = combo_key(c)
                        print(f"  fidelity {tag}: Paged.js {est}, PDF Chromium {real}, PDF Typst {typ}")
                        for engine, n in (("Chromium", real), ("Typst", typ)):
                            if not isinstance(n, int) or not isinstance(est, int) or abs(est - n) > tolerance(n):
                                bad.append(f"fidelity {tag}: estimate {est} pages, PDF {engine} {n}")
                finally:
                    browser.close()
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print("autotest: ok")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        argv = cdn_assets.pop_offline_arg(sys.argv[1:])
    except cdn_assets.AssetError as e:
        print(f"error: {e}")
        return 2
    if argv == ["--autotest"]:
        return autotest()
    ap = argparse.ArgumentParser(description="Layout explorer of a course (live pagination with Paged.js)")
    ap.add_argument("course")
    ap.add_argument("out")
    ap.add_argument("--learner", help='e.g. "age=13,struggling=no,reading=paper"')
    try:
        a = ap.parse_args(argv)
    except SystemExit:
        return 2
    return build(a.course, a.out, a.learner)


if __name__ == "__main__":
    sys.exit(main())
