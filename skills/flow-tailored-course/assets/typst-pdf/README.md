# typst-pdf (pinned copy)

`typst_pdf.py` and `pdf_fields.py` here are byte-for-byte copies of the shared **typst-pdf** engine of the author's own
tooling (a Typst PDF foundation with no look of its own), which was itself taken from this skill's
`scripts/render_typst.py`. The engine is the source of truth; this repository keeps a pinned copy so
that the skill still needs nothing outside its folder.

- What `render_typst.py` takes from it: the LaTeX checks and rewrites for mitex (`latex_problems`,
  `mitex_commands`, `rewrite_latex`, `unknown_macros`). The layout, the skins and the compile call
  stay in `render_typst.py`.
- What `scripts/pdf_fields.py` takes from it: `pdf_fields.add_fields`, the accessible form fields
  (a radio button on each box to tick, a text field on each answer zone, PDF/UA-1 kept whole). The
  skill gives the labels (templates/<lang>.json); the brick has none of its own.
- sha256 of `pdf_fields.py`: `08bb7b365432ec923ea2d7a47e39900338ded1f028c7ecf49ee77bcf6d2f661f` (`PDF_FIELDS_PINNED` in `scripts/pdf_fields.py`, checked by its autotest).
- sha256 of `typst_pdf.py`: `4e2088dacff391773f7baa257d3e1f8feb56e7939405adc0d3df34d46817429c`
  (`TYPST_PDF_PINNED` in `scripts/render_typst.py`; `python3 scripts/render_typst.py --autotest`
  fails if the file differs by one byte, or if its Typst pins differ from the skill's).
- Its messages and docstrings are in French. It reads the Typst packages of `../typst-packages/`
  (passed by `render_typst.py`).
- Standard library and the `typst` Python package.

To update: copy the new engine file here unchanged, put its sha256 in this README and in
`TYPST_PDF_PINNED` (or `PDF_FIELDS_PINNED`), then run every autotest of the skill.
