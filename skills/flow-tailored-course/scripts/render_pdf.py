#!/usr/bin/env python3
"""Render a course written in Markdown to an A4 PDF, one pagination per section.

Self-contained script: standard library, Playwright and PyMuPDF only, plus `cdn_assets.py`
(KaTeX and marked, pinned) from the same folder. It imports nothing from any other skill or project.

Usage:
    python3 render_pdf.py <source.md> <output.pdf> [--offline-assets <folder>]
    python3 render_pdf.py --autotest

--offline-assets <folder> (or the environment variable FLOW_TAILORED_COURSE_ASSETS) loads local
copies of KaTeX and marked instead of the CDN; see cdn_assets.py for the folder and its checks.

Source format:
    A header of `key: value` lines up to the first `---` line, then one section per `# ` title.
    Header keys: title, subtitle, kicker, for, footer, hero, lang (fr|en, default en),
    cheat (index of the section laid out in two columns).
    The first italic line of a section is its function (shown under the title).

Markers:
    > [!type] Title      callout (tip, question, info, warning, danger, abstract, example,
                         quote, feynman, companion); an empty title falls back to the default
                         title of templates/<lang>.json
    <!-- zone: N -->     N ruled lines to write on
    <!-- rating -->      the four Anki ratings, as boxes to tick
    <!-- pagebreak -->   page break
    ____                 blank to fill in
    ![caption](figures/x.svg)   figure with caption
    French aliases from the prototype are accepted: `note` (rating), `saut` (pagebreak),
    `parent` (companion).

Rendering: marked + KaTeX in Chrome through Playwright, on your machine (the page is a local file;
the only network use is the one-time fetch of the two libraries from the CDN, with an integrity
hash: an altered script is refused, so the learner header in the page never reaches a third party) (falls back to the Chromium that
Playwright ships), then PyMuPDF adds the footer "Section N · Title - page i/Y" on every page, a link
back to the contents, the bookmarks, and keeps the PDF tagged.

Requirements: python3, playwright (with Chrome or `playwright install chromium`), PyMuPDF (fitz),
network access to cdn.jsdelivr.net for marked and KaTeX, unless --offline-assets is given.

Exit codes: 0 success, 1 rendering or check failure (KaTeX error, missing image, internal link
without target, section not found, failed autotest), 2 usage error (bad arguments, unreadable or
empty source, missing template).
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cdn_assets  # noqa: E402  (pinned KaTeX and marked, integrity hashes, offline copies)

TEMPLATES = HERE.parent / "templates"

CSS = r"""
/* Theme "clean": ink #1d1d1f, a single action blue #0066cc, light grey panels #f5f5f7, hairlines #e0e0e0,
   radii 11 and 18 px, no shadow. Secondary grey #6e6e73 keeps 4.5:1 contrast (WCAG 1.4.3). */
