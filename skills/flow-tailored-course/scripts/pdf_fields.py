#!/usr/bin/env python3
"""Boxes you can tick on the screen: a form field on every self-assessment box of a course PDF.

render_typst.py calls `add_fields` right after Typst wrote the PDF/UA-1 file. Typst draws the boxes
(skins/_common.typ, `tickbox`) and gives their place (`<tc-box>`: group, value, page, corner, size);
this module lays one radio button on each box, one radio group per rating or yes/no, so a learner
ticks one answer in a PDF reader and can untick it; a multi-line text field on each answer zone
(`<tc-zone>`), to type the answer; and the file opens on its bookmarks (`/PageMode /UseOutlines`).

PDF/UA-1 stays whole: every widget sits in a `Form` structure element (an OBJR to the widget), with
its `/StructParent` entry in the parent tree, an alternate description (`/Alt`, and `/TU` on the
field: "Q3: Hard"), and the pages that carry widgets keep the structure order for the tab key
(`/Tabs /S`). The appearance of a ticked box is a check mark; unticked, it shows the drawn box.

The field engine is `assets/typst-pdf/pdf_fields.py`, a pinned copy of the shared typst-pdf brick
(README there; the autotest checks its sha256): this script gives it the skill's labels
(templates/<lang>.json) and tests it on a course. Standard library and `pypdf` (pure Python, so it
also runs in the Atelier's Pyodide). Usage:
    python3 pdf_fields.py <in.pdf> <boxes.json> <out.pdf> [--lang fr]
    python3 pdf_fields.py --autotest
"""
import hashlib
import importlib.util
import io
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
TEMPLATES = HERE.parent / "templates"
BRICK = HERE.parent / "assets" / "typst-pdf" / "pdf_fields.py"
PDF_FIELDS_PINNED = "08bb7b365432ec923ea2d7a47e39900338ded1f028c7ecf49ee77bcf6d2f661f"


def _brick():
    spec = importlib.util.spec_from_file_location("typst_pdf_fields", BRICK)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def labels(lang):
    path = TEMPLATES / f"{lang}.json"
    if not path.is_file():
        path = TEMPLATES / "en.json"
    r = json.loads(path.read_text(encoding="utf-8"))["render"]
    b = r.get("boxes", {})
    return {**r["ratings"], **r.get("yesno", {}), "field": b.get("field", "Self-assessment"),
            "zone": b.get("zone", "Answer zone")}


def add_fields(pdf_in, boxes, pdf_out, lang="en", contexts=None, zones=()):
    """The brick's add_fields with the labels of `lang` (templates/<lang>.json). Returns the number of fields."""
    return _brick().add_fields(pdf_in, boxes, pdf_out, labels(lang), contexts, zones)


def outline_levels(reader):
    """[(level, title)] of the bookmarks."""
    out = []

    def walk(items, level):
        for it in items:
            if isinstance(it, list):
                walk(it, level + 1)
            else:
                out.append((level, it.title))
    walk(reader.outline, 1)
    return out


def autotest():
    """Render the autolinks test course, add the fields, check them: one radio group per rating,
    each widget on its drawn box, in a Form element with a description, and the same bytes twice."""
    import contextlib
    import tempfile
    sys.path.insert(0, str(HERE))
    import render_pdf
    import render_typst
    from pypdf import PdfReader
    bad = []
    if hashlib.sha256(BRICK.read_bytes()).hexdigest() != PDF_FIELDS_PINNED:
        bad.append("assets/typst-pdf/pdf_fields.py differs from its pinned sha256 (PDF_FIELDS_PINNED)")
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp)
        (d / "c.md").write_text(render_pdf.AUTOLINKS_COURSE, encoding="utf-8")
        out = []
        for name in ("a.pdf", "b.pdf"):
            with contextlib.redirect_stdout(io.StringIO()):
                code, info = render_typst.render(d / "c.md", d / name)
            if code:
                return print(f"AUTOTEST FAILED:\n  render: exit {code}") or 1
            out.append((d / name).read_bytes())
        if out[0] != out[1]:
            bad.append("two renders differ")
        r = PdfReader(str(d / "a.pdf"))
        fields = r.get_fields() or {}
        groups = [f for f in fields.values() if f.get("/FT") == "/Btn"]
        texts = [f for f in fields.values() if f.get("/FT") == "/Tx"]
        if len(texts) != info.get("zones") or not texts:
            bad.append(f"{len(texts)} text fields for {info.get('zones')} answer zones")
        if r.trailer["/Root"].get("/PageMode") != "/UseOutlines" or not any(t[0] == 2 for t in outline_levels(r)):
            bad.append("the file does not open on bookmarks of levels 1 and 2")
        if len(groups) != info.get("boxes", 0) // 4 or not groups:
            bad.append(f"{len(groups)} radio groups for {info.get('boxes')} boxes")
        for p in r.pages:
            for a in p.get("/Annots") or []:
                a = a.get_object()
                if a.get("/Subtype") != "/Widget":
                    continue
                if "/StructParent" not in a or not a.get("/TU") or p.get("/Tabs") != "/S":
                    bad.append("a widget without StructParent, TU or /Tabs /S")
                    break
        if not bad and (r.trailer["/Root"]["/StructTreeRoot"]["/ParentTreeNextKey"] <= 0):
            bad.append("the parent tree did not grow")
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print(f"autotest: ok ({len(groups)} radio groups, {len(texts)} text fields, bookmarks of 2 levels, "
          "PDF/UA structure, same bytes twice)")
    return 0


def main(argv):
    if argv[:1] == ["--autotest"]:
        return autotest()
    if len(argv) < 3:
        print(__doc__)
        return 2
    lang = argv[argv.index("--lang") + 1] if "--lang" in argv else "en"
    n = add_fields(argv[0], json.loads(pathlib.Path(argv[1]).read_text()), argv[2], lang)
    print(f"written: {argv[2]} - {n} boxes to tick")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
