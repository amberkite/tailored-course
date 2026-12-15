# typst-pdf (pinned copy)

`typst_pdf.py` here is a byte-for-byte copy of the shared **typst-pdf** engine of the author's own
tooling (a Typst PDF foundation with no look of its own), which was itself taken from this skill's
`scripts/render_typst.py`. The engine is the source of truth; this repository keeps a pinned copy so
that the skill still needs nothing outside its folder.

- What `render_typst.py` takes from it: the LaTeX checks and rewrites for mitex (`latex_problems`,
  `mitex_commands`, `rewrite_latex`, `unknown_macros`). The layout, the skins and the compile call
  stay in `render_typst.py`.
- sha256 of this copy: `4e2088dacff391773f7baa257d3e1f8feb56e7939405adc0d3df34d46817429c`
  (`TYPST_PDF_PINNED` in `scripts/render_typst.py`; `python3 scripts/render_typst.py --autotest`
  fails if the file differs by one byte, or if its Typst pins differ from the skill's).
- Its messages and docstrings are in French. It reads the Typst packages of `../typst-packages/`
  (passed by `render_typst.py`).
- Standard library and the `typst` Python package.

To update: copy the new engine file here unchanged, put its sha256 in this README and in
`TYPST_PDF_PINNED`, then run every autotest of the skill.