@page { size: A4; margin: 18mm 18mm 20mm; }
:root { --ink:#1d1d1f; --blue:#0066cc; --panel:#f5f5f7; --line:#e0e0e0; --grey:#6e6e73;
        --green:#1e7a1e; --orange:#a3520a; --red:#b0201f; --violet:#6b3fa0; --brown:#7a4a3a; --olive:#5d5e0f; --cyan:#0b6e79; }
body { font-family: "SF Pro Text", -apple-system, BlinkMacSystemFont, Inter, Helvetica, sans-serif;
       font-size: 12pt; line-height: 1.47; color: var(--ink); text-align: left; letter-spacing: -0.01em; }
h1, h2, h3, .title, .kicker { font-family: "SF Pro Display", -apple-system, BlinkMacSystemFont, Inter, Helvetica, sans-serif; }
.cover { min-height: 250mm; display: flex; flex-direction: column; justify-content: center; }
.cover img.hero { width: 100%; max-height: 66mm; object-fit: contain; margin-bottom: 14px; }
.cover .kicker { color: var(--blue); font-weight: 600; font-size: 11pt; }
.cover h1.title { font-size: 38pt; font-weight: 700; letter-spacing: -0.025em; line-height: 1.05; margin: 4px 0 6px; color: var(--ink); border: none; }
.cover .sub { font-size: 17pt; color: var(--grey); margin-bottom: 18px; letter-spacing: -0.015em; }
.cover .for { background: var(--panel); border-radius: 18px; padding: 12px 18px; margin: 0 0 14px; }
.toc { background: var(--panel); border-radius: 18px; padding: 12px 18px; }
.toc .t { font-weight: 600; font-size: 13pt; margin-bottom: 6px; }
.toc ol { margin: 0; padding: 0; list-style: none; }
.toc li { display: flex; gap: 10px; padding: 5px 0; border-bottom: 1px solid var(--line); font-size: 11pt; }
.toc li:last-child { border-bottom: none; }
.toc li .n { font-weight: 600; color: var(--blue); width: 18px; }
.toc li a { color: var(--ink); border: none; font-weight: 600; }
.toc li .f { color: var(--grey); margin-left: auto; font-size: 9.5pt; text-align: right; }
section.sec { break-before: page; }
.sec .num { font-family: "SF Pro Display", -apple-system, sans-serif; color: var(--blue); font-weight: 600; font-size: 11pt; }
h1 { font-size: 26pt; font-weight: 700; letter-spacing: -0.022em; line-height: 1.1; margin: 2px 0 4px; color: var(--ink); }
.sec .function { color: var(--grey); font-size: 12pt; margin: 0 0 16px; padding-bottom: 10px; border-bottom: 1px solid var(--line); }
h2 { font-size: 15pt; font-weight: 600; letter-spacing: -0.015em; margin: 20px 0 6px; break-after: avoid; }
h3 { font-size: 12.5pt; font-weight: 600; margin: 14px 0 4px; break-after: avoid; }
h3.qh { font-size: 13pt; margin: 20px 0 6px; padding-left: 9px; border-left: 3px solid var(--blue); }
div.keep, div.qblock { break-inside: avoid; }
ul.subq { list-style: none; padding-left: 0; margin: 8px 0 0; }
ul.subq > li { margin: 12px 0 0; break-after: avoid; }
p, li { margin: 5px 0; }
table { border-collapse: collapse; width: 100%; margin: 8px 0 12px; font-size: 10.5pt; break-inside: avoid; }
th { text-align: left; font-weight: 600; color: var(--grey); font-size: 9.5pt; padding: 5px 8px; border-bottom: 1.5px solid var(--ink); }
td { padding: 6px 8px; border-bottom: 1px solid var(--line); vertical-align: top; }
figure { margin: 10px auto 12px; text-align: center; break-inside: avoid; }
figure img { max-width: 86%; max-height: 82mm; }
figcaption { font-size: 10pt; color: var(--grey); margin-top: 4px; }
.callout { background: var(--panel); border-radius: 14px; padding: 9px 14px; margin: 10px 0; break-inside: avoid; }
.callout .ct { font-family: "SF Pro Display", -apple-system, sans-serif; font-weight: 600; margin-bottom: 3px; }
.callout .ct::before { margin-right: 7px; }
.callout.tip .ct { color: var(--green); } .callout.tip .ct::before { content: "🧭"; }
.callout.question .ct { color: var(--violet); } .callout.question .ct::before { content: "🤔"; }
.callout.info .ct { color: var(--brown); } .callout.info .ct::before { content: "🔗"; }
.callout.warning { background: #fff6e8; } .callout.warning .ct { color: var(--orange); } .callout.warning .ct::before { content: "⚠️"; }
.callout.danger { background: #fdeeee; } .callout.danger .ct { color: var(--red); } .callout.danger .ct::before { content: "⛔"; }
.callout.abstract .ct { color: var(--blue); } .callout.abstract .ct::before { content: "📌"; }
.callout.example .ct { color: var(--cyan); } .callout.example .ct::before { content: "✏️"; }
.callout.quote .ct { color: var(--ink); } .callout.quote .ct::before { content: "💬"; }
.callout.feynman { background: #eef5fc; } .callout.feynman .ct { color: var(--blue); } .callout.feynman .ct::before { content: "🗣️"; }
.callout.companion .ct { color: var(--grey); } .callout.companion .ct::before { content: "👪"; }
.callout table td, .callout table th { background: transparent; }
.zone { border: 1px solid #d2d2d7; border-radius: 11px; margin: 4px 0 12px; break-inside: avoid;
  background-image: repeating-linear-gradient(#fff 0 7.5mm, #ececf0 7.5mm 7.8mm); }
.blank { display: inline-block; min-width: 42mm; border-bottom: 1px solid #86868b; height: 1.1em; vertical-align: baseline; margin: 0 2px; }
.callout .zone { background-color: #fff; margin: 6px 0 2px; }
.callout ol, .callout ul { margin: 4px 0; padding-left: 20px; }
.callout ol li { padding: 3px 0; }
.ratings { white-space: nowrap; font-size: 9pt; }
.chip { display: inline-block; border: 1.2px solid; border-radius: 9999px; padding: 0 7px; margin-left: 4px; font-weight: 600; }
.chip.r { color: var(--red); } .chip.o { color: var(--orange); } .chip.g { color: var(--green); } .chip.b { color: var(--blue); }
.pagebreak { break-after: page; column-span: all; height: 0; }
a { color: var(--blue); text-decoration: none; border-bottom: 1px solid rgba(0,102,204,.35); }
.cheat { columns: 2; column-gap: 7mm; font-size: 10.5pt; }
.cheat .callout { break-inside: avoid; margin: 0 0 6px; padding: 7px 11px; }
.cheat h2 { column-span: all; }
.cheat figure img { max-height: 42mm; }
.marker { font-size: 2px; color: #fff; line-height: 2px; height: 2px; overflow: hidden; }
.katex { font-size: 1.04em; }
"""

CALLOUT_ALIASES = {"parent": "companion"}


def load_labels(lang):
    """Return the `render` labels of templates/<lang>.json (English when the language is unknown)."""
    path = TEMPLATES / f"{lang}.json"
    if not path.is_file():
        path = TEMPLATES / "en.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))["render"]
    except (OSError, ValueError, KeyError) as e:
        raise SystemExit(f"error: cannot read the labels in {path}: {e}")


def read_course(md_path):
    text = pathlib.Path(md_path).read_text(encoding="utf-8")
    head, _, body = text.partition("\n---\n")
    meta = {k.strip(): v.strip() for k, v in (l.split(":", 1) for l in head.splitlines() if ":" in l)}
    sections = []
    for block in re.split(r"(?m)^# ", body)[1:]:
        title, _, content = block.partition("\n")
        function = ""
        m = re.match(r"\s*\*([^*\n]+)\*\s*\n", content)
        if m:
            function, content = m.group(1), content[m.end():]
        sections.append((title.strip(), function, content))
    return meta, sections


LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\S")


def list_spacing(lines):
    """Insert the blank line Markdown needs before a list that follows a paragraph.

    Without it, marked folds the list into the paragraph and prints raw markers
    (found by an independent review on 2026-12-12)."""
    out = []
    for line in lines:
        if LIST_ITEM.match(line) and out and out[-1].strip() and not LIST_ITEM.match(out[-1]) \
                and not out[-1].startswith((" ", "\t", "|", "<")):
            out.append("")
        out.append(line)
    return out


def prepare(md, base, labels):
    """Turn the course markers into HTML; protect the maths from marked."""
    maths = []

    def keep(m):
        maths.append((m.group(1) or m.group(2), bool(m.group(1))))
        return f"@@M{len(maths) - 1}@@"
    md = re.sub(r"\$\$(.+?)\$\$|\$([^$\n]+?)\$", keep, md, flags=re.S)
    out, lines, i = [], md.splitlines(), 0
    while i < len(lines):
        m = re.match(r"> \[!(\w+)\] ?(.*)", lines[i])
        if not m:
            out.append(lines[i]); i += 1; continue
        kind = CALLOUT_ALIASES.get(m.group(1), m.group(1))
        title = m.group(2).strip() or labels.get("callouts", {}).get(kind, "")
        body = []
        i += 1
        while i < len(lines) and lines[i].startswith(">"):
            body.append(re.sub(r"^ ", "", lines[i][1:])); i += 1
        out += [f'<div class="callout {kind}"><div class="ct">{title}</div>', "", *body, "", "</div>", ""]
    md = "\n".join(list_spacing(out))
    md = re.sub(r"<!-- zone: (\d+) -->", lambda m: f'\n\n<div class="zone" style="height:{int(m.group(1)) * 7.8}mm"></div>\n\n', md)
    md = re.sub(r"_{4,}", '<span class="blank"></span>', md)
    r = labels["ratings"]
    chips = (f'<span class="ratings"><span class="chip r">☐ {r["again"]}</span><span class="chip o">☐ {r["hard"]}</span>'
             f'<span class="chip g">☐ {r["good"]}</span><span class="chip b">☐ {r["easy"]}</span></span>')
    md = re.sub(r"<!--\s*(?:rating|note)\s*-->", lambda m: chips, md)
    md = re.sub(r"<!--\s*(?:pagebreak|saut)\s*-->", '\n\n<div class="pagebreak"></div>\n\n', md)
    # [ \t]*, not \s*: \s* ate the blank line after a figure, so the next paragraph fell
    # into the figure's HTML block and printed raw ** (independent review, 2026-12-12).
    md = re.sub(r"(?m)^!\[([^\]]*)\]\(([^)]+)\)[ \t]*$",
                lambda m: f'\n<figure><img alt="{m.group(1)}" src="{(base / m.group(2)).resolve().as_uri()}"><figcaption>{m.group(1)}</figcaption></figure>\n', md)
    return md, maths


def page_html(meta, sections, base, labels):
    chunks, maths = [], []
    toc = "".join(f'<li><span class="n">{n}</span><a href="#s{n}">{t}</a><span class="f">{f}</span></li>'
                  for n, (t, f, _) in enumerate(sections))
    hero = f'<img class="hero" src="{(base / meta["hero"]).resolve().as_uri()}">' if meta.get("hero") else ""
    cover = (f'<div class="cover">{hero}<div class="kicker">{meta.get("kicker", "")}</div>'
             f'<h1 class="title">{meta.get("title", "")}</h1><div class="sub">{meta.get("subtitle", "")}</div>'
             + (f'<div class="for">{meta["for"]}</div>' if meta.get("for") else "")
             + f'<div class="toc" id="toc"><div class="t">{labels["contents"]}</div><ol>{toc}</ol></div></div>')
    for n, (title, function, content) in enumerate(sections):
        md, m = prepare(content, base, labels)
        shift = len(maths)
        md = re.sub(r"@@M(\d+)@@", lambda x: f"@@M{int(x.group(1)) + shift}@@", md)
        maths += m
        chunks.append({"n": n, "title": title, "function": function, "md": md,
                       "cls": "cheat" if meta.get("cheat") == str(n) else ""})
    data = json.dumps({"S": chunks, "M": maths, "label": labels["section"]}).replace("</", "<\\/")
    return f"""<!doctype html><html lang="{meta.get("lang", "en")}"><head><meta charset="utf-8"><title>{meta.get("title", "")}</title>
{cdn_assets.katex_tags()}
{cdn_assets.tag("marked.js")}
<style>{CSS}</style></head><body>{cover}<div id="c"></div>
<script>
const D = {data}, S = D.S, M = D.M;
window.err = 0;
const k = h => h.replace(/@@M(\\d+)@@/g, (_, n) => {{ try {{ return katex.renderToString(M[n][0], {{displayMode: M[n][1], throwOnError: true}}); }} catch (e) {{ window.err++; return '<b style="color:red">' + M[n][0] + '</b>'; }} }});
document.getElementById("c").innerHTML = S.map(s => `<section class="sec" id="s${{s.n}}"><div class="marker">@@SEC${{s.n}}@@</div><div class="num">${{D.label}} ${{s.n}}</div><h1>${{s.title}}</h1>` +
  (s.function ? `<p class="function">${{s.function}}</p>` : "") + `<div class="${{s.cls}}">${{k(marked.parse(s.md))}}</div></section>`).join("");
const slug = t => t.toLowerCase().normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
document.querySelectorAll("h2,h3").forEach(h => {{ if (!h.id) h.id = slug(h.textContent); }});
document.querySelectorAll("h3").forEach(h => {{ if (/^(Question|Exercice|Exercise|Quiz)\\b/i.test(h.textContent)) h.classList.add("qh"); }});
document.querySelectorAll("ul > li").forEach(li => {{ const b = li.firstElementChild; if (b && b.tagName === "STRONG" && /^\\([a-z0-9]{{1,2}}\\)/i.test(b.textContent)) li.parentElement.classList.add("subq"); }});
document.querySelectorAll(".zone").forEach(z => {{ const p = z.previousElementSibling; if (!p || p.classList.contains("keep") || p.classList.contains("zone")) return; const k = document.createElement("div"); k.className = "keep"; z.parentNode.insertBefore(k, p); k.appendChild(p); k.appendChild(z); }});
document.querySelectorAll("h3").forEach(h => {{ if (!/^(Question|Exercice|Exercise|Quiz|Q\\d)/i.test(h.textContent.trim())) return; const b = document.createElement("div"); b.className = "qblock"; h.parentNode.insertBefore(b, h); b.appendChild(h); let n = b.nextSibling; while (n && !(n.nodeType === 1 && /^(H1|H2|H3|SECTION)$/.test(n.tagName)) && !(n.nodeType === 1 && n.classList.contains("pagebreak"))) {{ const x = n.nextSibling; b.appendChild(n); n = x; }} }});
window.broken = [...document.querySelectorAll('a[href^="#"]')].filter(a => !document.getElementById(decodeURIComponent(a.hash.slice(1)))).map(a => a.hash);
Promise.all([...document.images].map(i => i.decode().catch(() => null))).then(() => {{
  window.images = [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src);
  window.ready = true;
}});
</script></body></html>"""


def launch_browser(p):
    """Chrome first, then the Chromium bundled with Playwright."""
    try:
        return p.chromium.launch(channel="chrome")
    except Exception as e:  # Chrome not installed or not launchable
        print(f"note: Chrome unavailable ({str(e).splitlines()[0][:80]}), using Playwright's Chromium")
        return p.chromium.launch()


def render(md_path, pdf_path):
    """Render md_path to pdf_path. Returns (exit code, info dict)."""
    md_path, pdf_path = pathlib.Path(md_path), pathlib.Path(pdf_path)
    if not md_path.is_file():
        print(f"error: source not found: {md_path}")
        return 2, {}
    try:
        meta, sections = read_course(md_path)
    except (OSError, UnicodeDecodeError) as e:
        print(f"error: cannot read {md_path}: {e}")
        return 2, {}
    if not sections:
        print("error: no section found (a section starts with a line `# Title`)")
        return 2, {}
    labels = load_labels(meta.get("lang", "en"))
    tmp = pathlib.Path(tempfile.mkdtemp())
    try:
        (tmp / "c.html").write_text(page_html(meta, sections, md_path.resolve().parent, labels), encoding="utf-8")
        raw = tmp / "raw.pdf"
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = launch_browser(p)
            pg = browser.new_page()
            pg.goto((tmp / "c.html").as_uri(), wait_until="networkidle")
            pg.wait_for_function("window.ready === true", timeout=30000)
            err, broken, images = pg.evaluate("window.err"), pg.evaluate("window.broken"), pg.evaluate("window.images")
            if err or broken or images:
                print(f"FAILED: {err} formula(s) in error; internal links without target: {broken}; missing images: {images}")
                browser.close()
                return 1, {}
            pg.pdf(path=str(raw), format="A4", print_background=True, prefer_css_page_size=True, tagged=True, outline=True)
            browser.close()
        return finish(raw, pdf_path, meta, sections, labels)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def finish(raw, pdf_path, meta, sections, labels):
    import fitz
    doc = fitz.open(raw)
    start = {}
    for i, page in enumerate(doc):
        for n in range(len(sections)):
            if n not in start and page.search_for(f"@@SEC{n}@@"):
                start[n] = i
    missing = sorted(set(range(len(sections))) - set(start))
    if missing:
        print(f"FAILED: sections not found in the PDF: {missing}")
        return 1, {}
    bounds = [(-1, labels["contents"], 0, start[0])] + [
        (n, sections[n][0], start[n], start.get(n + 1, len(doc))) for n in range(len(sections))]
    toc = [[1, labels["contents"], 1]] + [[1, f"{n}. {t}", a + 1] for n, t, a, _ in bounds if n >= 0]
    blue, grey = (0, 0.4, 0.8), (0.43, 0.43, 0.45)
    word, page_word = labels["section"], labels["page"]
    for n, title, a, b in bounds:
        for j, i in enumerate(range(a, b)):
            page = doc[i]
            for r in page.search_for(f"@@SEC{n}@@"):
                page.add_redact_annot(r)
            links = page.get_links()
            page.apply_redactions(images=0, graphics=0)
            if len(page.get_links()) < len(links):  # redaction drops links: put them back
                for l in page.get_links():
                    page.delete_link(l)
                for l in links:
                    page.insert_link(l)
            w, h = page.rect.width, page.rect.height
            left = meta.get("footer", "") if n < 0 else f"{word} {n} · {title}"
            right = f"{word} {n} - {page_word} {j + 1}/{b - a}" if n >= 0 else f"{page_word} {j + 1}/{b - a}"
            page.draw_line((42, h - 40), (w - 42, h - 38), color=(0.88, 0.88, 0.88), width=0.5)
            page.insert_text((42, h - 27), left, fontsize=9, fontname="helv", color=grey)
            tw = fitz.get_text_length(right, fontname="helv", fontsize=9)
            page.insert_text((w - 42 - tw, h - 26), right, fontsize=9, fontname="helv", color=blue)
            if n >= 0:
                back = labels["back_to_contents"]
                bw = fitz.get_text_length(back, fontname="helv", fontsize=9)
                x = w / 2 - bw / 2 + 25
                page.insert_text((x, h - 26), back, fontsize=9, fontname="helv", color=blue)
                page.insert_link({"kind": fitz.LINK_GOTO, "page": 0, "from": fitz.Rect(x - 2, h - 35, x + bw + 2, h - 22)})
    doc.set_toc(toc)
    # Neutral, reproducible metadata: no browser build, no operating system, no creation time.
    doc.set_metadata({"title": meta.get("title", ""), "author": "", "subject": "", "keywords": "",
                      "creator": "flow-tailored-course", "producer": "flow-tailored-course",
                      "creationDate": "", "modDate": ""})
    doc.save(pdf_path, garbage=3, deflate=True)
    internal = sum(1 for p in doc for l in p.get_links() if l["kind"] != fitz.LINK_URI)
    info = {"pages": len(doc), "sections": len(sections), "internal_links": internal,
            "per_section": [(n, t, b - a) for n, t, a, b in bounds]}
    print(f"written: {pathlib.Path(pdf_path).name} - {len(doc)} pages, {len(sections)} sections, {internal} internal links")
    for n, t, a, b in bounds:
        print(f"  {'S' + str(n) if n >= 0 else '--'} {t}: {b - a} page(s)")
    return 0, info


def is_tagged(pdf_path):
    """True when the PDF declares itself tagged (pdfinfo, else the catalog's MarkInfo)."""
    if shutil.which("pdfinfo"):
        out = subprocess.run(["pdfinfo", str(pdf_path)], capture_output=True, text=True).stdout
        m = re.search(r"(?m)^Tagged:\s*(\w+)", out)
        if m:
            return m.group(1).lower() == "yes"
    import fitz
    doc = fitz.open(pdf_path)
    return "true" in doc.xref_get_key(doc.pdf_catalog(), "MarkInfo")[1].lower()


COURSES = {
    "fr": """title: Cours minimal
subtitle: Test de rendu
lang: fr
footer: Cours minimal
---
# Premiere section
*Fonction de la section*

## Un titre
Du texte avec une formule $a^2 + b^2 = c^2$ et un trou ____ a remplir. Voir la [section 1](#s1).

> [!tip]
> Un conseil.

<!-- rating -->

<!-- zone: 3 -->

# Seconde section
*Autre fonction*

Retour a la [section 0](#s0).

<!-- saut -->

Suite de la seconde section.
""",
    "en": """title: Minimal course
subtitle: Render test
lang: en
footer: Minimal course
---
# First section
*Function of the section*

## A heading
Text with a formula $a^2 + b^2 = c^2$ and a ____ to fill in. See [section 1](#s1).

> [!companion]
> A note for the helper.

<!-- rating -->

<!-- zone: 3 -->

# Second section
*Another function*

Back to [section 0](#s0).

<!-- pagebreak -->

More of the second section.
""",
    # Lists that Markdown folds into the paragraph unless list_spacing adds the blank line
    # (review of 2026-12-12): a list right after a paragraph, and a list with a nested list inside a box.
    "lists": """title: Listes
lang: en
footer: Listes
---
# Lists
*Function*

Intro line just before the list:
- first **bold** item
- second item
1. numbered **one**
2. numbered two

> [!tip]
> Sentence before the list in the box:
> - outer **alpha**
>   - inner **beta**
>   - inner gamma
> - outer delta
>
> 1. step **one**
> 2. step two

Right after the box, a paragraph with **bold**.

![A square](figures/square.svg)
- list straight after a figure, **bold**
- second

<!-- pagebreak -->
- list straight after a page break, **bold**
""",
    # Bug of 2026-12-12: the figure regex swallowed the blank line, so a bold paragraph and a list
    # right after a figure fell into the figure's HTML block and printed raw ** and "- ".
    # Question format of 2026-12-12: a ### title, a case box, then sub-questions as a list, each with its own zone.
    "question": """title: Question
lang: en
footer: Question
---
# Les questions
*Fonction*

### Question 9 - Le mot hébergement (8 points)

> [!example] Le cas
> Une phrase courte du cas.
>
> - donnée un ;
> - donnée deux.

Consigne en une ligne.

- **(a) Classe** deux activités (3 points)
<!-- zone: 4 -->
- **(b) Nomme** la solution (2 points)
<!-- zone: 3 -->

### Question 10 - Suite (4 points)
- **(a) Dis** pourquoi (4 points)
<!-- zone: 3 -->

# Fin
*Fonction*

Texte de fin.
""",
    "figure_para": """title: Figure
lang: en
footer: Figure
---
# Figure
*Function*

![A square](figures/square.svg)
**Bold paragraph straight after the figure.**
- list item **one**
- list item two
""",
}


def autotest():
    import fitz
    bad = []
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        for lang, text in COURSES.items():
            src, pdf = d / f"{lang}.md", d / f"{lang}.pdf"
            src.write_text(text, encoding="utf-8")
            (d / "figures").mkdir(exist_ok=True)
            (d / "figures" / "square.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40"><rect width="40" height="40" fill="#4e79a7"/></svg>',
                encoding="utf-8")
            code, info = render(src, pdf)
            if code != 0:
                bad.append(f"{lang}: render failed with code {code}")
                continue
            labels = load_labels(lang)
            doc = fitz.open(pdf)
            full = "\n".join(p.get_text() for p in doc)
            for n, _, count in info["per_section"]:
                if n < 0:
                    continue
                for j in range(count):
                    want = f"{labels['section']} {n} - {labels['page']} {j + 1}/{count}"
                    if want not in full:
                        bad.append(f"{lang}: footer missing: {want}")
            if info["internal_links"] <= 0:
                bad.append(f"{lang}: no internal link")
            if not is_tagged(pdf):
                bad.append(f"{lang}: PDF not tagged")
            if lang in ("lists", "figure_para", "question"):
                if "**" in full or re.search(r"(?m)^\s*[-*+] ", full):
                    bad.append(f"{lang}: raw Markdown left in the PDF text (** or a '- ' list marker)")
                words = (("Bold paragraph straight after the figure", "list item one", "list item two")
                         if lang == "figure_para" else
                         ("Question 9", "Le cas", "donnée deux", "(a) Classe", "(b) Nomme", "Question 10")
                         if lang == "question" else
                         ("alpha", "beta", "gamma", "delta", "numbered", "one", "step", "straight after a figure", "straight after a page break", "Right after the box"))
                for word in words:
                    if word not in full:
                        bad.append(f"{lang}: list text lost: {word}")
            if "@@" in full:
                bad.append(f"{lang}: leftover '@@' marker in the text")
            if labels["back_to_contents"] not in full:
                bad.append(f"{lang}: contents link label missing")
            md_meta = doc.metadata or {}
            if "Chrome" in (md_meta.get("creator") or "") or "Chrome" in (md_meta.get("producer") or ""):
                bad.append(f"{lang}: browser identity left in the PDF metadata")
    page = page_html({"title": "t"}, [("s", "", "x")], pathlib.Path("."), load_labels("en"))
    if not cdn_assets.offline_dir():
        bad += cdn_assets.check_page_sri(page)
        if page.count('integrity="sha384-') != 3:
            bad.append("page: expected 3 integrity attributes (katex css, katex js, marked)")
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print("autotest: ok")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        args = cdn_assets.pop_offline_arg(sys.argv[1:])
    except cdn_assets.AssetError as e:
        print(f"error: {e}")
        return 2
    if args == ["--autotest"]:
        return autotest()
    if len(args) != 2 or args[0].startswith("-"):
        print(__doc__)
        return 2
    try:
        if cdn_assets.offline_dir():
            for note in cdn_assets.check_offline():
                print("note:", note)
        return render(args[0], args[1])[0]
    except cdn_assets.AssetError as e:
        print(f"error: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
