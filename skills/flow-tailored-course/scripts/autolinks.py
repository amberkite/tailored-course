#!/usr/bin/env python3
"""Automatic navigation inside a course: statement and answer linked both ways, mentions of an
item linked to it, key terms linked to where they are explained.

Self-contained module: standard library only. Imported by render_pdf.py, render_typst.py and
build_layout_explorer.py, which call `apply` right after `render_pdf.read_course`, so both PDF
engines get the same Markdown with the same links. It imports nothing from any other skill or project.

Usage:
    python3 autolinks.py <source.md>        print the sections as the renderers will get them
    python3 autolinks.py --autotest

What it rewrites (on by default; the header key `autolinks: no` turns it off, and the sections
then reach the engines untouched):
    Items        a `##`/`###` heading or a bold label at the start of a line (`**Exercise 3.**`,
                 `**Q2.**`) whose text starts with an item word and a number (`Exercise 3`, `Q2`,
                 `Notion 2`, `2.1`). The words come from `render.autolinks.items` in
                 templates/<lang>.json, one list per kind of item (`Q` and `Question` are one kind).
    Answers      the answer key is the section whose title matches render_pdf.BREAK_KEPT. An item
                 found outside it (the statement, first occurrence) and inside it (the answer) gets
                 `[→ answer](#...)` after its label or heading, and the answer `[← statement](#...)`
                 (labels `to_answer`, `to_statement`). A `**Quiz.**` answer links back to the quiz
                 heading (a heading holding a word of `render.autolinks.quiz`).
    Mentions     "exercise 3", "Q2", "notions 1 and 3" in running text link to the statement of the
                 item (its answer when there is no statement). Never inside a heading, a link or an
                 image, inline code or a code block, maths, an HTML comment or tag, a box title, or
                 the block of that item itself. A mention of no item stays plain text.
    Key terms    `<!-- links: term = target ; term = target -->` (French alias `liens`) is removed and
                 links the first occurrence of each term in each section (whole word, any case, an
                 optional plural s) to its target: a heading text, a section title or an item name;
                 never inside the target's own block. A malformed pair or an unknown target is an
                 error that names the pair.
    Anchors      a bold-label item that a link points to gets `<!-- anchor: name -->` in front of
                 its label; render_pdf.py turns the marker into an `id`, render_typst.py into a
                 Typst label. An author may write the marker by hand; its name is then kept.

The rewrite is idempotent: run twice, it changes nothing more.

Exit codes: 0 success, 1 failed autotest or an error in the links (malformed pair, unknown target),
2 usage error (unreadable source, bad `autolinks:` value).
"""
import json
import pathlib
import re
import sys
import unicodedata

HERE = pathlib.Path(__file__).resolve().parent
TEMPLATES = HERE.parent / "templates"

# The same rule as render_pdf.BREAK_KEPT (the sections that keep their page break): render_pdf
# passes its own pattern to `apply`; this copy only serves the command line of this script.
ANSWER_KEY = re.compile(r"corrig|correctif|answer key|answers|solutions", re.I)
OFF = {"no", "non", "off", "false", "0"}
ON = {"", "yes", "oui", "on", "true", "1"}

NUM = r"\d+(?:\.\d+)*"
HEADING = re.compile(r"^(#{1,6})[ \t]+(.*?)[ \t]*#*[ \t]*$")
FENCE = re.compile(r"^\s*(?:>\s?)*(```|~~~)")
CALLOUT_TITLE = re.compile(r"^\s*(?:>\s?)*\[!\w+\]")
ANCHOR = re.compile(r"<!--\s*anchor:\s*([A-Za-z0-9][\w-]*)\s*-->")
LINKS_MARKER = re.compile(r"<!--\s*(?:links|liens)\s*:(.*?)-->", re.S)
# A bold label at the start of a line: box prefix, hand anchor, the label, a link right after it.
LABEL = re.compile(r"^(?P<pre>(?:>[ ]?)*)(?P<anchor><!--\s*anchor:\s*(?P<name>[A-Za-z0-9][\w-]*)\s*-->)?"
                   r"(?P<label>\*\*(?P<inner>[^*\n]+)\*\*)(?P<nav>[ ]\[[^\]\n]*\]\(#[^)\s]*\))?")
