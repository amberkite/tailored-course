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
                 `Exercise 2.1`), followed by the end of the label, `.`, `:`, `)`, ` (` or ` - ` and a
                 title: `## Q3 2025 results` is no item. The words come from `render.autolinks.items`
                 in templates/<lang>.json (English when the language has no file), one entry per kind
                 (`Q` and `Question` are one kind), with `answered`: whether the kind has answers.
                 One-letter words (`Q`, `P`) count in capitals only.
    Answers      every section whose title matches render_pdf.BREAK_KEPT is an answer key. An item of
                 an answered kind found outside them (the statement, first occurrence) and inside one
                 (the answer) gets `[→ answer](#...)` at the end of its statement (before its rating
                 boxes, else at the end of its text, else in a paragraph closing the block), and the answer
                 `[← statement](#...)` (labels `to_answer`, `to_statement`). A `**Quiz.**` answer links
                 back to the quiz heading (a heading holding a word of `render.autolinks.quiz`). An item
                 written twice outside the answer key, an answer without statement, numbered items
                 without answer key: a `note:` line, never an error.
    Mentions     "exercise 3", "Q2", "notions 1 and 3" in running text link to the statement of the
                 item (its answer when there is no statement), unless the number is followed by
                 another number (`Q1 2026`) or a word of `not_before` ("3 times"). Never inside a
                 heading, a link (inline, reference, wrapped over two lines) or an image, a reference
                 definition, a URL, inline code or a code block, maths, an HTML comment or tag, a box
                 title, or the block of that item itself. A mention of no item stays plain text.
    Key terms    `<!-- links: term = target ; term = target -->` (French alias `liens`; ignored inside
                 code) is removed and links the first occurrence of each term in each section (whole
                 word, any case, an optional plural s) to its target: a heading text, a section title,
                 an item name, or an anchor written `#slug` or `#s<n>`; never inside the target's own
                 block. A pair splits at its first ` = `. A malformed pair or an unknown target is an
                 error that names the pair.
    Links back   the main path sends the reader to secondary sections (answer keys, Anki guide,
                 thesaurus, annexes: `render.autolinks.secondary`, or the header key `secondary: 5, 7`)
                 and must bring them back: a target in a secondary section gets one line
                 `↩ Linked from: [A](#a) · [B](#b)` (label `came_from`) with a link to each place of
                 another section that links to it (a secondary one included) and that its first
                 paragraph does not link to already (the item, else the heading, else the section the
                 link sits in). Never in a main section.
    Anchors      a bold-label item that a link points to gets `<!-- anchor: name -->` in front of
                 its label; render_pdf.py turns the marker into an `id`, render_typst.py into a
                 Typst label (never inside code; the first of a name wins, a `note:` names the
                 others). An author may write the marker by hand; its name is then kept.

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
# What a mention or a term never touches: inline code, maths, inline and reference links and images,
# comments, tags and autolinks, bare URLs. Shortcut links (`[text]` with a definition) are added per course.
PROTECTED = (r"(`+).+?\1|\$\$.+?\$\$|\$[^$\n]+?\$|!?\[[^\]\n]*\]\([^)\n]*\)|!?\[[^\]\n]*\]\[[^\]\n]*\]"
             r"|<!--.*?-->|<[^>\n]+>|\bhttps?://\S+|\bwww\.\S+")
# A link reference definition, `[ref]: url "title"`: the whole line is left alone.
REFDEF = re.compile(r"^ {0,3}(?:>\s?)*\[([^\]\n]+)\]:\s*\S")
# Link text that wraps over two lines.
WRAPPED = re.compile(r"!?\[[^\]\n]*\n[^\]\n]*\](?:\([^)\n]*\)|\[[^\]\n]*\])")
INLINE_CODE = re.compile(r"(`+).+?\1")
# What may follow the number of an item in a heading or a bold label: the end, `.`, `:`, `)`,
# ` (` or ` - ` and a title. `## Q3 2025 results` is not an item.
HEAD_END = re.compile(r"$|[.:)]|[ \t]\(|[ \t]+-[ \t]+\S")


