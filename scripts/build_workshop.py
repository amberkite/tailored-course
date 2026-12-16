#!/usr/bin/env python3
"""build_workshop.py - assemble the Atelier page of flow-tailored-course: the files to publish as one
claude.ai artifact (references/workshop.md of the skill).

Python standard library only. Output, in dist/atelier/ by default (ignored by git):

    index.html, methode.js, atelier.js, engine.js   the page (skills/flow-tailored-course/workshop/)
    intake.json                                     the intake questions (templates/intake.json)
    steps.json                                      the steps of a course and their nature (templates/steps.json)
    styles.json                                     styles and recommendation table (styles.py --atelier)
    engine.json                                     the skill's scripts, skins, templates, schemas, Typst
                                                    packages, the two examples' Components, the Python
                                                    side of the page and the unzipped wheels (base64)
    tc/typst_ts_web_compiler.mjs, ..._bg.wasm       typst.ts 0.7.0 patched for PDF/UA-1 (tools/typst-ts)
    py/pyodide.mjs, pyodide.asm.js, pyodide.asm.wasm, pyodide-lock.json, stdlib.json
                                                    Pyodide 0.29.3; its standard library in base64 JSON
                                                    (an artifact does not serve .zip or .whl files)
    pdfjs/pdf.min.js, pdf.worker.min.js            pdf.js 3.11.174 (pdfjs-dist), to show the pages
    vendor/mammoth.browser.min.js                  mammoth.js 1.13.1 (BSD-2): a dropped .docx becomes Markdown
    fonts/                                          the skill's fonts and Typst's own (NewCMMath, DejaVu
                                                    Sans Mono: the web compiler has no embedded fonts)
    assets.json                                     the engine files with size and sha256 (progress bar)
    SHA256SUMS                                      every file

Every download is pinned by sha256 (or the npm sha512 integrity) and kept in DIR/.cache; a different
file is refused. Sources: registry.npmjs.org (Pyodide, pdf.js), files.pythonhosted.org (pure wheels),
cdn.jsdelivr.net/pyodide (the sqlite3 and pyyaml wheels built for Pyodide), raw.githubusercontent.com
(typst-assets). --wheels DIR and --pyodide FILE take local copies instead.

typst.ts: --typst-ts DIR, the output folder of tools/typst-ts/build.sh (or the unzipped release
asset typst-ts-0.7.0-pdfua.zip); its SHA256SUMS is checked.

Usage:
    python3 scripts/build_workshop.py --typst-ts DIR [--out DIR] [--wheels DIR] [--pyodide TGZ]
    python3 scripts/build_workshop.py --autotest        self-test, no network, no typst.ts needed

Exit codes: 0 success, 1 a check or the self-test failed, 2 usage error, 3 a download failed or
was not the pinned file.
"""
import argparse
import base64
import hashlib
import io
import json
import os
import shutil
import sys
import tarfile
import tempfile
import urllib.request
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "flow-tailored-course"
WORKSHOP = SKILL / "workshop"
LIMIT = 64 * 1024 * 1024  # one publication of an artifact: 64 MiB in all

PYODIDE = ("pyodide-0.29.3.tgz", "https://registry.npmjs.org/pyodide/-/pyodide-0.29.3.tgz",
           "924f3167d6bf5e553bda392615eaa82edd82a9cffc32a1cc49853a926b148c5c")
PDFJS = ("pdfjs-dist-3.11.174.tgz", "https://registry.npmjs.org/pdfjs-dist/-/pdfjs-dist-3.11.174.tgz",
         "11402926f38e7d5c71e63f4c3fdcfcb9172afd5bd202900994cecfa8ee7a98c4")
PDFJS_FILES = ("pdf.min.js", "pdf.worker.min.js")
# mammoth.js (BSD-2-Clause): the page converts a dropped .docx to Markdown before the upload.
MAMMOTH = ("mammoth-1.13.1.tgz", "https://registry.npmjs.org/mammoth/-/mammoth-1.13.1.tgz",
           "1cd9a789b525f3e1ea57a1d3a0f7362170378dc784762d728d6e4a4ea7ac1395")
