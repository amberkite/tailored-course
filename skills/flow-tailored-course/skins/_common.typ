// Shared part of the Typst skins (scripts/render_typst.py): the functions every skin template
// calls, written once. A skin (basic.typ, clean.typ, encre.typ, lisible.typ) only declares
// `#let theme = (...)`: its fonts, colours, sizes and the few closures where the drawing differs
// (callout frame, table rules). render_typst.py writes the skin, then this file, after the preamble
// (the cmarker and mitex imports and `#let cfg = (...)`, the course and its layout from layout.py).
//
// One template for two hosts: the command line (the `typst` Python package) and, later, a claude.ai
// artifact (typst.ts). Nothing here reads a file, the clock or the network.
//
// cfg keys: page (width, height, top, side, bottom, fill, in mm), size (pt), ratio (scale of the
// skin's point sizes), line (top, bottom: the CSS line box around the baseline, em), gap (par, li, box, head, in em), col (mm, text column),
// compact, figwide (mm, the most a wide figure may be high), pitch (mm between writing lines),
// foot (accent, text, rule, size, inset), labels, meta (its footer, when not empty, stands at the
// left of every page's footer),
// toc, cheat, text_x.
//
// theme sizes are the point sizes of the skin's stylesheet (skins/<name>.css), scaled by cfg.ratio (pt()).
//
// PDF/UA-1: the footer is a page artifact, so it carries no link (Typst refuses a link in an
// artifact); the bookmarks and the contents on the cover lead to each section.

// At 10 and 10.5 pt (cfg.size under 12) a text already at or under the running size keeps its size and a
// larger one never goes under it: layout.scaled_size(), the same rule as the stylesheets.
#let pt(x) = if cfg.ratio < 1 and cfg.size < 12 {
  (if x <= cfg.size { x } else { calc.max(cfg.size, x * cfg.ratio) }) * 1pt
} else { x * cfg.ratio * 1pt }
#let body-height = (cfg.page.height - cfg.page.top - cfg.page.bottom) * 1mm
#let accent = theme.accent
// The arrows of the automatic links (→ answer, ← statement) are missing from Atkinson Hyperlegible and
// Noto Emoji: DejaVu Sans Mono, embedded in Typst, draws them rather than an unshipped fallback.
#let fonts = theme.font + ("Noto Emoji", "DejaVu Sans Mono")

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
  set text(size: f.size * 1pt, fill: rgb(f.text), tracking: 0pt, spacing: 100%)
  // The course's own footer text, when given, stands at the left of every page, on one line, in the
  // footer's font chain at the size render_pdf.footer_fit found (smaller when too long, cut with an
  // ellipsis under 7 pt); else the section number and title. Text only: a page artifact.
  let own = cfg.meta.footer != ""
  pad(x: -(margin - f.inset) * 1mm, {
  line(length: 100%, stroke: 0.5pt + rgb(f.rule))
  v(-0.4em)
  grid(columns: if own { (1fr, auto) } else { (1fr, 1fr) }, column-gutter: if own { 14pt } else { 0pt },
    align(left, if own { text(font: f.chain, fallback: false, size: f.own * 1pt, cfg.meta.footer) } else if n < 0 { cfg.meta.footer } else { cfg.labels.section + " " + str(n) + " · " + cfg.toc.at(n).title }),
    align(right, text(fill: rgb(f.accent),
      if n < 0 { cfg.labels.page + " " + str(j) + "/" + str(mine.len()) }
      else { cfg.labels.section + " " + str(n) + " - " + cfg.labels.page + " " + str(j) + "/" + str(mine.len()) })),
  )})
}

// ---- headings ---------------------------------------------------------------------------------

