"""Figures of the fractions example course, drawn with the skill's svg_kit (step 5 of SKILL.md).

Run from this folder: python3 figures.py   (writes figures/*.svg next to this file).
`SKILL_SCRIPTS` below is the skill's scripts/ folder: the environment variable SKILL_DIR when set,
otherwise three levels above this folder (the layout of the skill's examples/)."""
import math
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SKILL_SCRIPTS = pathlib.Path(os.environ["SKILL_DIR"]) / "scripts" if os.environ.get("SKILL_DIR") else HERE.parent.parent.parent / "scripts"
sys.path.insert(0, str(SKILL_SCRIPTS))
import svg_kit as k  # noqa: E402

ICI = HERE / "figures"
S, L = k.STRONG, k.LIGHT


def save(name, w, h, body):
    k.save(ICI / name, w, h, body)


def hero():
    c = k.pie(110, 110, 80, 2, 1, L["orange"]) + k.text(110, 215, "1/2 tarte", 16)
    c += k.text(220, 120, "+", 40, S["grey"]) + k.pie(330, 110, 80, 3, 1, L["blue"]) + k.text(330, 215, "1/3 tarte", 16)
    c += k.text(440, 120, "=", 40, S["grey"]) + k.pie(560, 110, 80, 6, 5, L["green"]) + k.text(560, 215, "5/6 tarte", 16, S["green"], bold=True)
    save("hero.svg", 680, 230, c)


def foin():
    w = 120
    c = ""
    for i in range(4):
        fill = L["orange"] if i == 0 else (L["blue"] if i < 3 else "#fff")
        c += k.rect(100 + i * w, 50, w, 46, fill=fill, stroke="#555", stroke_width=2)
    c += k.text(90, 80, "1 botte", 15, anchor="end", bold=True)
    c += k.text(100 + w / 2, 40, "Tonnerre : 1/4", 14, S["orange"], bold=True) + k.text(100 + 2 * w, 40, "Étoile : 2/4", 14, S["blue"], bold=True)
    c += k.text(100 + 3.5 * w, 40, "reste : 1/4", 14, S["grey"])
    c += k.text(340, 135, "1/4 + 2/4 = 3/4 : les parts ont la même taille, on compte les parts", 14, S["grey"])
    c += k.text(340, 165, "Le 4 dit en combien de parts on a coupé : il ne s'additionne pas", 14, S["green"], bold=True)
    save("foin.svg", 680, 185, c)


def barres():
    c = k.split_bar(120, 20, 480, 38, 2, 1, L["orange"], "1/2", 105) + k.split_bar(120, 70, 480, 38, 3, 1, L["blue"], "1/3", 105)
    c += k.text(360, 135, "On découpe tout en sixièmes : même taille de morceau", 14, S["grey"])
    c += k.split_bar(120, 150, 480, 38, 6, 3, L["orange"], "3/6", 105) + k.split_bar(120, 200, 480, 38, 6, 2, L["blue"], "2/6", 105)
    c += k.split_bar(120, 250, 480, 38, 6, 5, L["green"], "5/6", 105)
    save("barres.svg", 640, 300, c)


def droite():
    x = lambda v: 60 + 520 * v
    c = k.number_line(x(0), x(1), 70, ticks=6, labels=("0", "1"))
    for v, lab, coul in ((1 / 3, "1/3 = 2/6", S["blue"]), (1 / 2, "1/2 = 3/6", S["orange"]), (5 / 6, "5/6", S["green"])):
        c += k.point(x(v), 70, coul, label=lab, label_dy=-30)
    c += k.curved_arrow(round(x(1 / 2), 1), 86, round(x(2 / 3), 1), 136, round(x(5 / 6), 1), 86, S["green"])
    c += k.text(x(2 / 3), 150, "+ 2/6 : on avance de deux sixièmes", 13, S["grey"])
    save("droite.svg", 640, 165, c)


