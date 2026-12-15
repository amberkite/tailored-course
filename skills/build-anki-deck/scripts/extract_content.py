#!/usr/bin/env python3
"""
extract_content.py - Extract text (and optionally images) from a PDF, DOCX, PPTX or EPUB file.

EPUB uses the standard library only (zipfile + html.parser): chapters follow the
spine order of the package, one entry per spine item, DRM-protected files are not supported.

Usage:
    python3 scripts/extract_content.py --input course.pdf --output extracted.json
    python3 scripts/extract_content.py --input slides.pptx --output extracted.json --extract-images
    python3 scripts/extract_content.py --input book.epub --output extracted.json

Self-test: python3 scripts/extract_content.py --autotest

Why not markitdown (measured on 2026-12-14, markitdown 0.1.10, pdfminer.six 20260107): on a real
75-page course PDF it returned the text with no page break at all (the `Page::pNNN` tags of the cards
come from the pages), merged the two columns of each table line by line, and took 6.5 s against
0.3 s for PyMuPDF. On a plain 3-page PDF it did keep the pages (form feeds): the loss depends on the
layout. PyMuPDF stays the PDF reader; the DOCX, PPTX and EPUB readers are small and keep no page.
"""

from __future__ import annotations

import argparse
import json
import posixpath
import re
import sys
import zipfile
from html.parser import HTMLParser
from urllib.parse import unquote
from xml.etree import ElementTree as ET
from pathlib import Path
from typing import Any


def _sortie_console() -> None:
    """Force UTF-8 on stdout/stderr (a redirected stream would die on a non-cp1252 character)."""
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def extract_pdf(path: Path, extract_images: bool, img_dir: Path | None) -> dict[str, Any]:
    try:
        import fitz  # PyMuPDF
    except ImportError:
        print("ERROR: PyMuPDF missing. Install with: pip install PyMuPDF", file=sys.stderr)
        sys.exit(1)

    doc = fitz.open(str(path))
    pages = []
    images_meta = []
    for page_idx, page in enumerate(doc):
        text = page.get_text("text")
        pages.append({"page": page_idx + 1, "text": text})

        if extract_images and img_dir is not None:
            img_dir.mkdir(parents=True, exist_ok=True)
            for img_idx, img in enumerate(page.get_images(full=True)):
                xref = img[0]
                base = doc.extract_image(xref)
                ext = base["ext"]
                out = img_dir / f"page{page_idx+1}_img{img_idx+1}.{ext}"
                out.write_bytes(base["image"])
                images_meta.append({"page": page_idx + 1, "path": str(out)})
    doc.close()  # Windows: an open PDF stays locked

    return {
        "format": "pdf",
        "n_pages": len(pages),
        "pages": pages,
        "images": images_meta,
    }


def extract_docx(path: Path) -> dict[str, Any]:
    try:
        import docx
    except ImportError:
        print("ERROR: python-docx missing. Install with: pip install python-docx", file=sys.stderr)
        sys.exit(1)

    doc = docx.Document(str(path))
    paragraphs = []
    for p in doc.paragraphs:
        if p.text.strip():
            paragraphs.append({
                "style": p.style.name if p.style else "",
                "text": p.text,
            })
    tables_text = []
    for t in doc.tables:
        rows = []
        for row in t.rows:
            rows.append([cell.text.strip() for cell in row.cells])
        tables_text.append(rows)

    return {
        "format": "docx",
        "n_paragraphs": len(paragraphs),
        "paragraphs": paragraphs,
        "tables": tables_text,
    }


def extract_pptx(path: Path, extract_images: bool, img_dir: Path | None) -> dict[str, Any]:
    try:
        from pptx import Presentation
        from pptx.util import Emu  # noqa
    except ImportError:
        print("ERROR: python-pptx missing. Install with: pip install python-pptx", file=sys.stderr)
        sys.exit(1)

    prs = Presentation(str(path))
    slides = []
    images_meta = []
    for slide_idx, slide in enumerate(prs.slides):
        texts = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    txt = "".join(run.text for run in para.runs).strip()
                    if txt:
                        texts.append(txt)
            if extract_images and img_dir is not None and shape.shape_type == 13:  # PICTURE
                try:
                    image = shape.image
                    ext = image.ext
                    img_dir.mkdir(parents=True, exist_ok=True)
                    out = img_dir / f"slide{slide_idx+1}_img.{ext}"
                    out.write_bytes(image.blob)
                    images_meta.append({"slide": slide_idx + 1, "path": str(out)})
                except Exception:
                    pass

        slides.append({"slide": slide_idx + 1, "text": "\n".join(texts)})

    return {
        "format": "pptx",
        "n_slides": len(slides),
        "slides": slides,
        "images": images_meta,
    }