PYODIDE_FILES = ("pyodide.mjs", "pyodide.asm.js", "pyodide.asm.wasm", "pyodide-lock.json")
JSD = "https://cdn.jsdelivr.net/pyodide/v0.29.3/full/"
PYPI = "https://files.pythonhosted.org/packages/py3/"
# genanki (build_deck.py) and what it imports; sqlite3 and pyyaml are compiled for Pyodide.
WHEELS = {
    "genanki-0.13.1-py3-none-any.whl": "65b59434008588a1213b940474d1aca8cca83243af6fc0e26200b560efe4d9e3",
    "cached_property-2.0.1-py3-none-any.whl": "f617d70ab1100b7bcf6e42228f9ddcb78c676ffa167278d9f730d1c2fba69ccb",
    "chevron-0.14.0-py3-none-any.whl": "fbf996a709f8da2e745ef763f482ce2d311aa817d287593a5b990d6d6e4f0443",
    "frozendict-2.5.1-py3-none-any.whl": "b6e602e286b912beca1e12615f50eda6c74646b440c8cfde34221adee6c98c5e",
    "sqlite3-1.0.0-cp313-cp313-pyodide_2025_0_wasm32.whl": "aab7214b987a3803fca283a8221e4b9d3274abc05d0cf506ea1a2ae7e09e3bf0",
    "pyyaml-6.0.2-cp313-cp313-pyodide_2025_0_wasm32.whl": "d0b3d100f3ebe90c0ea62f04d9ac2d3c38ca0023be5d240ef92c77b94c9495f8",
    # pdf_fields.py: the boxes to tick as form fields (pure Python), the same version as requirements.txt.
    "pypdf-6.17.0-py3-none-any.whl": "5bd827266a21553b74d910e350131a6227b72f2ab4209bf372814b8195fa11c5",
}
TYPST_ASSETS = "https://raw.githubusercontent.com/typst/typst-assets/v0.14.2/files/fonts/"
TYPST_FONTS = {
    "NewCMMath-Regular.otf": "ad746f5307fed53d8e5d7d201f5054abe73f1f47c51040767d898e3481c6e648",
    "NewCMMath-Book.otf": "765b14d6f8a8d3e9b319f168cc1b10dd89df38d34108e75b44013904bb173218",
    "NewCMMath-Bold.otf": "9cf39c5665ca73d4d5921628798126daa7eec4db3b83e0ca617c224d0c0ddd56",
    "DejaVuSansMono.ttf": "b4a6c3e4faab8773f4ff761d56451646409f29abedd68f05d38c2df667d3c582",
    "DejaVuSansMono-Bold.ttf": "bce60f1b4421acd9ea51ba6623d7024ecbe6817a953e3654df62a5e6bdf8f769",
    "DejaVuSansMono-Oblique.ttf": "742097840c541870e8d6dc5c9b37bb1ceeea6c0dedd1d475faf903ef9df734b0",
    "DejaVuSansMono-BoldOblique.ttf": "91713a71d550bba22c2a6b2bb2a9ad8f9a159e12e4e9f0a5b2677998ba21213e",
}
TC_FILES = ("typst_ts_web_compiler.mjs", "typst_ts_web_compiler_bg.wasm")
PAGE = ("index.html", "methode.js", "atelier.js", "engine.js")
# What the page's Python needs from the skill, under skill/ in engine.json.
SKILL_PARTS = ("scripts", "skins", "templates", "schemas", "assets/typst-packages",
               "assets/typst-pdf", "assets/apkg-core",  # render_typst.py and build_deck.py load them
               "examples/fractions-fr/Components", "examples/ddd-en/Components")
# assets/ folders the page does not need: fonts come apart (fonts/), the others serve HTML outputs
# or the release zip, which the Atelier does not build.
ASSETS_NOT_SHIPPED = {"fonts", "offline", "taste-kit", "page-guard"}
SKIP_NAMES = {"learner.md", "__pycache__", ".DS_Store"}  # learner.md is personal, never published
SKIP_SUFFIXES = {".pyc", ".pdf", ".apkg", ".zip"}


