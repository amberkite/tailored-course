// Skin "lisible" for the Typst engine: the look of skins/lisible.css, for children, struggling
// readers and readers with dyslexia (British Dyslexia Association style guide): a cream page,
// 13 pt, line height 1.5, slightly wider letter and word spacing, emphasis in bold only, tinted
// boxes with a wide coloured bar and rounded corners. Only the theme lives here; the functions are
// in _common.typ (shared by every skin).
//
// Font: Atkinson Hyperlegible (SIL OFL), shipped in assets/fonts, as in lisible.css. Symbols of
// the box titles: Noto Emoji (SIL OFL), monochrome.

#let c = (ink: rgb("#1c1c1c"), accent: rgb("#1d4f91"), panel: rgb("#fffdf6"), line: rgb("#d8cda9"),
  grey: rgb("#4a4a4a"))
#let theme = (
  font: ("Atkinson Hyperlegible",), tracking: 0.02em, spacing: 100% + 0.12em, emph-bold: true,
  markers: ("\u{2022}", "\u{2013}", "\u{2022}"),  // disc, dash: Atkinson Hyperlegible has no white bullet
  math: 1.08,
  ink: c.ink, accent: c.accent, muted: c.grey,
  cover: (
    kicker: (size: 12, fill: c.accent), title: (size: 32, fill: c.ink), sub: (size: 16, fill: c.grey),
    reader: (fill: c.panel, stroke: 1.1pt + c.line, radius: 12pt),
  ),
  toc: (frame: (fill: c.panel, stroke: 1.1pt + c.line, radius: 12pt), size: 12, head: (size: 15, fill: c.ink),
    num: c.accent, link: c.ink, weight: "bold", function: 10.5, sep: 0.75pt + c.line, pad: 4pt),
  sec: (num: (size: 12, fill: c.accent), title: (size: 24, fill: c.ink),
    function: (size: 13, fill: c.grey, rule: 1.5pt + c.line)),
  h2: (size: 17, fill: c.ink), h3: (size: 15, fill: c.ink),
  qh: (size: 15, bar: 3.75pt + c.accent), h4: (size: 13, fill: c.ink),
  link: it => text(fill: c.accent, weight: "bold", it),
  table: (stroke: (x, y) => (bottom: if y == 0 { 1.5pt + c.ink } else { 0.75pt + c.line }),
    inset: (x: 7pt, y: 5pt), fill: c.panel, size: 12),
  kinds: (
    tip: (bar: rgb("#1d6b2c"), tint: rgb("#eaf4e6"), title: rgb("#1d6b2c"), icon: "🧭"),
    question: (bar: rgb("#5b3591"), tint: rgb("#efe9f6"), title: rgb("#5b3591"), icon: "🤔"),
    info: (bar: rgb("#6b4231"), tint: rgb("#f4ece3"), title: rgb("#6b4231"), icon: "🔗"),
    warning: (bar: rgb("#8a4b00"), tint: rgb("#fbecd2"), title: rgb("#8a4b00"), icon: "⚠"),
    danger: (bar: rgb("#a01d1d"), tint: rgb("#f8e1dc"), title: rgb("#a01d1d"), icon: "⛔"),
    abstract: (bar: c.accent, tint: rgb("#e5edf6"), title: c.accent, icon: "📌"),
    example: (bar: rgb("#0b5f69"), tint: rgb("#e3f1f0"), title: rgb("#0b5f69"), icon: "✏"),
    quote: (bar: c.grey, tint: rgb("#f1ede2"), title: c.ink, icon: "💬"),
    feynman: (bar: c.accent, tint: rgb("#e5edf6"), title: c.accent, icon: "🗣"),
    companion: (bar: c.grey, tint: rgb("#efebe0"), title: c.grey, icon: "👪"),
  ),
  frame: (kind, k) => (fill: k.tint, stroke: (left: 4.5pt + k.bar), radius: 8pt, inset: (x: 12pt, y: 8pt)),
  callout-title: 13.5, icon-gap: 8pt,
  zone: (stroke: 1.1pt + rgb("#b9ae8c"), radius: 8pt, rule: rgb("#cfc7ad")),
  blank: (width: 44mm, stroke: 1.1pt + rgb("#555555")),
  chip: (stroke: 1.1pt, radius: 50%, pad: 6pt, size: 10.5, fill: white,
    colors: (rgb("#a01d1d"), rgb("#8a4b00"), rgb("#1d6b2c"), c.accent)),
  fig: (width: 0.9, height: 70mm, caption: 12),
  cheat: (size: 12, gutter: 8mm),
)
