#!/usr/bin/env python3
"""Export a video storyboard for each notion of a tailored course.

Self-contained script (standard library only, plus `cdn_assets.py` and `skins.py` from the same
folder; no import from any other skill or tool).

Usage:
    export_video_storyboard.py <course.md> <out_dir> [--notion N] [--skin <name>] [--offline-assets <folder>] [--autotest]

--skin <name> (or `skin:` in the course header; the option wins) gives the slideshows the font and
the accent colour of a skin of ../skins/ (default basic); the stage stays dark, made for a screen.
clean, the look the slideshows are written in, leaves them as they are.

For every notion (a "## Notion ..." heading, also "## Concept/Idea/Lesson ...")
of the course, writes into <out_dir>:
    storyboard-NN.json   machine-readable storyboard (import it in a video tool)
    storyboard-NN.md     the same, readable
    notion-NN.html       minimal playable slideshow (inline SVG, subtitles,
                         play/pause/next, optional read-aloud by the browser)
and one README.md explaining how to turn this into a video.

Scenes (a scene is skipped when the course has nothing for it): hook (the
analogy), figure (the figure that builds up), example (worked step by step),
why, pitfall, recap. The narration is cut and reordered from the course text,
never invented. On-screen text is limited to a short label (Mayer: narration
plus image, no text that doubles the narration). Only the notions section is
read: the learner profile (for:, footer:) and companion/parent boxes never
reach the output.

Exit codes: 0 success, 1 course problem (no notion, missing figure),
2 usage error or failed autotest.
"""
import argparse
import html
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cdn_assets  # noqa: E402  (pinned KaTeX, integrity hash, offline copies)
import skins  # noqa: E402  (font and accent of the chosen skin)

LABELS = {
    "fr": {"hook": "Analogie", "figure": "Figure", "example": "Exemple",
           "why": "Pourquoi", "pitfall": "Piège", "recap": "À retenir",
           "play": "Lecture", "pause": "Pause", "next": "Suivant",
           "prev": "Précédent", "voice": "Lire à voix haute",
           "subs": "Sous-titres", "speech": "fr-FR"},
    "en": {"hook": "Analogy", "figure": "Figure", "example": "Example",
           "why": "Why", "pitfall": "Pitfall", "recap": "Remember",
           "play": "Play", "pause": "Pause", "next": "Next",
           "prev": "Previous", "voice": "Read aloud",
           "subs": "Subtitles", "speech": "en-US"},
}
ANIM = {
    "hook": "Fade in the title label, hold on a calm background while the analogy is told.",
    "figure": "Build the figure progressively, parts appearing in the order they are told.",
    "example": "Reveal each formula one after the other, at the moment it is spoken.",
    "why": "Keep the last formula on screen, highlight the part that is explained.",
    "pitfall": "Show the wrong formula, then mark it crossed out or in red.",
    "recap": "Show the key formula or figure alone, large, for the closing sentence.",
}
NOTION_RE = re.compile(r"^##\s+(Notion|Concept|Idea|Lesson)\b", re.I)
PREFIX_RE = re.compile(r"^(Notion|Concept|Idea|Lesson)\s*\d*\s*[-:.\u2013]?\s*", re.I)
SKIP_TYPES = {"feynman", "companion", "parent", "question_self"}
TYPE_ALIAS = {"parent": "companion"}


def read_course(path):
    text = Path(path).read_text(encoding="utf-8-sig")
    lines = text.splitlines()
    meta = {}
    body = lines
    for i, ln in enumerate(lines):
        if ln.strip() == "---":
            for h in lines[:i]:
                m = re.match(r"^([A-Za-z_]+):\s*(.*)$", h)
                if m:
                    meta[m.group(1).lower()] = m.group(2).strip()
            body = lines[i + 1:]
            break
    return meta, body


def split_notions(body):
    """Return [(title, [lines])] for each notion heading."""
    out, cur = [], None
    for ln in body:
        if NOTION_RE.match(ln):
            cur = (PREFIX_RE.sub("", ln[2:].strip()) or ln[2:].strip(), [])
            out.append(cur)
        elif re.match(r"^#{1,2}\s", ln):
            cur = None
        elif cur is not None:
            cur[1].append(ln)
    return out