class BuildError(Exception):
    def __init__(self, msg, code=1):
        super().__init__(msg)
        self.code = code


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def fetch(name, url, digest, cache, local=None):
    """The file, from a local folder, the cache or the network; refused unless its sha256 is digest."""
    for p in ([local / name] if local else []) + [cache / name]:
        if p.is_file():
            data = p.read_bytes()
            if sha256(data) != digest:
                raise BuildError(f"{p}: sha256 {sha256(data)}, expected {digest}", 3)
            return data
    try:
        with urllib.request.urlopen(url, timeout=120) as r:
            data = r.read()
    except OSError as e:
        raise BuildError(f"{name}: download failed from {url} ({e}); give a local copy", 3)
    if sha256(data) != digest:
        raise BuildError(f"{name}: {url} is not the pinned file (sha256 {sha256(data)})", 3)
    cache.mkdir(parents=True, exist_ok=True)
    (cache / name).write_bytes(data)
    return data


def wheel_url(name):
    if "pyodide_" in name:
        return JSD + name
    project = name.split("-")[0]
    return f"{PYPI}{project[0]}/{project}/{name}"


def skill_files():
    """{path under skill/: bytes} for SKILL_PARTS, sorted, without personal or generated files."""
    out = {}
    for part in SKILL_PARTS:
        root = SKILL / part
        for p in sorted(root.rglob("*")):
            rel = p.relative_to(SKILL)
            if not p.is_file() or p.suffix in SKIP_SUFFIXES or any(x in SKIP_NAMES or x.startswith(".") for x in rel.parts):
                continue
            out[rel.as_posix()] = p.read_bytes()
    return out


def unzip_wheels(wheels):
    """{path under site/: bytes} from {name: wheel bytes}; a wheel is a zip of its import tree."""
    out = {}
    for name in sorted(wheels):
        with zipfile.ZipFile(io.BytesIO(wheels[name])) as z:
            for info in sorted(z.infolist(), key=lambda i: i.filename):
                if info.is_dir() or info.filename.endswith(".pyc"):
                    continue
                if ".." in Path(info.filename).parts or info.filename.startswith("/"):
                    raise BuildError(f"{name}: unsafe path {info.filename}")
                out["site/" + info.filename] = z.read(info)
    return out


def engine_bundle(wheels):
    """engine.json: {path: base64}, written under /w/ by engine.js."""
    files = {"skill/" + k: v for k, v in skill_files().items()}
    files.update(unzip_wheels(wheels))
    for n in ("typst_shim.py", "atelier_py.py"):
        files["workshop/" + n] = (WORKSHOP / n).read_bytes()
    return json.dumps({k: base64.b64encode(files[k]).decode() for k in sorted(files)},
                      separators=(",", ":")).encode()


def styles_json():
    sys.path.insert(0, str(SKILL / "scripts"))
    try:
        import styles
    finally:
        sys.path.pop(0)
    data = {lg: dict(styles.catalogue(lg), recommendations=styles.table(lg)) for lg in ("fr", "en")}
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def pyodide_files(tgz):
    out = {}
    with tarfile.open(fileobj=io.BytesIO(tgz), mode="r:gz") as t:
        for n in PYODIDE_FILES + ("python_stdlib.zip",):
            out[n] = t.extractfile("package/" + n).read()
    out["stdlib.json"] = json.dumps(base64.b64encode(out.pop("python_stdlib.zip")).decode()).encode()
    return out


def pdfjs_files(tgz):
    with tarfile.open(fileobj=io.BytesIO(tgz), mode="r:gz") as t:
        return {n: t.extractfile("package/build/" + n).read() for n in PDFJS_FILES}


def mammoth_files(tgz):
    with tarfile.open(fileobj=io.BytesIO(tgz), mode="r:gz") as t:
        return {"mammoth.browser.min.js": t.extractfile("package/mammoth.browser.min.js").read(),
                "mammoth.LICENSE": t.extractfile("package/LICENSE").read()}


def typst_ts(folder):
    sums = {}
    sf = folder / "SHA256SUMS"
    if not sf.is_file():
        raise BuildError(f"{folder}: no SHA256SUMS (the output of tools/typst-ts/build.sh)", 2)
    for line in sf.read_text().splitlines():
        if line.strip():
            h, n = line.split(None, 1)
            sums[n.strip().lstrip("*")] = h
    out = {}
    for n in TC_FILES:
        data = (folder / n).read_bytes()
        if sums.get(n) != sha256(data):
            raise BuildError(f"{folder / n}: does not match its SHA256SUMS")
        out[n] = data
    return out


