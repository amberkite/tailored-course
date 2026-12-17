#!/usr/bin/env python3
"""Export a tailored course to listening-friendly Markdown sources for NotebookLM.

Usage:
    export_notebooklm.py <course.md> <out_dir> [--sections 2,3] [--redact "Name,word"] [--autotest]

Writes one Markdown source per selected section ("NN - <title>.md", NN = the
zero-based section index of the course) plus a README.md in the course language.

Default selection: the sections worth listening to (concepts, answer key,
thesaurus), found by title keywords, falling back to indices 2, 5, 7.
Quizzes, writing areas, the fill-in cheat sheet and Anki sections are skipped.

Privacy: the `for:` and `footer:` header fields never leave the course file,
every `companion` / `parent` callout is dropped, and --redact removes any other
word (replaced by "the learner" / "l'apprenant"). The script finally lists the
capitalised words that remain so a human can check for stray names.

Standalone: standard library only, no paths assumed.
Exit codes: 0 success, 1 runtime error (bad input, nothing exported), 2 usage error.
Note: this skill script is deliberately self-contained and imports nothing outside the standard library.
"""
import argparse
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import export_files  # noqa: E402  (the course read, the export's files written)

HEADER_KEYS = {"title", "subtitle", "kicker", "for", "footer", "hero", "lang", "cheat"}
DROPPED_CALLOUTS = {"companion", "parent"}  # "parent" is a legacy alias of "companion"

# Title keywords of the sections worth listening to, and of the ones to skip.
KEEP_WORDS = ("notion", "concept", "correctif", "answer", "solution", "thésaurus",
              "thesaurus", "glossaire", "glossary")
SKIP_WORDS = ("anki", "cheat", "quiz", "autoévaluation", "self-assessment",
              "entraînement", "practice", "exercise", "comment fonctionne", "how this course")
DEFAULT_INDICES = (2, 5, 7)  # the notions, the answer key and the thesaurus (references/course-structure.md §4)

LABELS = {
    "fr": {
        "figure": "Figure", "learner": "l'apprenant", "function": "Fonction de cette section",
        "callout": {"tip": "Conseil", "question": "Question", "info": "Information",
                    "warning": "Attention", "danger": "Piège à éviter", "abstract": "À retenir",
                    "example": "Exemple", "quote": "Citation", "feynman": "Test de Feynman"},
    },
    "en": {
        "figure": "Figure", "learner": "the learner", "function": "Purpose of this section",
        "callout": {"tip": "Tip", "question": "Question", "info": "Info",
                    "warning": "Warning", "danger": "Pitfall to avoid", "abstract": "Key points",
                    "example": "Example", "quote": "Quote", "feynman": "Feynman test"},
    },
}

README = {
    "fr": """# Sources audio pour NotebookLM

Ces fichiers sont des extraits d'un cours, nettoyés pour l'écoute. Un fichier par section : `NN - <titre>.md`.

## Créer le notebook

1. Ouvrez NotebookLM (notebooklm.google.com) et créez un nouveau notebook.
2. Cliquez sur « Ajouter une source », choisissez « Importer un fichier » et déposez tous les fichiers `.md` de ce dossier.
3. Pour chaque source : sélectionnez-la seule (décochez les autres), ouvrez le panneau « Studio », puis demandez un « Audio Overview » (résumé audio). Vous obtenez ainsi un épisode par section.
4. Vous pouvez demander un ton ou un angle (par exemple « explique pour un débutant ») avant de lancer la génération.

## À savoir avant d'envoyer

- **Le contenu part chez Google** dès que vous le déposez. Relisez les fichiers : ils ne contiennent rien du profil de l'apprenant, mais vérifiez quand même qu'aucun nom ni détail personnel ne reste.
- **La conversation est générée par IA et peut se tromper**, simplifier ou inventer un détail. C'est une aide d'écoute, pas une source de vérité.
- **Le PDF du cours fait foi** : en cas de doute, ou de différence avec l'audio, c'est le PDF qui a raison.
""",
    "en": """# Audio sources for NotebookLM

These files are excerpts of a course, cleaned up for listening. One file per section: `NN - <title>.md`.

## Create the notebook

1. Open NotebookLM (notebooklm.google.com) and create a new notebook.
2. Click "Add source", choose "Upload a file", and drop every `.md` file from this folder.
3. For each source: select it alone (untick the others), open the "Studio" panel, then request an "Audio Overview". This gives you one episode per section.
4. You can ask for a tone or an angle (for example "explain for a beginner") before generating.

## Before you upload

- **The content leaves your machine and goes to Google** as soon as you upload it. Read the files first: they contain nothing from the learner's profile, but check anyway that no name or personal detail remains.
- **The conversation is AI-generated and can be wrong**, oversimplify, or invent a detail. Treat it as a listening aid, not a source of truth.
- **The course PDF is the reference**: when in doubt, or when the audio differs, the PDF is right.
""",
}