# ---------------------------------------------------------------- text tools
def _group(s, i):
    """Read a {...} group starting at s[i]; return (content, next_index)."""
    if i >= len(s) or s[i] != "{":
        return None, i
    depth, j = 0, i
    while j < len(s):
        if s[j] == "{":
            depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
        j += 1
    return None, i


def linearize(tex):
    """Turn a LaTeX snippet into a plain linear form for narration."""
    s = tex
    while True:
        m = re.search(r"\\d?frac\s*", s)
        if not m:
            break
        a, i = _group(s, m.end())
        b, j = _group(s, i)
        if a is None or b is None:
            s = s[:m.start()] + s[m.end():]
            continue
        a, b = linearize(a), linearize(b)
        wrap = lambda x: f"({x})" if re.search(r"[\s+\-\u00d7/]", x) else x
        s = s[:m.start()] + f"{wrap(a)}/{wrap(b)}" + s[j:]
    for k, v in {r"\times": "\u00d7", r"\cdot": "\u00b7", r"\div": "\u00f7",
                 r"\neq": "\u2260", r"\leq": "\u2264", r"\geq": "\u2265",
                 r"\approx": "\u2248", r"\pm": "\u00b1", r"\sqrt": "\u221a",
                 r"\left": "", r"\right": "", r"\quad": " ", r"\,": " ",
                 r"\;": " ", r"\ ": " "}.items():
        s = s.replace(k, v)
    s = re.sub(r"\\text\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\[A-Za-z]+", "", s)
    s = s.replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", s).strip()


MATH_INLINE = re.compile(r"\$\$(.+?)\$\$|\$([^$\n]+?)\$", re.S)


def extract_formulas(text):
    return [(m.group(1) or m.group(2)).strip() for m in MATH_INLINE.finditer(text)]


def to_narration(text):
    """Plain spoken text from course markdown (no invention)."""
    t = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    t = MATH_INLINE.sub(lambda m: " " + linearize(m.group(1) or m.group(2)) + " ", t)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = t.replace("**", "").replace("*", "")
    out = []
    for ln in t.splitlines():
        ln = re.sub(r"^\s*(?:[-+]|\d+[.)])\s+", "", ln).strip()
        if not ln or "____" in ln or ln.startswith("|") or ln.startswith("#"):
            continue
        out.append(ln)
    r = re.sub(r"\s+", " ", " ".join(out)).strip()
    return re.sub(r"\s+([.,;!?])", r"\1", r)


def sentences(narr):
    return [s.strip() for s in re.split(r"(?<=[.!?:])\s+", narr) if s.strip()]


# ---------------------------------------------------------------- block parse
def parse_blocks(lines):
    blocks, i = [], 0
    n = len(lines)
    while i < n:
        ln = lines[i]
        s = ln.strip()
        if not s or re.fullmatch(r"<!--.*-->", s) or s.startswith("###"):
            i += 1
        elif s.startswith("> [!"):
            m = re.match(r">\s*\[!(\w+)\]\s*(.*)", s)
            typ = TYPE_ALIAS.get(m.group(1).lower(), m.group(1).lower())
            body = []
            i += 1
            while i < n and lines[i].lstrip().startswith(">"):
                body.append(lines[i].lstrip()[1:].strip())
                i += 1
            blocks.append({"k": "callout", "type": typ, "title": m.group(2).strip(),
                           "text": "\n".join(body)})
        elif s.startswith("$$"):
            buf = s
            if not (s.endswith("$$") and len(s) > 2):
                i += 1
                while i < n and "$$" not in lines[i]:
                    buf += " " + lines[i].strip()
                    i += 1
                buf += " " + (lines[i].strip() if i < n else "$$")
            i += 1
            blocks.append({"k": "math", "latex": buf.strip().strip("$").strip()})
        elif re.match(r"!\[[^\]]*\]\([^)]*\)", s):
            m = re.match(r"!\[([^\]]*)\]\(([^)]*)\)", s)
            blocks.append({"k": "image", "caption": m.group(1), "src": m.group(2)})
            i += 1
        elif s.startswith("|"):
            while i < n and lines[i].strip().startswith("|"):
                i += 1
        else:
            buf = []
            while i < n and lines[i].strip() and not re.match(
                    r"(>|\$\$|!\[|\||###|<!--)", lines[i].strip()):
                buf.append(lines[i].strip())
                i += 1
            blocks.append({"k": "para", "text": " ".join(buf)})
    return blocks