def fonts(cache, local_dir=None):
    out = {}
    for p in sorted((SKILL / "assets" / "fonts").iterdir()):
        if p.suffix in (".ttf", ".otf"):
            out[p.name] = p.read_bytes()
    for n, h in TYPST_FONTS.items():
        out[n] = fetch(n, TYPST_ASSETS + n, h, cache, local_dir)
    return out


def assemble(files, out):
    """Write {path: bytes} into out (emptied first), assets.json, SHA256SUMS; check the size limit."""
    engine = sorted(p for p in files if p.split("/")[0] in ("tc", "py", "fonts") or p == "engine.json")
    files = dict(files)
    files["assets.json"] = json.dumps({"files": [{"path": p, "bytes": len(files[p]), "sha256": sha256(files[p])}
                                                 for p in engine]}, indent=1).encode()
    files["SHA256SUMS"] = "".join(f"{sha256(files[p])}  {p}\n" for p in sorted(files)).encode()
    total = sum(len(v) for v in files.values())
    if total >= LIMIT:
        raise BuildError(f"{total} bytes: more than the 64 MiB an artifact accepts in one publication")
    if out.exists():
        shutil.rmtree(out)
    for p, data in files.items():
        (out / p).parent.mkdir(parents=True, exist_ok=True)
        (out / p).write_bytes(data)
    return total


def build(args):
    out = Path(args.out)
    cache = out.parent / ".cache"
    local = Path(args.wheels) if args.wheels else None
    files = {}
    for n in PAGE:
        files[n] = (WORKSHOP / n).read_bytes()
    files["intake.json"] = (SKILL / "templates" / "intake.json").read_bytes()
    files["steps.json"] = (SKILL / "templates" / "steps.json").read_bytes()
    files["styles.json"] = styles_json()
    if args.pyodide:
        tgz = Path(args.pyodide).read_bytes()
        if sha256(tgz) != PYODIDE[2]:
            raise BuildError(f"{args.pyodide}: not the pinned Pyodide tarball", 3)
    else:
        tgz = fetch(PYODIDE[0], PYODIDE[1], PYODIDE[2], cache)
    files.update({"py/" + k: v for k, v in pyodide_files(tgz).items()})
    files.update({"pdfjs/" + k: v for k, v in pdfjs_files(fetch(PDFJS[0], PDFJS[1], PDFJS[2], cache, local)).items()})
    files.update({"vendor/" + k: v for k, v in mammoth_files(fetch(*MAMMOTH, cache, local)).items()})
    files.update({"tc/" + k: v for k, v in typst_ts(Path(args.typst_ts)).items()})
    files.update({"fonts/" + k: v for k, v in fonts(cache, local).items()})
    wheels = {n: fetch(n, wheel_url(n), h, cache, local) for n, h in WHEELS.items()}
    files["engine.json"] = engine_bundle(wheels)
    total = assemble(files, out)
    print(f"{out}: {len(files) + 2} files, {total / 1048576:.1f} MiB (limit 64 MiB)")
    return 0