def parse_course(text):
    """Return (header dict, [(title, function, body_lines)]) from course markdown."""
    lines = text.replace("\r\n", "\n").split("\n")
    header, i = {}, 0
    while i < len(lines) and lines[i].strip() != "---":
        m = re.match(r"^([A-Za-z_]+)\s*:\s*(.*)$", lines[i])
        if m and m.group(1).lower() in HEADER_KEYS:
            header[m.group(1).lower()] = m.group(2).strip()
        i += 1
    if i >= len(lines):
        raise ValueError("no header separator '---' found")
    sections, cur, fence = [], None, False
    for line in lines[i + 1:]:
        if line.lstrip().startswith("```"):
            fence = not fence
        if not fence and re.match(r"^# \S", line):
            cur = [line[2:].strip(), []]
            sections.append(cur)
        elif cur is not None:
            cur[1].append(line)
    out = []
    for title, body in sections:
        k = 0
        while k < len(body) and not body[k].strip():
            k += 1
        func = ""
        if k < len(body) and re.match(r"^\*[^*].*\*$", body[k].strip()):
            func = body[k].strip().strip("*").strip()
            body = body[k + 1:]
        out.append((title, func, body))
    return header, out


def apply_redact(text, words, learner):
    for w in words:
        text = re.sub(r"(?<!\w)" + re.escape(w) + r"(?!\w)", learner, text, flags=re.IGNORECASE)
    return text


def render_callouts(lines, lang):
    """Turn blockquote callouts into titled paragraphs; drop companion/parent ones."""
    labels = LABELS[lang]["callout"]
    out, i = [], 0
    while i < len(lines):
        if not lines[i].startswith(">"):
            out.append(lines[i])
            i += 1
            continue
        block = []
        while i < len(lines) and lines[i].startswith(">"):
            block.append(re.sub(r"^>\s?", "", lines[i]))
            i += 1
        m = re.match(r"^\[!(\w+)\]\s*(.*)$", block[0].strip())
        if m:
            ctype, title = m.group(1).lower(), m.group(2).strip()
            if ctype in DROPPED_CALLOUTS:
                continue
            title = title or labels.get(ctype, ctype.capitalize())
            body = block[1:]
            out += ["", f"**{title}**", ""] + body + [""]
        else:  # plain blockquote: keep as a paragraph
            out += [""] + block + [""]
    return out


def clean_body(lines, lang, learner):
    text = "\n".join(render_callouts(lines, lang))
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    fig = LABELS[lang]["figure"]
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", lambda m: f"[{fig} : {m.group(1)}]" if m.group(1) else "", text)
    text = re.sub(r"\[([^\]]+)\]\((?:#[^)]*|https?://[^)]*)\)", r"\1", text)  # links keep their text
    text = re.sub(r"</?[A-Za-z][^>]*>", "", text)  # stray HTML tags
    text = re.sub(r"\\boxed\{\\phantom\{0\}\}", "?", text)  # blank to fill -> "?"
    text = re.sub(r"\\boxed\{([^}]*)\}", r"\1", text)
    text = re.sub(r"_{3,}", "", text)  # fill-in blanks
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def pick_sections(sections, wanted, cheat_idx):
    if wanted is not None:
        return [i for i in wanted if 0 <= i < len(sections)]
    picked = []
    for i, (title, _f, _b) in enumerate(sections):
        t = title.lower()
        if i == cheat_idx or any(s in t for s in SKIP_WORDS):
            continue
        if any(k in t for k in KEEP_WORDS):
            picked.append(i)
    return picked or [i for i in DEFAULT_INDICES if i < len(sections) and i != cheat_idx]


def safe_name(title):
    return re.sub(r'[\\/:*?"<>|]+', " ", title).strip()[:80]


def leftover_names(texts):
    """Capitalised words not at a sentence start: a rough hint for a human check."""
    found = {}
    cap = r"[A-ZÀ-ÖØ-Þ][a-zà-öø-ÿ'-]{2,}"
    for text in texts:
        for m in re.finditer(r"(?<![.!?:|#*\n>\-]\s)(?<!^)(?<=\w\s)(" + cap + r")", text):
            found[m.group(1)] = found.get(m.group(1), 0) + 1
    return sorted(found.items(), key=lambda kv: (-kv[1], kv[0]))


