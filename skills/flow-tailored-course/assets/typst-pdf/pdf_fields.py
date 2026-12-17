#!/usr/bin/env python3
"""Champs de formulaire accessibles sur un PDF/UA-1 : cases à cocher (boutons radio) et zones de saisie.

Brique typst-pdf. Le document est compilé par Typst en PDF/UA-1 ; l'appelant donne la place de chaque
case et de chaque zone (lue dans les métadonnées Typst, par exemple `query(<tc-box>)`), et ce module
pose un bouton radio par case (un groupe par question : on coche une réponse et on peut la décocher),
un champ texte multiligne par zone, et ouvre le fichier sur ses signets (`/PageMode /UseOutlines`).

PDF/UA-1 reste entier : chaque widget est dans un élément de structure `Form` (un OBJR vers le
widget), avec son `/StructParent` dans l'arbre des parents, une description (`/Alt`, et `/TU` sur le
champ : « Q3 : Difficile ») ; les pages qui portent des widgets gardent l'ordre de la structure pour
la tabulation (`/Tabs /S`). Case cochée : une coche ; non cochée : la case dessinée par Typst.

Les libellés viennent de l'appelant (aucune langue en dur). Bibliothèque standard et `pypdf`
(Python pur : tourne aussi dans Pyodide). Aucun import d'un autre projet.
"""
import io
import pathlib

RADIO = 1 << 15  # drapeau de champ : bouton radio (sans NoToggleToOff : un second clic décoche)
MULTILINE = 1 << 12  # drapeau de champ : texte sur plusieurs lignes
FONT_SIZE = 11  # réglage non mesuré : la taille du texte tapé dans un champ ; à régler sur un PDF rempli


def add_fields(pdf_in, boxes, pdf_out, words, contexts=None, zones=()):
    """Écrit pdf_out : pdf_in avec un bouton radio sur chaque case et un champ texte sur chaque zone,
    ouvert sur ses signets. boxes : liste de cases (g groupe, v valeur, c contexte, page, x, y, s en pt,
    depuis le coin haut gauche de la page). zones : liste de zones (c, page, x, y, w, h). words : les
    libellés de l'appelant ({valeur: texte}, plus "field" et "zone"). contexts : {groupe: texte} dit
    avant la valeur (« Q3 ») ; par défaut le `c` de la case, sinon « <field> <n> ».
    Renvoie le nombre de champs."""
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import (ArrayObject, DictionaryObject, FloatObject, NameObject, NumberObject,
                               StreamObject, TextStringObject)

    words = {"field": "Self-assessment", "zone": "Answer zone", **(words or {})}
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
