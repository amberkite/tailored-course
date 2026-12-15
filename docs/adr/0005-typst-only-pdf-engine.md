<p align="center"><b>English</b> · <a href="0005-typst-only-pdf-engine.fr.md">Français</a></p>

# 0005. Typst is the only PDF engine: the Chromium engine is retired

- Status: accepted
- Date: 2026-12-15

## Context and problem

Since 0.7.0 the course PDF has had two engines: Typst (the default) and Chromium through Playwright
(the fallback). ADR 0004 kept Chromium "for now", for the LaTeX that mitex, the Typst LaTeX reader,
cannot read, and set the condition for its retirement: a version of the course that runs without
ever needing it.

That condition is met. In 0.15.0, `\overparen` and `alignat`, the two forms the measure found, are
rewritten for mitex; every formula of the two real test courses and of the shipped examples
renders with Typst. Two engines cost a second layout to keep in step (footers, boxes, links,
measure), a browser to install, and a parity test. A browser cannot run in the Atelier's Pyodide
runtime either (ADR 0003): one engine is one contract everywhere.

## Considered options

1. Keep Chromium as the fallback.
2. Retire the Chromium PDF engine; keep the course's HTML for the layout explorer.
3. Retire Chromium and the layout explorer with it.

## Decision

Option 2. `render_pdf.py` stays the command line and the course reader, and always hands over to
`render_typst.py`. `--engine typst` is still accepted; `--engine chromium` is a usage error (exit 2)
that says the engine is retired and how to rewrite a formula mitex cannot read. The parity test is
gone. The layout explorer keeps paginating the course's HTML with Paged.js in the browser (an
estimate, as before); its self-test now measures the gap to the Typst PDF only (five combinations:
the same page count, measured 2026-12-15).

## Consequences

- Good: one PDF layout to maintain; the PDF needs no browser; render_pdf.py loses about 370 lines.
- Bad: a LaTeX command unknown to mitex now stops the render (exit 1, the command named) with no
  way round it but rewriting the formula. To watch: a new real course that hits one; the answer is
  a rewrite in the shared typst-pdf brick, not a second engine.
- Playwright stays a test dependency: the HTML pages and the layout explorer are tested in a browser.
