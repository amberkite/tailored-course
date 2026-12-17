#!/usr/bin/env python3
"""The disk side of the Dossier: the skill's own JSON files, a Components folder, a bundle's files.

Adapter of the course context (docs/architecture.md): it reads and writes, and decides nothing.
What is packed, which path is safe and how a file is encoded stay rules of dossier.py, which
passes them in (`keep`) or checks them before calling (`write_files`). Runs under CPython and
Pyodide alike (standard library only).

    python3 dossier_files.py --autotest
"""
import json
import pathlib
import sys
import tempfile

SKILL = pathlib.Path(__file__).resolve().parent.parent


def skill_json(rel):
    """A JSON file shipped with the skill, by its path under the skill (templates/steps.json)."""
    return json.loads((SKILL / rel).read_text(encoding="utf-8"))


def load_json(path):
    """A JSON file given on the command line; OSError or ValueError when it cannot be read."""
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def read_tree(root, keep):
    """([(relative path, bytes)], [left out]) of the files under `root`, sorted; only the files
    `keep(relative path, name, suffix)` accepts are read. NotADirectoryError when `root` is none."""
    root = pathlib.Path(root)
    if not root.is_dir():
        raise NotADirectoryError(str(root))
    files, left = [], []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if keep(rel, p.name, p.suffix.lower()):
            files.append((rel, p.read_bytes()))
        else:
            left.append(rel)
    return files, left


def write_files(out, files):
    """Write {relative path: bytes or text} under `out`; text keeps its line ends (newline="")."""
    out = pathlib.Path(out)
    for rel, v in files.items():
        p = out / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(v, bytes):
            p.write_bytes(v)
        else:
            p.write_text(v, encoding="utf-8", newline="")


def autotest():
    fails = []

    def ok(cond, what):
        print(("ok   " if cond else "FAIL ") + what)
        if not cond:
            fails.append(what)

    ok("groups" in skill_json("templates/steps.json"), "a skill JSON file is read by its path under the skill")
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        write_files(t / "c", {"course.md": "a\r\nb", "sub/x.bin": b"\x00\xff", "skip.pdf": b"%PDF"})
        ok((t / "c" / "course.md").read_bytes() == b"a\r\nb", "text is written with its line ends")
        files, left = read_tree(t / "c", lambda rel, name, suffix: suffix != ".pdf")
        ok(files == [("course.md", b"a\r\nb"), ("sub/x.bin", b"\x00\xff")] and left == ["skip.pdf"],
           "only the kept files are read, sorted; the others are listed as left out")
        (t / "j.json").write_text('{"a": 1}', encoding="utf-8")
        ok(load_json(t / "j.json") == {"a": 1}, "a JSON file is loaded")
        try:
            read_tree(t / "none", lambda *a: True)
            ok(False, "a missing folder is refused")
        except NotADirectoryError:
            ok(True, "a missing folder is refused")
    print("autotest: " + ("ok" if not fails else f"{len(fails)} failed"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(autotest() if sys.argv[1:] == ["--autotest"] else (print(__doc__) or 2))