# What a mention or a term never touches: inline code, maths, links and images, comments, tags.
PROTECTED = re.compile(r"(`+).+?\1|\$\$.+?\$\$|\$[^$\n]+?\$|!?\[[^\]\n]*\]\([^)\n]*\)|<!--.*?-->|<[^>\n]+>")


class AutolinkError(Exception):
    """A malformed `links` pair or an unknown target (the renderers stop with exit 1)."""


class AutolinkUsageError(AutolinkError):
    """A bad value of the header key `autolinks:` (the renderers stop with exit 2)."""


def slug(text):
    """The anchor of a heading, as render_pdf.py's page computes it (accents dropped)."""
    t = unicodedata.normalize("NFD", text.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"^-|-$", "", re.sub(r"[^a-z0-9]+", "-", t))


def plain(md_text):
    """Heading text as the browser shows it: no emphasis marks, no link targets."""
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", md_text)
    return re.sub(r"[*_`]", "", t)


def enabled(meta):
    """True unless the header says `autolinks: no`. AutolinkUsageError on another value."""
    v = meta.get("autolinks", "").strip().lower()
    if v in OFF:
        return False
    if v in ON:
        return True
    raise AutolinkUsageError(f"autolinks: '{meta['autolinks']}' is not a value; admitted values: yes, no")


def load_config(lang):
    """`render.autolinks` of templates/<lang>.json (English when the language is unknown)."""
    path = TEMPLATES / f"{lang}.json"
    if not path.is_file():
        path = TEMPLATES / "en.json"
    return json.loads(path.read_text(encoding="utf-8"))["render"]["autolinks"]


class Vocab:
    """The item words of one language, as regular expressions."""

    def __init__(self, cfg):
        self.to_answer, self.to_statement = cfg["to_answer"], cfg["to_statement"]
        self.kind = {}
        for kind, words in cfg["items"].items():
            for w in words:
                self.kind[w.lower()] = kind
        alts = "|".join(re.escape(w) for w in sorted(self.kind, key=len, reverse=True))
        self.item = re.compile(rf"(?<![\w])(?P<w>{alts})(?P<s>s?)(?P<sp>[  ]*)(?P<n>{NUM})(?![\w])", re.I)
        self.quiz = re.compile(r"(?<![\w])(?:" + "|".join(re.escape(w) for w in cfg["quiz"]) + r")(?![\w])", re.I)
        joins = "|".join(re.escape(w) for w in cfg["and"])
        self.chain = re.compile(rf"(?:\s*,\s*(?:(?:{joins})\s+)?|\s+(?:{joins})\s+)(?P<n>{NUM})(?![\w])", re.I)

    def key(self, m, plural=False):
        """(kind, number) of an item match, or None when the spacing or the plural does not fit."""
        w = m.group("w")
        single = len(w) == 1
        if single and (m.group("s") or m.group("sp")):
            return None
        if not single and not m.group("sp"):
            return None
        if m.group("s") and not plural:
            return None
        return self.kind[w.lower()], m.group("n")

    def head(self, text):
        """(kind, number) when text starts with an item, else None."""
        m = self.item.match(text.strip())
        return self.key(m) if m else None

    def is_quiz(self, text):
        return bool(self.quiz.search(text)) and self.head(text) is None


def anchor_name(key, answer=False):
    kind, num = key
    return ("tc-answer-" if answer else "tc-") + f"{kind}-{num.replace('.', '-')}"


def line_states(lines):
    """For each line, True when it is inside a code block, display maths or a multi-line comment."""
    out, fence, maths, comment = [], None, False, False
    for line in lines:
        if fence:
            out.append(True)
            if FENCE.match(line) and FENCE.match(line).group(1) == fence:
                fence = None
            continue
        m = FENCE.match(line)
        if m:
            fence = m.group(1)
            out.append(True)
            continue
        if maths or comment:
            out.append(True)
            if maths and line.count("$$") % 2:
                maths = False
            if comment and "-->" in line:
                comment = False
            continue
        if line.count("$$") % 2:
            maths = True
            out.append(True)
            continue
        stripped = re.sub(r"<!--.*?-->", "", line)
        if "<!--" in stripped:
            comment = True
            out.append(True)
            continue
        out.append(False)
    return out