// A Markdown heading keeps the look of its source level (`look`, set just before it by
// render_typst.py), while its tag level never skips one (PDF/UA-1).
#let look = state("tc-look", 2)
#let hstyle(lv, it, q: false) = {
  let rule(x) = x.at("rule", default: none)
  let bar(x) = x.at("bar", default: none)
  if q and lv == 3 {
    let h = theme.qh
    block(above: cfg.gap.head * 0.75em, below: 0.5em, sticky: true,
      stroke: (left: h.bar), inset: (left: 8pt, y: 1pt),
      text(size: pt(h.size), fill: h.at("fill", default: theme.h3.fill), weight: "bold", it.body))
  } else if lv == 2 {
    let h = theme.h2
    block(above: cfg.gap.head * 1em, below: 0.5em, sticky: true, stroke: (bottom: rule(h)),
      inset: (bottom: if rule(h) != none { 2pt } else { 0pt }), width: if rule(h) != none { 100% } else { auto },
      text(size: pt(h.size), fill: h.fill, weight: "bold", it.body))
  } else if lv == 3 {
    let h = theme.h3
    block(above: cfg.gap.head * 0.75em, below: 0.5em, sticky: true,
      stroke: (left: bar(h)), inset: (left: if bar(h) != none { 8pt } else { 0pt }, y: 1pt),
      text(size: pt(h.size), fill: h.fill, weight: "bold", it.body))
  } else {
    let h = theme.h4
    block(above: 1em, below: 0.4em, sticky: true, text(size: pt(h.size), fill: h.fill, weight: "bold", it.body))
  }
}

// ---- the document -----------------------------------------------------------------------------

#let course(body) = {
  set document(title: cfg.meta.title, author: (), date: none)
  set page(width: cfg.page.width * 1mm, height: cfg.page.height * 1mm,
    margin: (top: cfg.page.top * 1mm, x: cfg.page.side * 1mm, bottom: cfg.page.bottom * 1mm),
    fill: rgb(cfg.page.fill), footer: footer(), footer-descent: 30%)
  set text(font: fonts, size: cfg.size * 1pt, fill: theme.ink, lang: cfg.meta.lang,
    hyphenate: false, tracking: theme.at("tracking", default: 0em),
    spacing: theme.at("spacing", default: 100%))
  // Formulas a touch larger than the text, as `.katex { font-size }` in the stylesheets.
  show math.equation: set text(font: "New Computer Modern Math", tracking: 0em, spacing: 100%,
    size: theme.at("math", default: 1.04) * 1em)
  show raw: set text(font: "DejaVu Sans Mono", tracking: 0em, spacing: 100%)
  show emph: it => if theme.at("emph-bold", default: false) { strong(it.body) } else { it }
  set text(top-edge: cfg.line.top * 1em, bottom-edge: -cfg.line.bottom * 1em)
  set par(leading: 0em, spacing: cfg.gap.par * 1em, justify: false)
  // Bullets as the browser draws them (disc, circle, dash), in a glyph the skin's font has.
  set list(spacing: cfg.gap.li * 1em, indent: 0.4em, marker: theme.at("markers", default: ("\u{2022}", "\u{25E6}", "\u{2013}")))
  set enum(spacing: cfg.gap.li * 1em, indent: 0.4em)
  set heading(bookmarked: false, outlined: false)
  // Bookmarks: the sections (level 1, set where they are made) and their level-2 headings.
  show heading.where(level: 2): set heading(bookmarked: true)
  show heading: it => if it.level == 1 { it.body } else { context hstyle(look.get(), it) }
  show link: theme.link
  let t = theme.table
  set table(stroke: t.stroke, inset: t.inset, fill: t.fill)
  show table.cell.where(y: 0): set text(weight: "bold", fill: t.at("head-fill", default: theme.ink))
  show table: it => block(above: 0.6em, below: 0.8em, it)
  show table: set text(size: pt(t.size))
  body
}

// ---- Markdown, maths, inline markers ----------------------------------------------------------

// LaTeX through mitex; the source is the alt text a PDF/UA reader speaks.
#let mx(block: false, src) = { set math.equation(alt: src); mitex(src, block: block) }

#let blank() = box(width: theme.blank.width, height: 1.1em, baseline: 0.2em, stroke: (bottom: theme.blank.stroke))

