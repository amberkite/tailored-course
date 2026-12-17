#!/usr/bin/env python3
"""Check that no quiz question leaks into the course (step 4, before the review).

The entry quiz (`**Q1.**`...) and the prerequisite mini-test (`**P1.**`...) measure what the learner
can do before the course; the exit self-assessment asks them again. If a worked example, an exercise,
a cheat-sheet box or an Anki card already solves the same case, the exit score measures memory of
that case, not the notion (first real test, 2026-12-13: an example of the source document was used as
a worked example and as Q3, then an exercise and a card repeated Q3 and Q4).

Standard library only. Reads `course.md` and, if given, `cards.json`. For each quiz or prerequisite
question (the first time its label appears outside the answer key), it takes:
    formulas   each `$...$` or `$$...$$` of the statement, normalised (spaces, `\\left`, `\\right`,
               `\\,` and `{}` dropped); only formulas of 5 characters or more that hold a digit and an
               operator (a bare number or fraction is no case)
    words      every run of 8 words of the statement, formulas, its label and headings left out
and reports every place outside the questions themselves and outside the answer key where one of
them appears: a notion, an exercise, the cheat sheet, an annex, or a card (front, back, extra).
A question repeated under its own label (the exit self-assessment) is not a leak.

Usage:
    python3 quiz_leak.py <course.md> [--cards <cards.json>]
    python3 quiz_leak.py --autotest

Exit codes: 0 no leak, 1 leak found (one line each) or failed autotest, 2 usage error.
"""
import json
import pathlib
import re
import sys

ANSWER_KEY = re.compile(r"corrig|correctif|answer key|answers|solutions", re.I)  # as course_prep.BREAK_KEPT
LABEL = re.compile(r"^\s*\*\*([QP])\s*(\d+)\s*[.:)]?\s*\*\*")
FORMULA = re.compile(r"\$\$(.+?)\$\$|\$(.+?)\$", re.S)
WORD = re.compile(r"[\w'’]+", re.U)
MIN_FORMULA, RUN = 5, 8


def norm_formula(f):
    f = re.sub(r"\\left|\\right|\\[,;!: ]|\\quad|\\qquad|[{}\s]", "", f)
    return f.replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")


def formulas(text):
    out = set()
    for m in FORMULA.finditer(text):
        f = norm_formula(m.group(1) or m.group(2) or "")
        if len(f) >= MIN_FORMULA and re.search(r"\d", f) and re.search(r"[-+=<>^]|\\times|\\cdot|\\div", f):
            out.add(f)
    return out


def word_runs(text):
    text = "\n".join(LABEL.sub("", l) for l in text.splitlines() if not l.lstrip().startswith("#"))
    text = re.sub(r"\]\(#[^)\s]*\)", "]", text)  # the anchor of an internal link is not prose
    words = [w.lower() for w in WORD.findall(FORMULA.sub(" ", re.sub(r"<!--.*?-->", " ", text, flags=re.S)))]
    return {" ".join(words[i:i + RUN]) for i in range(len(words) - RUN + 1)}


def sections(text):
    """[(title, [lines])] after the header block (up to the first `---` line, if any)."""
    lines = text.splitlines()
    if "---" in lines[:40]:
        lines = lines[lines.index("---") + 1:]
    out, title, cur = [], "", []
    for line in lines:
        if line.startswith("# "):
            if title or cur:
                out.append((title, cur))
            title, cur = line[2:].strip(), []
        else:
            cur.append(line)
    out.append((title, cur))
    return out


def blocks(lines):
    """Blocks of a section: a labelled item runs to the next label, heading or blank line after a list."""
    out, cur, label = [], [], None
    for line in lines:
        m = LABEL.match(line)
        if m or line.startswith("#"):
            if cur:
                out.append((label, cur))
            cur, label = [line], (m.group(1) + m.group(2) if m else None)
        elif not line.strip() and label is None:
            if cur:
                out.append((None, cur))
            cur = []
        else:
            cur.append(line)
    if cur:
        out.append((label, cur))
    return out