def code_ranges(text):
    """[(start, end)] of the fenced code blocks and inline code spans of a text."""
    out, pos, fence, start = [], 0, None, 0
    for line in text.split("\n"):
        end = pos + len(line)
        m = FENCE.match(line)
        if fence:
            if m and m.group(1) == fence:
                out.append((start, end))
                fence = None
        elif m:
            fence, start = m.group(1), pos
        else:
            out += [(pos + x.start(), pos + x.end()) for x in INLINE_CODE.finditer(line)]
        pos = end + 1
    if fence:
        out.append((start, len(text)))
    return out


def outside_code(rx, text):
    """The matches of rx in text that do not start inside code."""
    ranges = code_ranges(text)
    return [m for m in rx.finditer(text) if not any(a <= m.start() < b for a, b in ranges)]


def sub_outside_code(rx, fn, text):
    """rx.sub(fn, text), code left verbatim: a marker inside a code block or inline code is text."""
    out, pos = [], 0
    for m in outside_code(rx, text):
        out += [text[pos:m.start()], fn(m)]
        pos = m.end()
    out.append(text[pos:])
    return "".join(out)


def anchor_notes(sections):
    """One note per anchor name written more than once (outside code): the first one is used."""
    count = {}
    for _, _, content in sections:
        for m in outside_code(ANCHOR, content):
            count[m.group(1)] = count.get(m.group(1), 0) + 1
    return [f"note: anchor '{n}' is written {c} times; links go to the first one" for n, c in count.items() if c > 1]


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
        self.came_from = cfg.get("came_from", "Linked from:")
        self.kind, self.answered = {}, set()
        for kind, spec in cfg["items"].items():
            for w in spec["words"]:
                self.kind[w.lower()] = kind
            if spec.get("answered"):
                self.answered.add(kind)
        self.not_before = re.compile(r"[ \u00a0]+(?:\d|(?:" + "|".join(re.escape(w) for w in cfg["not_before"])
                                     + r")(?![\w]))", re.I)
        alts = "|".join(re.escape(w) for w in sorted(self.kind, key=len, reverse=True))
        self.item = re.compile(rf"(?<![\w])(?P<w>{alts})(?P<s>s?)(?P<sp>[  ]*)(?P<n>{NUM})(?![\w])", re.I)
        self.quiz = re.compile(r"(?<![\w])(?:" + "|".join(re.escape(w) for w in cfg["quiz"]) + r")(?![\w])", re.I)
        joins = "|".join(re.escape(w) for w in cfg["and"])
        self.chain = re.compile(rf"(?:\s*,\s*(?:(?:{joins})\s+)?|\s+(?:{joins})\s+)(?P<n>{NUM})(?![\w])", re.I)

    def key(self, m, plural=False):
        """(kind, number) of an item match, or None when the spacing or the plural does not fit."""
        w = m.group("w")
        single = len(w) == 1
        if single and (m.group("s") or m.group("sp") or not w.isupper()):
            return None
        if not single and not m.group("sp"):
            return None
        if m.group("s") and not plural:
            return None
        return self.kind[w.lower()], m.group("n")

    def head(self, text):
        """(kind, number) when text starts with an item followed by HEAD_END, else None."""
        text = text.strip()
        m = self.item.match(text)
        if not m or not HEAD_END.match(text, m.end()):
            return None
        return self.key(m)

    def name(self, text):
        """The item as written at the start of text (`Exercise 3`)."""
        return self.item.match(text.strip()).group(0)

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


def rewrite_free(text, start, fn, protect, extra=()):
    """Apply fn to the parts of text[start:] outside the protected spans (matches of protect, and the
    (start, end) ranges of extra); text[:start] is kept."""
    out, pos = [text[:start]], start
    for a, b in sorted([m.span() for m in protect.finditer(text)] + list(extra)):
        if b <= pos:
            continue
        a = max(a, pos)
        out += [fn(text[pos:a]), text[a:b]]
        pos = b
    out.append(fn(text[pos:]))
    return "".join(out)