def export(course, out_dir, wanted=None, redact=()):
    header, sections = parse_course(export_files.course_text(course))
    lang = header.get("lang", "en").lower()
    lang = lang if lang in LABELS else "en"
    learner = LABELS[lang]["learner"]
    cheat = int(header["cheat"]) if header.get("cheat", "").isdigit() else None
    chosen = pick_sections(sections, wanted, cheat)
    if not chosen:
        raise ValueError("no section selected")
    texts, written = [], []
    for i in chosen:
        title, func, body = sections[i]
        md = f"# {title}\n\n"
        if func:
            md += f"*{LABELS[lang]['function']} : {func}*\n\n"
        md += clean_body(body, lang, learner) + "\n"
        md = apply_redact(md, redact, learner)
        written += export_files.write_texts(out_dir, {f"{i:02d} - {safe_name(title)}.md": md})
        texts.append(md)
    export_files.write_texts(out_dir, {"README.md": README[lang]})
    return written, leftover_names(texts)


def autotest():
    course = """kicker: Test
title: Mini course
subtitle: Test
for: Pour Zoé, 12 ans, elle aime les chevaux.
footer: Mini course · pour Zoé
lang: fr
cheat: 4
---
# Intro
*S'orienter*

Texte d'intro.

# Quiz
*Se situer*

Q1. Combien ? <!-- zone: 1 -->

# Les notions
*Comprendre : une notion*

## Notion 1
> [!info] Analogie
> Un exemple avec les chevaux de Zoé.

> [!companion] Pour l'accompagnant
> Zoé est suivie par son parent Marc.

![Deux barres](figures/a.svg)

$$\\frac{1}{4}$$

Résultat : ____ <!-- pagebreak -->

# Le correctif
*Se corriger*

Q1 : 3.

# La cheat sheet
*Tout revoir*

Complète : ____

# Le thésaurus
*Retrouver un mot*

Mot : sens.
"""
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "course.md"
        src.write_text(course, encoding="utf-8")
        out = Path(tmp) / "out"
        written, _ = export(src, out, redact=("cheval", "Zoé"))
        names = sorted(p.name for p in out.iterdir())
        problems = []
        want = ["02 - Les notions.md", "03 - Le correctif.md", "05 - Le thésaurus.md", "README.md"]
        for w in want:
            if w not in names:
                problems.append(f"missing output {w}")
        if len(names) != len(want):
            problems.append(f"unexpected outputs: {names}")
        blob = "\n".join(p.read_text(encoding="utf-8") for p in out.iterdir())
        for bad in ("Zoé", "Marc", "Pour l'accompagnant", "<!--", "____", "12 ans", "[!"):
            if bad in blob:
                problems.append(f"forbidden text present: {bad!r}")
        if "[Figure : Deux barres]" not in blob:
            problems.append("figure caption missing")
        if "**Analogie**" not in blob:
            problems.append("callout not rendered")
    if problems:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(problems))
        return 1
    print("autotest ok")
    return 0


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Export a tailored course to NotebookLM sources.")
    ap.add_argument("course", nargs="?", help="course.md")
    ap.add_argument("out_dir", nargs="?", help="output folder")
    ap.add_argument("--sections", help="zero-based section indices, e.g. 2,3 (default: concepts, answer key, thesaurus)")
    ap.add_argument("--redact", default="", help='comma-separated extra words to remove, e.g. "Léa,cheval"')
    ap.add_argument("--autotest", action="store_true", help="run the built-in self test")
    try:
        args = ap.parse_args(argv)
    except SystemExit as e:
        return 0 if e.code in (0, None) else 2
    if args.autotest:
        return autotest()
    if not args.course or not args.out_dir:
        ap.print_usage()
        return 2
    try:
        wanted = [int(x) for x in args.sections.split(",") if x.strip()] if args.sections else None
    except ValueError:
        print("--sections expects integers separated by commas")
        return 2
    redact = [w.strip() for w in args.redact.split(",") if w.strip()]
    try:
        written, names = export(args.course, args.out_dir, wanted, redact)
    except (OSError, ValueError) as e:
        print(f"error: {e}")
        return 1
    for p in written:
        print(f"wrote {p}")
    print(f"wrote {Path(args.out_dir) / 'README.md'}")
    if names:
        print("Capitalised words remaining (check for names): " + ", ".join(f"{w} ({n})" for w, n in names))
    else:
        print("No capitalised words remaining beyond sentence starts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
