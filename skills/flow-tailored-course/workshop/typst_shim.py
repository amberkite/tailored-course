"""The `typst` module of the Atelier: the calls render_typst.py makes to the Python package `typst`,
answered by typst.ts (Typst 0.14.2 compiled to WebAssembly, the same compiler as typst==0.14.9),
through two functions the page defines (atelier.js: tsQuery, tsCompile). Fonts and packages are
loaded by the page, so font_paths, package_path and ignore_system_fonts are ignored here.
Format 3 of the patched typst.ts writes PDF/UA-1 (tools/typst-ts/0.7.0-pdfua.patch)."""
import json

import js

__version__ = "0.14.9"


class TypstError(Exception):
    hints = []


def _s(x):
    return x.decode("utf-8") if isinstance(x, (bytes, bytearray)) else str(x)


def query(input, selector, field=None, one=False, root=None, **kw):
    try:
        out = json.loads(js.tsQuery(_s(input), root, selector, field))
    except Exception as e:  # a JS error arrives as a JsException
        raise TypstError(str(e))
    if one:
        if len(out) != 1:
            raise TypstError(f"expected one element, found {len(out)}")
        out = out[0]
    return json.dumps(out)


def compile(input, output=None, root=None, pdf_standards=None, **kw):
    if pdf_standards not in (None, ["ua-1"]):
        raise TypstError(f"only PDF/UA-1 is available in the Atelier, not {pdf_standards}")
    try:
        pdf = bytes(js.tsCompile(_s(input), root, bool(pdf_standards)).to_py())
    except Exception as e:
        raise TypstError(str(e))
    if output:
        with open(output, "wb") as f:
            f.write(pdf)
    return pdf
