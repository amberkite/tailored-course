// Skin "lisible" for the Typst engine: the look of skins/lisible.css, for children, struggling
// readers and readers with dyslexia (British Dyslexia Association style guide): a cream page,
// 13 pt, line height 1.5, slightly wider letter and word spacing, emphasis in bold only, tinted
// boxes with a wide coloured bar and rounded corners. Only the theme lives here; the functions are
// in _common.typ (shared by every skin).
//
// Font: Atkinson Hyperlegible (SIL OFL), shipped in assets/fonts, as in lisible.css. Symbols of
// the box titles: Noto Emoji (SIL OFL), monochrome.

#let theme = (
  font: ("Atkinson Hyperlegible",), tracking: 0.02em, spacing: 100% + 0.12em, emph-bold: true,
  markers: ("\u{2022}", "\u{2013}", "\u{2022}"),  // disc, dash: Atkinson Hyperlegible has no white bullet
  math: 1.08,
  ink: tok.ink, accent: tok.accent, muted: tok.grey,
  cover: (
    kicker: (size: 12, fill: tok.accent), title: (size: 32, fill: tok.ink), sub: (size: 16, fill: tok.grey),
    reader: (fill: tok.panel, stroke: 1.1pt + tok.line, radius: 12pt),
  ),
  toc: (frame: (fill: tok.panel, stroke: 1.1pt + tok.line, radius: 12pt), size: 12, head: (size: 15, fill: tok.ink),
    num: tok.accent, link: tok.ink, weight: "bold", function: 10.5, sep: 0.75pt + tok.line, pad: 4pt),
  sec: (num: (size: 12, fill: tok.accent), title: (size: 24, fill: tok.ink),
    function: (size: 13, fill: tok.grey, rule: 1.5pt + tok.line)),
  h2: (size: 17, fill: tok.ink), h3: (size: 15, fill: tok.ink),
  qh: (size: 15, bar: 3.75pt + tok.accent), h4: (size: 13, fill: tok.ink),
  link: it => text(fill: tok.accent, weight: "bold", it),
  table: (stroke: (x, y) => (bottom: if y == 0 { 1.5pt + tok.ink } else { 0.75pt + tok.line }),
    inset: (x: 7pt, y: 5pt), fill: tok.panel, size: 12),
  kinds: (
    tip: (bar: tok.green, tint: rgb("#eaf4e6"), title: tok.green, icon: "🧭"),
    question: (bar: tok.violet, tint: rgb("#efe9f6"), title: tok.violet, icon: "🤔"),
    info: (bar: tok.brown, tint: rgb("#f4ece3"), title: tok.brown, icon: "🔗"),
    warning: (bar: tok.orange, tint: rgb("#fbecd2"), title: tok.orange, icon: "⚠"),
    danger: (bar: tok.red, tint: rgb("#f8e1dc"), title: tok.red, icon: "⛔"),
    abstract: (bar: tok.accent, tint: rgb("#e5edf6"), title: tok.accent, icon: "📌"),
    example: (bar: tok.cyan, tint: rgb("#e3f1f0"), title: tok.cyan, icon: "✏"),
    quote: (bar: tok.grey, tint: rgb("#f1ede2"), title: tok.ink, icon: "💬"),
    feynman: (bar: tok.accent, tint: rgb("#e5edf6"), title: tok.accent, icon: "🗣"),
    companion: (bar: tok.grey, tint: rgb("#efebe0"), title: tok.grey, icon: "👪"),
  ),
  frame: (kind, k) => (fill: k.tint, stroke: (left: 4.5pt + k.bar), radius: 8pt, inset: (x: 12pt, y: 8pt)),
  callout-title: 13.5, icon-gap: 8pt,
  zone: (stroke: 1.1pt + rgb("#b9ae8c"), radius: 8pt, rule: rgb("#cfc7ad")),
  blank: (width: 44mm, stroke: 1.1pt + rgb("#555555")),
  chip: (stroke: 1.1pt, radius: 50%, pad: 6pt, size: 10.5, fill: white,
    colors: (tok.red, tok.orange, tok.green, tok-own.accent)),
  fig: (width: 0.9, height: 70mm, caption: 12),
  cheat: (size: 12, gutter: 8mm),
)