def count_words(t):
    return len(t.split())


def build_scenes(blocks, lang):
    lab = LABELS[lang]
    fig_imgs, post_imgs, paras, formulas = [], [], [], []
    hook = example = pitfall = recap = why = None
    seen_example = False
    for b in blocks:
        if b["k"] == "callout":
            t = b["type"]
            if t in SKIP_TYPES or t == "companion":
                continue
            if t in ("info", "tip") and hook is None and not seen_example:
                hook = b
            elif t == "example" and example is None:
                example, seen_example = b, True
            elif t == "question" and why is None:
                why = b
            elif t in ("danger", "warning") and pitfall is None:
                pitfall = b
            elif t == "abstract" and recap is None:
                recap = b
        elif b["k"] == "image":
            (post_imgs if seen_example else fig_imgs).append(b)
        elif b["k"] == "math":
            formulas.append(b["latex"])
        elif b["k"] == "para":
            paras.append(b["text"])

    scenes = []

    def add(kind, label, narration, figs=(), forms=()):
        narration = narration.strip()
        if not narration and not figs and not forms:
            return
        scenes.append({"kind": kind, "label": label, "narration": narration,
                       "figures": [dict(src=f["src"], caption=f["caption"]) for f in figs],
                       "formulas": list(forms)})

    if hook:
        add("hook", hook["title"] or lab["hook"], to_narration(hook["text"]))
    fig_narr = to_narration(" ".join(paras))
    if not fig_narr and not example:
        fig_narr = " ".join(linearize(f) for f in formulas)
    elif not fig_narr and formulas:
        fig_narr = " ".join(linearize(f) for f in formulas)
    add("figure", lab["figure"], fig_narr, fig_imgs, formulas)
    if example:
        ex_forms = extract_formulas(example["text"])
        add("example", example["title"] or lab["example"],
            to_narration(example["text"]), post_imgs, ex_forms)
    elif post_imgs:
        add("figure", lab["figure"], "", post_imgs)
    if why:
        add("why", lab["why"], to_narration(why["text"]),
            forms=extract_formulas(why["text"]))
    if pitfall:
        add("pitfall", pitfall["title"] or lab["pitfall"],
            to_narration(pitfall["text"]), forms=extract_formulas(pitfall["text"]))
    if recap:
        add("recap", lab["recap"], to_narration(recap["text"]),
            forms=extract_formulas(recap["text"]))
    return scenes


def set_durations(scenes):
    """Durations from word count; pad with pauses up to 60 s when too short."""
    warnings = []
    for rate, pause in ((2.5, 1.5), (3.0, 0.8)):
        for s in scenes:
            w = count_words(s["narration"])
            s["duration"] = round(max(4.0, w / rate + pause), 1)
            s["hold"] = 0.0
        total = sum(s["duration"] for s in scenes)
        if total <= 90:
            break
    total = sum(s["duration"] for s in scenes)
    if total < 60 and scenes:
        extra = (60 - total) / len(scenes)
        for s in scenes:
            s["hold"] = round(extra, 1)
            s["duration"] = round(s["duration"] + extra, 1)
        warnings.append("Course text is short: scenes padded with pauses to reach 60 s "
                        "(use them for a visual build or a question to the viewer).")
    total = round(sum(s["duration"] for s in scenes), 1)
    if total > 90:
        warnings.append(f"Narration is long ({total} s): split this notion or trim the course text.")
    return total, warnings


def make_storyboard(num, title, lines, lang, course_dir):
    scenes = build_scenes(parse_blocks(lines), lang)
    total, warnings = set_durations(scenes)
    for k, s in enumerate(scenes, 1):
        s["id"] = k
        s["sentences"] = sentences(s["narration"])
        s["animation"] = ANIM[s["kind"]]
        s["on_screen"] = s["label"]
    return {"notion": num, "title": title, "lang": lang, "total_seconds": total,
            "scenes": scenes, "warnings": warnings}


