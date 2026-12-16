#!/usr/bin/env python3
"""Check that the French « vous » skeletons keep the structure of their « tu » source.

    python3 scripts/check_skeletons.py            check templates/*.fr-vous.md
    python3 scripts/check_skeletons.py --autotest the same, plus a case that must fail

`templates/course-skeleton.fr-vous.md` and `templates/mock-exam-skeleton.fr-vous.md` are the « tu »
skeletons said with « vous » (an adult learner, intake A4). They are kept by hand; this check stops
them from drifting: the same lines in the same order for every heading level, box type and marker
(zone, rating, pagebreak), the same internal links once their « te/vous » words are set aside, and
no « tu » word left. Standard library only.
"""
import pathlib
import re
import sys

TEMPLATES = pathlib.Path(__file__).resolve().parent.parent / "templates"
PAIRS = (("course-skeleton.fr.md", "course-skeleton.fr-vous.md"),
         ("mock-exam-skeleton.fr.md", "mock-exam-skeleton.fr-vous.md"))
TU = re.compile(r"\b(tu|ta|ton|tes|te|toi|tienne?)\b|\bt['’]", re.I)
MARK = re.compile(r"<!--\s*(zone:\s*\d+|rating|pagebreak|saut)\s*-->")


def shape(text):
    """The structure of a skeleton: heading levels, box types, markers, link targets, in order."""
    out = []
    for line in text.splitlines():
        h = re.match(r"(#{1,6}) ", line)
        if h:
            out.append("h" + str(len(h.group(1))))
        box = re.match(r"> \[!(\w+)\]", line)
        if box:
            out.append("box " + box.group(1))
        out += ["mark " + re.sub(r"\s", "", m) for m in MARK.findall(line)]
        # an anchor made from a heading changes with the pronoun: compare it without that word
        out += ["link " + re.sub(r"-(te|vous)-", "-", t) for t in re.findall(r"\]\((#[^)]+)\)", line)]
    return out


def problems(tu_text, vous_text):
    bad = []
    a, b = shape(tu_text), shape(vous_text)
    if a != b:
        k = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        bad.append(f"structure differs at item {k}: « tu » {a[k:k + 2]}, « vous » {b[k:k + 2]}")
    for i, line in enumerate(vous_text.splitlines(), 1):
        if TU.search(line):
            bad.append(f"line {i} still says « tu »: {line.strip()[:80]}")
    return bad


def check(texts):
    """The problems of every pair; `texts` maps a template file name to its text."""
    bad = []
    for tu, vous in PAIRS:
        bad += [f"{vous}: {p}" for p in problems(texts[tu], texts[vous])]
    return bad


def main():
    return {name: (TEMPLATES / name).read_text(encoding="utf-8") for pair in PAIRS for name in pair}


def autotest():
    bad = check(main())
    tu = "# A\n**Q1.** Réponds. <!-- rating -->\n<!-- zone: 2 -->\n[notes](#les-notes-comment-te-juger)\n"
    if problems(tu, tu.replace("Réponds", "Répondez").replace("-te-", "-vous-")):
        bad.append("a faithful « vous » copy was refused")
    if not problems(tu, tu.replace("Réponds", "Répondez").replace("<!-- zone: 2 -->\n", "")):
        bad.append("a lost zone was not seen")
    if not problems(tu, tu.replace("Réponds", "Réponds, puis note-toi")):
        bad.append("a « tu » word was not seen")
    if bad:
        print("AUTOTEST FAILED:\n  - " + "\n  - ".join(bad))
        return 1
    print("autotest: ok (" + ", ".join(v for _, v in PAIRS) + ")")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--autotest"]:
        sys.exit(autotest())
    found = check(main())
    print("\n".join(found) or "skeletons: ok")
    sys.exit(1 if found else 0)
