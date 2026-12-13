// Skin "encyclo" for the Typst engine: the look of skins/encyclo.css, a reference encyclopedia. A
// Times face, large serif titles in small capitals, a dark red rule, a dropped capital at the start of
// each section (droplet, in assets/typst-packages), fine boxes on a light paper tint. Only the theme
// lives here, its colours in tokens/encyclo.typ (`tok`, generated from tokens/encyclo.json); the
// functions are in _common.typ (shared by every skin).
//
// Font: TeX Gyre Termes (GUST Font License), the free clone of Times. Box symbols as in encre:
// Noto Emoji (SIL OFL, monochrome), New Computer Modern Math and DejaVu Sans Mono (in Typst).

#let sym(s) = text(font: "New Computer Modern Math", s)
#let mono(s) = text(font: "DejaVu Sans Mono", s)
#let circled-i = box(baseline: 0.12em, circle(radius: 0.42em, stroke: 0.6pt + black, inset: 0pt,
  align(center + horizon, text(size: 0.7em, weight: "bold", "i"))))
#let theme = (
  font: ("TeX Gyre Termes",),
  dropcap: (height: 3, fill: tok.rule, gap: 3pt),
  math: 1.02,
  ink: tok.ink, accent: tok.rule, muted: tok.grey,
  cover: (
    kicker: (size: 10, fill: tok.grey), title: (size: 36, fill: tok.rule, rule: 1.2pt + tok.rule, smallcaps: true),
    sub: (size: 15, fill: tok.grey), reader: (stroke: (left: 1.5pt + tok.rule)),
  ),
  toc: (frame: (stroke: 0.75pt + tok.ink), size: 10, head: (size: 11.5, fill: tok.ink),
    num: tok.ink, link: tok.ink, weight: "bold", function: 9, sep: 0.4pt + tok.soft),
  sec: (num: (size: 10, fill: tok.grey), title: (size: 26, fill: tok.rule, rule: 0.9pt + tok.rule, smallcaps: true),
    function: (size: 10.5, fill: tok.grey)),
  h2: (size: 16, fill: tok.rule, rule: 0.5pt + tok.soft), h3: (size: 13, fill: tok.ink),
  qh: (size: 13, bar: 1.5pt + tok.rule), h4: (size: 12, fill: tok.ink),
  link: it => if type(it.dest) == str { it } else {
    underline(stroke: (paint: tok.ink, thickness: 0.6pt, dash: "dotted"), offset: 2pt, it) },
  table: (stroke: (x, y) => (top: if y == 0 { 1.1pt + tok.ink }, bottom: if y == 0 { 0.75pt + tok.ink } else { 0.4pt + tok.soft }),
    inset: (x: 6pt, y: 3.5pt), fill: none, size: 9.5),
  kinds: (
    tip: (icon: mono("☞"), border: 0.75pt + tok.ink),
    question: (icon: "?", border: (paint: tok.ink, thickness: 0.75pt, dash: "dashed")),
    info: (icon: circled-i, border: (paint: tok.ink, thickness: 1.1pt, dash: "dotted")),
    warning: (icon: "⚠", border: 1.5pt + tok.ink),
    danger: (icon: "✖", border: 2.6pt + tok.rule),
    abstract: (icon: sym("★"), border: 0.75pt + tok.soft, left: 3pt + tok.rule),
    example: (icon: mono("✎"), border: 0.75pt + tok.soft),
    quote: (icon: mono("❝"), border: none, left: 2.25pt + tok.ink),
    feynman: (icon: "☺", border: (paint: tok.ink, thickness: 1.1pt, dash: "dashed"), left: 3.75pt + tok.ink),
    companion: (icon: sym("◆"), border: (paint: tok.ink, thickness: 0.75pt, dash: "dotted")),
  ),
  frame: (kind, k) => (inset: (x: 11pt, y: 6pt), fill: rgb("#f6f2ea"),
    stroke: (top: k.border, right: k.border, bottom: k.border, left: k.at("left", default: k.border))),
  icon-width: 1.25em, icon-gap: 0pt,
  zone: (stroke: 0.75pt + tok.grey, radius: 0pt, rule: rgb("#c9c2b6")),
  blank: (width: 40mm, stroke: 0.75pt + tok.ink),
  chip: (stroke: 0.75pt, radius: 0pt, pad: 3.5pt, size: 8.5, colors: (tok.ink, tok.ink, tok.ink, tok.ink)),
  fig: (width: 0.8, height: 76mm, caption: 9),
  cheat: (size: 10, gutter: 6mm, rule: 0.4pt + tok.soft),
)