# ------------------------------------------------------------------- outputs
def storyboard_md(sb):
    o = [f"# Storyboard {sb['notion']:02d} - {sb['title']}", "",
         f"Total: {sb['total_seconds']} s. Language: {sb['lang']}.", ""]
    for w in sb["warnings"]:
        o.append(f"> {w}")
    if sb["warnings"]:
        o.append("")
    for s in sb["scenes"]:
        o += [f"## Scene {s['id']} - {s['kind']} ({s['duration']} s)", "",
              f"- **On screen (label only):** {s['on_screen']}"]
        if s["figures"]:
            o.append("- **Figures:** " + ", ".join(f"`{f['src']}`" for f in s["figures"]))
        if s["formulas"]:
            o.append("- **Formulas (LaTeX):** " + " ; ".join(f"`{f}`" for f in s["formulas"]))
        o += [f"- **Animation:** {s['animation']}", "", "**Narration:**", ""]
        o += [f"> {x}" for x in s["sentences"]] or ["> (silent scene)"]
        o.append("")
    return "\n".join(o)


def load_svg(course_dir, src):
    p = (course_dir / src).resolve()
    if not p.is_file():
        return None
    t = p.read_text(encoding="utf-8")
    t = re.sub(r"<\?xml[^>]*\?>", "", t)
    t = re.sub(r"<!DOCTYPE[^>]*>", "", t)
    return t.strip()


HTML_TMPL = """<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
{katex}
<style>
body{{margin:0;font-family:-apple-system,Helvetica,Arial,sans-serif;background:#111;color:#f5f5f7}}
#stage{{max-width:960px;margin:0 auto;aspect-ratio:16/9;position:relative;background:#1c1c1e;overflow:hidden}}
.scene{{position:absolute;inset:0;display:none;flex-direction:column;align-items:center;justify-content:center;gap:18px;padding:24px 40px 90px;box-sizing:border-box}}
.scene.on{{display:flex}}
.label{{font-size:34px;font-weight:600;letter-spacing:-.01em}}
.fig svg{{max-width:100%;max-height:300px;height:auto;background:#fff;border-radius:12px}}
.formula{{font-size:34px;opacity:0;transition:opacity .6s;background:#fff;color:#111;padding:6px 18px;border-radius:10px}}
.formula.show{{opacity:1}}
#sub{{position:absolute;left:0;right:0;bottom:0;padding:14px 30px;background:rgba(0,0,0,.65);font-size:20px;min-height:52px;text-align:center}}
#sub.off{{visibility:hidden}}
#bar{{height:4px;background:#0a84ff;width:0}}
#ctl{{max-width:960px;margin:10px auto;display:flex;gap:10px;align-items:center;flex-wrap:wrap;padding:0 8px}}
button{{font-size:16px;padding:8px 16px;border-radius:8px;border:0;background:#0a84ff;color:#fff;cursor:pointer}}
label{{font-size:14px}}
</style></head><body>
<div id="stage">{scenes_html}<div id="sub"></div></div>
<div id="bar"></div>
<div id="ctl"><button id="prev">{prev}</button><button id="play">{play}</button><button id="next">{next}</button>
<label><input type="checkbox" id="voice"> {voice}</label>
<label><input type="checkbox" id="subs" checked> {subs}</label><span id="clock"></span></div>
<script>
const SB={sb_json};
const L={labels_json};
const scenes=[...document.querySelectorAll('.scene')];
let idx=0,t=0,playing=false,spoken=true,timer=null;
const sub=document.getElementById('sub'),bar=document.getElementById('bar');
function renderMath(){{
  document.querySelectorAll('.formula').forEach(e=>{{
    if(e.dataset.done)return;
    if(window.katex){{try{{window.katex.render(e.dataset.tex,e,{{throwOnError:false}});e.dataset.done=1}}catch(x){{e.textContent=e.dataset.tex}}}}
    else if(!e.textContent){{e.textContent=e.dataset.tex}}
  }});
}}
window.addEventListener('load',()=>setTimeout(renderMath,300));
function speak(s){{
  if(!document.getElementById('voice').checked||!('speechSynthesis' in window))return;
  speechSynthesis.cancel();spoken=false;
  const u=new SpeechSynthesisUtterance(s.narration);u.lang=L.speech;
  u.onend=u.onerror=()=>{{spoken=true}};speechSynthesis.speak(u);
}}
function show(i){{
  idx=Math.max(0,Math.min(scenes.length-1,i));t=0;spoken=true;
  scenes.forEach((s,k)=>s.classList.toggle('on',k===idx));
  scenes[idx].querySelectorAll('.formula').forEach(f=>f.classList.remove('show'));
  sub.textContent=SB.scenes[idx].narration;renderMath();
  if(playing)speak(SB.scenes[idx]);
}}
function tick(){{
  if(!playing)return;
  t+=0.1;const d=SB.scenes[idx].duration;
  const fs=scenes[idx].querySelectorAll('.formula');
  fs.forEach((f,k)=>{{if(t>=(k+1)*d/(fs.length+1))f.classList.add('show')}});
  bar.style.width=(100*(t/d))+'%';
  if(t>=d&&spoken){{
    if(idx<scenes.length-1)show(idx+1);else{{setPlay(false)}}
  }}
}}
function setPlay(p){{
  playing=p;document.getElementById('play').textContent=p?L.pause:L.play;
  if('speechSynthesis' in window){{if(p){{if(speechSynthesis.paused)speechSynthesis.resume();else speak(SB.scenes[idx])}}else speechSynthesis.pause()}}
}}
document.getElementById('play').onclick=()=>setPlay(!playing);
document.getElementById('next').onclick=()=>{{if('speechSynthesis' in window)speechSynthesis.cancel();show(idx+1)}};
document.getElementById('prev').onclick=()=>{{if('speechSynthesis' in window)speechSynthesis.cancel();show(idx-1)}};
document.getElementById('subs').onchange=e=>sub.classList.toggle('off',!e.target.checked);
timer=setInterval(tick,100);show(0);
</script></body></html>
"""