def verifier():
    """Notion 3: the result must lie beyond each part (order of magnitude), and 6/12 regroups into 1/2."""
    x = lambda v: 60 + 520 * v
    c = k.number_line(x(0), x(1), 60, ticks=6, labels=("0", "1"))
    c += k.point(x(1 / 2), 60, S["orange"], label="1/2 (déjà mangé)", label_dy=-28)
    c += k.point(x(5 / 6), 60, S["green"], label="5/6 (le résultat)", label_dy=-28)
    c += k.text(x(1 / 3), 105, "le point rouge (2/5) est avant 1/2 : le résultat est faux", 13, S["red"])
    c += k.point(x(2 / 5), 60, S["red"], radius=5)
    c += k.split_bar(120, 135, 480, 34, 12, 6, L["green"], "6/12", 105)
    c += k.split_bar(120, 185, 480, 34, 2, 1, L["green"], "1/2", 105)
    c += k.text(360, 245, "On regroupe les parts par 6 : 6/12 et 1/2 montrent la même quantité", 14, S["grey"])
    save("verifier.svg", 640, 262, c)


def oubli():
    X = lambda j: 60 + j * 17
    Y = lambda p: 30 + (1 - p) * 190
    c = k.axes(60, 220, 590, 30, "jours après la leçon", None) + k.text(20, 125, "souvenir", 13, S["grey"], rotate=-90)
    c += k.polyline([(X(j), Y(math.exp(-j / 2.2))) for j in range(0, 31)], S["red"], 2.5, dash="6 4")
    c += k.text(X(9), Y(0.08) - 8, "sans révision", 13, S["red"], anchor="start")
    revues, stab, pts = [0, 1, 3, 8, 18], [1.6, 4, 9, 22, 60], []
    for i, j0 in enumerate(revues):
        fin = revues[i + 1] if i + 1 < len(revues) else 31
        pts += [(X(j), Y(math.exp(-(j - j0) / stab[i]))) for j in [j0 + u / 4 for u in range(int((fin - j0) * 4) + 1)]]
        if i:
            c += k.point(X(j0), Y(1), S["green"], radius=5, label=f"J{j0}", label_dy=-9, size=12)
    c += k.polyline(pts, S["green"], 2.5)
    c += k.text(X(22), Y(0.78), "avec révisions espacées", 13, S["green"], anchor="start")
    save("oubli.svg", 620, 265, c)


def boucle():
    boutons = [("À revoir", S["red"], "dans 1 min"), ("Difficile", S["orange"], "un peu plus tard"),
               ("Correct", S["green"], "dans quelques jours"), ("Facile", S["blue"], "beaucoup plus tard")]
    box = lambda x, titre, l1, l2: (k.rect(x, 20, 200, 110, fill="#f4f4f4", stroke="#999", radius=10) + k.text(x + 100, 62, titre, 14, bold=True)
                                    + k.text(x + 100, 88, l1, 13, S["grey"]) + k.text(x + 100, 108, l2, 13, S["grey"]))
    c = box(20, "1. Lis la question", "réponds dans ta tête", "ou sur papier") + box(270, "2. Retourne la carte", "compare honnêtement", "avec la réponse")
    c += k.arrow(222, 75, 266, 75, "#555")
    c += k.text(245, 165, "3. Note-toi : Anki choisit quand la carte reviendra", 14, bold=True)
    for i, (lab, coul, quand) in enumerate(boutons):
        x = 20 + i * 118
        c += k.rect(x, 180, 108, 34, fill=coul, stroke=coul, radius=6) + k.text(x + 54, 202, lab, 13, "#fff", bold=True) + k.text(x + 54, 232, quand, 11, S["grey"])
    save("boucle.svg", 490, 245, c)


if __name__ == "__main__":
    hero(); foin(); barres(); droite(); verifier(); oubli(); boucle()
    print("figures :", ", ".join(sorted(p.name for p in ICI.glob("*.svg"))))
    sys.exit(0)
