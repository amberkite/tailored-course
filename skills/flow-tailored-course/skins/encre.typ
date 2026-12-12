// Skin "encre" for the Typst engine: the look of skins/encre.css, black-and-white print on a
// monochrome laser printer. No colour and no tinted fill: black ink, greys for secondary text and
// rules, boxes drawn with rules (one line style per type) and a monochrome symbol. Only the theme
// lives here, its colours in tokens/encre.typ (`tok`, generated from tokens/encre.json); the functions are in _common.typ (shared by every skin).
//
// Font: TeX Gyre Heros (GUST Font License), the free clone of Helvetica (encre.css: Helvetica Neue,
// Helvetica). Box symbols (encre.css: Apple Symbols), from the fonts the PDF already holds: Noto
// Emoji (SIL OFL, monochrome) for ⚠ ✖ ☺, New Computer Modern Math (in Typst) for ★ ◆, DejaVu Sans
// Mono (in Typst) for ☞ ✎ ❝; no free font at hand has ⓘ, drawn as an i in a circle.

#let sym(s) = text(font: "New Computer Modern Math", s)
#let mono(s) = text(font: "DejaVu Sans Mono", s)
#let circled-i = box(baseline: 0.12em, circle(radius: 0.42em, stroke: 0.6pt + black, inset: 0pt,
  align(center + horizon, text(size: 0.7em, weight: "bold", "i"))))
#let theme = (
  font: ("TeX Gyre Heros",),
  math: 1.02,
  ink: tok.ink, accent: tok.ink, muted: tok.grey,
  cover: (
    kicker: (size: 9.5, fill: tok.ink), title: (size: 30, fill: tok.ink, rule: 1.9pt + tok.ink),
    sub: (size: 14, fill: tok.grey), reader: (stroke: (left: 2.25pt + tok.ink)),
  ),
  toc: (frame: (stroke: 0.75pt + tok.ink), size: 10, head: (size: 11.5, fill: tok.ink),
    num: tok.ink, link: tok.ink, weight: "bold", function: 9, sep: 0.4pt + tok.soft),
  sec: (num: (size: 9.5, fill: tok.ink), title: (size: 20, fill: tok.ink, rule: 1.5pt + tok.ink),
    function: (size: 10.5, fill: tok.grey)),
  h2: (size: 13.5, fill: tok.ink, rule: 0.6pt + tok.ink), h3: (size: 11.5, fill: tok.ink),
  qh: (size: 11.5, bar: 2.25pt + tok.ink), h4: (size: 11, fill: tok.ink),
  link: it => if type(it.dest) == str { it } else {
    underline(stroke: (paint: tok.ink, thickness: 0.6pt, dash: "dotted"), offset: 2pt, it) },
  table: (stroke: (x, y) => (top: if y == 0 { 1.1pt + tok.ink }, bottom: if y == 0 { 0.75pt + tok.ink } else { 0.4pt + tok.soft }),
    inset: (x: 6pt, y: 3.5pt), fill: none, size: 9.5),
  kinds: (
    tip: (icon: mono("☞"), border: 0.75pt + tok.ink),
    question: (icon: "?", border: (paint: tok.ink, thickness: 0.75pt, dash: "dashed")),
    info: (icon: circled-i, border: (paint: tok.ink, thickness: 1.1pt, dash: "dotted")),
    warning: (icon: "⚠", border: 1.5pt + tok.ink),
    danger: (icon: "✖", border: 2.6pt + tok.ink),
    abstract: (icon: sym("★"), border: 0.75pt + tok.ink, left: 3.75pt + tok.ink),
    example: (icon: mono("✎"), border: 0.75pt + tok.soft),
    quote: (icon: mono("❝"), border: none, left: 2.25pt + tok.ink),
    feynman: (icon: "☺", border: (paint: tok.ink, thickness: 1.1pt, dash: "dashed"), left: 3.75pt + tok.ink),
    companion: (icon: sym("◆"), border: (paint: tok.ink, thickness: 0.75pt, dash: "dotted")),
  ),
  frame: (kind, k) => (inset: (x: 11pt, y: 6pt),
    stroke: (top: k.border, right: k.border, bottom: k.border, left: k.at("left", default: k.border))),
  icon-width: 1.25em, icon-gap: 0pt,
  zone: (stroke: 0.75pt + tok.ink, radius: 0pt, rule: rgb("#8a8a8a")),
  blank: (width: 40mm, stroke: 0.75pt + tok.ink),
  chip: (stroke: 0.75pt, radius: 0pt, pad: 3.5pt, size: 8.5, colors: (tok.ink, tok.ink, tok.ink, tok.ink)),
  fig: (width: 0.8, height: 76mm, caption: 9),
  cheat: (size: 10, gutter: 6mm, rule: 0.4pt + tok.soft),
)