def storyboard_html(sb, course_dir):
    lab = LABELS[sb["lang"]]
    parts = []
    for s in sb["scenes"]:
        h = [f'<section class="scene" aria-label="{html.escape(s["kind"])}">',
             f'<div class="label">{html.escape(s["on_screen"])}</div>']
        for f in s["figures"]:
            svg = load_svg(course_dir, f["src"])
            if svg is None:
                raise FileNotFoundError(f"figure not found: {f['src']}")
            h.append(f'<div class="fig" role="img" aria-label="{html.escape(f["caption"])}">{svg}</div>')
        for tex in s["formulas"]:
            h.append(f'<div class="formula" data-tex="{html.escape(tex, quote=True)}"></div>')
        h.append("</section>")
        parts.append("".join(h))
    data = json.dumps(sb, ensure_ascii=False).replace("</", "<\\/")
    labels = json.dumps({"play": lab["play"], "pause": lab["pause"],
                         "speech": lab["speech"]}, ensure_ascii=False)
    return HTML_TMPL.format(katex=cdn_assets.katex_tags(defer=True), lang=sb["lang"], title=html.escape(sb["title"]),
                            scenes_html="".join(parts), sb_json=data,
                            labels_json=labels, prev=lab["prev"], play=lab["play"],
                            next=lab["next"], voice=lab["voice"], subs=lab["subs"])


