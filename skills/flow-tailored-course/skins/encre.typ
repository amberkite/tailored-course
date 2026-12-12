// Skin "encre" for the Typst engine: the look of skins/encre.css, black-and-white print on a
// monochrome laser printer. No colour and no tinted fill: black ink, greys for secondary text and
// rules, boxes drawn with rules (one line style per type) and a monochrome symbol. Only the theme
// lives here; the functions are in _common.typ (shared by every skin).
//
// Font: TeX Gyre Heros (GUST Font License), the free clone of Helvetica (encre.css: Helvetica Neue,
// Helvetica). Box symbols (encre.css: Apple Symbols), from the fonts the PDF already holds: Noto
// Emoji (SIL OFL, monochrome) for ⚠ ✖ ☺, New Computer Modern Math (in Typst) for ★ ◆, DejaVu Sans
// Mono (in Typst) for ☞ ✎ ❝; no free font at hand has ⓘ, drawn as an i in a circle.

#let c = (ink: black, grey: rgb("#333333"), soft: rgb("#777777"))
#let sym(s) = text(font: "New Computer Modern Math", s)
#let mono(s) = text(font: "DejaVu Sans Mono", s)
#let circled-i = box(baseline: 0.12em, circle(radius: 0.42em, stroke: 0.6pt + black, inset: 0pt,
  align(center + horizon, text(size: 0.7em, weight: "bold", "i"))))
#let theme = (
  font: ("TeX Gyre Heros",),
  math: 1.02,
  ink: c.ink, accent: c.ink, muted: c.grey,
  cover: (
    kicker: (size: 9.5, fill: c.ink), title: (size: 30, fill: c.ink, rule: 1.9pt + c.ink),
    sub: (size: 14, fill: c.grey), reader: (stroke: (left: 2.25pt + c.ink)),
  ),
  toc: (frame: (stroke: 0.75pt + c.ink), size: 10, head: (size: 11.5, fill: c.ink),
    num: c.ink, link: c.ink, weight: "bold", function: 9, sep: 0.4pt + c.soft),
  sec: (num: (size: 9.5, fill: c.ink), title: (size: 20, fill: c.ink, rule: 1.5pt + c.ink),
    function: (size: 10.5, fill: c.grey)),
  h2: (size: 13.5, fill: c.ink, rule: 0.6pt + c.ink), h3: (size: 11.5, fill: c.ink),
  qh: (size: 11.5, bar: 2.25pt + c.ink), h4: (size: 11, fill: c.ink),
  link: it => if type(it.dest) == str { it } else {
    underline(stroke: (paint: c.ink, thickness: 0.6pt, dash: "dotted"), offset: 2pt, it) },
  table: (stroke: (x, y) => (top: if y == 0 { 1.1pt + c.ink }, bottom: if y == 0 { 0.75pt + c.ink } else { 0.4pt + c.soft }),
    inset: (x: 6pt, y: 3.5pt), fill: none, size: 9.5),
  kinds: (
    tip: (icon: mono("☞"), border: 0.75pt + c.ink),
    question: (icon: "?", border: (paint: c.ink, thickness: 0.75pt, dash: "dashed")),
    info: (icon: circled-i, border: (paint: c.ink, thickness: 1.1pt, dash: "dotted")),
    warning: (icon: "⚠", border: 1.5pt + c.ink),
    danger: (icon: "✖", border: 2.6pt + c.ink),
    abstract: (icon: sym("★"), border: 0.75pt + c.ink, left: 3.75pt + c.ink),
    example: (icon: mono("✎"), border: 0.75pt + c.soft),
    quote: (icon: mono("❝"), border: none, left: 2.25pt + c.ink),
    feynman: (icon: "☺", border: (paint: c.ink, thickness: 1.1pt, dash: "dashed"), left: 3.75pt + c.ink),
    companion: (icon: sym("◆"), border: (paint: c.ink, thickness: 0.75pt, dash: "dotted")),
  ),
  frame: (kind, k) => (inset: (x: 11pt, y: 6pt),
    stroke: (top: k.border, right: k.border, bottom: k.border, left: k.at("left", default: k.border))),
  icon-width: 1.25em, icon-gap: 0pt,
  zone: (stroke: 0.75pt + c.ink, radius: 0pt, rule: rgb("#8a8a8a")),
  blank: (width: 40mm, stroke: 0.75pt + c.ink),
  chip: (stroke: 0.75pt, radius: 0pt, pad: 3.5pt, size: 8.5, colors: (c.ink, c.ink, c.ink, c.ink)),
  fig: (width: 0.8, height: 76mm, caption: 9),
  cheat: (size: 10, gutter: 6mm, rule: 0.4pt + c.soft),
)
