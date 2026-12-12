// Skin "clean" for the Typst engine: the look of skins/clean.css. Ink #1d1d1f, one action blue,
// light grey panels with large radii, hairlines, no shadow. Only the theme lives here; the
// functions are in _common.typ (shared by every skin).
//
// Font: TeX Gyre Heros (GUST Font License). clean.css asks for SF Pro, which only Apple systems
// have and no one may ship; Helvetica, its stated fallback, is the nearest free shape (TeX Gyre
// Heros is its clone). No negative letter spacing (clean.css: -0.01em, tuned for SF Pro): with
// Helvetica's wider shapes it would push the line past 70 characters. Symbols of the box titles:
// Noto Emoji (SIL OFL), monochrome.

#let c = (ink: rgb("#1d1d1f"), blue: rgb("#0066cc"), panel: rgb("#f5f5f7"), line: rgb("#e0e0e0"),
  grey: rgb("#6e6e73"))
#let theme = (
  font: ("TeX Gyre Heros",),
  ink: c.ink, accent: c.blue, muted: c.grey,
  cover: (
    kicker: (size: 11, fill: c.blue), title: (size: 38, fill: c.ink), sub: (size: 17, fill: c.grey),
    reader: (fill: c.panel, radius: 18pt),
  ),
  toc: (frame: (fill: c.panel, radius: 18pt), size: 11, head: (size: 13, fill: c.ink),
    num: c.blue, link: c.ink, weight: "bold", function: 9.5, sep: 0.75pt + c.line, pad: 4pt),
  sec: (num: (size: 11, fill: c.blue), title: (size: 26, fill: c.ink),
    function: (size: 12, fill: c.grey, rule: 0.75pt + c.line)),
  h2: (size: 15, fill: c.ink), h3: (size: 12.5, fill: c.ink),
  qh: (size: 13, bar: 3pt + c.blue), h4: (size: 11, fill: c.ink),
  link: it => if type(it.dest) == str { text(fill: c.blue, it) } else {
    underline(stroke: 0.75pt + rgb(0, 102, 204, 89), offset: 2pt, text(fill: c.blue, it)) },
  table: (stroke: (x, y) => (bottom: if y == 0 { 1.1pt + c.ink } else { 0.75pt + c.line }),
    inset: (x: 6pt, y: 4.5pt), fill: none, size: 10.5, head-fill: c.grey),
  kinds: (
    tip: (title: rgb("#1e7a1e"), icon: "🧭"),
    question: (title: rgb("#6b3fa0"), icon: "🤔"),
    info: (title: rgb("#7a4a3a"), icon: "🔗"),
    warning: (title: rgb("#a3520a"), tint: rgb("#fff6e8"), icon: "⚠"),
    danger: (title: rgb("#b0201f"), tint: rgb("#fdeeee"), icon: "⛔"),
    abstract: (title: c.blue, icon: "📌"),
    example: (title: rgb("#0b6e79"), icon: "✏"),
    quote: (title: c.ink, icon: "💬"),
    feynman: (title: c.blue, tint: rgb("#eef5fc"), icon: "🗣"),
    companion: (title: c.grey, icon: "👪"),
  ),
  frame: (kind, k) => (fill: k.at("tint", default: c.panel), radius: 14pt, inset: (x: 14pt, y: 9pt)),
  icon-gap: 7pt,
  zone: (stroke: 0.75pt + rgb("#d2d2d7"), radius: 11pt, rule: rgb("#ececf0")),
  blank: (width: 42mm, stroke: 0.75pt + rgb("#86868b")),
  chip: (stroke: 0.9pt, radius: 50%, pad: 5pt, size: 9,
    colors: (rgb("#b0201f"), rgb("#a3520a"), rgb("#1e7a1e"), c.blue)),
  fig: (width: 0.86, height: 82mm, caption: 10),
  cheat: (size: 10.5, gutter: 7mm),
)
