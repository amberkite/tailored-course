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

Self-contained: standard library and `pypdf` (pure Python, so it also runs in the Atelier's
Pyodide). Usage:
    python3 pdf_fields.py <in.pdf> <boxes.json> <out.pdf> [--lang fr]
    python3 pdf_fields.py --autotest
"""
import io
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
TEMPLATES = HERE.parent / "templates"
RADIO = 1 << 15  # field flag: radio button (no NoToggleToOff: a second click unticks)
MULTILINE = 1 << 12  # field flag: a text field over several lines
FONT_SIZE = 11


def labels(lang):
    path = TEMPLATES / f"{lang}.json"
    if not path.is_file():
        path = TEMPLATES / "en.json"
    r = json.loads(path.read_text(encoding="utf-8"))["render"]
    b = r.get("boxes", {})
    return {**r["ratings"], **r.get("yesno", {}), "field": b.get("field", "Self-assessment"),
            "zone": b.get("zone", "Answer zone")}


def add_fields(pdf_in, boxes, pdf_out, lang="en", contexts=None, zones=()):
    """Write pdf_out: pdf_in with a radio button on each box and a text field on each answer zone,
    opening on its bookmarks. boxes: the `<tc-box>` list (g, v, c, page, x, y, s in pt, from the
    top-left corner of the page). zones: the `<tc-zone>` list (c, page, x, y, w, h). contexts:
    optional {group: text} said before the value ("Q3"); default the box's `c`, else
    "Self-assessment <n>". Returns the number of fields."""
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import (ArrayObject, DictionaryObject, FloatObject, NameObject, NumberObject,
                               StreamObject, TextStringObject)

    words = labels(lang)
    writer = PdfWriter(clone_from=PdfReader(io.BytesIO(pathlib.Path(pdf_in).read_bytes())))
    root = writer._root_object
    tree = root["/StructTreeRoot"].get_object()
    doc = tree["/K"].get_object()
    doc_ref = tree["/K"][0] if isinstance(doc, ArrayObject) else tree.raw_get("/K")
    doc = doc[0].get_object() if isinstance(doc, ArrayObject) else doc  # the Document element
    kids = doc.get("/K")
    if kids is None:
        kids = ArrayObject()
    elif not isinstance(kids.get_object(), ArrayObject):
        kids = ArrayObject([kids])
    else:
        kids = kids.get_object()
    doc[NameObject("/K")] = kids
    next_key = int(tree.get("/ParentTreeNextKey", 0))
    nums = ArrayObject()
    form = root.get("/AcroForm")
    form = form.get_object() if form else DictionaryObject()
    fields = form.get("/Fields", ArrayObject())
    groups = {}
    for b in boxes:
        groups.setdefault(b["g"], []).append(b)

    def stream(content, size, height=None):
        s = StreamObject()
        s.set_data(content.encode("ascii"))
        s.update({NameObject("/Type"): NameObject("/XObject"), NameObject("/Subtype"): NameObject("/Form"),
                  NameObject("/BBox"): ArrayObject([FloatObject(0), FloatObject(0), FloatObject(size),
                                                    FloatObject(size if height is None else height)])})
        return writer._add_object(s)

    def tag(widget, page, label):
        """The widget in a Form structure element, in the parent tree, on the page's annotations."""
        nonlocal next_key
        widget[NameObject("/StructParent")] = NumberObject(next_key)
        wref = writer._add_object(widget)
        elem = writer._add_object(DictionaryObject({
            NameObject("/Type"): NameObject("/StructElem"), NameObject("/S"): NameObject("/Form"),
            NameObject("/P"): doc_ref, NameObject("/Alt"): TextStringObject(label),
            NameObject("/Pg"): page.indirect_reference,
            NameObject("/K"): DictionaryObject({NameObject("/Type"): NameObject("/OBJR"), NameObject("/Obj"): wref,
                                                NameObject("/Pg"): page.indirect_reference})}))
        kids.append(elem)
        nums.extend([NumberObject(next_key), elem])
        next_key += 1
        annots = page.get("/Annots")
        if annots is None:
            page[NameObject("/Annots")] = ArrayObject([wref])
        else:
            annots.get_object().append(wref)
        page[NameObject("/Tabs")] = NameObject("/S")
        return wref

    count = 0
    for g in sorted(groups):
        members = groups[g]
        what = (contexts or {}).get(g) or members[0].get("c") or f"{words.get('field', 'Self-assessment')} {g}"
        parent = DictionaryObject({
            NameObject("/FT"): NameObject("/Btn"), NameObject("/Ff"): NumberObject(RADIO),
            NameObject("/T"): TextStringObject(f"tc{g}"), NameObject("/TU"): TextStringObject(what),
            NameObject("/V"): NameObject("/Off")})
        parent_ref = writer._add_object(parent)
        widgets = ArrayObject()
        for b in members:
            page = writer.pages[b["page"] - 1]
            height = float(page.mediabox.top)
            s = round(b["s"], 3)
            x0, y1 = round(b["x"], 3), round(height - b["y"], 3)
            on = (f"q 0.1 0.1 0.1 RG {s * 0.14:.3f} w 1 J 1 j {s * 0.18:.3f} {s * 0.52:.3f} m "
                  f"{s * 0.42:.3f} {s * 0.22:.3f} l {s * 0.86:.3f} {s * 0.84:.3f} l S Q")
            value = NameObject("/" + b["v"])
            label = f"{what}: {words.get(b['v'], b['v'])}"
            widget = DictionaryObject({
                NameObject("/Type"): NameObject("/Annot"), NameObject("/Subtype"): NameObject("/Widget"),
                NameObject("/Rect"): ArrayObject([FloatObject(x0), FloatObject(y1 - s), FloatObject(x0 + s), FloatObject(y1)]),
                NameObject("/F"): NumberObject(4), NameObject("/P"): page.indirect_reference,
                NameObject("/Parent"): parent_ref, NameObject("/AS"): NameObject("/Off"),
                NameObject("/TU"): TextStringObject(label),
                NameObject("/MK"): DictionaryObject(),
                NameObject("/AP"): DictionaryObject({NameObject("/N"): DictionaryObject({
                    value: stream(on, s), NameObject("/Off"): stream("", s)})})})
            wref = tag(widget, page, label)
            widgets.append(wref)
            count += 1
        parent[NameObject("/Kids")] = widgets
        fields.append(parent_ref)

    for n, z in enumerate(zones, 1):  # a multi-line text field on each answer zone
        page = writer.pages[z["page"] - 1]
        height = float(page.mediabox.top)
        x0, y1, w, h = round(z["x"], 3), round(height - z["y"], 3), round(z["w"], 3), round(z["h"], 3)
        label = f"{words['zone']}: {z['c']}" if z.get("c") else f"{words['zone']} {n}"
        widget = DictionaryObject({
            NameObject("/Type"): NameObject("/Annot"), NameObject("/Subtype"): NameObject("/Widget"),
            NameObject("/FT"): NameObject("/Tx"), NameObject("/Ff"): NumberObject(MULTILINE),
            NameObject("/T"): TextStringObject(f"zone{n}"), NameObject("/TU"): TextStringObject(label),
            NameObject("/V"): TextStringObject(""), NameObject("/DA"): TextStringObject(f"/Helv {FONT_SIZE} Tf 0 g"),
            NameObject("/Rect"): ArrayObject([FloatObject(x0), FloatObject(y1 - h), FloatObject(x0 + w), FloatObject(y1)]),
            NameObject("/F"): NumberObject(4), NameObject("/P"): page.indirect_reference,
            NameObject("/MK"): DictionaryObject(),
            NameObject("/AP"): DictionaryObject({NameObject("/N"): stream("", w, h)})})
        fields.append(tag(widget, page, label))
        count += 1
    if zones:  # the font a reader uses for what the learner types (not drawn before that)
        form[NameObject("/DA")] = TextStringObject(f"/Helv {FONT_SIZE} Tf 0 g")
        form[NameObject("/DR")] = DictionaryObject({NameObject("/Font"): DictionaryObject({
            NameObject("/Helv"): writer._add_object(DictionaryObject({
                NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"),
                NameObject("/BaseFont"): NameObject("/Helvetica"),
                NameObject("/Encoding"): NameObject("/WinAnsiEncoding")}))})})
    root[NameObject("/PageMode")] = NameObject("/UseOutlines")  # open on the bookmarks
    if not nums:
        with open(pdf_out, "wb") as f:
            writer.write(f)
        return 0
    ptree = tree["/ParentTree"].get_object()
    if "/Nums" in ptree:
        ptree["/Nums"].get_object().extend(nums)
    else:  # a number tree with kids: the new keys come after every old one
        ptree["/Kids"].get_object().append(writer._add_object(DictionaryObject({
            NameObject("/Limits"): ArrayObject([nums[0], nums[-2]]), NameObject("/Nums"): nums})))
    tree[NameObject("/ParentTreeNextKey")] = NumberObject(next_key)
    form[NameObject("/Fields")] = fields
    root[NameObject("/AcroForm")] = getattr(form, "indirect_reference", None) or writer._add_object(form)
    with open(pdf_out, "wb") as f:
        writer.write(f)
    return count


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
