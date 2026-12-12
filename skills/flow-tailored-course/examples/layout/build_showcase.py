"""Render the skins showcase and the layout explorer of the fictional course.

Run from anywhere:  python3 build_showcase.py
Writes next to this file:
    figures/slope.svg                 (figures.py)
    Skins_showcase_<skin>.pdf         showcase.md rendered with each skin
    Skins_showcase.pdf                one landscape sheet per skin: the first page of section 0 (the notion)
                                      and the first page of section 1 (the question), side by side
    Layout_explorer.html              build_layout_explorer.py on showcase.md, for a fictional learner
                                      (13 years old, no particular need, printed course)
Needs what render_pdf.py needs (Playwright, PyMuPDF)."""
import os
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
SCRIPTS = pathlib.Path(os.environ["SKILL_DIR"]) / "scripts" if os.environ.get("SKILL_DIR") else HERE.parent.parent / "scripts"
SKINS = ("basic", "clean", "lisible", "encre")
LEARNER = "age=13,struggling=no,dyslexia=no,reading=paper"
FOR_WHOM = {
    "basic": "basic (default) - the first prototype's look: Tableau blue titles, tinted boxes with a coloured bar",
    "clean": "clean - calm, airy, one accent colour; screen or colour print",
    "lisible": "lisible - children, struggling or dyslexic readers: 13 pt Atkinson Hyperlegible, cream sheet, line height 1.5",
    "encre": "encre - black-and-white laser print, adults in training: rules and symbols, no colour fill",
}


def first_page(doc, label):
    for i, page in enumerate(doc):
        if label in page.get_text():
            return i
    raise SystemExit(f"page not found: {label}")


def main():
    import fitz
    subprocess.run([sys.executable, str(HERE / "figures.py")], check=True)
    sheets = fitz.open()
    for skin in SKINS:
        pdf = HERE / f"Skins_showcase_{skin}.pdf"
        subprocess.run([sys.executable, str(SCRIPTS / "render_pdf.py"), str(HERE / "showcase.md"), str(pdf),
                        "--skin", skin], check=True)
        doc = fitz.open(pdf)
        pages = [first_page(doc, "Section 0 - page 1/"), first_page(doc, "Section 1 - page 1/")]
        W, H = 842, 595  # A4 landscape
        sheet = sheets.new_page(width=W, height=H)
        sheet.insert_text((30, 34), FOR_WHOM[skin], fontsize=12, fontname="helv", color=(0.1, 0.1, 0.1))
        pw, ph = 595 * 0.62, 842 * 0.62
        for k, i in enumerate(pages):
            x = 30 + k * (pw + 22)
            r = fitz.Rect(x, 48, x + pw, 48 + ph)
            sheet.show_pdf_page(r, doc, i)
            sheet.draw_rect(r, color=(0.6, 0.6, 0.6), width=0.5)
    sheets.set_metadata({"title": "Skins showcase", "author": "", "creator": "flow-tailored-course",
                         "producer": "flow-tailored-course", "creationDate": "", "modDate": ""})
    out = HERE / "Skins_showcase.pdf"
    sheets.save(out, garbage=3, deflate=True)
    print(f"written: {out.name} - {len(sheets)} sheets")
    subprocess.run([sys.executable, str(SCRIPTS / "build_layout_explorer.py"), str(HERE / "showcase.md"),
                    str(HERE / "Layout_explorer.html"), "--learner", LEARNER], check=True)


if __name__ == "__main__":
    main()
