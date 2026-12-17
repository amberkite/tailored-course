"""What both the PDF engine and the course's command line need to prepare a course.

Core of the rendering context (docs/architecture.md): the user's choice of style and layout
(`choice_guard`), the boxes to tick and the automatic links (`fill_boxes`, `link_course`), the
spacing of lists, the wide figures, the answer-key sections that keep their page break, and the
course's footer text (one font chain, one fit, for both the PDF and the layout explorer). Moved as
they were from render_pdf.py, which keeps every name for its callers; render_typst.py imports them
from here, so the PDF engine no longer imports the command line that calls it.
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import autolinks  # noqa: E402  (statement and answer, mentions, key terms: the links both engines get)
import layout  # noqa: E402  (support, size, density, writing, profiles)
import skins  # noqa: E402  (skin names and tokens)
import skill_files  # noqa: E402  (the shipped fonts, read from the disk)
from course_files import load_labels, read_course  # noqa: E402  (the course file and the labels)


CALLOUT_ALIASES = {"parent": "companion"}

CHOICE_MISSING = ("error: {name} names no style and no layout: its header has neither `skin:` nor `profile:`, "
                  "and no --skin or --profile was given: ask the user the style (F4) and the layout (F5), "
                  "then write `skin:` and `profile:` in the header (references/intake.md, step 0 of SKILL.md). "
                  "To render with the defaults anyway (profile eco, skin basic), add --defaults.")

def pop_defaults_arg(argv):
    """Remove `--defaults`; return (given, rest)."""
    return "--defaults" in argv, [a for a in argv if a != "--defaults"]

def choice_guard(src, skin, options, defaults):
    """The style and the layout are the user's choice (F4, F5). Returns None when the render may
    go on, else 2 with the message printed: neither `skin:` nor `profile:` in the header of `src`, no
    --skin and no --profile. With --defaults the render goes on and one `defaults:` line on stdout names
    what was used. Both engines call it from their command line (render() itself never refuses: the
    autotests and the layout explorer call it directly)."""
    if skin or (options or {}).get("profile"):
        return None
    try:
        meta, _ = read_course(src)
    except (OSError, UnicodeDecodeError, ValueError):
        return None  # the render reports an unreadable source
    if meta.get("skin", "").strip() or meta.get("profile", "").strip():
        return None
    if not defaults:
        print(CHOICE_MISSING.format(name=pathlib.Path(src).name))
        return 2
    try:
        lay = layout.resolve(meta, options, quiet=True)
        used = f"profile {lay['profile'] or 'none'}, skin {lay['skin']}, " + ", ".join(
            f"{a} {lay['settings'][a]}" for a in layout.AXES)
    except (layout.LayoutError, skins.SkinError):
        used = "the defaults"
    print(f"defaults: {pathlib.Path(src).name} names no skin and no profile; rendered with {used} (--defaults). "
          "Next time ask the user the style (F4) and the layout (F5), then write `skin:` and `profile:` in the header.")
    return None

RATING_SHORT = "<!-- rating: short -->"

YESNO = "<!-- yesno -->"

def _cells(row):
    """The cells of a Markdown table row (no outer pipes); None when the line is no table row."""
    r = row.strip()
    if not r.startswith("|"):
        return None
    return [c.strip() for c in r.strip("|").split("|")]

def fill_boxes(sections, labels):
    """Every self-assessment gets boxes to tick, tables included (the rule of the course). In a table:
    a `<!-- rating -->` becomes the short form `<!-- rating: short -->` (four small boxes with an
    initial), an empty cell under a header holding a word of `boxes.rating_words` ("note", "rating")
    gets it too, an empty cell under a header ending with "?" gets `<!-- yesno -->`; a table with short
    boxes is followed by the legend of the initials (`boxes.legend`). Idempotent; code untouched."""
    box = labels.get("boxes", {})
    words = [w.lower() for w in box.get("rating_words", [])]
    legend = f"*{box['legend']}*" if box.get("legend") else None
    out = []
    for title, function, content in sections:
        lines, code = content.split("\n"), autolinks.line_states(content.split("\n"))
        new, i = [], 0
        while i < len(lines):
            head = _cells(lines[i]) if not code[i] else None
            sep = _cells(lines[i + 1]) if head and i + 1 < len(lines) else None
            if not (head and sep and all(re.fullmatch(r":?-{3,}:?", c) for c in sep)):
                new.append(lines[i])
                i += 1
                continue
            kinds = [RATING_SHORT if any(w in h.lower() for w in words) else YESNO if h.endswith("?") else None
                     for h in head]
            new += lines[i:i + 2]
            i += 2
            short = False
            while i < len(lines) and _cells(lines[i]) is not None and not code[i]:
                cells = _cells(lines[i])
                first = re.sub(r"[|*_`\[\]]|\(#[^)]*\)|<!--.*?-->", "", cells[0]).strip() if cells else ""

                def where(k):  # said by a screen reader with the box: "Q1 · My rating before"
                    h = head[k] if k < len(head) else ""
                    return " · ".join(x for x in (first, h) if x).replace("-->", "")
                cells = [re.sub(r"<!--\s*(?:rating|note)\s*-->", RATING_SHORT, c) for c in cells]
                cells = [kinds[k] if not c and k < len(kinds) and kinds[k] else c for k, c in enumerate(cells)]
                cells = [c.replace(RATING_SHORT, f"<!-- rating: short | {where(k)} -->").replace(
                    YESNO, f"<!-- yesno | {where(k)} -->") if c in (RATING_SHORT, YESNO) else c
                    for k, c in enumerate(cells)]
                short = short or any("<!-- rating: short" in c for c in cells)
                new.append("| " + " | ".join(cells) + " |")
                i += 1
            if short and legend:
                j = i
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j >= len(lines) or lines[j].strip() != legend:
                    new += ["", legend]
        out.append((title, function, "\n".join(new)))
    return out

def link_course(meta, sections):
    """(exit code, sections) after the automatic links of autolinks.py; the same sections when the
    header says `autolinks: no`. The `note:` lines (an item written twice, an answer without statement,
    no answer key, an anchor name written twice) go to stderr. The code is 1 on a malformed `links` pair or an unknown target, 2 on
    a bad `autolinks:` value; the message is printed. Called by both engines right after read_course."""
    notes = []
    try:
        sections = autolinks.apply(meta, sections, load_labels(meta.get("lang", "en")).get("autolinks"),
                                   BREAK_KEPT, notes)
        for note in notes + autolinks.anchor_notes(sections):  # never an error: the render goes on
            print(note, file=sys.stderr)
        return 0, fill_boxes(sections, load_labels(meta.get("lang", "en")))
    except autolinks.AutolinkUsageError as e:
        print(f"error: {e}")
        return 2, sections
    except autolinks.AutolinkError as e:
        print(f"FAILED: {e}")
        return 1, sections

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

# `<!-- figure: wide -->` on the line just before a figure: that figure takes the full text width.
WIDE_FIGURE = re.compile(r"^[ \t]*<!--\s*figure:\s*wide\s*-->", re.I)

BREAK_KEPT = autolinks.ANSWER_KEY

FONTS_DIR = HERE.parent / "assets" / "fonts"

# The fonts the footer text may use, all shipped in ../assets/fonts: the skin's text font first, then
# the others, for the characters it lacks (TeX Gyre Heros has the arrows Atkinson Hyperlegible lacks).
FOOTER_FONTS = {"TeX Gyre Heros": "texgyreheros-regular.otf",
                "Atkinson Hyperlegible": "AtkinsonHyperlegible-Regular.ttf", "Noto Emoji": "NotoEmoji.ttf"}

SKIN_TEXT_FONT = {"lisible": "Atkinson Hyperlegible"}  # every other skin: TeX Gyre Heros

FOOTER_FLOOR = 7.0  # pt: under it, the footer text is cut with an ellipsis instead of set smaller

ELLIPSIS = "\u2026"

def footer_chain(skin):
    """[(family, font file)] of the footer text, the skin's own font first."""
    first = SKIN_TEXT_FONT.get(skin, "TeX Gyre Heros")
    names = [first] + [n for n in FOOTER_FONTS if n != first]
    return [(n, FONTS_DIR / FOOTER_FONTS[n]) for n in names]

