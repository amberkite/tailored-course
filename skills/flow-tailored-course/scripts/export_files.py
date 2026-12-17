#!/usr/bin/env python3
"""The files of an export: the course read, its figures read, the export's files written.

Adapter of the exports context (docs/architecture.md): `export_notebooklm.py` and
`export_video_storyboard.py` read and write through it, and decide nothing here. Which sections
are exported, what a storyboard holds and how a name is made safe stay theirs. Standard library only.

    python3 export_files.py --autotest
"""
import pathlib
import sys
import tempfile


def course_text(path):
    """The text of a course file; a byte order mark is dropped."""
    return pathlib.Path(path).read_text(encoding="utf-8-sig")


def figure_text(path):
    """The text of a figure file, or None when there is no such file."""
    p = pathlib.Path(path)
    return p.read_text(encoding="utf-8") if p.is_file() else None


def write_texts(out, files):
    """Write {file name: text} in `out` (created if missing), in the given order; returns the paths."""
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, text in files.items():
        p = out / name
        p.write_text(text, encoding="utf-8")
        paths.append(p)
    return paths


def autotest():
    fails = []

    def ok(cond, what):
        print(("ok   " if cond else "FAIL ") + what)
        if not cond:
            fails.append(what)

    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        paths = write_texts(d / "out", {"a.md": "é\n", "README.md": "r\n"})
        ok([p.name for p in paths] == ["a.md", "README.md"], "the files are written in the given order")
        ok(course_text(paths[0]) == "é\n", "a written file reads back the same")
        (d / "bom.md").write_bytes("\ufeffx".encode("utf-8"))
        ok(course_text(d / "bom.md") == "x", "a byte order mark is dropped from a course")
        ok(figure_text(d / "none.svg") is None, "a missing figure is None, not an error")
    print("autotest: " + ("ok" if not fails else f"{len(fails)} failed"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(autotest() if sys.argv[1:] == ["--autotest"] else (print(__doc__) or 2))