def check(course_text, cards=None):
    questions, places = {}, []
    for title, lines in sections(course_text):
        key = ANSWER_KEY.search(title) is not None
        for label, blk in blocks(lines):
            text = "\n".join(blk)
            if label:
                if not key and label not in questions:
                    questions[label] = text
                continue
            if key:
                continue
            head = next((l.strip("# ").strip() for l in blk if l.strip()), "")[:50]
            places.append((f"section « {title[:40]} », {head!r}", text))
    for c in (cards or []):
        text = "\n".join(str(c.get(k, "")) for k in ("front", "back", "extra"))
        places.append((f"card {c.get('id', '?')}", text))
    found = []
    for label, q in sorted(questions.items()):
        fq, wq = formulas(q), word_runs(q)
        for where, text in places:
            shared = fq & formulas(text)
            if shared:
                found.append(f"leak: {label} and {where} share the formula ${sorted(shared)[0]}$")
                continue
            runs = wq & word_runs(text)
            if runs:
                found.append(f"leak: {label} and {where} share the words « {sorted(runs)[0]} »")
    return found


def autotest():
    bad = []
    course = "\n".join([
        "title: t", "---",
        "# Entry self-assessment",
        "**Q1.** Solve $x^2 - 5x + 6 = 0$. <!-- rating -->",
        "**Q2.** Explain why the brakes of a car heat up when it stops on a long downhill road.",
        "# The notions",
        "## Notion 1", "Worked example: solve $x^2-5x+6=0$ step by step.",
        "## Notion 2", "The brakes heat up: energy becomes heat.",
        "# Exit self-assessment",
        "**Q1.** Solve $x^2 - 5x + 6 = 0$.",
        "# Practice",
        "### Exercise 1", "Explain why the brakes of a car heat up when it stops on a long hill.",
        "### Exercise 2", "Solve $x^2 - 7x + 10 = 0$.",
        "# Answer key",
        "**Q1.** $x^2 - 5x + 6 = (x-2)(x-3)$",
        "Solve $x^2 - 5x + 6 = 0$: the roots are 2 and 3.",
    ])
    cards = [{"id": "c1", "front": "Roots of $x^{2} - 5 x + 6 = 0$?", "back": "2 and 3"},
             {"id": "c2", "front": "What is $\\Delta$?", "back": "$b^2 - 4ac$"}]
    got = check(course, cards)
    want = {"Q1": ["Notion 1", "card c1"], "Q2": ["Exercise 1"]}
    for label, wheres in want.items():
        for w in wheres:
            if not any(g.startswith(f"leak: {label} ") and w in g for g in got):
                bad.append(f"not caught: {label} in {w}")
    for wrong in ("Exercise 2", "card c2", "Answer key", "Notion 2"):
        if any(wrong in g for g in got):
            bad.append(f"false leak: {wrong}: {got}")
    if check("# Quiz\n**Q1.** Compute $2+2$.\n# Notions\nWe compute $2+2$ here."):
        bad.append("a formula under 5 characters was reported")
    linked = ("# Quiz\n**P3.** Prerequisite 3: draw the time line of the cash flows. "
              "[Catch-up page](#prerequisite-3-the-time-line-of-the-cash-flows-of-a-project)\n"
              "# Notions\n| Question | My rating | To read again |\n|---|---|---|\n"
              "| P3 | | [Page](#prerequisite-3-the-time-line-of-the-cash-flows-of-a-project) |")
    if check(linked):
        bad.append(f"the anchor of a link was read as prose: {check(linked)}")
    root = pathlib.Path(__file__).resolve().parent.parent / "examples"
    for ex in ("fractions-fr", "ddd-en"):
        comp = root / ex / "Components"
        if (comp / "course.md").exists():
            cj = comp / "cards.json"
            cards = json.loads(cj.read_text(encoding="utf-8"))["cards"] if cj.exists() else None
            leaks = check((comp / "course.md").read_text(encoding="utf-8"), cards)
            print(f"example {ex}: {len(leaks)} leak(s)" + "".join(f"\n    {l}" for l in leaks[:5]))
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
    cards = None
    if "--cards" in args:
        i = args.index("--cards")
        if i + 1 >= len(args):
            print(__doc__)
            return 2
        cards = json.loads(pathlib.Path(args[i + 1]).read_text(encoding="utf-8"))["cards"]
        del args[i:i + 2]
    if len(args) != 1 or args[0].startswith("-"):
        print(__doc__)
        return 2
    found = check(pathlib.Path(args[0]).read_text(encoding="utf-8"), cards)
    for line in found:
        print(line)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
