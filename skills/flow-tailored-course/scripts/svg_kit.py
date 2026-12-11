#!/usr/bin/env python3
"""Dependency-free SVG helpers for course figures (Tableau 20 palette).

Self-contained script: standard library only, no import from any other skill or project.

Import it from a figure script (`sys.path.insert(0, <scripts dir>)`, then `import svg_kit as k`):

    body = k.rect(10, 10, 200, 40, fill=k.LIGHT["blue"]) + k.text(110, 36, "Hello", bold=True)
    k.save("figures/hello.svg", 220, 60, body)

Every helper returns an SVG fragment (a string); `save` wraps fragments in an <svg> document.

    python3 svg_kit.py --autotest     writes 3 figures to a temporary folder and checks they are valid XML

Exit codes: 0 success, 1 failed autotest.
"""
import math
import pathlib
import sys
import tempfile
import xml.etree.ElementTree as ET

# Tableau 20: the ten strong colours and their light tints.
STRONG = {"blue": "#1f77b4", "orange": "#ff7f0e", "green": "#2ca02c", "red": "#d62728", "violet": "#9467bd",
          "brown": "#8c564b", "pink": "#e377c2", "grey": "#7f7f7f", "olive": "#bcbd22", "cyan": "#17becf"}
LIGHT = {"blue": "#aec7e8", "orange": "#ffbb78", "green": "#98df8a", "red": "#ff9896", "violet": "#c5b0d5",
         "brown": "#c49c94", "pink": "#f7b6d2", "grey": "#c7c7c7", "olive": "#dbdb8d", "cyan": "#9edae5"}
INK, LINE = "#222", "#555"
FONT = 'font-family="Helvetica, Arial, sans-serif"'


def save(path, width, height, body):
    """Write an SVG file (parent folders created) and return its path."""
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
                    f'width="{width}" height="{height}">{body}</svg>', encoding="utf-8")
    return path


def text(x, y, s, size=14, color=INK, anchor="middle", bold=False, rotate=None):
    """A text label; `anchor` is start, middle or end; `rotate` in degrees around (x, y)."""
    rot = f' transform="rotate({rotate} {x} {y})"' if rotate is not None else ""
    weight = ' font-weight="bold"' if bold else ""
    s = str(s).replace("&", "&amp;").replace("<", "&lt;")
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" fill="{color}" text-anchor="{anchor}"{weight}{rot}>{s}</text>'


def rect(x, y, w, h, fill="#fff", stroke=LINE, stroke_width=1.5, radius=0):
    """A rectangle; `fill="none"` for an outline."""
    r = f' rx="{radius}"' if radius else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}"{r} fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>'


def line(x1, y1, x2, y2, color=LINE, width=2, dash=None, marker=None):
    """A line; `marker` is a marker id from `arrow_marker`."""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    m = f' marker-end="url(#{marker})"' if marker else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"{d}{m}/>'


def arrow_marker(marker_id="arrow", color=LINE):
    """The <defs> block of an arrowhead; put it once in the body, reference it with `marker=marker_id`."""
    return (f'<defs><marker id="{marker_id}" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">'
            f'<path d="M0,0 L8,4 L0,8 Z" fill="{color}"/></marker></defs>')


def arrow(x1, y1, x2, y2, color=LINE, width=2, marker_id="arrow"):
    """A straight arrow with its own marker definition."""
    return arrow_marker(marker_id, color) + line(x1, y1, x2, y2, color, width, marker=marker_id)


def curved_arrow(x1, y1, cx, cy, x2, y2, color=LINE, width=2, marker_id="arrow"):
    """A quadratic-curve arrow from (x1, y1) to (x2, y2) bent towards (cx, cy)."""
    return (arrow_marker(marker_id, color) +
            f'<path d="M{x1},{y1} Q{cx},{cy} {x2},{y2}" fill="none" stroke="{color}" stroke-width="{width}" marker-end="url(#{marker_id})"/>')


def split_bar(x, y, width, height, parts, filled, color, label=None, label_x=None):
    """A bar cut into `parts` equal cells, the first `filled` coloured (fractions, shares)."""
    w, s = width / parts, ""
    for k in range(parts):
        s += rect(round(x + k * w, 1), y, round(w, 1), height, fill=color if k < filled else "#fff")
    if label is not None:
        s += text(label_x if label_x is not None else x - 15, y + height * 0.65, label, 15, anchor="end", bold=True)
    return s


