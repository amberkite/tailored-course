#!/usr/bin/env python3
"""Find the numbers of a text that no check file computed: a typo in a copied result.

    python3 scripts/numbers_in.py Components/course.md [more.md ...] --values Components/values_A.json [--values ...] [--strict]
    python3 scripts/numbers_in.py --autotest

A check file (`checks_<writer>.py`, step 4) recomputes every result, but the text is typed by hand:
"832,52" in the course where the check computed 832.525... passes every check. Here each check file
also writes the numbers it computed or used, `{"name": value}`, to `Components/values_<writer>.json`
(`json.dump(values, open(..., "w"))`). This script lists every number of the text with a decimal part,
or of 1 000 and more (years 1900 to 2100 aside), that no value gives once rounded to the decimals shown (the value, or the value
times 100 for a percentage). Small whole numbers (counts, points, section numbers) are not checked.

French (`lang: fr` in the header): decimal comma, thousands separated by a space ("1 687,30");
English: decimal point, thousands by a comma ("1,687.30"). Formulas are read too (`832{,}52`).
Exit 0; with --strict, exit 1 when a number is unexplained. Standard library only.
"""
import json
import math
import pathlib
import re
import sys

SPACES = "    "


def lang_of(text):
    m = re.search(r"^lang:\s*(\w+)", text, re.M)
    return m.group(1).lower() if m else "en"


def numbers(text, lang="en"):
    """[(shown text, value, decimals, line number)] of the numbers worth checking."""
    text = text.replace("{,}", ",").replace("{.}", ".").replace("\\,", " ").replace("\\ ", " ").replace("−", "-")
    if lang == "fr":
        pat = re.compile(r"(?<![\w.,/])(\d{1,3}(?:[" + SPACES + r"]\d{3})+|\d+)(?:,(\d+))?(?![\w/]|,\d|\.\d)")
    else:
        pat = re.compile(r"(?<![\w.,/])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(?![\w/]|\.\d|,\d)")
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        if re.match(r"\s*(<!--|\w+:\s)", line) and i < 30 and ":" in line[:15]:
            continue  # header lines
        for m in pat.finditer(line):
            whole = re.sub(r"[" + SPACES + ",]", "", m.group(1)) if lang == "fr" else m.group(1).replace(",", "")
            dec = m.group(2) or ""
            value = float(whole + ("." + dec if dec else ""))
            year = not dec and m.group(1).isdigit() and 1900 <= value <= 2100
            if (dec or value >= 1000) and not year:
                out.append((m.group(0), value, len(dec), i))
    return out


def explained(value, decimals, known):
    tol = 0.5 * 10 ** -decimals + 1e-9
    for v in known:
        for w in (v, v * 100, -v):
            if abs(abs(w) - value) <= tol:
                return True
    return False


def check(texts, values):
    known = [float(v) for v in values if isinstance(v, (int, float)) and math.isfinite(v)]
    out = []
    for name, text in texts:
        for shown, value, dec, line in numbers(text, lang_of(text)):
            if not explained(value, dec, known):
                out.append(f"{name}:{line}: {shown.strip()} is computed by no check file")
    return out


def autotest():
    bad = []
    fr = "lang: fr\n---\nLa VAN vaut 832,53 k€, soit $\\text{VAN} = 832{,}53$ ; le TRI, 7,90 %.\nIl y a 3 notions et 1 687,30 € de reste.\n"
    vals = [832.5312, 0.0790, 1687.3]
    if check([("c", fr)], vals):
        bad.append(f"right numbers were reported: {check([('c', fr)], vals)}")
    typo = fr.replace("832,53 k€", "832,52 k€")
    got = check([("c", typo)], vals)
    if len(got) != 1 or "832,52" not in got[0]:
        bad.append(f"a typo was not reported alone: {got}")
    en = "lang: en\n---\nThe NPV is 1,687.30 and the rate 4.5%; 12 cards.\n"
    if check([("e", en)], [1687.3, 4.5]) or not check([("e", en)], [1687.3]):
        bad.append("English numbers are not read")
    if [n[:3] for n in numbers("lang: fr\n---\nle 2/3 et 1 2, règlement de 2014\n", "fr")]:
        bad.append("a fraction or a small whole number was taken")
    if bad:
        print("AUTOTEST FAILED:\n  - " + "\n  - ".join(bad))
        return 1
    print("autotest: ok")
    return 0


def main(argv):
    if argv == ["--autotest"]:
        return autotest()
    strict = "--strict" in argv
    argv = [a for a in argv if a != "--strict"]
    values, texts, k = [], [], 0
    while k < len(argv):
        if argv[k] == "--values" and k + 1 < len(argv):
            data = json.loads(pathlib.Path(argv[k + 1]).read_text(encoding="utf-8"))
            values += list(data.values()) if isinstance(data, dict) else list(data)
            k += 2
        else:
            texts.append((argv[k], pathlib.Path(argv[k]).read_text(encoding="utf-8")))
            k += 1
    if not texts or not values:
        print(__doc__)
        return 2
    found = check(texts, values)
    print("\n".join(found) if found else f"numbers: ok ({len(values)} values)")
    return 1 if strict and found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