def autotest():
    fails = []

    def ok(cond, what):
        if not cond:
            fails.append(what)

    sk = skill_files()
    ok("scripts/render_typst.py" in sk and "scripts/dossier.py" in sk and "scripts/styles.py" in sk, "skill scripts")
    ok(any(p.startswith("assets/typst-packages/") for p in sk), "Typst packages")
    ok("examples/fractions-fr/Components/course.md" in sk and "examples/ddd-en/Components/cards.json" in sk, "examples")
    # every assets/ folder a script reads is shipped (0.15.0 added typst-pdf and broke the page)
    import re
    used = {m for f in (SKILL / "scripts").glob("*.py")
            for m in re.findall(r'"assets"\s*/\s*"([\w-]+)"', f.read_text(encoding="utf-8"))}
    missing = sorted(u for u in used - ASSETS_NOT_SHIPPED if f"assets/{u}" not in SKILL_PARTS)
    ok(not missing, f"assets read by the scripts but not shipped: {missing}")
    ok(any(p.startswith("assets/typst-pdf/") for p in sk) and any(p.startswith("assets/apkg-core/") for p in sk),
       "typst-pdf and apkg-core shipped")
    ok(not any(p.endswith("learner.md") or p.endswith(".pyc") or "/__pycache__/" in p for p in sk), "no learner.md, no pyc")
    for n in PAGE + ("typst_shim.py", "atelier_py.py"):
        ok((WORKSHOP / n).is_file(), f"workshop/{n}")
    html = (WORKSHOP / "index.html").read_text(encoding="utf-8")
    ok("cdnjs" not in html and "jsdelivr" not in html, "index.html loads nothing from another host")
    for ref in ("methode.js", "atelier.js", "./pdfjs/pdf.min.js", "./pdfjs/pdf.worker.min.js"):
        ok(ref in html, f"index.html loads {ref}")
    st = json.loads(styles_json())
    ok(set(st) == {"fr", "en"} and len(st["fr"]["styles"]) == 4, "styles.json")
    ok("|pass|" in st["fr"]["recommendations"], "styles.json: recommendation without answers")
    intake = json.loads((SKILL / "templates" / "intake.json").read_text(encoding="utf-8"))
    ok(intake.get("steps") and intake.get("outputs"), "intake.json")
    steps = json.loads((SKILL / "templates" / "steps.json").read_text(encoding="utf-8"))
    ok(set(steps.get("natures", {})) == {"ia", "calc", "you"} and steps.get("commands"), "steps.json")
    # wheels: unzipped with their paths; an unsafe path is refused
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("pkg/__init__.py", "x = 1\n")
        z.writestr("pkg/__pycache__/a.pyc", "")
    ok(unzip_wheels({"pkg-1-py3-none-any.whl": buf.getvalue()}) == {"site/pkg/__init__.py": b"x = 1\n"}, "unzip wheels")
    bad = io.BytesIO()
    with zipfile.ZipFile(bad, "w") as z:
        z.writestr("../evil.py", "")
    try:
        unzip_wheels({"bad.whl": bad.getvalue()})
        ok(False, "unsafe wheel path refused")
    except BuildError:
        pass
    ok(wheel_url("genanki-0.13.1-py3-none-any.whl") == PYPI + "g/genanki/genanki-0.13.1-py3-none-any.whl", "pypi url")
    ok(wheel_url("sqlite3-1.0.0-cp313-cp313-pyodide_2025_0_wasm32.whl").startswith(JSD), "pyodide url")
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "x.bin").write_bytes(b"abc")
        try:
            fetch("x.bin", "http://invalid.invalid/x", "0" * 64, d / "cache", d)
            ok(False, "a wrong sha256 is refused")
        except BuildError as e:
            ok(e.code == 3, "wrong sha256: exit code 3")
        ok(fetch("x.bin", "http://invalid.invalid/x", sha256(b"abc"), d / "cache", d) == b"abc", "local copy")
        total = assemble({"index.html": b"<!DOCTYPE html>", "tc/a.wasm": b"\0asm", "engine.json": b"{}"}, d / "out")
        a = json.loads((d / "out" / "assets.json").read_text())
        ok([f["path"] for f in a["files"]] == ["engine.json", "tc/a.wasm"], "assets.json lists the engine files")
        ok("index.html" in (d / "out" / "SHA256SUMS").read_text() and total > 0, "SHA256SUMS")
        try:
            assemble({"big": b"\0" * LIMIT}, d / "out2")
            ok(False, "size limit")
        except BuildError:
            pass
    if fails:
        print("autotest: FAILED")
        for f in fails:
            print("  -", f)
        return 1
    print(f"autotest: ok ({len(sk)} skill files, {len(WHEELS)} wheels pinned, {len(TYPST_FONTS)} Typst fonts pinned)")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--typst-ts", help="output folder of tools/typst-ts/build.sh")
    ap.add_argument("--out", default=str(REPO / "dist" / "atelier"))
    ap.add_argument("--wheels", help="folder with local copies of the wheels and Typst fonts")
    ap.add_argument("--pyodide", help="local copy of pyodide-0.29.3.tgz")
    ap.add_argument("--autotest", action="store_true")
    args = ap.parse_args()
    if args.autotest:
        return autotest()
    if not args.typst_ts:
        ap.print_usage()
        return 2
    try:
        return build(args)
    except BuildError as e:
        print(f"error: {e}")
        return e.code


if __name__ == "__main__":
    sys.exit(main())