README = {}
README["en"] = """# Video storyboards

One storyboard per notion: `storyboard-NN.json` (for a tool), `storyboard-NN.md`
(to read) and `notion-NN.html` (a playable slideshow, no install needed).

## Make the video

**Option 1 - record the slideshow.** Open `notion-NN.html` in a browser, switch on
"Read aloud" (or "Lire a voix haute"), then record the screen with the recorder
built into your computer or phone (QuickTime on macOS, Xbox Game Bar on Windows)
while you press Play. Each notion lasts 60 to 90 seconds. Subtitles can be hidden.
The browser needs a connection only to draw the formulas (KaTeX from a CDN, loaded with an
integrity hash: an altered script is refused); without it the formulas show as plain LaTeX.
Rebuild with `--offline-assets <folder>` to embed local copies of KaTeX instead.

**Option 2 - import the JSON in a video tool.** `storyboard-NN.json` lists, for each
scene, its duration in seconds, the narration (cut from the course, never rewritten),
the visual (figure files from the course `figures/` folder, LaTeX formulas, a short
on-screen label) and an animation hint. Feed it to a video editor, to an
HTML-to-video generator (HyperFrames, Remotion) or to a recorded presentation:
one slide per scene, narration recorded by you or by a voice tool.

## Good to know

- **Synthetic voices may mispronounce formulas.** The narration spells formulas
  in a linear form (for example `1/2 + 1/3`); listen once and correct the text
  in the JSON if a reading is wrong.
- **Pauses.** When a notion is short, scenes are padded with pauses to reach
  60 seconds; use them to build the figure or to ask the viewer a question.
- **On-screen text is only a short label.** Narration and image carry the
  content together (multimedia principle): do not add the narration as text.

## Privacy

Only the notions section of the course is read. No learner profile goes into
these files: the `for:` and `footer:` header lines and the companion / parent
boxes are never exported. Before sharing a video, still check the figures and
the examples, which may carry a first name or a personal detail.
"""


README["fr"] = """# Storyboards vidéo

Un storyboard par notion : `storyboard-NN.json` (pour un outil), `storyboard-NN.md`
(à lire) et `notion-NN.html` (un diaporama jouable, sans installation).

## Faire la vidéo

**Option 1 - enregistrer le diaporama.** Ouvrez `notion-NN.html` dans un navigateur, activez
« Lire à voix haute », puis enregistrez l'écran avec l'enregistreur de votre ordinateur ou
de votre téléphone (QuickTime sur macOS, Xbox Game Bar sur Windows) pendant que vous lancez la lecture.
Chaque notion dure de 60 à 90 secondes. Les sous-titres peuvent être masqués.
Le navigateur n'a besoin d'une connexion que pour dessiner les formules (KaTeX depuis un CDN, chargé avec une
empreinte d'intégrité : un script modifié est refusé) ; sans elle, les formules s'affichent en LaTeX brut.
Reconstruisez avec `--offline-assets <dossier>` pour intégrer des copies locales de KaTeX.

**Option 2 - importer le JSON dans un outil vidéo.** `storyboard-NN.json` liste, pour chaque
scène, sa durée en secondes, la narration (coupée dans le cours, jamais réécrite),
le visuel (fichiers de figures du dossier `figures/` du cours, formules LaTeX, une courte
étiquette à l'écran) et une indication d'animation. Donnez-le à un éditeur vidéo, à un
générateur HTML vers vidéo (HyperFrames, Remotion) ou à une présentation enregistrée :
une diapositive par scène, narration enregistrée par vous ou par un outil de voix.

## À savoir

- **Les voix de synthèse peuvent mal prononcer les formules.** La narration écrit les formules
  sous forme linéaire (par exemple `1/2 + 1/3`) ; écoutez une fois et corrigez le texte
  dans le JSON si une lecture est fausse.
- **Pauses.** Quand une notion est courte, les scènes sont complétées par des pauses pour atteindre
  60 secondes ; servez-vous-en pour construire la figure ou poser une question au spectateur.
- **Le texte à l'écran n'est qu'une courte étiquette.** La narration et l'image portent
  le contenu ensemble (principe multimédia) : n'ajoutez pas la narration en texte.

## Confidentialité

Seule la section des notions du cours est lue. Aucun profil d'apprenant ne passe dans ces fichiers :
les lignes d'en-tête `for:` et `footer:` et les encadrés accompagnant / parent
ne sont jamais exportés. Avant de partager une vidéo, vérifiez quand même les figures et
les exemples, qui peuvent porter un prénom ou un détail personnel.
"""


