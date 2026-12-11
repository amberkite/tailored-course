"""Figures of the strategic DDD example course (fictional logistics company).

Run: python3 figures.py   (writes figures/*.svg next to this file)
Uses the skill's svg_kit (scripts/ folder, three levels up from this file).
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str((HERE / ".." / ".." / ".." / "scripts").resolve()))
import svg_kit as k  # noqa: E402

OUT = HERE / "figures"
S, L, G = k.STRONG, k.LIGHT, k.STRONG["grey"]


def box(x, y, w, h, title, lines, fill, stroke=k.LINE, size=13, dash=False):
    s = k.rect(x, y, w, h, fill=fill, stroke=stroke, stroke_width=2, radius=10)
    if dash:
        s = s.replace("/>", ' stroke-dasharray="7 5"/>')
    s += k.text(x + w / 2, y + 24, title, 15, bold=True)
    for i, ln in enumerate(lines):
        s += k.text(x + w / 2, y + 48 + i * 19, ln, size)
    return s


def hero():
    c = box(20, 20, 200, 90, "Sales", ["shipment = what the", "customer ordered"], L["blue"])
    c += box(250, 20, 200, 90, "Planning", ["load = pallets of several", "customers, one truck"], L["orange"])
    c += box(480, 20, 200, 90, "Billing", ["shipment = a line", "on an invoice"], L["green"])
    c += k.text(350, 145, "One project, several models. Each holds inside its own boundary.", 15, bold=True)
    k.save(OUT / "hero.svg", 700, 165, c)


def subdomains():
    c = box(20, 40, 220, 150, "CORE", ["Load consolidation", "Delivery-day promise"], L["orange"], S["orange"])
    c += k.text(130, 165, "the edge: build, deep model", 13, S["red"], bold=True)
    c += box(250, 40, 220, 150, "SUPPORTING", ["Dock slot booking", "Driver document checks"], L["blue"])
    c += k.text(360, 165, "needed, specific: build simply", 13)
    c += box(480, 40, 220, 150, "GENERIC", ["Invoicing  ·  Payroll", "User login  ·  Maps"], L["grey"])
    c += k.text(590, 165, "everyone has it: buy or reuse", 13)
    c += k.text(360, 25, "Where does the company win? The vision statement decides.", 15, bold=True)
    c += k.arrow(690, 225, 30, 225, S["red"], 3, "eff")
    c += k.text(360, 250, "more effort and the best people go towards the core", 14, S["red"], bold=True)
    c += k.text(360, 275, "\"Supporting\" is a later label; the Reference names core domain and generic subdomains.", 12, G)
    k.save(OUT / "subdomains.svg", 720, 290, c)


def language():
    c = k.text(170, 22, "WITHOUT a shared language", 15, S["red"], bold=True)
    c += k.text(540, 22, "WITH a ubiquitous language", 15, S["green"], bold=True)
    rows = [("Speech", "\"merge the small orders\"", "\"consolidate pallets into a load\""),
            ("Diagram", "MergeJob, Record", "Load, Pallet"),
            ("Code", "combineRecs(r1, r2)", "load.consolidate(pallet)")]
    for i, (lab, bad, good) in enumerate(rows):
        y = 45 + i * 75
        c += k.text(20, y + 30, lab, 14, anchor="start", bold=True)
        c += k.rect(95, y, 170, 46, fill=L["red"], radius=8) + k.text(180, y + 28, bad, 12)
        c += k.rect(420, y, 240, 46, fill=L["green"], radius=8) + k.text(540, y + 28, good, 13, bold=True)
        if i < 2:
            c += k.text(285, y + 64, "translation", 12, S["red"], anchor="start")
            c += k.line(180, y + 46, 180, y + 75, S["red"], 2, dash="5 4")
            c += k.line(540, y + 46, 540, y + 75, S["green"], 3)
    c += k.text(360, 290, "Same words from the meeting to the code: no translation, no lost meaning.", 14, bold=True)
    k.save(OUT / "language.svg", 720, 305, c)


def contexts():
    c = k.text(360, 22, "The word \"shipment\" in three bounded contexts", 16, bold=True)
    c += box(20, 40, 215, 120, "Sales context", ["shipment = an order:", "customer, price,", "promised day"], L["blue"], dash=True)
    c += box(252, 40, 215, 120, "Warehouse context", ["shipment = pallets", "that pass a dock,", "with weight and label"], L["orange"], dash=True)
    c += box(485, 40, 215, 120, "Billing context", ["shipment = one line", "on an invoice:", "amount, tax"], L["green"], dash=True)
    c += k.text(360, 190, "Dashed line = boundary. Inside it, one meaning, kept strict.", 14)
    c += k.text(360, 213, "Across boundaries, translate on purpose. Ask: \"in which context?\"", 14, bold=True)
    k.save(OUT / "contexts.svg", 720, 225, c)


def contextmap():
    c = k.text(360, 22, "Context map of the rebuild (fictional): who depends on whom", 16, bold=True)
    c += box(30, 50, 170, 60, "Sales", [], L["blue"])
    c += box(275, 50, 170, 60, "Planning (core)", [], L["orange"], S["orange"])
    c += box(520, 50, 170, 60, "Warehouse", [], L["blue"])
    c += box(275, 215, 170, 60, "Billing", [], L["green"])
    c += box(520, 215, 170, 70, "Legacy transport", ["system: big ball of mud"], L["grey"], dash=True)
    c += box(30, 215, 170, 60, "Payroll", [], "#fff")
    c += k.arrow(200, 80, 273, 80, k.LINE, 2.5, "m1") + k.text(237, 70, "U → D", 12, bold=True)
    c += k.arrow(445, 80, 518, 80, k.LINE, 2.5, "m2") + k.text(482, 70, "U → D", 12, bold=True)
    c += k.arrow(115, 110, 300, 213, k.LINE, 2.5, "m3") + k.text(175, 175, "U → D", 12, bold=True)
    c += k.rect(470, 132, 120, 40, fill=L["violet"], stroke=S["violet"], radius=6)
    c += k.text(530, 150, "anticorruption", 12, bold=True) + k.text(530, 165, "layer", 12, bold=True)
    c += k.line(590, 213, 560, 172, k.LINE, 2.5)
    c += k.arrow(480, 132, 420, 112, k.LINE, 2.5, "m4")
    c += k.text(625, 200, "U → D", 12, bold=True, anchor="start")
    c += k.text(115, 300, "separate ways: no link", 12, G)
    c += k.text(360, 325, "U = upstream (its changes affect the other), D = downstream.", 13)
    k.save(OUT / "contextmap.svg", 720, 340, c)


def forgetting():
    c = k.axes(70, 220, 680, 30, "days", "what you remember")
    c += k.polyline([(70, 40), (120, 140), (170, 180), (250, 200), (400, 212), (680, 216)], S["red"], 2.5, "6 4")
    c += k.text(500, 205, "no review: fast forgetting", 13, S["red"], bold=True)
    pts = [(70, 40), (130, 120), (130, 45), (230, 95), (230, 45), (400, 75), (400, 45), (680, 62)]
    c += k.polyline(pts, S["green"], 3)
    for x in (130, 230, 400):
        c += k.point(x, 45, S["green"], 5)
    c += k.text(400, 30, "each dot = one review at the right moment", 13, S["green"], bold=True)
    c += k.text(375, 265, "Schematic after Ebbinghaus (1885): a shape, not data.", 12, G)
    k.save(OUT / "forgetting.svg", 720, 275, c)


def loop():
    steps = [("1. Read", "the question"), ("2. Answer", "in your head"), ("3. Turn over", "compare"),
             ("4. Rate", "Again · Hard · Good · Easy")]
    c = ""
    for i, (a, b) in enumerate(steps):
        x = 20 + i * 175
        c += k.rect(x, 30, 150, 70, fill=L["blue"] if i < 3 else L["orange"], radius=10)
        c += k.text(x + 75, 58, a, 15, bold=True) + k.text(x + 75, 82, b, 12)
        if i < 3:
            c += k.arrow(x + 150, 65, x + 173, 65, k.LINE, 2, f"l{i}")
    c += k.curved_arrow(620, 100, 360, 175, 95, 102, G, 2, "lb")
    c += k.text(360, 160, "Anki sets the next date from your rating", 13, G)
    k.save(OUT / "loop.svg", 720, 185, c)


if __name__ == "__main__":
    for f in (hero, subdomains, language, contexts, contextmap, forgetting, loop):
        f()
    print("figures written:", ", ".join(sorted(p.name for p in OUT.glob("*.svg"))))
