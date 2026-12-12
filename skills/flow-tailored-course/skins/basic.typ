// Skin "basic" for the Typst engine (scripts/render_typst.py): the look of skins/basic.css,
// blue titles and links, an orange bar on question titles, boxes with a coloured left border on a
// light tint, bordered tables with a grey header.
//
// One template for two hosts: the command line (render_typst.py, Typst through the `typst` Python
// package) and, later, a claude.ai artifact (typst.ts, WebAssembly). Both prepend the same
// preamble: the two package imports (cmarker, mitex) and `#let cfg = (...)`, the course and its
// layout computed by scripts/layout.py. Nothing here reads a file, the clock or the network.
//
// cfg keys: page (width, height, top, side, bottom, in mm), size (pt), ratio (heading scale),
// leading (em), gap (par, li, box, head, in em), col (mm, text column), compact (bool),
// pitch (mm between writing lines), foot (accent, text, rule, size), labels, meta, toc.
//
// Font: Atkinson Hyperlegible, shipped in assets/fonts (SIL OFL 1.1), for the text; New Computer
// Modern Math, embedded in Typst, for the formulas. Helvetica, the font of basic.css, is not free
// to ship: the PDF would change from one machine to the next.
//
// What the other skins (clean, encre, lisible) will need, phase 2: the same function names
// (course, cover, section, md, callout, zone, keep, qblock, subq, fig, blank, ratings), their
// own colours, font and margins; `lisible` a cream page fill, `encre` rules and symbols instead
// of tints.

#let accent = rgb(cfg.foot.accent)
#let orange = rgb("#ff7f0e")
#let ink = rgb("#222222")
#let grey = rgb("#666666")
#let tints = (
  tip: (rgb("#2ca02c"), rgb("#eef8ee")),
  question: (rgb("#9467bd"), rgb("#f5f0fb")),
  info: (rgb("#8c564b"), rgb("#f7f1ee")),
  warning: (rgb("#ff7f0e"), rgb("#fff3e6")),
  danger: (rgb("#d62728"), rgb("#fdeeee")),
  abstract: (rgb("#1f77b4"), rgb("#eef5fb")),
  example: (rgb("#17becf"), rgb("#eefafb")),
  quote: (rgb("#d63384"), rgb("#fdf0f7")),
  feynman: (rgb("#8a8b16"), rgb("#f8f8e8")),
  companion: (rgb("#7f7f7f"), rgb("#f4f4f4")),
)
#let pt(x) = x * cfg.ratio * 1pt
#let body-height = (cfg.page.height - cfg.page.top - cfg.page.bottom) * 1mm

// ---- page attribution: the section that runs at the top of each page --------------------------

// A page belongs to the last section that started before it, or at its very top.
#let page-map() = {
  let marks = query(<tc-sec>).map(m => (m.value, m.location().position()))
  let total = counter(page).final().first()
  range(1, total + 1).map(p => {
    let s = -1
    for (n, pos) in marks {
      if pos.page < p or (pos.page == p and pos.y < (cfg.page.top + 6) * 1mm) { s = n }
    }
    s
  })
}

#let footer() = context {
  let map = page-map()
  let p = here().page()
  let n = map.at(p - 1)
  let mine = range(map.len()).filter(i => map.at(i) == n)
  let j = mine.position(i => i == p - 1) + 1
  let f = cfg.foot
  // The footer spans the same width on every page, whatever the text column.
  let margin = if n < 0 or n == cfg.cheat { cfg.page.side } else { cfg.text_x }
  set text(size: f.size * 1pt, fill: rgb(f.text))
  pad(x: -(margin - f.inset) * 1mm, {
  line(length: 100%, stroke: 0.5pt + rgb(f.rule))
  v(-0.4em)
  grid(columns: (1fr, auto, 1fr),
    align(left, if n < 0 { cfg.meta.footer } else { cfg.labels.section + " " + str(n) + " · " + cfg.toc.at(n).title }),
    if n >= 0 { link(<toc>, text(fill: rgb(f.accent), cfg.labels.back)) },
    align(right, text(fill: rgb(f.accent),
      if n < 0 { cfg.labels.page + " " + str(j) + "/" + str(mine.len()) }
      else { cfg.labels.section + " " + str(n) + " - " + cfg.labels.page + " " + str(j) + "/" + str(mine.len()) })),
  )})
}

// ---- the document -----------------------------------------------------------------------------

