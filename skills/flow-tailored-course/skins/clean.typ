// Skin "clean" for the Typst engine: the look of skins/clean.css. Ink #1d1d1f, one action blue,
// light grey panels with large radii, hairlines, no shadow. Only the theme lives here; the
// functions are in _common.typ (shared by every skin).
//
// Font: TeX Gyre Heros (GUST Font License). clean.css asks for SF Pro, which only Apple systems
// have and no one may ship; Helvetica, its stated fallback, is the nearest free shape (TeX Gyre
// Heros is its clone). No negative letter spacing (clean.css: -0.01em, tuned for SF Pro): with
// Helvetica's wider shapes it would push the line past 70 characters. Symbols of the box titles:
// Noto Emoji (SIL OFL), monochrome.

#let theme = (
  font: ("TeX Gyre Heros",),
  ink: tok.ink, accent: tok.blue, muted: tok.grey,
  cover: (
    kicker: (size: 11, fill: tok.blue), title: (size: 38, fill: tok.ink), sub: (size: 17, fill: tok.grey),
    reader: (fill: tok.panel, radius: 18pt),
  ),
  toc: (frame: (fill: tok.panel, radius: 18pt), size: 11, head: (size: 13, fill: tok.ink),
    num: tok.blue, link: tok.ink, weight: "bold", function: 9.5, sep: 0.75pt + tok.line, pad: 4pt),
  sec: (num: (size: 11, fill: tok.blue), title: (size: 26, fill: tok.ink),
    function: (size: 12, fill: tok.grey, rule: 0.75pt + tok.line)),
  h2: (size: 15, fill: tok.ink), h3: (size: 12.5, fill: tok.ink),
  qh: (size: 13, bar: 3pt + tok.blue), h4: (size: 11, fill: tok.ink),
  link: it => if type(it.dest) == str { text(fill: tok.blue, it) } else {
    underline(stroke: 0.75pt + (if tok.blue == tok-own.blue { rgb(0, 102, 204, 89) } else { tok.blue.transparentize(65%) }), offset: 2pt, text(fill: tok.blue, it)) },
  table: (stroke: (x, y) => (bottom: if y == 0 { 1.1pt + tok.ink } else { 0.75pt + tok.line }),
    inset: (x: 6pt, y: 4.5pt), fill: none, size: 10.5, head-fill: tok.grey),
  kinds: (
    tip: (title: tok.green, icon: "🧭"),
    question: (title: tok.violet, icon: "🤔"),
    info: (title: tok.brown, icon: "🔗"),
    warning: (title: tok.orange, tint: rgb("#fff6e8"), icon: "⚠"),
    danger: (title: tok.red, tint: rgb("#fdeeee"), icon: "⛔"),
    abstract: (title: tok.blue, icon: "📌"),
    example: (title: tok.cyan, icon: "✏"),
    quote: (title: tok.ink, icon: "💬"),
    feynman: (title: tok.blue, tint: rgb("#eef5fc"), icon: "🗣"),
    companion: (title: tok.grey, icon: "👪"),
  ),
  frame: (kind, k) => (fill: k.at("tint", default: tok.panel), radius: 14pt, inset: (x: 14pt, y: 9pt)),
  icon-gap: 7pt,
  zone: (stroke: 0.75pt + rgb("#d2d2d7"), radius: 11pt, rule: rgb("#ececf0")),
  blank: (width: 42mm, stroke: 0.75pt + rgb("#86868b")),
  chip: (stroke: 0.9pt, radius: 50%, pad: 5pt, size: 9,
    colors: (tok.red, tok.orange, tok.green, tok-own.blue)),
  fig: (width: 0.86, height: 82mm, caption: 10),
  cheat: (size: 10.5, gutter: 7mm),
)