// The four Anki ratings as boxes to tick; `short`: initials only, for a table cell (a legend
// under the table, added by render_pdf.fill_boxes, names them).
// The place of every box to tick, for render_typst.py, which lays a form field on it (`<tc-box>`):
// the group (one rating, one yes/no), the value, the page and the top-left corner, in pt.
#let tc-group = counter("tc-group")
#let tickbox(group, value, size, col, ctx: "") = box(width: size, height: size, stroke: 0.6pt + col, baseline: 0.05em,
  place(top + left, context {
    let p = here().position()
    [#metadata((g: group, v: value, c: ctx, page: p.page, x: p.x.pt(), y: p.y.pt(), s: size.to-absolute().pt())) <tc-box>]
  }))

#let ratings(short: false, ctx: "") = {
  tc-group.step()
  context {
    let g = tc-group.get().first()
    let c = theme.chip
    let r = if short { cfg.labels.ratings_short } else { cfg.labels.ratings }
    let chip(col, key) = box(stroke: c.stroke + col, radius: c.radius, inset: (x: if short { 2pt } else { c.pad }, y: 1.5pt),
      fill: c.at("fill", default: none), text(size: pt(c.size), weight: "bold", fill: col,
        [#tickbox(g, key, 0.65em, col, ctx: ctx) #r.at(key)]))
    let (a, b, gg, e) = c.colors
    let gap = if short { 1.5pt } else { 3pt }
    box(chip(a, "again") + h(gap) + chip(b, "hard") + h(gap) + chip(gg, "good") + h(gap) + chip(e, "easy"))
  }
}

// Yes or no, two boxes to tick (a table cell under a header ending with "?").
#let yesno(ctx: "") = {
  tc-group.step()
  context {
    let g = tc-group.get().first()
    box([#tickbox(g, "yes", 0.65em, black, ctx: ctx) #cfg.labels.yesno.yes #h(4pt) #tickbox(g, "no", 0.65em, black, ctx: ctx) #cfg.labels.yesno.no])
  }
}

// The anchor of a heading (`[text](#slug)`), set by render_typst.py with the slug of render_pdf.py;
// cmarker's own heading labels get a prefix, so they never collide with these.
#let anchor(name) = [#metadata(none) #label(name)]

// raw-typst: false, so a course can never run Typst code (`<!--raw-typst ...-->` is dropped). The
// markers of render_typst.py come as custom HTML tags; a malformed one renders nothing.
#let md(s) = cmarker.render(s, math: mx, smart-punctuation: false, label-prefix: "cm-",
  prefix-label-uses: false, raw-typst: false, html: (
    tcblank: ("void", a => blank()),
    tcratings: ("void", a => ratings(ctx: a.at("ctx", default: ""))),
    tcratingsshort: ("void", a => ratings(short: true, ctx: a.at("ctx", default: ""))),
    tcyesno: ("void", a => yesno(ctx: a.at("ctx", default: ""))),
    tcanchor: ("void", a => if a.at("name", default: "") != "" { anchor(a.name) }),
    tclook: ("void", a => {
      let l = a.at("level", default: "")
      if l in ("1", "2", "3", "4", "5", "6") { look.update(int(l)) }
    }),
  ))

// ---- blocks -----------------------------------------------------------------------------------

// Never split body across two pages, unless it is taller than a page (then it flows).
#let nobreak(body) = layout(size => {
  let h = measure(block(width: size.width, body)).height
  block(breakable: h > body-height * 0.95, width: 100%, body)
})

// An answer zone; its place goes to render_typst.py (`<tc-zone>`), which lays a text field on it.
#let zone(h, inside: false, ctx: "") = {
  let z = theme.zone
  block(width: 100%, height: h * 1mm, above: 0.3em, below: 0.8em,
    stroke: z.stroke, radius: z.radius, fill: white, clip: true, breakable: false, {
      place(top + left, layout(size => context {
        let p = here().position()
        [#metadata((c: ctx, page: p.page, x: p.x.pt(), y: p.y.pt(), w: size.width.pt(), h: size.height.pt())) <tc-zone>]
      }))
      let n = calc.floor(h / cfg.pitch)
      for i in range(1, n + 1) {
        place(top + left, dy: (i * cfg.pitch - 0.3) * 1mm, line(length: 100%, stroke: 0.3mm + z.rule))
      }
    })
}

// A spaced hyphen never starts a line of the cover: a no-break space before it ("design - mock exam").
#let keep-dash(s) = s.replace(" - ", "\u{a0}- ")

