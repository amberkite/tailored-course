// Skin "basic" for the Typst engine: the look of skins/basic.css. Blue titles and links, an orange
// bar on question titles, boxes with a coloured left border on a light tint, bordered tables with
// a grey header. Only the theme lives here; the functions are in _common.typ (shared by every skin).
//
// Font: TeX Gyre Heros (GUST Font License), the free clone of Helvetica, the font of basic.css;
// shipped in assets/fonts. Symbols of the box titles: Noto Emoji (SIL OFL), monochrome.

#let theme = (
  font: ("TeX Gyre Heros",),
  ink: tok.ink, accent: tok.blue, muted: tok.grey,
  cover: (
    kicker: (size: 10, fill: tok.grey), title: (size: 28, fill: tok.blue, rule: 3pt + tok.blue),
    sub: (size: 14, fill: rgb("#444444")),
    reader: (fill: rgb("#eef5fb"), stroke: (left: 4pt + tok.blue)),
  ),
  toc: (frame: (stroke: 0.75pt + rgb("#dddddd"), radius: 5pt), size: 9.8, head: (size: 9.8, fill: tok.blue),
    num: tok.blue, link: tok.blue, function: 9),
  sec: (num: (size: 10, fill: tok.orange), title: (size: 19, fill: tok.blue, rule: 3pt + tok.blue),
    function: (size: 10.5, fill: rgb("#555555"))),
  h2: (size: 15, fill: tok.blue), h3: (size: 12, fill: rgb("#333333"), bar: 4pt + tok.orange),
  qh: (size: 12, bar: 4pt + tok.orange), h4: (size: 11, fill: rgb("#444444")),
  link: it => if type(it.dest) == str { text(fill: tok.blue, it) } else {
    underline(stroke: (paint: tok.blue, thickness: 0.6pt, dash: "dotted"), offset: 2pt, text(fill: tok.blue, it)) },
  table: (stroke: 0.75pt + tok.line, inset: (x: 6pt, y: 3pt), fill: (_, y) => if y == 0 { rgb("#f1f1f1") }, size: 9.8),
  kinds: (
    tip: (bar: tok.green, tint: rgb("#eef8ee"), icon: "🧭"),
    question: (bar: tok.violet, tint: rgb("#f5f0fb"), icon: "🤔"),
    info: (bar: tok.brown, tint: rgb("#f7f1ee"), icon: "🔗"),
    warning: (bar: tok.orange, tint: rgb("#fff3e6"), icon: "⚠"),
    danger: (bar: tok.red, tint: rgb("#fdeeee"), icon: "⛔"),
    abstract: (bar: tok.blue, tint: rgb("#eef5fb"), icon: "📌"),
    example: (bar: tok.cyan, tint: rgb("#eefafb"), icon: "✏"),
    quote: (bar: tok.pink, tint: rgb("#fdf0f7"), icon: "💬"),
    feynman: (bar: tok.olive, tint: rgb("#f8f8e8"), icon: "🗣"),
    companion: (bar: rgb("#7f7f7f"), tint: rgb("#f4f4f4"), icon: "👪"),
  ),
  frame: (kind, k) => (fill: k.tint, stroke: (left: 4pt + k.bar)),
  quote-italic: true,
  zone: (stroke: 0.75pt + tok.line, radius: 3pt, rule: rgb("#e4e4e4")),
  blank: (width: 40mm, stroke: 0.75pt + rgb("#888888")),
  chip: (stroke: 0.75pt, radius: 2pt, pad: 3pt, size: 8.5,
    colors: (rgb("#c01f20"), rgb("#b85a00"), rgb("#23801f"), tok-own.blue)),
  fig: (width: 0.72, height: 82mm, caption: 9),
  cheat: (size: 10, gutter: 6mm),
)
