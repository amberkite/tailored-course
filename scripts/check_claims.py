#!/usr/bin/env python3
"""Refuse a claim of research without a source (repository check, run in CI).

A sentence such as "research shows", "studies show", "research converges" or "la recherche montre"
tells the reader that evidence exists. The skills must then say which: an author and a year
("Hill and Tyson, 2009", "Agarwal (2019)", "Rowland 2014", "Dunlosky et al. 2013") or a DOI, on the
same line or in the 5 lines that follow. A claim without one is a design choice and must be written
as such. Origin: build-anki-deck said "Cognitive-science research converges" with no source
(restructuring review, 2026-12-13).

Reads every .md and .json file under skills/ and docs/, and the README files, CHANGELOG files left out.

Usage:
    python3 scripts/check_claims.py             0 clean, 1 one line per unsourced claim
    python3 scripts/check_claims.py --autotest
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLAIM = re.compile(r"research (shows|converges|says|has shown|confirms|proves)|studies (show|have shown|confirm|prove)"
                   r"|science (shows|says|proves)|evidence shows|it is (scientifically )?proven"
                   r"|la recherche (montre|confirme|prouve|dit)|les (études|recherches) (montrent|confirment|prouvent)"
                   r"|la science (montre|prouve)|c'est prouvé", re.I)
SOURCE = re.compile(r"\b[A-Z][\w'’-]+(?: et al\.?| (?:and|et|&) [A-Z][\w'’-]+)?,? \(?(?:19|20)\d{2}[a-z]?\b|doi\.org/|\b10\.\d{4,}/")
WINDOW = 5


def unsourced(text):
    lines = text.splitlines()
    return [i + 1 for i, line in enumerate(lines)
            if CLAIM.search(line) and not any(SOURCE.search(l) for l in lines[i:i + WINDOW + 1])]


def files():
    for base in ("skills", "docs"):
        for p in sorted((ROOT / base).rglob("*")):
            if p.suffix in (".md", ".json") and p.is_file() and not p.name.startswith("CHANGELOG"):
                yield p
    yield from sorted(ROOT.glob("README*.md"))


def autotest():
    bad = []
    for ok in ("Research shows this helps (Hill and Tyson, 2009).", "La recherche montre que ça aide (Hill et Tyson, 2009).",
               "> [!question] What research says\n> Spacing beats massing.\n> Cepeda et al. 2006 measured it.",
               "Studies show it: https://doi.org/10.1037/a0037559", "Agarwal (2019) found it; research confirms it."):
        if unsourced(ok):
            bad.append(f"refused a sourced claim: {ok!r}")
    for ko in ("Cognitive-science research converges: mixing levels helps.", "Les études montrent que c'est mieux.",
               "Research shows it.\n\n\n\n\n\nLater: Rowland 2014."):
        if not unsourced(ko):
            bad.append(f"missed an unsourced claim: {ko!r}")
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print("autotest: ok")
    return 0


def main():
    if sys.argv[1:] == ["--autotest"]:
        return autotest()
    if sys.argv[1:]:
        print(__doc__)
        return 2
    found = [f"{p.relative_to(ROOT)}:{n}: a claim of research without an author and year or a DOI nearby"
             for p in files() for n in unsourced(p.read_text(encoding="utf-8", errors="replace"))]
    for line in found:
        print(line)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