def wrapped_ranges(lines):
    """{line: [(start, end)]} covered by a link whose text wraps over two lines."""
    text, starts, pos = "\n".join(lines), [], 0
    for line in lines:
        starts.append(pos)
        pos += len(line) + 1
    out = {}
    for m in WRAPPED.finditer(text):
        for i, st in enumerate(starts):
            a, b = max(m.start(), st), min(m.end(), st + len(lines[i]))
            if a < b or (a == b and st <= m.start() <= st + len(lines[i])):
                out.setdefault(i, []).append((a - st, b - st))
    return out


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
                            self.occ.append(dict(sec=s, line=i, form="heading", key=key, level=level,
                                                 name=vocab.name(text) if key[0] != "quiz" else text))
                    continue
                m = LABEL.match(line)
                if m:
                    inner = m.group("inner")
                    key = vocab.head(inner) or (("quiz",) if vocab.is_quiz(inner) and len(inner) < 40 else None)
                    if key:
                        self.occ.append(dict(sec=s, line=i, form="label", key=key, level=9,
                                             hand=m.group("name"),
                                             name=vocab.name(inner) if key[0] != "quiz" else inner))
        self.slug_count = {}
        for h in self.headings:
            self.slug_count[h[4]] = self.slug_count.get(h[4], 0) + 1
        for o in self.occ:
            o["end"] = self.block_end(o)
        # statement: first occurrence outside every answer key; answer: first inside one, for the
        # kinds that have answers (render.autolinks.items.<kind>.answered) and the quiz
        self.statement, self.answer_of, twice = {}, {}, []
        for o in self.occ:
            k = o["key"]
            if not self.answer[o["sec"]]:
                if k in self.statement and k != ("quiz",) and self.statement[k]["name"] not in twice:
                    twice.append(self.statement[k]["name"])
                self.statement.setdefault(k, o)
            elif k[0] == "quiz" or k[0] in vocab.answered:
                self.answer_of.setdefault(k, o)
        for o in self.occ:  # an item without answers found only in the answer key is its own statement
            if o["key"][0] not in vocab.answered and o["key"][0] != "quiz":
                self.statement.setdefault(o["key"], o)
        self.notes = []
        if twice:
            self.notes.append("note: items written more than once outside the answer key (links go to the "
                              "first one): " + ", ".join(twice))
        alone = [o["name"] for k, o in self.answer_of.items() if k not in self.statement and k[0] != "quiz"]
        # Only in a course that pairs some statement with its answer: a file of answers alone (a mock
        # exam's answer key) or of statements alone (a mock exam) is a normal document, not a slip.
        paired = any(k in self.statement for k in self.answer_of if k[0] != "quiz")
        if alone and paired:
            self.notes.append("note: answers without a statement in this course: " + ", ".join(alone))
        self.used = set()  # id() of the label occurrences a link points to
        # shortcut reference links, `[text]` with a definition `[text]: url`, are protected as well
        defs = sorted({re.sub(r"\s+", " ", m.group(1).strip()) for ls in self.lines for line in ls
                       for m in [REFDEF.match(line)] if m}, key=len, reverse=True)
        extra = r"|!?\[(?:" + "|".join(re.escape(d).replace(r"\ ", r"\s+") for d in defs) + r")\]" if defs else ""
        self.protect = re.compile(PROTECTED + extra, re.I)
        self.hand = {m.group(1) for _, _, c in sections for m in outside_code(ANCHOR, c)}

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
        return (self.protected[s][i] or HEADING.match(line) or CALLOUT_TITLE.match(line) or REFDEF.match(line)
                or (line.lstrip().startswith("<") and not line.lstrip().startswith("<!--")))

    def free_start(self, s, i):
        """Where running text starts on a line: after a bold-label item and the link that follows it."""
        m = LABEL.match(self.lines[s][i])
        if m and any(o["sec"] == s and o["line"] == i for o in self.occ):
            return m.end()
        return 0


def parse_terms(sections):
    """[(term, target, the pair as written)] of every `links` marker of the course (not in code). A
    pair splits at its first ` = ` (else its first `=`): the target may hold `=`, never `;`."""
    pairs = []
    for _, _, content in sections:
        for m in outside_code(LINKS_MARKER, content):
            for raw in m.group(1).split(";"):
                if not raw.strip():
                    continue
                term, eq, target = (x.strip() for x in raw.partition(" = " if " = " in raw else "="))
                if not eq or not term or not target:
                    raise AutolinkError(f"links marker: malformed pair '{raw.strip()}' (write: term = target)")
                pairs.append((term, target, raw.strip()))
    return pairs


def resolve_target(course, target, pair):
    """(anchor, block (sec, start, end); (-1, 0, 0) when none) of a key-term target."""
    if target.startswith("#"):  # an anchor: a heading's slug, `s<n>`, or a hand anchor
        name = target[1:]
        for s, i, level, text, sl in course.headings:
            if sl == name:
                return sl, (s, i, course.heading_block(s, i, level))
        n = re.fullmatch(r"s(\d+)", name)
        if n and int(n.group(1)) < len(course.titles):
            return name, (int(n.group(1)), 0, len(course.lines[int(n.group(1))]))
        if name in course.hand:
            return name, (-1, 0, 0)
        raise AutolinkError(f"links marker: '{pair}': no heading, section or anchor '{target}'")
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