def number_line(x0, x1, y, ticks=None, labels=None, color="#333"):
    """A horizontal axis from x0 to x1 with `ticks` evenly spaced marks and optional end labels (a pair)."""
    s = line(x0, y, x1, y, color, 2)
    for k in range(ticks + 1 if ticks else 0):
        x = x0 + (x1 - x0) * k / ticks
        s += line(round(x, 1), y - 8, round(x, 1), y + 8, "#999", 1.5)
    if labels:
        s += text(x0, y + 30, labels[0], 15) + text(x1, y + 30, labels[1], 15)
    return s


def point(x, y, color=STRONG["blue"], radius=7, label=None, label_dy=-30, size=14):
    """A dot, with an optional bold label above (negative dy) or below it."""
    s = f'<circle cx="{round(x, 1)}" cy="{y}" r="{radius}" fill="{color}"/>'
    if label is not None:
        s += text(round(x, 1), y + label_dy, label, size, color, bold=True)
    return s


def axes(x0, y0, x1, y1, xlabel=None, ylabel=None, color="#333"):
    """A Cartesian frame: x axis along the bottom (y0), y axis up the left (x0 to y1), with optional titles."""
    s = line(x0, y0, x1, y0, color, 1.5) + line(x0, y0, x0, y1, color, 1.5)
    if xlabel:
        s += text((x0 + x1) / 2, y0 + 30, xlabel, 13, STRONG["grey"])
    if ylabel:
        mid = (y0 + y1) / 2
        s += text(x0 - 40, mid, ylabel, 13, STRONG["grey"], rotate=-90)
    return s


def polyline(points, color=STRONG["blue"], width=2.5, dash=None):
    """A polyline through (x, y) pairs."""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{width}"{d}/>'


def pie(cx, cy, r, parts, filled, color):
    """A circle cut into `parts` equal slices, the first `filled` coloured."""
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" stroke="{LINE}" stroke-width="2"/>'
    for k in range(parts):
        a0, a1 = -math.pi / 2 + 2 * math.pi * k / parts, -math.pi / 2 + 2 * math.pi * (k + 1) / parts
        x0, y0, x1, y1 = cx + r * math.cos(a0), cy + r * math.sin(a0), cx + r * math.cos(a1), cy + r * math.sin(a1)
        fill = color if k < filled else "#fff"
        large = 1 if a1 - a0 > math.pi else 0
        s += (f'<path d="M{cx},{cy} L{x0:.1f},{y0:.1f} A{r},{r} 0 {large},1 {x1:.1f},{y1:.1f} Z" '
              f'fill="{fill}" stroke="{LINE}" stroke-width="2"/>')
    return s


def autotest():
    bad = []
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        files = [
            save(d / "pie.svg", 340, 230, pie(110, 110, 80, 3, 1, LIGHT["blue"]) + text(110, 215, "1/3", 16)
                 + pie(250, 110, 80, 6, 5, LIGHT["green"]) + text(250, 215, "5/6", 16, STRONG["green"], bold=True)),
            save(d / "bars.svg", 640, 120,
                 split_bar(120, 20, 480, 38, 2, 1, LIGHT["orange"], "1/2")
                 + split_bar(120, 70, 480, 38, 6, 3, LIGHT["orange"], "3/6")),
            save(d / "line.svg", 640, 150,
                 number_line(60, 580, 70, ticks=6, labels=("0", "1")) + point(60 + 520 / 3, 70, STRONG["blue"], label="1/3")
                 + curved_arrow(320, 52, 450, 10, 494, 52, STRONG["green"]) + arrow(60, 130, 200, 130)
                 + axes(60, 140, 300, 100, "x", "y") + polyline([(60, 140), (120, 120), (200, 110)], STRONG["red"], dash="6 4")
                 + rect(300, 100, 40, 20, fill=LIGHT["violet"], radius=4)),
        ]
        for f in files:
            try:
                root = ET.fromstring(f.read_text(encoding="utf-8"))
                if not root.tag.endswith("svg"):
                    bad.append(f"{f.name}: root is not <svg>")
            except ET.ParseError as e:
                bad.append(f"{f.name}: invalid XML ({e})")
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print("autotest: ok (3 figures, valid XML)")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1:] == ["--autotest"]:
        return autotest()
    print(__doc__)
    return 0 if len(sys.argv) == 1 else 2


if __name__ == "__main__":
    sys.exit(main())
