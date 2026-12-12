// Skin "basic" for the Typst engine: the look of skins/basic.css. Blue titles and links, an orange
// bar on question titles, boxes with a coloured left border on a light tint, bordered tables with
// a grey header. Only the theme lives here; the functions are in _common.typ (shared by every skin).
//
// Font: TeX Gyre Heros (GUST Font License), the free clone of Helvetica, the font of basic.css;
// shipped in assets/fonts. Symbols of the box titles: Noto Emoji (SIL OFL), monochrome.

#let c = (blue: rgb("#1f77b4"), orange: rgb("#ff7f0e"), ink: rgb("#222222"), grey: rgb("#666666"))
#let theme = (
  font: ("TeX Gyre Heros",),
  ink: c.ink, accent: c.blue, muted: c.grey,
  cover: (
    kicker: (size: 10, fill: c.grey), title: (size: 28, fill: c.blue, rule: 3pt + c.blue),
    sub: (size: 14, fill: rgb("#444444")),
    reader: (fill: rgb("#eef5fb"), stroke: (left: 4pt + c.blue)),
  ),
  toc: (frame: (stroke: 0.75pt + rgb("#dddddd"), radius: 5pt), size: 9.8, head: (size: 9.8, fill: c.blue),
    num: c.blue, link: c.blue, function: 9),
  sec: (num: (size: 10, fill: c.orange), title: (size: 19, fill: c.blue, rule: 3pt + c.blue),
    function: (size: 10.5, fill: rgb("#555555"))),
  h2: (size: 15, fill: c.blue), h3: (size: 12, fill: rgb("#333333"), bar: 4pt + c.orange),
  qh: (size: 12, bar: 4pt + c.orange), h4: (size: 11, fill: rgb("#444444")),
  link: it => if type(it.dest) == str { text(fill: c.blue, it) } else {
    underline(stroke: (paint: c.blue, thickness: 0.6pt, dash: "dotted"), offset: 2pt, text(fill: c.blue, it)) },
  table: (stroke: 0.75pt + rgb("#cccccc"), inset: (x: 6pt, y: 3pt), fill: (_, y) => if y == 0 { rgb("#f1f1f1") }, size: 9.8),
  kinds: (
    tip: (bar: rgb("#2ca02c"), tint: rgb("#eef8ee"), icon: "🧭"),
    question: (bar: rgb("#9467bd"), tint: rgb("#f5f0fb"), icon: "🤔"),
    info: (bar: rgb("#8c564b"), tint: rgb("#f7f1ee"), icon: "🔗"),
    warning: (bar: c.orange, tint: rgb("#fff3e6"), icon: "⚠"),
    danger: (bar: rgb("#d62728"), tint: rgb("#fdeeee"), icon: "⛔"),
    abstract: (bar: c.blue, tint: rgb("#eef5fb"), icon: "📌"),
    example: (bar: rgb("#17becf"), tint: rgb("#eefafb"), icon: "✏"),
    quote: (bar: rgb("#d63384"), tint: rgb("#fdf0f7"), icon: "💬"),
    feynman: (bar: rgb("#8a8b16"), tint: rgb("#f8f8e8"), icon: "🗣"),
    companion: (bar: rgb("#7f7f7f"), tint: rgb("#f4f4f4"), icon: "👪"),
  ),
  frame: (kind, k) => (fill: k.tint, stroke: (left: 4pt + k.bar)),
  quote-italic: true,
  zone: (stroke: 0.75pt + rgb("#cccccc"), radius: 3pt, rule: rgb("#e4e4e4")),
  blank: (width: 40mm, stroke: 0.75pt + rgb("#888888")),
  chip: (stroke: 0.75pt, radius: 2pt, pad: 3pt, size: 8.5,
    colors: (rgb("#c01f20"), rgb("#b85a00"), rgb("#23801f"), c.blue)),
  fig: (width: 0.72, height: 82mm, caption: 9),
  cheat: (size: 10, gutter: 6mm),
)