def apply(meta, sections, cfg=None, answer_key=ANSWER_KEY, notes=None):
    """The sections with their automatic links; the same list when `autolinks: no`.

    meta, sections: as render_pdf.read_course returns them. cfg: `render.autolinks` of the course
    language (read from templates/ when None). answer_key: the pattern of the answer-key title
    (render_pdf.BREAK_KEPT); every section whose title matches it is an answer key. notes: a list
    that receives the `note:` lines (an item written twice, an answer without statement, no answer
    key), which never stop the render. Raises AutolinkError (malformed pair, unknown target)."""
    if not enabled(meta):
        return sections
    if cfg is None:
        cfg = load_config(meta.get("lang", "en"))
    vocab = Vocab(cfg)
    course = Course(sections, vocab, answer_key)
    if notes is not None:
        notes += course.notes
    terms = parse_terms(sections)
    resolved = [(t, *resolve_target(course, target, pair)) for t, target, pair in terms]
    lines = course.lines

    # 1. mentions
    for s in range(len(lines)):
        wrapped = wrapped_ranges(lines[s])
        for i in range(len(lines[s])):
            if course.skip_line(s, i):
                continue

            def mention(seg, s=s, i=i):
                out, pos = [], 0
                for m in vocab.item.finditer(seg):
                    if m.start() < pos:
                        continue
                    key = vocab.key(m, plural=True)
                    if key is None or vocab.not_before.match(seg, m.end()):  # "Q1 2026", "3 times"
                        continue
                    out.append(seg[pos:m.start()])
                    out.append(link(m.group(0), key))
                    pos = m.end()
                    while True:  # "exercises 2 and 3", "Q1, 2 or 4"
                        c = vocab.chain.match(seg, pos)
                        if not c or vocab.not_before.match(seg, c.end()):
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
            lines[s][i] = rewrite_free(lines[s][i], course.free_start(s, i), mention, course.protect,
                                       wrapped.get(i, ()))

    # 2. key terms: the first occurrence in each section, longest term first
    for term, anchor, (ts, t0, t1) in sorted(resolved, key=lambda r: -len(r[0])):
        words = r"\s+".join(re.escape(w) for w in term.split())
        rx = re.compile(rf"(?<![\w])(?:{words})s?(?![\w])", re.I)
        for s in range(len(lines)):
            done, wrapped = False, wrapped_ranges(lines[s])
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
                lines[s][i] = rewrite_free(lines[s][i], course.free_start(s, i), first, course.protect,
                                           wrapped.get(i, ()))

    # 3. statement and answer, both ways; the quiz answers back to the quiz heading
    after, before, label_nav, tail = {}, {}, {}, {}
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
        nav_end(course, st, a_anchor, vocab.to_answer, tail)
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
    for (s, j), (mode, link) in tail.items():
        if mode == "rating":
            lines[s][j] = RATING.sub(lambda r: f" {link} {r.group(0).strip()}", lines[s][j], count=1)
        elif mode == "inline":
            lines[s][j] = lines[s][j].rstrip() + " " + link
    out = []
    for s, (title, function, _) in enumerate(sections):
        new = []
        for i, line in enumerate(lines[s]):
            if (s, i) in before:
                new += [f"<!-- anchor: {before[(s, i)]} -->", ""]
            new.append(line)
            if (s, i) in after:
                new += [after[(s, i)], ""]
            if tail.get((s, i), ("",))[0] == "para":
                new += ["", tail[(s, i)][1]]
        text = sub_outside_code(LINKS_MARKER, lambda m: "", "\n".join(new))
        out.append((title, function, text))
    return back_links(out, vocab, course.answer, secondary_sections(meta, sections, cfg, course.answer))


LINK = re.compile(r"(?<!!)\[([^\]\n]*)\]\(#([^)\s]*)\)")


