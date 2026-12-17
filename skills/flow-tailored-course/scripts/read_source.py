#!/usr/bin/env python3
"""Read a source PDF safely: which pages hold formulas the text layer garbles, and their images.

Step 1 reads the user's document in full. Text extraction is enough for prose, but formulas set with
the old equation fonts (Symbol, MT Extra, the Equation Editor of Word, the Computer Modern maths fonts)
come out wrong: on the first real test, a Belgian maths syllabus gave "/" for x, "#" for a and "D" for
Delta. The agent then read wrong statements without knowing it.

This script, PyMuPDF only, looks at each page and marks it `render` when the text layer cannot be
trusted:
    maths font     a span set in a font whose name says maths or symbols (Symbol, MT Extra, Math,
                   Equation, CMSY, CMMI, CMEX, MSAM, MSBM, Cambria Math, STIX, ...)
    private use    characters of the Unicode private use area (a font without a real encoding)
    little text    a page with drawings or images and under 200 characters of text (a scanned page,
                   a formula drawn as an image)
It writes `pages.json` (one entry per page: number, `text` or `render`, the reasons, the text) and, for
every `render` page, `page-<NNN>.png` at 150 dpi. Read the text of the `text` pages, and LOOK at the
images of the `render` pages: copy each statement from the image, never from the text layer.

Usage:
    python3 read_source.py <document.pdf> <out_dir> [--dpi 150] [--all]   (--all: an image of every page)
    python3 read_source.py --autotest

Exit codes: 0 done (the summary says how many pages to read as images), 1 failed autotest, 2 usage error.
"""
import json
import pathlib
import re
import sys
import tempfile

try:
    import pymupdf as fitz  # PyMuPDF 1.24+
except ImportError:  # older PyMuPDF
    import fitz

MATH_FONT = re.compile(r"symbol|mt ?extra|math|equation|^cm(sy|mi|ex)|msam|msbm|stix|euclid|mathtype|wingding", re.I)
PRIVATE = re.compile("[-]")
LITTLE = 200  # a setting, not measured: under it a page with drawings or images is read as an image; calibrate on scanned pages


def look(page):
    """(verdict, reasons, text) for one page."""
    reasons, text = [], page.get_text("text")
    fonts = set()
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                if span["text"].strip():
                    fonts.add(span["font"].split("+")[-1])
    maths = sorted(f for f in fonts if MATH_FONT.search(f))
    if maths:
        reasons.append("maths font: " + ", ".join(maths[:4]))
    if PRIVATE.search(text):
        reasons.append("private use characters")
    stripped = len(re.sub(r"\s", "", text))
    if stripped < LITTLE and (page.get_images() or page.get_drawings()):
        reasons.append(f"little text ({stripped} characters) beside drawings or images")
    return ("render" if reasons else "text"), reasons, text


def read(pdf, out, dpi=150, every=False):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    pages = []
    with fitz.open(pdf) as doc:
        for i, page in enumerate(doc, 1):
            verdict, reasons, text = look(page)
            entry = {"page": i, "read": verdict, "reasons": reasons, "text": text}
            if verdict == "render" or every:
                name = f"page-{i:03d}.png"
                page.get_pixmap(dpi=dpi).save(out / name)
                entry["image"] = name
            pages.append(entry)
    (out / "pages.json").write_text(json.dumps(pages, ensure_ascii=False, indent=1), encoding="utf-8")
    return pages


def autotest():
    bad = []
    with tempfile.TemporaryDirectory() as t:
        pdf = pathlib.Path(t) / "src.pdf"
        doc = fitz.open()
        p1 = doc.new_page()
        p1.insert_text((72, 72), "Chapter 1. A page of plain prose, long enough to be trusted as text. " * 4,
                       fontname="helv", fontsize=10)
        p2 = doc.new_page()
        p2.insert_text((72, 72), "Solve the equation below for every real number. " * 5, fontname="helv", fontsize=10)
        p2.insert_text((72, 120), "a D b", fontname="symb", fontsize=12)  # Symbol: what a maths syllabus uses
        p3 = doc.new_page()
        p3.draw_rect(fitz.Rect(72, 72, 300, 200))
        p3.insert_text((72, 230), "Figure 3", fontname="helv", fontsize=10)
        doc.save(pdf)
        doc.close()
        pages = read(pdf, pathlib.Path(t) / "out")
        got = [p["read"] for p in pages]
        if got != ["text", "render", "render"]:
            bad.append(f"verdicts {got}, expected text, render, render")
        if not any("maths font" in r for r in pages[1]["reasons"]):
            bad.append(f"the Symbol font was not named: {pages[1]['reasons']}")
        if not (pathlib.Path(t) / "out" / "page-002.png").exists() or (pathlib.Path(t) / "out" / "page-001.png").exists():
            bad.append("images: only the pages to render get one")
        if not json.loads((pathlib.Path(t) / "out" / "pages.json").read_text(encoding="utf-8"))[0]["text"].startswith("Chapter 1"):
            bad.append("pages.json does not hold the text")
        if len(read(pdf, pathlib.Path(t) / "all", every=True)) != 3 or not (pathlib.Path(t) / "all" / "page-001.png").exists():
            bad.append("--all did not render every page")
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print("autotest: ok (prose read as text; Symbol font and drawn page rendered as images)")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    if args == ["--autotest"]:
        return autotest()
    every = "--all" in args
    if every:
        args.remove("--all")
    dpi = 150
    if "--dpi" in args:
        i = args.index("--dpi")
        try:
            dpi = int(args[i + 1])
        except (IndexError, ValueError):
            print(__doc__)
            return 2
        del args[i:i + 2]
    if len(args) != 2 or args[0].startswith("-"):
        print(__doc__)
        return 2
    pages = read(args[0], args[1], dpi, every)
    render = [p["page"] for p in pages if p["read"] == "render"]
    print(f"{len(pages)} pages; {len(render)} to read as images"
          + (f": {', '.join(map(str, render[:40]))}{' ...' if len(render) > 40 else ''}" if render else "")
          + f"\nwritten: {pathlib.Path(args[1]) / 'pages.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