def rewrite_free(text, start, fn):
    """Apply fn to the parts of text[start:] outside the protected spans; text[:start] is kept."""
    out, pos = [text[:start]], start
    for m in PROTECTED.finditer(text, start):
        out.append(fn(text[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(fn(text[pos:]))
    return "".join(out)


class Course:
    """The items, headings and blocks of a course, found before any rewrite."""

    def __init__(self, sections, vocab, answer_key):
        self.v = vocab
        self.lines = [content.split("\n") for _, _, content in sections]
        self.titles = [t for t, _, _ in sections]
        self.answer = [bool(answer_key.search(t)) for t in self.titles]
        self.protected = [line_states(ls) for ls in self.lines]
        self.occ = []  # dict(sec, line, form, key, level, anchor)
        self.headings = []  # (sec, line, level, plain text, slug)
        for s, lines in enumerate(self.lines):
            for i, line in enumerate(lines):
                if self.protected[s][i]:
                    continue
                h = HEADING.match(line)
                if h:
                    level, text = len(h.group(1)), plain(h.group(2)).strip()
                    if level >= 2:
                        self.headings.append((s, i, level, text, slug(text)))
                    if level in (2, 3):
                        key = vocab.head(text) or (("quiz",) if vocab.is_quiz(text) else None)
                        if key:
                            self.occ.append(dict(sec=s, line=i, form="heading", key=key, level=level))
                    continue
                m = LABEL.match(line)
                if m:
                    inner = m.group("inner")
                    key = vocab.head(inner) or (("quiz",) if vocab.is_quiz(inner) and len(inner) < 40 else None)
                    if key:
                        self.occ.append(dict(sec=s, line=i, form="label", key=key, level=9,
                                             hand=m.group("name")))
        self.slug_count = {}
        for h in self.headings:
            self.slug_count[h[4]] = self.slug_count.get(h[4], 0) + 1
        for o in self.occ:
            o["end"] = self.block_end(o)
        # statement: first occurrence outside the answer key; answer: first inside it
        self.statement, self.answer_of = {}, {}
        for o in self.occ:
            target = self.answer_of if self.answer[o["sec"]] else self.statement
            target.setdefault(o["key"], o)
        self.used = set()  # id() of the label occurrences a link points to

    def block_end(self, o):
        """The line after the block of an occurrence: a label runs to the next item or heading, a
        heading to the next heading of its level or above."""
        lines, s = self.lines[o["sec"]], o["sec"]
        starts = {x["line"] for x in self.occ if x["sec"] == s}
        for j in range(o["line"] + 1, len(lines)):
            if self.protected[s][j]:
                continue
            h = HEADING.match(lines[j])
            if h and (o["form"] == "label" or len(h.group(1)) <= o["level"]):
                return j
            if o["form"] == "label" and j in starts:
                return j
        return len(lines)

    def heading_block(self, s, i, level):
        lines = self.lines[s]
        for j in range(i + 1, len(lines)):
            h = HEADING.match(lines[j])
            if h and not self.protected[s][j] and len(h.group(1)) <= level:
                return j
        return len(lines)

    def anchor_of(self, o, answer=False):
        """The anchor a link to this occurrence uses (and marks the label occurrence as used)."""
        if o["form"] == "label":
            self.used.add(id(o))
            return o.get("hand") or anchor_name(o["key"], answer)
        text = plain(HEADING.match(self.lines[o["sec"]][o["line"]]).group(2)).strip()
        s = slug(text)
        if answer and (self.slug_count.get(s, 0) > 1 or not s):
            o["marker"] = self.hand_before(o) or anchor_name(o["key"], True)
            return o["marker"]
        return s

    def hand_before(self, o):
        """A hand anchor alone on the line before a heading (blank lines skipped)."""
        lines = self.lines[o["sec"]]
        for j in range(o["line"] - 1, -1, -1):
            if lines[j].strip():
                m = ANCHOR.fullmatch(lines[j].strip())
                return m.group(1) if m else None
        return None

    def target(self, key):
        """The anchor of an item: its statement, else its answer; None when it does not exist."""
        if key in self.statement:
            return self.anchor_of(self.statement[key])
        if key in self.answer_of:
            return self.anchor_of(self.answer_of[key], True)
        return None

    def in_block(self, s, i, key):
        return any(o["sec"] == s and o["key"] == key and o["line"] <= i < o["end"] for o in self.occ)

    def skip_line(self, s, i):
        line = self.lines[s][i]
        return (self.protected[s][i] or HEADING.match(line) or CALLOUT_TITLE.match(line)
                or (line.lstrip().startswith("<") and not line.lstrip().startswith("<!--")))

    def free_start(self, s, i):
        """Where running text starts on a line: after a bold-label item and the link that follows it."""
        m = LABEL.match(self.lines[s][i])
        if m and any(o["sec"] == s and o["line"] == i for o in self.occ):
            return m.end()
        return 0


def parse_terms(sections):
    """[(term, target, the pair as written)] of every `links` marker of the course."""
    pairs = []
    for _, _, content in sections:
        for m in LINKS_MARKER.finditer(content):
            for raw in m.group(1).split(";"):
                if not raw.strip():
                    continue
                term, eq, target = (x.strip() for x in raw.partition("="))
                if not eq or not term or not target or "=" in target:
                    raise AutolinkError(f"links marker: malformed pair '{raw.strip()}' (write: term = target)")
                pairs.append((term, target, raw.strip()))
    return pairs


def resolve_target(course, target, pair):
    """(anchor, block (sec, start, end) or None) of a key-term target."""
    m = course.v.item.fullmatch(target.strip())
    key = course.v.key(m) if m else None
    if key:
        anchor = course.target(key)
        if anchor is None:
            raise AutolinkError(f"links marker: '{pair}': no item '{target}' in the course")
        o = course.statement.get(key) or course.answer_of[key]
        return anchor, (o["sec"], o["line"], o["end"])
    want = target.strip().lower()
    for s, i, level, text, sl in course.headings:
        if text.lower() == want:
            return sl, (s, i, course.heading_block(s, i, level))
    for n, title in enumerate(course.titles):
        if plain(title).strip().lower() == want:
            return f"s{n}", (n, 0, len(course.lines[n]))
    raise AutolinkError(f"links marker: '{pair}': unknown target '{target}' (a heading text, a section title or an item name)")


def apply(meta, sections, cfg=None, answer_key=ANSWER_KEY):
    """The sections with their automatic links; the same list when `autolinks: no`.

    meta, sections: as render_pdf.read_course returns them. cfg: `render.autolinks` of the course
    language (read from templates/ when None). answer_key: the pattern of the answer-key title
    (render_pdf.BREAK_KEPT). Raises AutolinkError (malformed pair, unknown target)."""
    if not enabled(meta):
        return sections
    if cfg is None:
        cfg = load_config(meta.get("lang", "en"))
    vocab = Vocab(cfg)
    course = Course(sections, vocab, answer_key)
    terms = parse_terms(sections)
    resolved = [(t, *resolve_target(course, target, pair)) for t, target, pair in terms]
    lines = course.lines

    # 1. mentions
    for s in range(len(lines)):
        for i in range(len(lines[s])):
            if course.skip_line(s, i):
                continue

            def mention(seg, s=s, i=i):
                out, pos = [], 0
                for m in vocab.item.finditer(seg):
                    if m.start() < pos:
                        continue
                    key = vocab.key(m, plural=True)
                    if key is None:
                        continue
                    out.append(seg[pos:m.start()])
                    out.append(link(m.group(0), key))
                    pos = m.end()
                    while True:  # "exercises 2 and 3", "Q1, 2 or 4"
                        c = vocab.chain.match(seg, pos)
                        if not c:
                            break
                        out.append(seg[pos:c.start("n")])
                        out.append(link(c.group("n"), (key[0], c.group("n"))))
                        pos = c.end()
                out.append(seg[pos:])
                return "".join(out)

            def link(text, key, s=s, i=i):
                if course.in_block(s, i, key):
                    return text
                anchor = course.target(key)
                return f"[{text}](#{anchor})" if anchor else text
            lines[s][i] = rewrite_free(lines[s][i], course.free_start(s, i), mention)

    # 2. key terms: the first occurrence in each section, longest term first
    for term, anchor, (ts, t0, t1) in sorted(resolved, key=lambda r: -len(r[0])):
        words = r"\s+".join(re.escape(w) for w in term.split())
        rx = re.compile(rf"(?<![\w])(?:{words})s?(?![\w])", re.I)
        for s in range(len(lines)):
            done = False
            for i in range(len(lines[s])):
                if done:
                    break
                if course.skip_line(s, i) or (s == ts and t0 <= i < t1):
                    continue

                def first(seg):
                    nonlocal done
                    if done:
                        return seg
                    m = rx.search(seg)
                    if not m:
                        return seg
                    done = True
                    return f"{seg[:m.start()]}[{m.group(0)}](#{anchor}){seg[m.end():]}"
                lines[s][i] = rewrite_free(lines[s][i], course.free_start(s, i), first)

    # 3. statement and answer, both ways; the quiz answers back to the quiz heading
    after, before, label_nav = {}, {}, {}
    for key, ans in course.answer_of.items():
        if key == ("quiz",):
            quiz = course.statement.get(key)
            if quiz and quiz["form"] == "heading":
                nav(course, ans, course.anchor_of(quiz), vocab.to_statement, after, label_nav)
            continue
        st = course.statement.get(key)
        if not st:
            continue
        a_anchor, s_anchor = course.anchor_of(ans, True), course.anchor_of(st)
        nav(course, st, a_anchor, vocab.to_answer, after, label_nav)
        nav(course, ans, s_anchor, vocab.to_statement, after, label_nav)
    for o in course.occ:
        if o.get("marker") and o.get("marker") != course.hand_before(o):
            before[(o["sec"], o["line"])] = o["marker"]

    # 4. anchors on the labels a link points to, then the lines
    for o in course.occ:
        if o["form"] == "label" and id(o) in course.used and not o.get("hand"):
            answer = course.answer[o["sec"]]
            m = LABEL.match(lines[o["sec"]][o["line"]])
            line = lines[o["sec"]][o["line"]]
            lines[o["sec"]][o["line"]] = (line[:m.end("pre")] + f"<!-- anchor: {anchor_name(o['key'], answer)} -->"
                                          + line[m.end("pre"):])
    for (s, i), text in label_nav.items():
        line = lines[s][i]
        m = LABEL.match(line)
        lines[s][i] = line[:m.end("label")] + text + line[m.end("label"):]
    out = []
    for s, (title, function, _) in enumerate(sections):
        new = []
        for i, line in enumerate(lines[s]):
            if (s, i) in before:
                new += [f"<!-- anchor: {before[(s, i)]} -->", ""]
            new.append(line)
            if (s, i) in after:
                new += [after[(s, i)], ""]
        text = "\n".join(new)
        text = LINKS_MARKER.sub("", text)
        out.append((title, function, text))
    return out


def nav(course, o, anchor, label, after, label_nav):
    """Plan the short link of an occurrence to its counterpart, unless it is already there."""
    s, i = o["sec"], o["line"]
    link = f"[{label}](#{anchor})"
    if o["form"] == "label":
        m = LABEL.match(course.lines[s][i])
        if not (m.group("nav") or "").startswith(f" [{label}]("):
            label_nav[(s, i)] = " " + link
        return
    nxt = course.lines[s][i + 1].strip() if i + 1 < len(course.lines[s]) else ""
    if nxt != link:
        after[(s, i)] = link


def links_of(sections):
    """[(text, target)] of the internal links of rewritten sections (for the tests)."""
    return [(m.group(1), m.group(2)) for _, _, c in sections
            for m in re.finditer(r"(?<!!)\[([^\]\n]*)\]\(#([^)\s]*)\)", c)]


# ---- self-test ------------------------------------------------------------------------------------

EN = """title: Autolinks
lang: en
---
# Entry quiz
*Locate yourself*

## The quiz
**Q1.** What is a slope? <!-- rating -->
<!-- zone: 2 -->

**Q2.** Compute $Q3 + 1$ and see `Q3` and Q3. <!-- rating -->

**Q3.** Same as Q1 and Q2, then Q9. Q3 stays plain here.

<!-- links: slope = Notion 1 - The slope ; rise = Exercise 1 -->

# Notions
*Understand*

## Notion 1 - The slope
The slope is rise over run. Notion 1 stays plain here, Q1 does not.

```
Q1 in a code block, exercise 1
```

$$
Q2 in display maths
$$

<!-- Q1 in a comment -->

> [!tip] Box title with Q1
> Body with a [link to Q2](#s0) and ![Q3 image](figures/x.svg).

# Practice
*Practise*

### Exercise 1 (guided) - The walker
Statement of exercise 1, then exercises 1 and 2, as in notion 1. A slope here. A rise there.

### Exercise 2
No answer for this one. See exercise 1. Another slope.

# Answer key
*Correct yourself*

**Quiz.** Q1: slopes compare rises.

**Q1.** Rise over run, see notion 1.

**Q2.** Four.

**Exercise 1.** Two thirds; the slope again.
"""

FR = """title: Liens
lang: fr
---
# Pratique
*S'entraîner*

### Exercice 1 - La recette
Énoncé de l'exercice 1. Voir les exercices 1 et 2 et la notion 3.

### Exercice 2
Suite.

<!-- liens: recette = Exercice 1 -->

# Le correctif
*Se corriger*

<!-- anchor: ma-reponse -->**Exercice 2.** Réponse, comme pour l'exercice 1 ; la recette.
"""


def parse(text):
    """(meta, sections) of a test course, as render_pdf.read_course reads a file."""
    head, _, body = text.partition("\n---\n")
    meta = dict(l.split(": ", 1) for l in head.splitlines())
    secs = []
    for block in re.split(r"(?m)^# ", body)[1:]:
        title, _, content = block.partition("\n")
        m = re.match(r"\s*\*([^*\n]+)\*\s*\n", content)
        secs.append((title.strip(), m.group(1) if m else "", content[m.end():] if m else content))
    return meta, secs


def dead_links(sections):
    """The internal links of rewritten sections whose target is no anchor, no heading, no section."""
    body = "\n".join(c for _, _, c in sections)
    anchors = set(ANCHOR.findall(body)) | {slug(plain(h)) for h in re.findall(r"(?m)^#{2,3} (.*)$", body)}
    return [t for _, t in links_of(sections) if t not in anchors and not re.fullmatch(r"s\d+", t)]


def autotest():
    bad = []
    en, fr = load_config("en"), load_config("fr")
    for lang, cfg in (("en", en), ("fr", fr)):
        for k in ("to_answer", "to_statement", "items", "quiz", "and"):
            if k not in cfg:
                bad.append(f"templates/{lang}.json: render.autolinks.{k} missing")
        if set(cfg.get("items", {})) != set(en.get("items", {})):
            bad.append(f"templates/{lang}.json: item kinds differ from English")
    meta, secs = parse(EN)
    out = apply(meta, secs, en)
    body = "\n".join(c for _, _, c in out)
    want = [
        ("statement -> answer (label)", "<!-- anchor: tc-question-1 -->**Q1.** [→ answer](#tc-answer-question-1) What"),
        ("answer -> statement (label)", "<!-- anchor: tc-answer-question-1 -->**Q1.** [← statement](#tc-question-1) Rise"),
        ("statement -> answer (heading)", "### Exercise 1 (guided) - The walker\n[→ answer](#tc-answer-exercise-1)\n"),
        ("answer -> heading statement", "**Exercise 1.** [← statement](#exercise-1-guided-the-walker)"),
        ("quiz answer -> quiz heading", "**Quiz.** [← statement](#the-quiz)"),
        ("mention list", "Same as [Q1](#tc-question-1) and [Q2](#tc-question-2), then Q9. Q3 stays plain here."),
        ("mention after protected spans", "and [Q3](#tc-question-3). <!-- rating -->"),
        ("anchor of a mentioned item", "<!-- anchor: tc-question-3 -->**Q3.**"),
        ("mention outside the item's block", "[Q1](#tc-question-1) does not"),
        ("mention of a notion", "as in [notion 1](#notion-1-the-slope)"),
        ("chained numbers", "exercises 1 and [2](#exercise-2)"),
        ("mention in the answer key", "see [notion 1](#notion-1-the-slope)"),
        ("key terms, plural", "[Q1](#tc-question-1): [slopes](#notion-1-the-slope) compare [rises](#exercise-1-guided-the-walker)."),
        ("key term in another section", "is [rise](#exercise-1-guided-the-walker) over run"),
        ("key term, first in its section", "A [slope](#notion-1-the-slope) here."),
    ]
    for what, text in want:
        if text not in body:
            bad.append(f"en: {what}: '{text}' not found")
    never = [
        ("maths", "$[Q3"), ("inline code", "`[Q3"), ("code block", "[Q1](#tc-question-1) in a code block"),
        ("display maths", "[Q2](#tc-question-2) in display"), ("comment", "<!-- [Q1]"),
        ("box title", "Box title with [Q1]"), ("existing link", "[link to [Q2]"), ("image", "![[Q3"),
        ("heading", "## [Notion"), ("own block (label)", "[Q3](#tc-question-3) stays plain"),
        ("own block (heading)", "[Notion 1](#notion-1-the-slope) stays"), ("own statement", "Statement of [exercise 1]"),
        ("links marker left", "<!-- links"), ("second term in a section", "Another [slope"),
        ("term in its target's block", "The [slope"), ("term in its item's block", "A [rise"),
        ("second term in the answer key", "the [slope"), ("mention of nothing", "[Q9]"),
    ]
    for what, text in never:
        if text in body:
            bad.append(f"en: link {what}: '{text}' found")
    if dead_links(out):
        bad.append(f"en: links without target: {dead_links(out)}")
    added = len(links_of(out)) - len(links_of(secs))
    if added != 21:  # 7 short links (both ways, the quiz), 9 mentions, 5 key terms
        bad.append(f"en: {added} internal links added, want 21")
    if apply(meta, out, en) != out:
        bad.append("en: not idempotent (a second run changed the sections)")
    if apply(dict(meta, autolinks="no"), secs, en) is not secs:
        bad.append("autolinks: no did not leave the sections untouched")
    try:
        apply(dict(meta, autolinks="maybe"), secs, en)
        bad.append("autolinks: maybe was accepted")
    except AutolinkUsageError:
        pass
    marker = "<!-- links: slope = Notion 1 - The slope ; rise = Exercise 1 -->"
    for wrong, what in (("<!-- links: slope -->", "malformed pair"),
                        ("<!-- links: slope = Nowhere -->", "unknown target"),
                        ("<!-- links: slope = Exercise 7 -->", "unknown item")):
        try:
            apply(meta, [(t, f, c.replace(marker, wrong)) for t, f, c in secs], en)
            bad.append(f"{what}: no error")
        except AutolinkUsageError:
            bad.append(f"{what}: taken as a usage error")
        except AutolinkError as e:
            if "slope" not in str(e):
                bad.append(f"{what}: the message does not name the pair: {e}")
    meta, secs = parse(FR)
    out = apply(meta, secs, fr)
    body = "\n".join(c for _, _, c in out)
    for what, text in (("statement -> answer, hand anchor", "### Exercice 2\n[→ correctif](#ma-reponse)"),
                       ("answer -> statement", "<!-- anchor: ma-reponse -->**Exercice 2.** [← énoncé](#exercice-2)"),
                       ("mention", "l'[exercice 1](#exercice-1-la-recette)"),
                       ("chain", "exercices 1 et [2](#exercice-2)"),
                       ("term", "la [recette](#exercice-1-la-recette)")):
        if text not in body:
            bad.append(f"fr: {what}: '{text}' not found")
    if "[notion 3]" in body or "Énoncé de l'[exercice 1]" in body or "<!-- liens" in body:
        bad.append("fr: a mention of no item or in its own block was linked, or the marker was left")
    if dead_links(out):
        bad.append(f"fr: links without target: {dead_links(out)}")
    if apply(meta, out, fr) != out:
        bad.append("fr: not idempotent")
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print("autotest: ok (statement and answer, mentions, key terms, autolinks: no, idempotence, en and fr)")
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
    sys.path.insert(0, str(HERE))
    import render_pdf
    try:
        meta, sections = render_pdf.read_course(args[0])
    except (OSError, UnicodeDecodeError) as e:
        print(f"error: cannot read {args[0]}: {e}")
        return 2
    try:
        sections = apply(meta, sections, answer_key=render_pdf.BREAK_KEPT)
    except AutolinkUsageError as e:
        print(f"error: {e}")
        return 2
    except AutolinkError as e:
        print(f"FAILED: {e}")
        return 1
    for title, function, content in sections:
        print(f"# {title}\n" + (f"*{function}*\n" if function else "") + content, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