def secondary_sections(meta, sections, cfg, answer):
    """Per section, True when it is secondary: a place the main path sends the reader to and back
    from (answer keys, the Anki guide, the thesaurus, the annexes). The header key `secondary:` lists
    their numbers (`secondary: 5, 6, 7, 9`; `secondary: none` for none); without it, an answer key,
    or a title holding a word of `render.autolinks.secondary` of the course language."""
    v = meta.get("secondary", "").strip().lower()
    if v:
        if v in OFF | {"none", "aucune", "aucun"}:
            return [False] * len(sections)
        nums = re.findall(r"\d+", v)
        if not nums or re.sub(r"[\d,;\s]", "", v):
            raise AutolinkUsageError(f"secondary: '{meta['secondary']}' is not a list of section numbers")
        return [str(s) in nums for s in range(len(sections))]
    words = [w.lower() for w in cfg.get("secondary", [])]
    return [answer[s] or any(w in t.lower() for w in words) for s, (t, _, _) in enumerate(sections)]


def back_links(sections, vocab, answer, secondary):
    """5. The way back from a secondary section. A link from A, in any other section, to B, in a
    secondary one (`secondary_sections`), where the first paragraph of B's block holds no link to A,
    adds `↩ Linked from: [A](#a) · ...` (label `came_from`) at B: on the line after B's heading (after
    its own statement/answer link), after the first paragraph of B's bold label, or at the top of B's section for a `#s<n>`
    target. A is the item the link sits in (when it has an anchor), else its heading, else its
    section; one link back per source, never grouped. The links of a `↩` line are never sources."""
    word = re.sub(r"^\W+", "", vocab.to_answer)
    lines = [c.split("\n") for _, _, c in sections]
    where, ctx_of = {}, []  # anchor -> (sec, line, kind, name); per link (target, item, head)
    for s, (title, _, _) in enumerate(sections):
        where.setdefault(f"s{s}", (s, -1, "section", title))
        code, pending, item, head = line_states(lines[s]), None, None, (f"s{s}", title)
        for i, line in enumerate(lines[s]):
            if code[i]:
                continue
            h = HEADING.match(line)
            alone = ANCHOR.fullmatch(line.strip())
            if alone:
                pending = alone.group(1)
                continue
            if h:
                name = plain(h.group(2)).strip()
                a = pending or slug(name)
                where.setdefault(a, (s, i, "heading", name))
                if pending:
                    where.setdefault(slug(name), (s, i, "heading", name))
                head, item, pending = (a, name), None, None
                continue
            m = LABEL.match(line)
            if m and line.strip():
                a = m.group("name")
                if a:
                    name = plain(m.group("inner")).strip().rstrip(".:")
                    if answer[s]:
                        name = f"{name} ({word})"
                    where.setdefault(a, (s, i, "label", name))
                    item = (a, name)
                elif vocab.head(m.group("inner")):
                    item = None
            if line.strip():
                pending = None
            if h is None and not line.lstrip().startswith("#"):
                for lk in LINK.finditer(line.split("↩")[0]):
                    ctx_of.append((lk.group(2), item, head, (f"s{s}", title), s, i))

    codes = [line_states(ls) for ls in lines]

    def block(a):
        """(sec, first line, end line) of the block an anchor opens."""
        s, i, kind, _ = where[a]
        j = i + 1
        while j < len(lines[s]):
            ln = lines[s][j]
            if codes[s][j]:
                j += 1
                continue
            if HEADING.match(ln) or ANCHOR.fullmatch(ln.strip()) or (kind == "label" and LABEL.match(ln) and LABEL.match(ln).group("name")):
                break
            j += 1
        return s, max(i, 0), j

    def head_end(s, t0, t1):
        """End of what the reader sees on landing: the heading or label line and the first
        paragraph after it. Only a link there counts as a way back already written; one at the
        foot of the block (often on the next page) does not."""
        j, seen = t0 + 1, False
        while j < t1:
            ln = lines[s][j].strip()
            if ln and not (ln.startswith("↩") or re.match(r"\[[→←][^\]]*\]\(#", ln)):
                seen = True
            elif not ln and seen:
                break
            j += 1
        return j

    sources = {}
    for target, item, head, sec, s, i in ctx_of:
        if target not in where:
            continue
        src = item or head
        ts, t0, t1 = block(target)
        if src[0] == target or (s == ts and t0 <= i < t1) or not secondary[ts] or (secondary[s] and s == ts):
            continue
        sources.setdefault(target, []).append((src, head, sec))
    adds = {}
    for target, pairs in sources.items():
        chosen = list(dict.fromkeys(p[0] for p in pairs))
        ts, t0, t1 = block(target)
        text = "\n".join(lines[ts][t0:head_end(ts, t0, t1)])
        chosen = [c for c in chosen if f"](#{c[0]})" not in text and c[0] != target]
        if chosen:
            adds[target] = f"↩ {vocab.came_from} " + " · ".join(f"[{name}](#{a})" for a, name in chosen)
    for target, text in sorted(adds.items(), key=lambda kv: where[kv[0]][:2], reverse=True):
        s, i, kind, _ = where[target]
        if kind == "label":  # its own paragraph, after the item's first paragraph
            j = i + 1
            while j < len(lines[s]) and lines[s][j].strip() and not HEADING.match(lines[s][j]):
                j += 1
            lines[s][j:j] = ["", text]
            continue
        j = i + 1
        while j < len(lines[s]) and re.match(r"\[[→←][^\]]*\]\(#", lines[s][j].strip()):
            j += 1  # after the heading's own link to its answer or statement
        tail = [] if j < len(lines[s]) and not lines[s][j].strip() else [""]
        lines[s][j:j] = (["", text] + tail) if i >= 0 else [text] + tail
    return [(t, f, "\n".join(lines[s])) for s, (t, f, _) in enumerate(sections)]


