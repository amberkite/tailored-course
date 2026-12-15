#!/usr/bin/env python3
"""Check the marking scheme of a mock exam, and that its statements are new.

    python3 scripts/mock_check.py Components/mock-exam.md [Components/mock-exam-answers.md] [--course Components/course.md]
    python3 scripts/mock_check.py --autotest

Read at step 7 (`references/mock-exam.md`). Exit 0 when everything holds, 1 with the problems.

- The points of the questions (`### Question N - title (p points)`) add up to the stated total
  (`Total`, in the instructions: "40 points").
- In each question, the sub-questions (`- **(a) ...** ... (p points)`) add up to the question's points.
- In the answer key, a question's points (its `###` title, when it gives them) are the exam's, and a
  marking table (`| Question N | p |` ... `| Total | N |`) adds up to the same total.
- With --course: no statement of the exam shares a formula or a run of 8 words with the course
  (the rule of `quiz_leak.py`: same skills, new wording, new numbers).

Standard library only.
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import quiz_leak  # noqa: E402

QUESTION = re.compile(r"^###\s+(?:Question|Exercice|Exercise)\s+(\d+)\b.*?\((\d+(?:[.,]\d+)?)\s*(?:points?|pts?)\)\s*$", re.I | re.M)
SUB = re.compile(r"^\s*-\s+\*\*\((\w{1,2})\).*\((\d+(?:[.,]\d+)?)\s*(?:points?|pts?)\)\s*$", re.I | re.M)
TOTAL = re.compile(r"\bTotal\b\W{0,8}?(\d+(?:[.,]\d+)?)\s*(?:points?|pts?)\b", re.I)
ROW = re.compile(r"^\|\s*(?:Question|Exercice|Exercise)\s+(\d+)\s*\|\s*(\d+(?:[.,]\d+)?)\s*\|", re.I | re.M)
ROW_TOTAL = re.compile(r"^\|\s*\**Total\**\s*\|\s*\**(\d+(?:[.,]\d+)?)\**\s*\|", re.I | re.M)


def num(s):
    return float(s.replace(",", "."))


def body(text):
    """The text after the header block (up to the first `---` line), if there is one."""
    parts = re.split(r"^---\s*$", text, maxsplit=1, flags=re.M)
    return parts[1] if len(parts) == 2 and ":" in parts[0] else text


def questions(text):
    """{number: (points, block text)} of the `###` questions."""
    text = body(text)
    heads = list(QUESTION.finditer(text))
    out = {}
    for k, m in enumerate(heads):
        end = heads[k + 1].start() if k + 1 < len(heads) else len(text)
        nxt = re.search(r"^#{1,3}\s", text[m.end():end], re.M)
        out[int(m.group(1))] = (num(m.group(2)), text[m.end():m.end() + nxt.start()] if nxt else text[m.end():end])
    return out


def check(exam, answers=None, course=None):
    bad = []
    qs = questions(exam)
    if not qs:
        return ["no `### Question N - title (p points)` heading found"]
    total = sum(p for p, _ in qs.values())
    stated = TOTAL.search(body(exam))
    if not stated:
        bad.append("no stated total (`Total ... N points`) in the instructions")
    elif abs(num(stated.group(1)) - total) > 1e-9:
        bad.append(f"the questions add up to {total:g} points, the instructions say {stated.group(1)}")
    for n, (p, blk) in sorted(qs.items()):
        subs = [num(x) for _, x in SUB.findall(blk)]
        if subs and abs(sum(subs) - p) > 1e-9:
            bad.append(f"question {n}: its sub-questions add up to {sum(subs):g} points, not {p:g}")
    if answers is not None:
        for n, (p, _) in sorted(questions(answers).items()):
            if n not in qs:
                bad.append(f"answer key: question {n} is not in the exam")
            elif abs(p - qs[n][0]) > 1e-9:
                bad.append(f"answer key: question {n} is worth {p:g} points, the exam says {qs[n][0]:g}")
        rows = ROW.findall(answers)
        if rows:
            s = sum(num(x) for _, x in rows)
            if abs(s - total) > 1e-9:
                bad.append(f"answer key: the marking table adds up to {s:g}, the exam to {total:g}")
            for n, x in rows:
                if int(n) in qs and abs(num(x) - qs[int(n)][0]) > 1e-9:
                    bad.append(f"answer key: table row of question {n} says {x}, the exam {qs[int(n)][0]:g}")
            t = ROW_TOTAL.search(answers)
            if t and abs(num(t.group(1)) - total) > 1e-9:
                bad.append(f"answer key: the table's Total says {t.group(1)}, the exam adds up to {total:g}")
    if course is not None:
        places = [(t, "\n".join(lines)) for t, lines in quiz_leak.sections(course)
                  if not quiz_leak.ANSWER_KEY.search(t)]
        for n, (_, blk) in sorted(qs.items()):
            fq, wq = quiz_leak.formulas(blk), quiz_leak.word_runs(blk)
            for title, text in places:
                shared = fq & quiz_leak.formulas(text)
                runs = wq & quiz_leak.word_runs(text)
                if shared:
                    bad.append(f"question {n} and course section « {title[:40]} » share the formula ${sorted(shared)[0]}$")
                elif runs:
                    bad.append(f"question {n} and course section « {title[:40]} » share the words « {sorted(runs)[0]} »")
    return bad


def autotest():
    exam = "\n".join([
        "title: t", "---", "# Instructions", "| Total | 10 points |", "# Questions",
        "### Question 1 - Start (4 points)", "Compute $3 \\times 7 + 2$.",
        "### Question 2 - Case (6 points)", "- **(a) Compute** the first value. (2 points)",
        "- **(b) Explain** the second one. (4 points)",
    ])
    key = "# Key\n### Question 1 - Start (4 points)\n23.\n| Question 1 | 4 |\n| Question 2 | 6 |\n| Total | 10 |\n"
    bad = []
    if check(exam, key):
        bad.append(f"a right exam was refused: {check(exam, key)}")
    wrong = {
        "total": exam.replace("| Total | 10 points |", "| Total | 12 points |"),
        "sub-questions": exam.replace("(4 points)\n- ", "(4 points)\n- ").replace("the second one. (4 points)", "the second one. (3 points)"),
    }
    for what, text in wrong.items():
        if not check(text):
            bad.append(f"a wrong {what} was not seen")
    if not check(exam, key.replace("| Question 2 | 6 |", "| Question 2 | 5 |")):
        bad.append("a wrong marking table was not seen")
    if not check(exam, key.replace("Start (4 points)", "Start (5 points)")):
        bad.append("a question worth other points in the key was not seen")
    course = "title: c\n---\n# Notions\nWorked example: compute $3 \\times 7 + 2$ step by step.\n"
    if not check(exam, course=course):
        bad.append("a formula copied from the course was not seen")
    root = pathlib.Path(__file__).resolve().parent.parent / "examples"
    for ex in ("fractions-fr", "ddd-en"):
        c = root / ex / "Components"
        if (c / "mock-exam.md").exists():
            got = check(*((c / f).read_text(encoding="utf-8") for f in ("mock-exam.md", "mock-exam-answers.md", "course.md")))
            if got:
                bad.append(f"example {ex}: {got}")
    if bad:
        print("AUTOTEST FAILED:\n  - " + "\n  - ".join(bad))
        return 1
    print("autotest: ok")
    return 0


def main(argv):
    if argv == ["--autotest"]:
        return autotest()
    course = None
    if "--course" in argv:
        i = argv.index("--course")
        course = pathlib.Path(argv[i + 1]).read_text(encoding="utf-8")
        argv = argv[:i] + argv[i + 2:]
    if not 1 <= len(argv) <= 2:
        print(__doc__)
        return 2
    exam = pathlib.Path(argv[0]).read_text(encoding="utf-8")
    answers = pathlib.Path(argv[1]).read_text(encoding="utf-8") if len(argv) == 2 else None
    bad = check(exam, answers, course)
    print("\n".join(bad) if bad else f"mock exam: ok ({len(questions(exam))} questions, "
          f"{sum(p for p, _ in questions(exam).values()):g} points)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