#let course(body) = {
  set document(title: cfg.meta.title, author: (), date: none)
  set page(width: cfg.page.width * 1mm, height: cfg.page.height * 1mm,
    margin: (top: cfg.page.top * 1mm, x: cfg.page.side * 1mm, bottom: cfg.page.bottom * 1mm),
    fill: rgb(cfg.page.fill), footer: footer(), footer-descent: 30%)
  set text(font: "Atkinson Hyperlegible", size: cfg.size * 1pt, fill: ink, lang: cfg.meta.lang,
    hyphenate: false)
  show math.equation: set text(font: "New Computer Modern Math")
  set par(leading: cfg.leading * 1em, spacing: cfg.gap.par * 1em + cfg.leading * 1em, justify: false)
  set list(spacing: cfg.gap.li * 1em + cfg.leading * 1em, indent: 0.4em)
  set enum(spacing: cfg.gap.li * 1em + cfg.leading * 1em, indent: 0.4em)
  set heading(bookmarked: false, outlined: false)
  show heading.where(level: 1): it => it.body
  show heading.where(level: 2): it => block(above: cfg.gap.head * 1em, below: 0.5em, sticky: true,
    text(size: pt(15), fill: accent, weight: "bold", it.body))
  show heading.where(level: 3): it => block(above: cfg.gap.head * 0.75em, below: 0.5em, sticky: true,
    stroke: (left: 4pt + orange), inset: (left: 8pt, y: 1pt),
    text(size: pt(12), fill: rgb("#333333"), weight: "bold", it.body))
  show heading.where(level: 4): it => block(above: 1em, below: 0.4em, sticky: true,
    text(size: pt(11), fill: rgb("#444444"), weight: "bold", it.body))
  show link: it => if type(it.dest) == str { text(fill: accent, it) } else {
    underline(stroke: (paint: accent, thickness: 0.6pt, dash: "dotted"), offset: 2pt, text(fill: accent, it)) }
  set table(stroke: 0.75pt + rgb("#cccccc"), inset: (x: 6pt, y: 3pt),
    fill: (_, y) => if y == 0 { rgb("#f1f1f1") })
  show table: it => block(above: 0.6em, below: 0.8em, it)
  show table: set text(size: pt(9.8))
  body
}

// ---- Markdown, maths, inline markers ----------------------------------------------------------

// LaTeX through mitex; the source is the alt text a PDF/UA reader speaks.
#let mx(block: false, src) = { set math.equation(alt: src); mitex(src, block: block) }

#let blank() = box(width: 40mm, height: 1.1em, baseline: 0.2em, stroke: (bottom: 0.75pt + rgb("#888888")))

#let ratings() = {
  let chip(c, t) = box(stroke: 0.75pt + c, radius: 2pt, inset: (x: 3pt, y: 1.5pt),
    text(size: pt(8.5), weight: "bold", fill: c,
      [#box(width: 0.65em, height: 0.65em, stroke: 0.6pt + c, baseline: 0.05em) #t]))
  let r = cfg.labels.ratings
  box(chip(rgb("#c01f20"), r.again) + h(3pt) + chip(rgb("#b85a00"), r.hard) + h(3pt)
    + chip(rgb("#23801f"), r.good) + h(3pt) + chip(accent, r.easy))
}

// The anchor of a heading (`[text](#slug)`), set by render_typst.py with the slug of render_pdf.py;
// cmarker's own heading labels get a prefix, so they never collide with these.
#let anchor(name) = [#metadata(none) #label(name)]

#let md(s) = cmarker.render(s, math: mx, smart-punctuation: false, label-prefix: "cm-",
  prefix-label-uses: false, scope: (blank: blank, ratings: ratings, anchor: anchor))

// ---- blocks -----------------------------------------------------------------------------------

// Never split body across two pages, unless it is taller than a page (then it flows).
#let nobreak(body) = layout(size => {
  let h = measure(block(width: size.width, body)).height
  block(breakable: h > body-height * 0.95, width: 100%, body)
})

#let zone(h, inside: false) = block(width: 100%, height: h * 1mm, above: 0.3em, below: 0.8em,
  stroke: 0.75pt + rgb("#cccccc"), radius: 3pt, fill: white, clip: true, breakable: false, {
    let n = calc.floor(h / cfg.pitch)
    for i in range(1, n + 1) {
      place(top + left, dy: (i * cfg.pitch - 0.3) * 1mm, line(length: 100%, stroke: 0.3mm + rgb("#e4e4e4")))
    }
  })