// A box: the skin's frame (fill, stroke, radius) around a title led by the kind's symbol.
#let callout(kind, title, body) = {
  let k = theme.kinds.at(kind, default: theme.kinds.abstract)
  let frame = (theme.frame)(kind, k)
  nobreak(block(width: 100%, inset: frame.at("inset", default: (x: 10pt, y: 6pt)),
    fill: frame.at("fill", default: none), stroke: frame.at("stroke", default: none),
    radius: frame.at("radius", default: 0pt),
    above: cfg.gap.box * 1em, below: cfg.gap.box * 1em, {
      let head = if title != "" { title } else { none }
      if head != none or k.icon != "" {
        block(below: 0.4em, text(weight: "bold", fill: k.at("title", default: theme.ink),
          size: if theme.at("callout-title", default: none) != none { pt(theme.callout-title) } else { 1em },
          { if k.icon != "" { box(width: theme.at("icon-width", default: auto), text(weight: "regular", k.icon)); h(theme.at("icon-gap", default: 6pt)) }; head }))
      }
      if kind == "quote" and theme.at("quote-italic", default: false) { emph(body) } else { body }
    }))
}

// A table of the running text overflows the text column into the margins, as in the stylesheet;
// a table inside a box or on the cheat sheet keeps the column. Never split, unless taller than a page.
#let wide(body) = {
  show table: it => pad(x: -(cfg.text_x - cfg.page.side) * 1mm, block(above: 0.6em, below: 0.8em, nobreak(it)))
  body
}

#let keep(body) = nobreak(body)
// A question: its heading takes the skin's question bar.
#let qblock(body) = {
  show heading: it => if it.level == 1 { it.body } else { context hstyle(look.get(), it, q: true) }
  nobreak(body)
}
// Sub-questions "(a) ...": a list without bullets.
#let subq(body) = { set list(marker: none, indent: 0pt, body-indent: 0pt, spacing: 1.1em); body }

// A figure at the skin's width; `wide` (the marker `<!-- figure: wide -->` before it) fills the
// text column, at most cfg.figwide mm high.
#let fig(path, caption, wide: false) = align(center, nobreak(layout(size => {
  let img = image(path, alt: caption)
  let s = measure(img)
  let k = if wide { calc.min(size.width / s.width, cfg.figwide * 1mm / s.height) }
    else { calc.min(1.0, theme.fig.width * size.width / s.width, theme.fig.height / s.height) }
  block(above: 0.5em, below: 0.9em, {
    image(path, alt: caption, width: s.width * k)
    if caption != "" { v(-0.3em); text(size: pt(theme.fig.caption), fill: theme.muted, caption) }
  })
})))

// ---- cover and sections ------------------------------------------------------------------------

// Small capitals where the skin asks for them (encyclo: the cover title and the section titles).
#let caps(t, body) = if t.at("smallcaps", default: false) { smallcaps(body) } else { body }

// The first paragraph of a section (render_typst.py splits it off): a dropped capital where the skin
// sets `dropcap:` (droplet), the paragraph unchanged otherwise.
#let lead(body) = {
  let d = theme.at("dropcap", default: none)
  if d == none { body } else {
    dropcap(height: d.height, gap: d.gap, fill: d.fill, weight: "regular", body)
  }
}