_CMAPS = {}

def font_codepoints(path):
    """The characters a shipped font file maps (its `cmap`, formats 4 and 12); the font is read by its name from assets/fonts."""
    import struct
    path = pathlib.Path(path)
    if path in _CMAPS:
        return _CMAPS[path]
    data = skill_files.font_bytes(path.name)
    if data is None:
        raise FileNotFoundError(path)
    tables = {data[12 + 16 * i:16 + 16 * i]: struct.unpack(">II", data[20 + 16 * i:28 + 16 * i])
              for i in range(struct.unpack(">H", data[4:6])[0])}
    base = tables[b"cmap"][0]
    out = set()
    for i in range(struct.unpack(">H", data[base + 2:base + 4])[0]):
        plat, enc, off = struct.unpack(">HHI", data[base + 4 + 8 * i:base + 12 + 8 * i])
        if plat not in (0, 3):
            continue
        t = base + off
        fmt = struct.unpack(">H", data[t:t + 2])[0]
        if fmt == 4:
            n = struct.unpack(">H", data[t + 6:t + 8])[0] // 2
            ends = struct.unpack(f">{n}H", data[t + 14:t + 14 + 2 * n])
            starts = struct.unpack(f">{n}H", data[t + 16 + 2 * n:t + 16 + 4 * n])
            deltas = struct.unpack(f">{n}h", data[t + 16 + 4 * n:t + 16 + 6 * n])
            ro = t + 16 + 6 * n
            offs = struct.unpack(f">{n}H", data[ro:ro + 2 * n])
            for k in range(n):
                for c in range(starts[k], ends[k] + 1):
                    if c == 0xFFFF:
                        continue
                    if offs[k] == 0:
                        g = (c + deltas[k]) & 0xFFFF
                    else:
                        at = ro + 2 * k + offs[k] + 2 * (c - starts[k])
                        g = struct.unpack(">H", data[at:at + 2])[0]
                        g = (g + deltas[k]) & 0xFFFF if g else 0
                    if g:
                        out.add(c)
        elif fmt == 12:
            for k in range(struct.unpack(">I", data[t + 12:t + 16])[0]):
                a, b, g = struct.unpack(">III", data[t + 16 + 12 * k:t + 28 + 12 * k])
                out.update(c for j, c in enumerate(range(a, b + 1)) if g + j)
    _CMAPS[path] = out
    return out

