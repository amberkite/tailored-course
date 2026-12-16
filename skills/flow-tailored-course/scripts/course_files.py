#!/usr/bin/env python3
"""Read a course file and the labels of its language: the disk side of the course reader.

Adapter of the rendering context (docs/architecture.md): it turns the Markdown file of a course into
(meta, sections) and `templates/<lang>.json` into the `render` labels, and decides nothing else.
Moved as they were from render_pdf.py (`read_course`, `load_labels`), which keeps both names for
its callers; autolinks.py reads a course through it without importing render_pdf.

    python3 course_files.py --autotest
"""
import json
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
TEMPLATES = HERE.parent / "templates"


def load_labels(lang):
    """Return the `render` labels of templates/<lang>.json (English when the language is unknown)."""
    path = TEMPLATES / f"{lang}.json"
    if not path.is_file():
        path = TEMPLATES / "en.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))["render"]
    except (OSError, ValueError, KeyError) as e:
        raise SystemExit(f"error: cannot read the labels in {path}: {e}")


def parse_course(text):
    """(meta, sections) of a course's text: header lines `key: value` before `---`, then one
    section per `# ` heading, each (title, function, content); the function is an italic first line."""
    head, _, body = text.partition("\n---\n")
    meta = {k.strip(): v.strip() for k, v in (l.split(":", 1) for l in head.splitlines() if ":" in l)}
    sections = []
    for block in re.split(r"(?m)^# ", body)[1:]:
        title, _, content = block.partition("\n")
        function = ""
        m = re.match(r"\s*\*([^*\n]+)\*\s*\n", content)
        if m:
            function, content = m.group(1), content[m.end():]
        sections.append((title.strip(), function, content))
    return meta, sections


def read_course(md_path):
    return parse_course(pathlib.Path(md_path).read_text(encoding="utf-8-sig"))


def autotest():
    ok = True

    def check(name, cond):
        nonlocal ok
        print(("ok   " if cond else "FAIL ") + name)
        ok = ok and bool(cond)

    text = "title: T\nlang: fr\n---\n# One\n*Teach*\nBody 1\n# Two\nBody 2\n"
    meta, sections = parse_course(text)
    check("header read", meta == {"title": "T", "lang": "fr"})
    check("two sections, the italic first line is the function",
          sections == [("One", "Teach", "Body 1\n"), ("Two", "", "Body 2\n")])
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t) / "c.md"
        p.write_bytes(("﻿" + text).encode("utf-8"))
        check("a file with a BOM reads as its text", read_course(p) == (meta, sections))
    check("labels of an unknown language fall back to English", load_labels("zz") == load_labels("en"))
    print("autotest passed" if ok else "autotest FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    if sys.argv[1:] == ["--autotest"]:
        sys.exit(autotest())
    print(__doc__)
    sys.exit(2)