#let cover() = {
  let m = cfg.meta
  let c = theme.cover
  v(1fr)
  if m.hero != none { align(center, image(m.hero, alt: m.title, width: 100%, height: 66mm, fit: "contain")); v(10pt) }
  text(size: pt(c.kicker.size), fill: c.kicker.fill, weight: "bold", m.kicker)
  block(above: 4pt, below: 6pt, width: 100%, stroke: (bottom: c.title.at("rule", default: none)),
    inset: (bottom: if c.title.at("rule", default: none) != none { 6pt } else { 0pt }),
    text(size: pt(c.title.size), fill: c.title.fill, weight: "bold", caps(c.title, keep-dash(m.title))))
  block(below: 12pt, text(size: pt(c.sub.size), fill: c.sub.fill, keep-dash(m.subtitle)))
  if m.reader != "" {
    block(width: calc.min(cfg.col, 182) * 1mm, below: 12pt, inset: (x: 12pt, y: 6pt), ..c.reader, md(m.reader))
  }
  let t = theme.toc
  [#block(width: 100%, inset: (x: 12pt, y: 8pt), ..t.frame, {
    set text(size: pt(t.size))
    heading(level: 1, bookmarked: true, outlined: false, numbering: none,
      text(fill: t.head.fill, weight: "bold", size: pt(t.head.size), cfg.labels.contents))
    let last = cfg.toc.len() - 1
    v(t.at("pad", default: 2pt))
    grid(columns: (16pt, auto, 1fr), column-gutter: 6pt, inset: (y: t.at("pad", default: 2pt)),
      stroke: (x, y) => if y < last { (bottom: t.at("sep", default: none)) },
      ..cfg.toc.map(s => (
        text(weight: "bold", fill: t.num, str(s.n)),
        link(label("s" + str(s.n)), text(fill: t.link, weight: t.at("weight", default: "regular"), s.title)),
        align(right, text(size: pt(t.function), fill: theme.muted, s.function)))).flatten())
  }) <toc>]
  v(1fr)
}

// A short document (fewer than 3 sections, or `cover: no`): no cover page, a title block on top of
// the first section instead (kicker, title, subtitle, reader line). The sections stay bookmarked.
#let titleblock() = {
  let m = cfg.meta
  let c = theme.cover
  text(size: pt(c.kicker.size), fill: c.kicker.fill, weight: "bold", m.kicker)
  block(above: 4pt, below: 4pt, width: 100%, stroke: (bottom: c.title.at("rule", default: none)),
    inset: (bottom: if c.title.at("rule", default: none) != none { 6pt } else { 0pt }),
    text(size: pt(c.title.size) * 0.75, fill: c.title.fill, weight: "bold", caps(c.title, keep-dash(m.title))))
  block(below: 10pt, text(size: pt(c.sub.size), fill: c.sub.fill, keep-dash(m.subtitle)))
  if m.reader != "" {
    block(width: calc.min(cfg.col, 182) * 1mm, below: 12pt, inset: (x: 12pt, y: 6pt), ..c.reader, md(m.reader))
  }
}

// One section: a page break (unless chained in compact density), the marker the footer reads,
// the number, the title (a level-1 heading: bookmark and PDF tag), the function, the body.
#let section(n, title, function, newpage: true, cheat: false, body) = {
  if newpage { pagebreak(weak: true) } else { v(9mm, weak: true) }
  [#metadata(n) <tc-sec>]
  if n == 0 and not cfg.at("cover", default: true) { titleblock() }
  let s = theme.sec
  let inner = {
    text(size: pt(s.num.size), fill: s.num.fill, weight: "bold", cfg.labels.section + " " + str(n))
    [#heading(level: 1, bookmarked: true, outlined: true, numbering: _ => str(n) + ".",
      block(width: 100%, above: 5pt, below: 6pt, stroke: (bottom: s.title.at("rule", default: none)),
        inset: (bottom: if s.title.at("rule", default: none) != none { 4pt } else { 0pt }),
        text(size: pt(s.title.size), fill: s.title.fill, weight: "bold", caps(s.title, title)))) #label("s" + str(n))]
    if function != "" {
      block(below: 12pt, width: 100%, stroke: (bottom: s.function.at("rule", default: none)),
        inset: (bottom: if s.function.at("rule", default: none) != none { 8pt } else { 0pt }),
        text(size: pt(s.function.size), fill: s.function.fill, function))
    }
  }
  show heading.where(level: 1): it => it.body
  if cheat {
    // body: an array of parts, one per page break of the source (a page break cannot sit in columns)
    inner
    let c = theme.cheat
    set text(size: pt(c.size))
    for (i, part) in body.enumerate() {
      if i > 0 { pagebreak(weak: true) }
      if c.at("rule", default: none) != none {
        block(width: 100%, {
          place(center + top, line(angle: 90deg, length: 100%, stroke: c.rule))
          columns(2, gutter: c.gutter, part)
        })
      } else { columns(2, gutter: c.gutter, part) }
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