def footer_text(meta, skin):
    """(the footer text, [characters no shipped font has]): those print as `?` in both engines, so
    both draw the same glyphs (a `note:` line names them)."""
    text = re.sub(r"\s+", " ", meta.get("footer", "")).strip()
    chain = [font_codepoints(f) for _, f in footer_chain(skin)]
    missing = sorted({c for c in text if c != " " and not any(ord(c) in cps for cps in chain)})
    if missing:
        text = "".join("?" if c in missing else c for c in text)
    return text, missing

def footer_runs(text, skin):
    """[(font file, run)]: each character in the first font of the chain that has it."""
    chain = footer_chain(skin)
    runs = []
    for ch in text:
        f = next((f for _, f in chain if ord(ch) in font_codepoints(f) or ch == " "), chain[0][1])
        if runs and runs[-1][0] == f:
            runs[-1][1] += ch
        else:
            runs.append([f, ch])
    return [tuple(r) for r in runs]

def footer_room(lay, labels, size, width_fn):
    """Room (pt) left to the footer text: the footer's span, less the page label (at its widest,
    `Section 99 - page 99/99`) and the link back to the contents, with 15 % to spare, and the gaps."""
    w = layout.PAGE[lay["settings"]["support"]][0] / 25.4 * 72
    span = w - 2 * layout.footer_inset(lay)
    right = f"{labels['section']} 99 - {labels['page']} 99/99"
    return span - 1.15 * (width_fn(right, size) + width_fn(labels["back_to_contents"], size)) - 28

def fit_footer(text, room, size, width_fn):
    """(text, size): the whole text at the footer size when it fits; else set smaller, down to
    FOOTER_FLOOR; under it, cut at a character with an ellipsis. Pure function of width_fn."""
    w = width_fn(text, size)
    if not text or w <= room:
        return text, round(size, 2)
    smaller = size * room / w
    if smaller >= FOOTER_FLOOR:
        return text, round(smaller, 2)
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if width_fn(text[:mid].rstrip() + ELLIPSIS, FOOTER_FLOOR) <= room:
            lo = mid
        else:
            hi = mid - 1
    return text[:lo].rstrip() + ELLIPSIS, FOOTER_FLOOR