class _TextExtractor(HTMLParser):
    """HTML to plain text: block tags become line breaks, scripts and styles are dropped."""

    _BLOCK = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "section", "blockquote"}

    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.title = ""
        self._skip = 0
        self._in_title = False
        self._heading: str | None = None
        self.first_heading = ""

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        if tag == "title":
            self._in_title = True
        if tag in ("h1", "h2", "h3") and not self.first_heading:
            self._heading = ""
        if tag in self._BLOCK:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        if tag == "title":
            self._in_title = False
        if tag in ("h1", "h2", "h3") and self._heading is not None:
            self.first_heading = self._heading.strip()
            self._heading = None
        if tag in self._BLOCK:
            self.parts.append("\n")

    def handle_data(self, data):
        if self._skip:
            return
        if self._in_title:
            self.title += data
            return
        if self._heading is not None:
            self._heading += data
        self.parts.append(data)

    def text(self) -> str:
        raw = "".join(self.parts)
        raw = re.sub(r"[ \t\r\f\v]+", " ", raw)
        return re.sub(r"\n\s*\n+", "\n\n", raw).strip()


def extract_epub(path: Path) -> dict[str, Any]:
    """Read an EPUB 2/3 with the standard library: chapters in spine order."""
    try:
        zf = zipfile.ZipFile(str(path))
    except zipfile.BadZipFile:
        print("ERROR: not a valid EPUB (zip) file.", file=sys.stderr)
        sys.exit(1)
    with zf:
        names = set(zf.namelist())
        if "META-INF/encryption.xml" in names:
            print("WARN: META-INF/encryption.xml present; if the book is DRM-protected, "
                  "text will be unreadable.", file=sys.stderr)
        container = ET.fromstring(zf.read("META-INF/container.xml"))
        ns_c = {"c": "urn:oasis:names:tc:opendocument:xmlns:container"}
        rootfile = container.find(".//c:rootfile", ns_c)
        if rootfile is None:
            print("ERROR: EPUB without rootfile in container.xml.", file=sys.stderr)
            sys.exit(1)
        opf_path = rootfile.attrib["full-path"]
        opf = ET.fromstring(zf.read(opf_path))
        opf_dir = posixpath.dirname(opf_path)
        ns = {"o": "http://www.idpf.org/2007/opf", "dc": "http://purl.org/dc/elements/1.1/"}
        title_el = opf.find(".//dc:title", ns)
        manifest = {it.attrib["id"]: it.attrib for it in opf.findall(".//o:manifest/o:item", ns)}
        chapters = []
        for ref in opf.findall(".//o:spine/o:itemref", ns):
            item = manifest.get(ref.attrib.get("idref", ""))
            if not item or "html" not in item.get("media-type", ""):
                continue
            href = posixpath.normpath(posixpath.join(opf_dir, unquote(item["href"].split("#")[0])))
            if href not in names:
                continue
            parser = _TextExtractor()
            parser.feed(zf.read(href).decode("utf-8", errors="replace"))
            text = parser.text()
            if not text:
                continue
            chapters.append({
                "chapter": len(chapters) + 1,
                "title": parser.first_heading or parser.title.strip() or item["href"],
                "text": text,
            })
    return {
        "format": "epub",
        "title": (title_el.text or "").strip() if title_el is not None else "",
        "n_chapters": len(chapters),
        "chapters": chapters,
    }


