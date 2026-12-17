#!/usr/bin/env python3
"""The page colour of the skin on the screen only: the sheet prints white.

A skin whose `page-bg` token is not white (today: lisible) colours the whole sheet. Typst paints the
page white; this module lays one annotation on each page, the size of the page, in the skin's colour,
in the blend mode Multiply (white becomes the colour, the ink stays dark). The annotation has no
Print flag (PDF annotation flag 3), so a reader leaves it out when it prints; it is Locked, so a
reader does not let the learner move or delete it. It comes first in `/Annots`: the form fields of
pdf_fields.py stay on top of it.

Why an annotation and not an optional content group (a layer that does not print): Acrobat Reader
honours a layer's print state only through the `/AS` key of the layer configuration, and PDF/UA-1
forbids that key (Matterhorn 20-003). Tested by the maintainer on 2026-12-16: Acrobat Reader prints the
annotation white; the layer without `/AS` printed beige. A reader that ignores the Print flag prints
the colour (scenario 3 of the specification, not decided yet).

PDF/UA-1 stays whole: each annotation sits in an `Annot` structure element (an OBJR to it) at the end
of the document element, with its `/StructParent` entry in the parent tree and an alternate
description (`/Alt`: render.page_background of templates/<lang>.json, passed by render_typst.py). The pages keep the
structure order for the tab key (`/Tabs /S`). veraPDF 1.28.2 (profile ua1) passes on such a file.

Standard library and `pypdf` (pure Python, so it also runs in the Atelier's Pyodide). Usage:
    python3 pdf_background.py <in.pdf> <#rrggbb> <out.pdf> [--lang fr]
    python3 pdf_background.py --autotest
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
TEMPLATES = HERE.parent / "templates"
PRINT, LOCKED = 4, 128  # PDF annotation flags (ISO 32000-1, table 165)
WHITE = "#ffffff"


def rgb(colour):
    """'#rrggbb' or '#rgb' as three numbers from 0 to 1; None when the colour is not hex."""
    m = re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", colour.strip())
    if not m:
        return None
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def needed(colour):
    """True when the skin colours the sheet (a hex colour other than white)."""
    c = rgb(colour or WHITE)
    return c is not None and c != (1.0, 1.0, 1.0)


def add_background(pdf_in, colour, pdf_out, alt="Page colour, on the screen only"):
    """Lay the screen-only background on every page of pdf_in, write pdf_out. Returns the number of
    pages coloured: 0 (and pdf_out untouched) when the colour is white or not hex."""
    from pypdf import PdfWriter
    from pypdf.generic import (ArrayObject as A, DictionaryObject as D, FloatObject as F,
                               NameObject as N, NumberObject as Num, StreamObject, TextStringObject as T)
    if not needed(colour):
        return 0
    r, g, b = rgb(colour)
    w = PdfWriter(clone_from=str(pdf_in))
    root = w._root_object
    tree = root["/StructTreeRoot"]
    kids = tree["/K"]
    doc_ref = kids[0] if isinstance(kids, A) else kids
    doc = doc_ref.get_object()
    if not isinstance(doc.get("/K"), A):
        doc[N("/K")] = A([doc["/K"]] if "/K" in doc else [])
    nums = tree["/ParentTree"].get_object()["/Nums"]
    key = int(tree.get("/ParentTreeNextKey", 0))
    n = 0
    for page in w.pages:
        x0, y0, x1, y1 = (float(v) for v in page.mediabox)
        form = StreamObject()
        form.set_data(b"/GS0 gs %.4f %.4f %.4f rg 0 0 %.2f %.2f re f" % (r, g, b, x1 - x0, y1 - y0))
        form.update({N("/Type"): N("/XObject"), N("/Subtype"): N("/Form"),
                     N("/BBox"): A([Num(0), Num(0), F(x1 - x0), F(y1 - y0)]),
                     N("/Resources"): D({N("/ExtGState"): D({N("/GS0"): D({
                         N("/Type"): N("/ExtGState"), N("/BM"): N("/Multiply")})})})})
        annot = D({N("/Type"): N("/Annot"), N("/Subtype"): N("/Square"),
                   N("/Rect"): A([F(x0), F(y0), F(x1), F(y1)]), N("/F"): Num(LOCKED),
                   N("/Contents"): T(alt), N("/Border"): A([Num(0), Num(0), Num(0)]),
                   N("/P"): page.indirect_reference, N("/StructParent"): Num(key),
                   N("/AP"): D({N("/N"): w._add_object(form)})})
        aref = w._add_object(annot)
        annots = page.get("/Annots")
        annots = annots.get_object() if annots is not None else A()
        annots.insert(0, aref)
        page[N("/Annots")] = annots
        el = w._add_object(D({N("/Type"): N("/StructElem"), N("/S"): N("/Annot"), N("/P"): doc_ref,
                              N("/Alt"): T(alt), N("/Pg"): page.indirect_reference,
                              N("/K"): D({N("/Type"): N("/OBJR"), N("/Obj"): aref,
                                          N("/Pg"): page.indirect_reference})}))
        doc["/K"].append(el)
        nums.extend([Num(key), el])
        key += 1
        page[N("/Tabs")] = N("/S")
        n += 1
    tree[N("/ParentTreeNextKey")] = Num(key)
    w.write(str(pdf_out))
    return n


def backgrounds(reader):
    """[(page index, annotation)] of the screen-only backgrounds of a PDF (pypdf reader)."""
    out = []
    for i, p in enumerate(reader.pages):
        for a in p.get("/Annots") or []:
            a = a.get_object()
            if a.get("/Subtype") == "/Square" and int(a.get("/F", 0)) & PRINT == 0 and "/AP" in a:
                out.append((i, a))
    return out


def autotest():
    """The four validated scenarios (maintainer, 2026-12-16) on the autolinks test course:
    1 the skin lisible shows its page colour on the screen; 2 the sheet itself is white and the
    background does not print; 4 PDF/UA-1, the form fields and the structure stay whole;
    5 a white skin gets no background. Scenario 3 (a reader that ignores the flag) is not decided."""
    import contextlib
    import io
    import tempfile
    sys.path.insert(0, str(HERE))
    import fitz
    import render_pdf
    import render_typst
    import skins
    from pypdf import PdfReader
    bad = []

    def ok(cond, msg):
        if not cond:
            bad.append(msg)

    colour = skins.tokens("lisible")["page-bg"]
    want = tuple(round(c * 255) for c in rgb(colour))
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp)
        (d / "c.md").write_text(render_pdf.AUTOLINKS_COURSE, encoding="utf-8")
        infos = {}
        for name, skin in (("a.pdf", "lisible"), ("b.pdf", "lisible"), ("w.pdf", "basic")):
            with contextlib.redirect_stdout(io.StringIO()):
                code, infos[name] = render_typst.render(d / "c.md", d / name, skin=skin)
            if code:
                return print(f"AUTOTEST FAILED:\n  render {skin}: exit {code}") or 1
        ok((d / "a.pdf").read_bytes() == (d / "b.pdf").read_bytes(), "two renders differ")
        r = PdfReader(str(d / "a.pdf"))
        bgs = backgrounds(r)
        # Scenario 1: every page shows the skin's colour on the screen.
        ok(len(bgs) == len(r.pages) == len({i for i, _ in bgs}), f"{len(bgs)} backgrounds for {len(r.pages)} pages")
        with fitz.open(d / "a.pdf") as doc:
            for i, page in enumerate(doc):
                shown = page.get_pixmap(dpi=20, annots=True).pixel(1, 1)
                sheet = page.get_pixmap(dpi=20, annots=False).pixel(1, 1)
                ok(all(abs(a - b) <= 2 for a, b in zip(shown, want)), f"page {i + 1}: screen {shown}, not {colour}")
                # Scenario 2: the sheet under the annotation is white, the annotation does not print.
                ok(sheet == (255, 255, 255), f"page {i + 1}: the printed sheet is {sheet}, not white")
            words = sum(len(p.get_text("words")) for p in doc)
        ok(words > 50, "the text of the course is not readable any more")
        for i, a in bgs:
            f = int(a.get("/F", 0))
            ok(f & PRINT == 0 and f & (2 | 32) == 0, f"page {i + 1}: flags {f} (Print, Hidden or NoView set)")
            ok(r.pages[i]["/Annots"][0].get_object() is a or r.pages[i]["/Annots"][0].get_object() == a,
               f"page {i + 1}: the background is not under the form fields")
        # Scenario 4: PDF/UA-1, the fields and the structure stay whole.
        info = infos["a.pdf"]
        fields = r.get_fields() or {}
        ok(len([f for f in fields.values() if f.get("/FT") == "/Tx"]) == info["zones"] and info["zones"],
           "the answer zones lost their text fields")
        ok(len([f for f in fields.values() if f.get("/FT") == "/Btn"]) == info["boxes"] // 4 and info["boxes"],
           "the boxes to tick lost their radio groups")
        ok(render_typst.is_pdf_ua(render_typst.pdf_facts(d / "a.pdf")), "the PDF no longer declares PDF/UA-1")
        tree = r.trailer["/Root"]["/StructTreeRoot"]
        nums = tree["/ParentTree"]["/Nums"]
        keys = {int(nums[k]) for k in range(0, len(nums), 2)}
        for i, a in bgs:
            sp = a.get("/StructParent")
            el = nums[2 * sorted(keys).index(int(sp)) + 1].get_object() if sp is not None and int(sp) in keys else None
            ok(el is not None and el.get("/S") == "/Annot" and el.get("/Alt"),
               f"page {i + 1}: the background has no Annot element with a description")
            ok(r.pages[i].get("/Tabs") == "/S", f"page {i + 1}: no /Tabs /S")
        ok(len(keys) == len(nums) // 2 and int(tree["/ParentTreeNextKey"]) > max(keys),
           "the parent tree keys are wrong")
        # Scenario 5: a white skin gets no background.
        ok(not backgrounds(PdfReader(str(d / "w.pdf"))), "the white skin basic got a background")
        ok(not needed("#ffffff") and not needed("#FFF") and needed(colour), "needed() is wrong")
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print(f"autotest: ok (lisible {colour} on {len(bgs)} pages on the screen, white sheet, no Print flag, "
          "fields and PDF/UA-1 kept, basic without background, same bytes twice)")
    return 0


def main(argv):
    if argv[:1] == ["--autotest"]:
        return autotest()
    args = [a for a in argv if not a.startswith("--")]
    lang = argv[argv.index("--lang") + 1] if "--lang" in argv else "en"
    if lang in args:
        args.remove(lang)
    if len(args) != 3:
        print(__doc__.strip().splitlines()[-2].strip())
        return 2
    path = TEMPLATES / f"{lang}.json"
    render = json.loads((path if path.is_file() else TEMPLATES / "en.json").read_text(encoding="utf-8"))["render"]
    n = add_background(args[0], args[1], args[2], render.get("page_background", "Page colour, on the screen only"))
    print(f"written: {args[2]} - {n} page(s) with the screen-only background" if n
          else "nothing to do: the colour is white (or not #rrggbb)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