def export(course, out_dir, only=None, skin=None):
    course = Path(course)
    out = Path(out_dir)
    meta, body = read_course(course)
    try:
        skin = skins.resolve(skin or meta.get("skin"))
    except skins.SkinError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    override = skins.html_override(skin, kind="video")
    lang = meta.get("lang", "")
    if lang not in LABELS:
        fr = len(re.findall(r"\b(le|la|les|des|est|une|sont|pour|avec)\b", " ".join(body), re.I))
        en = len(re.findall(r"\b(the|is|are|of|and|with|for|this)\b", " ".join(body), re.I))
        lang = "fr" if fr > en else "en"
    notions = split_notions(body)
    if not notions:
        print("error: no notion section found (## Notion ...)", file=sys.stderr)
        return 1
    if only is not None and not 1 <= only <= len(notions):
        print(f"error: --notion {only} out of range 1..{len(notions)}", file=sys.stderr)
        return 1
    out.mkdir(parents=True, exist_ok=True)
    rc = 0
    for num, (title, lines) in enumerate(notions, 1):
        if only is not None and num != only:
            continue
        sb = make_storyboard(num, title, lines, lang, course.parent)
        try:
            page = storyboard_html(sb, course.parent)
        except FileNotFoundError as e:
            print(f"error: notion {num}: {e}", file=sys.stderr)
            rc = 1
            continue
        (out / f"storyboard-{num:02d}.json").write_text(
            json.dumps(sb, ensure_ascii=False, indent=2), encoding="utf-8")
        (out / f"storyboard-{num:02d}.md").write_text(storyboard_md(sb), encoding="utf-8")
        if override:
            page = page.replace("</head>", override + "\n</head>", 1)
        (out / f"notion-{num:02d}.html").write_text(page, encoding="utf-8")
        print(f"notion {num:02d}: {len(sb['scenes'])} scenes, {sb['total_seconds']} s"
              + (f" ({'; '.join(sb['warnings'])})" if sb["warnings"] else ""))
    (out / "README.md").write_text(README[lang], encoding="utf-8")
    return rc