def main() -> None:
    _sortie_console()   # avant la 1re ligne imprimée
    parser = argparse.ArgumentParser(description="Extract content from PDF/DOCX/PPTX/EPUB.")
    parser.add_argument("--input", help="Input file path")
    parser.add_argument("--output", help="Output JSON path")
    parser.add_argument("--autotest", action="store_true", help="Run a self-test on generated sample files.")
    parser.add_argument("--extract-images", action="store_true", help="Extract embedded images")
    parser.add_argument("--img-dir", default=None, help="Where to save extracted images")
    args = parser.parse_args()
    if args.autotest:
        sys.exit(_autotest())
    if not args.input or not args.output:
        parser.error("--input and --output are required (or use --autotest)")

    path = Path(args.input)
    if not path.exists():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        sys.exit(1)

    img_dir = Path(args.img_dir) if args.img_dir else path.parent / f"{path.stem}_images"
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        result = extract_pdf(path, args.extract_images, img_dir)
    elif suffix == ".docx":
        result = extract_docx(path)
    elif suffix == ".pptx":
        result = extract_pptx(path, args.extract_images, img_dir)
    elif suffix == ".epub":
        result = extract_epub(path)
    else:
        print(f"ERROR: unsupported format: {suffix} (use .pdf, .docx, .pptx or .epub)", file=sys.stderr)
        sys.exit(1)

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK - extracted to {out}")
    # Short summary on stderr
    if "pages" in result:
        print(f"  {result['n_pages']} pages, {len(result.get('images', []))} images extracted", file=sys.stderr)
    elif "slides" in result:
        print(f"  {result['n_slides']} slides, {len(result.get('images', []))} images extracted", file=sys.stderr)
    elif "chapters" in result:
        print(f"  {result['n_chapters']} chapters", file=sys.stderr)
    elif "paragraphs" in result:
        print(f"  {result['n_paragraphs']} paragraphs, {len(result.get('tables', []))} tables", file=sys.stderr)


def _autotest() -> int:
    """Generate a tiny EPUB (always) plus DOCX, PPTX and PDF (when their libraries exist)."""
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        # EPUB, standard library only
        epub_path = tmp_path / "sample.epub"
        with zipfile.ZipFile(epub_path, "w") as z:
            z.writestr("mimetype", "application/epub+zip")
            z.writestr("META-INF/container.xml",
                       '<container xmlns="urn:oasis:names:tc:opendocument:xmlns:container" version="1.0">'
                       '<rootfiles><rootfile full-path="OEBPS/content.opf" '
                       'media-type="application/oebps-package+xml"/></rootfiles></container>')
            z.writestr("OEBPS/content.opf",
                       '<package xmlns="http://www.idpf.org/2007/opf" version="3.0">'
                       '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>Sample book</dc:title></metadata>'
                       '<manifest><item id="c1" href="ch1.xhtml" media-type="application/xhtml+xml"/>'
                       '<item id="c2" href="ch2.xhtml" media-type="application/xhtml+xml"/></manifest>'
                       '<spine><itemref idref="c1"/><itemref idref="c2"/></spine></package>')
            z.writestr("OEBPS/ch1.xhtml", "<html><body><h1>Chapter One</h1><p>Mitochondria make ATP.</p></body></html>")
            z.writestr("OEBPS/ch2.xhtml", "<html><body><h1>Chapter Two</h1><p>Ribosomes build proteins.</p></body></html>")
        out = extract_epub(epub_path)
        assert out["n_chapters"] == 2 and out["title"] == "Sample book", out
        assert out["chapters"][0]["title"] == "Chapter One" and "ATP" in out["chapters"][0]["text"], out
        checked = ["epub"]
        try:
            import docx
            d = docx.Document()
            d.add_paragraph("Photosynthesis happens in chloroplasts.")
            d.save(str(tmp_path / "s.docx"))
            assert extract_docx(tmp_path / "s.docx")["n_paragraphs"] == 1
            checked.append("docx")
        except ImportError:
            pass
        try:
            from pptx import Presentation
            prs = Presentation()
            slide = prs.slides.add_slide(prs.slide_layouts[5])
            slide.shapes.title.text = "Cell theory"
            prs.save(str(tmp_path / "s.pptx"))
            assert extract_pptx(tmp_path / "s.pptx", False, None)["n_slides"] == 1
            checked.append("pptx")
        except ImportError:
            pass
        try:
            import fitz
            doc = fitz.open()
            doc.new_page().insert_text((72, 72), "Cells are the unit of life.")
            doc.save(str(tmp_path / "s.pdf"))
            doc.close()
            assert extract_pdf(tmp_path / "s.pdf", False, None)["n_pages"] == 1
            checked.append("pdf")
        except ImportError:
            pass
    print(f"OK - extract_content autotest ({', '.join(checked)})")
    return 0


if __name__ == "__main__":
    main()
