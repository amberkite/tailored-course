"""Figure of the skins showcase, drawn with the skill's svg_kit.

Run from anywhere: python3 figures.py   (writes figures/slope.svg next to this file).
The figure carries its meaning by position and by labels, not by colour alone, so it stays
readable in the `encre` skin, which prints it in greys."""
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SKILL_SCRIPTS = pathlib.Path(os.environ["SKILL_DIR"]) / "scripts" if os.environ.get("SKILL_DIR") else HERE.parent.parent / "scripts"
sys.path.insert(0, str(SKILL_SCRIPTS))
import svg_kit as k  # noqa: E402

S = k.STRONG


def slope():
    # Frame: x from 0 to 6, y from 0 to 6; one unit = 60 px; origin at (80, 400).
    X = lambda v: 80 + 60 * v
    Y = lambda v: 400 - 60 * v
    c = k.axes(X(0), Y(0), X(6.4), Y(6.2), ylabel="kilometres")
    c += k.text((X(0) + X(6.4)) / 2, Y(0) + 42, "hours walked", 13, S["grey"])
    for v in range(1, 7):
        c += k.line(X(v), Y(0) - 5, X(v), Y(0) + 5, "#999", 1.5) + k.text(X(v), Y(0) + 20, v, 12, "#555")
        c += k.line(X(0) - 5, Y(v), X(0) + 5, Y(v), "#999", 1.5) + k.text(X(0) - 12, Y(v) + 4, v, 12, "#555", anchor="end")
    c += k.polyline([(X(0), Y(1)), (X(6), Y(5))], S["blue"], 3)
    c += k.line(X(1.5), Y(2), X(4.5), Y(2), S["orange"], 3, dash="7 5")
    c += k.line(X(4.5), Y(2), X(4.5), Y(4), S["green"], 3)
    c += k.point(X(1.5), Y(2), S["blue"], 6) + k.point(X(4.5), Y(4), S["blue"], 6)
    c += k.text(X(3), Y(2) + 24, "run: 3 hours", 14, "#8a4a00", bold=True)
    c += k.text(X(4.5) + 12, Y(3) + 5, "rise: 2 km", 14, "#1d6b2c", anchor="start", bold=True)
    c += k.text(X(4.9), Y(5.3), "slope = rise / run = 2/3", 15, "#222", bold=True)
    k.save(HERE / "figures" / "slope.svg", 500, 455, c)


if __name__ == "__main__":
    slope()
    print("written: figures/slope.svg")