#let callout(kind, title, body) = {
  let (bar, tint) = tints.at(kind, default: tints.abstract)
  nobreak(block(width: 100%, fill: tint, stroke: (left: 4pt + bar), inset: (x: 10pt, y: 6pt),
    above: cfg.gap.box * 1em, below: cfg.gap.box * 1em, {
      if title != "" { block(below: 0.4em, strong(title)) }
      if kind == "quote" { emph(body) } else { body }
    }))
}

// A table of the running text overflows the text column into the margins, as in basic.css;
// a table inside a box or on the cheat sheet keeps the column. Never split, unless taller than a page.
#let wide(body) = {
  show table: it => pad(x: -(cfg.text_x - cfg.page.side) * 1mm, block(above: 0.6em, below: 0.8em, nobreak(it)))
  body
}

#let keep(body) = nobreak(body)
#let qblock(body) = nobreak(body)
// Sub-questions "(a) ...": a list without bullets.
#let subq(body) = { set list(marker: none, indent: 0pt, body-indent: 0pt, spacing: 1.1em); body }

#let fig(path, caption) = align(center, nobreak(layout(size => {
  let img = image(path, alt: caption)
  let s = measure(img)
  let k = calc.min(1.0, 0.72 * size.width / s.width, 82mm / s.height)
  block(above: 0.5em, below: 0.9em, {
    image(path, alt: caption, width: s.width * k)
    if caption != "" { v(-0.3em); text(size: pt(9), fill: grey, caption) }
  })
})))

// ---- cover and sections ------------------------------------------------------------------------

#let cover() = {
  let m = cfg.meta
  v(1fr)
  if m.hero != none { align(center, image(m.hero, alt: m.title, width: 100%, height: 66mm, fit: "contain")); v(10pt) }
  text(size: pt(10), fill: grey, weight: "bold", m.kicker)
  block(above: 4pt, below: 6pt, width: 100%, stroke: (bottom: 3pt + accent), inset: (bottom: 6pt),
    text(size: pt(28), fill: accent, weight: "bold", m.title))
  block(below: 12pt, text(size: pt(14), fill: rgb("#444444"), m.subtitle))
  if m.reader != "" {
    block(width: calc.min(cfg.col, 182) * 1mm, fill: rgb("#eef5fb"), stroke: (left: 4pt + accent),
      inset: (x: 12pt, y: 6pt), below: 12pt, md(m.reader))
  }
  [#block(width: 100%, stroke: 0.75pt + rgb("#dddddd"), radius: 5pt, inset: (x: 12pt, y: 8pt), {
    set text(size: pt(9.8))
    heading(level: 1, bookmarked: true, outlined: false, numbering: none,
      text(fill: accent, weight: "bold", size: pt(9.8), cfg.labels.contents))
    for s in cfg.toc {
      grid(columns: (16pt, auto, 1fr), column-gutter: 6pt, row-gutter: 0pt, inset: (y: 2pt),
        text(weight: "bold", fill: accent, str(s.n)),
        link(label("s" + str(s.n)), text(fill: accent, s.title)),
        align(right, text(size: pt(9), fill: rgb("#7f7f7f"), s.function)))
    }
  }) <toc>]
  v(1fr)
}

// One section: a page break (unless chained in compact density), the marker the footer reads,
// the number, the title (a level-1 heading: bookmark and PDF tag), the function, the body.
#let section(n, title, function, newpage: true, cheat: false, body) = {
  if newpage { pagebreak(weak: true) } else { v(9mm, weak: true) }
  [#metadata(n) <tc-sec>]
  let inner = {
    text(size: pt(10), fill: orange, weight: "bold", cfg.labels.section + " " + str(n))
    [#heading(level: 1, bookmarked: true, outlined: true, numbering: _ => str(n) + ".",
      block(width: 100%, above: 2pt, below: 4pt, stroke: (bottom: 3pt + accent), inset: (bottom: 4pt),
        text(size: pt(19), fill: accent, weight: "bold", title))) #label("s" + str(n))]
    if function != "" { block(below: 12pt, text(size: pt(10.5), fill: rgb("#555555"), function)) }
  }
  show heading.where(level: 1): it => it.body
  if cheat {
    // body: an array of parts, one per page break of the source (a page break cannot sit in columns)
    inner
    set text(size: pt(10))
    for (i, part) in body.enumerate() {
      if i > 0 { pagebreak(weak: true) }
      columns(2, gutter: 6mm, part)
    }
  } else {
    // the page margins already make the text column (render_typst.py sets them per section)
    inner
    body
  }
}

// Read by render_typst.py (typst query): the section of every page, and the internal links.
#let report() = context [#metadata((
  pages: page-map(),
  links: query(link).filter(l => type(l.dest) == label).len(),
)) <tc-report>]