def autotest():
    secret = "ZEBRA-LEARNER-9"
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10">'
           '<rect id="marker-rect" width="10" height="10"/></svg>')
    course = f"""kicker: Test
title: Mini course
for: <b>For {secret}</b>, age 12, loves horses
footer: footer {secret}
lang: en
---
# Notions
*Understand*

> [!abstract] Words first
> Numerator: top number.

## Notion 1 - Same size pieces
> [!info] Analogy: hay bales
> A bale is cut in 4 equal parts. Ann eats 1 part and Bo eats 2 parts. Together they ate 3 parts of the same 4. The 4 tells the size of a part, so it is not added.

$$\\frac{{1}}{{4}} + \\frac{{2}}{{4}} = \\frac{{3}}{{4}}$$

![Bars showing parts](figures/bars.svg)

> [!example] Worked example
> We add $\\dfrac{{1}}{{4}} + \\dfrac{{2}}{{4}}$. The pieces have the same size, so we add the tops and keep the bottom: $\\dfrac{{3}}{{4}}$. Fill in: ____ <!-- zone: 2 -->

> [!danger] Pitfall
> Do not write $\\dfrac{{1}}{{4}} + \\dfrac{{2}}{{4}} = \\dfrac{{3}}{{8}}$ because the size of a part does not change.

> [!feynman] Explain it
> Explain it to a child.

> [!companion] For the parent
> {secret} struggles here.

> [!abstract] Remember
> Same size pieces: add the numerators. Otherwise cut again first.

## Notion 2 - Cutting again
Pieces of different sizes cannot be added. We cut everything into smaller equal pieces first, and the amount does not change.

> [!example] Worked example
> $\\dfrac{{1}}{{2}} = \\dfrac{{3}}{{6}}$ and $\\dfrac{{1}}{{3}} = \\dfrac{{2}}{{6}}$, so $\\dfrac{{1}}{{2}} + \\dfrac{{1}}{{3}} = \\dfrac{{5}}{{6}}$.

> [!abstract] Remember
> Different sizes: cut again, then add.

# Practice
Not a notion.
"""
    errs = []
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "figures").mkdir()
        (td / "figures" / "bars.svg").write_text(svg, encoding="utf-8")
        (td / "course.md").write_text(course, encoding="utf-8")
        rc = export(td / "course.md", td / "out")
        if rc != 0:
            errs.append(f"export returned {rc}")
        outd = td / "out"
        for n in (1, 2):
            jp = outd / f"storyboard-{n:02d}.json"
            if not jp.is_file():
                errs.append(f"missing {jp.name}")
                continue
            sb = json.loads(jp.read_text(encoding="utf-8"))
            if not 45 <= sb["total_seconds"] <= 120:
                errs.append(f"notion {n}: total {sb['total_seconds']} s out of 45..120")
            for s in sb["scenes"]:
                if "<!--" in s["narration"] or "____" in s["narration"]:
                    errs.append(f"notion {n}: marker left in narration")
            if not (outd / f"storyboard-{n:02d}.md").is_file():
                errs.append("missing md")
        if len(list(outd.glob("storyboard-*.json"))) != 2:
            errs.append("expected exactly two storyboards")
        h1 = (outd / "notion-01.html").read_text(encoding="utf-8")
        if "<svg" not in h1 or "marker-rect" not in h1:
            errs.append("html does not embed the figure inline")
        if not cdn_assets.offline_dir():
            errs += cdn_assets.check_page_sri(h1)
            if h1.count('integrity="sha384-') != 2:
                errs.append("html: KaTeX stylesheet and script need an integrity hash")
        rd = (outd / "README.md").read_text(encoding="utf-8")
        if not rd.startswith("# Video storyboards"):
            errs.append("README of an English course must be in English")
        with tempfile.TemporaryDirectory() as td2:
            cf = Path(td2) / "cours.md"
            cf.write_text(course.replace("lang: en", "lang: fr"), encoding="utf-8")
            shutil.copytree(Path(td) / "figures", Path(td2) / "figures") if (Path(td) / "figures").is_dir() else None
            outf = Path(td2) / "out"
            export(cf, outf)
            rf = outf / "README.md"
            if not rf.is_file() or not rf.read_text(encoding="utf-8").startswith("# Storyboards vidéo"):
                errs.append("README of a French course must be in French")
        if "speechSynthesis" not in h1:
            errs.append("html lacks read-aloud")
        if 'id="skin-%s"' % skins.DEFAULT not in h1:
            errs.append("the default skin was not applied to the slideshow")
        export(td / "course.md", td / "out-base", skin=skins.HTML_BASE)
        if 'id="skin-' in (td / "out-base" / "notion-01.html").read_text(encoding="utf-8"):
            errs.append("the base skin (clean) must leave the slideshow unchanged")
        export(td / "course.md", td / "out-lisible", skin="lisible")
        hl = (td / "out-lisible" / "notion-01.html").read_text(encoding="utf-8")
        if 'id="skin-lisible"' not in hl or "Atkinson Hyperlegible" not in hl:
            errs.append("skin lisible not applied to the slideshow")
        if export(td / "course.md", td / "out-nope", skin="nope") != 1:
            errs.append("an unknown skin was accepted")
        for f in outd.iterdir():
            if secret in f.read_text(encoding="utf-8"):
                errs.append(f"learner text leaked in {f.name}")
    if errs:
        for e in errs:
            print("autotest FAIL:", e, file=sys.stderr)
        return 2
    print("autotest OK")
    return 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Export per-notion video storyboards.")
    ap.add_argument("course", nargs="?")
    ap.add_argument("out_dir", nargs="?")
    ap.add_argument("--notion", type=int, help="export only notion N (1-based)")
    ap.add_argument("--autotest", action="store_true")
    ap.add_argument("--skin", metavar="NAME", help="skin of ../skins/ (wins over `skin:` in the course; default basic)")
    ap.add_argument("--offline-assets", metavar="FOLDER",
                    help="local copies of KaTeX, inlined in each slideshow (default: CDN with integrity hash)")
    a = ap.parse_args()
    if a.offline_assets:
        cdn_assets.set_offline(a.offline_assets)
    try:
        if cdn_assets.offline_dir() and not a.autotest:
            for note in cdn_assets.check_offline():
                print("note:", note)
    except cdn_assets.AssetError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if a.autotest:
        return autotest()
    if not a.course or not a.out_dir:
        ap.print_usage(sys.stderr)
        return 2
    if not Path(a.course).is_file():
        print(f"error: course not found: {a.course}", file=sys.stderr)
        return 2
    try:
        if a.skin:
            skins.resolve(a.skin)
        return export(a.course, a.out_dir, a.notion, a.skin)
    except skins.SkinError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    except cdn_assets.AssetError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