RATING = re.compile(r"[ ]?<!--\s*rating\s*-->")
OWN_PARAGRAPH = re.compile(r"^\s*(?:[|!>*+-]|\d+[.)]\s|\$\$|<|```|~~~)")


def nav_end(course, o, anchor, label, tail):
    """Plan the link of a statement to its answer at the END of the statement, unless it is there:
    before the `<!-- rating -->` boxes of a bold-label item, else at the end of its last line of
    running text, else (a heading, or a block that ends with a list, a table, an image, a formula)
    in its own paragraph after the last line of the block."""
    s, i = o["sec"], o["line"]
    lines, link = course.lines[s], f"[{label}](#{anchor})"
    if any(f"]({'#' + anchor})" in lines[j] and f"[{label}]" in lines[j] for j in range(i, o["end"])):
        return
    last = None
    for j in range(i, o["end"]):
        text = re.sub(r"<!--.*?-->", "", lines[j]).strip()
        if o["form"] == "label" and RATING.search(lines[j]):
            tail[(s, j)] = ("rating", link)
            return
        if text and (j > i or o["form"] == "label"):
            last = j
    if last is None:
        last = i
    if o["form"] == "label" and not course.protected[s][last] and not OWN_PARAGRAPH.match(lines[last]) \
            and (last == i or not lines[last].lstrip().startswith("**")):
        tail[(s, last)] = ("inline", link)
    else:
        tail[(s, last)] = ("para", link)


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
Catch-up page: [Catch-up 2](#catch-up-2).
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
No answer for this one. See exercise 1. Another slope. Check it in the [answer key](#s3), catch up with [Catch-up 1](#catch-up-1).

# Answer key
*Correct yourself*

**Quiz.** Q1: slopes compare rises.

**Q1.** Rise over run, see notion 1.

**Q2.** Four.

**Exercise 1.** Two thirds; the slope again. Catch up with [Catch-up 1](#catch-up-1).

# Annex A
*Catch up*

## Catch-up 1
The rise, again. Back to [Exercise 2](#exercise-2).

## Catch-up 2
Read [Catch-up 1](#catch-up-1).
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


EDGE = """title: Edge cases
lang: en
---
# Questions
*Locate yourself*

**Q1.** A real question.

## Q3 2025 results
The heading is not an item.

**Exercise 3 times a day** keeps you fit, not an item.

### Exercise 1 - Real
Statement of the real one.

### Exercise 2 (two)
Q1 2026 was good; repeat exercise 1 3 times, or exercise 1 x 2. A q1 in lower case. See exercise 1.
See [exercise 1][ref], [exercise 1][], [exercise 1] and https://example.org/exercise-1 or <https://example.org/q1>.
A link whose text [wraps over
exercise 1 lines](#s0) stays intact.

[exercise 1]: https://example.org/e1 "Exercise 1"
[ref]: https://example.org/exercise-1

`<!-- links: code = Exercise 9 -->` and `<!-- anchor: inline -->` stay text.

```
<!-- liens: block = Nowhere -->
<!-- anchor: fenced -->
```

### Exercise 1 - Again
A second statement of exercise 1.

## Notion 2 - The idea
Text.

<!-- links: ratio = Ratio a = b ; idea = #notion-2-the-idea ; whole = #s1 -->

## Ratio a = b
A ratio. The idea. The whole.

# Answer key
*Correct yourself*

**Notion 2, faded.** Not an answer.

**Exercise 7.** No statement.

# Solutions
*More answers*

**Exercise 2.** Answer in a second answer-key section; a ratio, the idea.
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


def edge_checks(en):
    """The fixes of the review: markers in code, reference links and URLs, stricter items, answered
    kinds, several answer keys, notes, `links` pairs split at ` = `, `#slug` and `#s<n>` targets."""
    bad = []
    meta, secs = parse(EDGE)
    notes = []
    out = apply(meta, secs, en, notes=notes)
    body = "\n".join(c for _, _, c in out)
    src = "\n".join(c for _, _, c in secs)
    for what, text in (
            ("not an item (number then a number)", "## Q3 2025 results\nThe heading"),
            ("not an item (number then a word)", "\n**Exercise 3 times a day** keeps"),
            ("a mention before a number", "Q1 2026 was good"), ("a mention before 'times'", "exercise 1 3 times"),
            ("a mention before 'x'", "exercise 1 x 2"), ("a lower-case single-letter word", "A q1 in"),
            ("reference links", "See [exercise 1][ref], [exercise 1][], [exercise 1] and https://example.org/exercise-1 or <https://example.org/q1>."),
            ("wrapped link text", "[wraps over\nexercise 1 lines](#s0)"),
            ("reference definitions", '[exercise 1]: https://example.org/e1 "Exercise 1"\n[ref]: https://example.org/exercise-1'),
            ("markers in inline code", "`<!-- links: code = Exercise 9 -->` and `<!-- anchor: inline -->`"),
            ("markers in a code block", "```\n<!-- liens: block = Nowhere -->\n<!-- anchor: fenced -->\n```"),
            ("a mention still linked", "See [exercise 1](#exercise-1-real)."),
            ("an answer in a second answer key", "```\n\n[→ answer](#tc-answer-exercise-2)\n\n### Exercise 1 - Again"),
            ("back from the second answer key", "**Exercise 2.** [← statement](#exercise-2-two)"),
            ("a target holding ' = '", "a [ratio](#ratio-a-b), the [idea](#notion-2-the-idea)."),
            ("a #slug and a #s<n> target", "The [idea](#notion-2-the-idea). The [whole](#s1)."),
            ("a notion is not answered", "## Notion 2 - The idea\nText.")):
        if text not in body:
            bad.append(f"edge: {what}: '{text}' not found")
    if "**[Notion 2](#notion-2-the-idea), faded.** Not" not in body or "[[" in body or "](#" in body.split("[ref]: ")[1].split("\n")[0]:
        bad.append("edge: a notion answer, a nested link or an altered definition")
    if body.count("<!-- links") != src.count("<!-- links") - 1 or body.count("<!-- liens") != 1:
        bad.append("edge: a links marker in code was removed, or the real one was kept")
    for want in ("more than once outside the answer key (links go to the first one): Exercise 1",
                 "answers without a statement in this course: Exercise 7"):
        if not any(want in n for n in notes):
            bad.append(f"edge: note missing: {want} (notes: {notes})")
    if dead_links(out) or apply(meta, out, en) != out:
        bad.append(f"edge: links without target {dead_links(out)}, or not idempotent")
    notes = []
    apply({"lang": "en"}, [("Practice", "", "### Exercise 1\nText.\n")], en, notes=notes)
    apply({"lang": "en"}, [("Answer key", "", "**Exercise 1.** Text.\n")], en, notes=notes)
    if notes:
        bad.append(f"edge: a file of statements alone or of answers alone printed a note: {notes}")
    dup = [("A", "", "<!-- anchor: x -->**Q1.** a\n\n<!-- anchor: x -->b\n\n`<!-- anchor: x -->`\n")]
    if anchor_notes(dup) != ["note: anchor 'x' is written 2 times; links go to the first one"]:
        bad.append(f"edge: anchor notes {anchor_notes(dup)}")
    if sub_outside_code(ANCHOR, lambda m: "A", "<!-- anchor: a --> `<!-- anchor: b -->`\n```\n<!-- anchor: c -->\n```") \
            != "A `<!-- anchor: b -->`\n```\n<!-- anchor: c -->\n```":
        bad.append("edge: sub_outside_code touched code")
    try:
        apply(meta, [(t, f, c.replace("whole = #s1", "whole = #nowhere")) for t, f, c in secs], en)
        bad.append("edge: an unknown #slug target gave no error")
    except AutolinkError as e:
        if "whole = #nowhere" not in str(e):
            bad.append(f"edge: the message does not name the pair: {e}")
    return bad


def autotest():
    bad = []
    en, fr = load_config("en"), load_config("fr")
    for lang, cfg in (("en", en), ("fr", fr)):
        for k in ("to_answer", "to_statement", "items", "quiz", "and", "not_before"):
            if k not in cfg:
                bad.append(f"templates/{lang}.json: render.autolinks.{k} missing")
        if set(cfg.get("items", {})) != set(en.get("items", {})) or \
                any(not v.get("words") or "answered" not in v for v in cfg.get("items", {}).values()):
            bad.append(f"templates/{lang}.json: item kinds differ from English, or a kind lacks words or answered")
    meta, secs = parse(EN)
    out = apply(meta, secs, en)
    body = "\n".join(c for _, _, c in out)
    want = [
        ("statement -> answer (label)", "<!-- anchor: tc-question-1 -->**Q1.** What is a [slope](#notion-1-the-slope)? [→ answer](#tc-answer-question-1) <!-- rating -->"),
        ("back to the main path (heading)", "## Catch-up 2\n\n↩ Linked from: [Q1](#tc-question-1)\n\nRead"),
        ("back to the main path (section)", "↩ Linked from: [Exercise 2](#exercise-2)\n\n**Quiz.**"),
        ("way back from another secondary section, none already linked at the top",
         "## Catch-up 1\n\n↩ Linked from: [Exercise 1 (answer)](#tc-answer-exercise-1)\n\nThe [rise]"),
        ("answer -> statement (label)", "<!-- anchor: tc-answer-question-1 -->**Q1.** [← statement](#tc-question-1) Rise"),
        ("statement -> answer (heading)", "A rise there.\n\n[→ answer](#tc-answer-exercise-1)\n\n### Exercise 2"),
        ("answer -> heading statement", "**Exercise 1.** [← statement](#exercise-1-guided-the-walker)"),
        ("quiz answer -> quiz heading", "**Quiz.** [← statement](#the-quiz)"),
        ("mention list", "Same as [Q1](#tc-question-1) and [Q2](#tc-question-2), then Q9. Q3 stays plain here."),
        ("mention after protected spans", "and [Q3](#tc-question-3). [→ answer](#tc-answer-question-2) <!-- rating -->"),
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
    if added != 25:  # 7 short links (both ways, the quiz), 9 mentions, 6 key terms, 3 links back
        bad.append(f"en: {added} internal links added, want 25")
    if "[Exercise 2](#exercise-2)" in body.split("## Catch-up 1")[1].split("The [rise]")[0]:
        bad.append("en: a link back to a place the target's first paragraph already links to")
    foot = EN.replace("The rise, again. Back to [Exercise 2](#exercise-2).",
                      "The rise, again.\n\nThen back to [Exercise 2](#exercise-2).")
    annex = apply(*parse(foot), en)[-1][2]
    if "↩ Linked from: [Exercise 2](#exercise-2) · [Exercise 1 (answer)]" not in annex:
        bad.append("en: a link back at the foot of the target was taken as the way back")
    if any("↩" in c for t, _, c in out if t not in ("Answer key", "Annex A")):
        bad.append("en: a link back in a main section")
    if any("↩" in c for _, _, c in apply({**meta, "secondary": "none"}, secs, en)):
        bad.append("en: `secondary: none` still adds links back")
    only = apply({**meta, "secondary": "4"}, secs, en)
    if "↩" in only[3][2] or "↩ Linked from: [Q1](#tc-question-1)" not in only[4][2]:
        bad.append("en: `secondary: 4` is not the only secondary section")
    try:
        apply({**meta, "secondary": "4, annex"}, secs, en)
        bad.append("en: a bad `secondary:` value gave no error")
    except AutolinkUsageError:
        pass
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
    for what, text in (("statement -> answer, hand anchor", "Suite.\n\n[→ correctif](#ma-reponse)"),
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
    bad += edge_checks(en)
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
