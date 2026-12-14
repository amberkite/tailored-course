#!/usr/bin/env python3
"""package.py - build the release zips of the skills: self-contained, reproducible, checked.

Python standard library only; runs the same on macOS, Linux and Windows.

Output, in dist/ by default (ignored by git):
    <skill>-<version>.zip          one per skill; version read from metadata.version in SKILL.md
    <plugin>-<version>.zip         every skill; name and version read from .claude-plugin/plugin.json
    SHA256SUMS                     "<sha256>  <zip name>", one line per zip, sorted

Each zip holds the skill folder at its root, named exactly like the skill (claude.ai requires it),
with SKILL.md, LICENSE, requirements.txt, scripts, references, templates, assets and an INSTALL.md
(English then French, rendered from scripts/INSTALL.zip.md). Left out: README, ROADMAP, the heavy
examples (only the small text files the skill or its self-tests name are kept; examples/README.md
points to GitHub for the rest), __pycache__, .DS_Store, hidden and development files.

Typst engine: a skill with scripts/render_typst.py ships its .typ templates, the Typst packages
of assets/typst-packages/ (cmarker, mitex, with their licences) and its fonts; --check refuses a
zip without them (TYPST_NEEDS).

Offline libraries: a skill that ships scripts/cdn_assets.py (flow-tailored-course) gets
assets/offline/ in its zip: KaTeX (with its fonts), marked and Paged.js, at the versions and
sha384 hashes pinned in cdn_assets.py, plus their licences. They are downloaded once from the
jsDelivr CDN into dist/.cache/, checked against the pinned hashes (a different file is refused),
and reused on the next run. cdn_assets.py takes assets/offline/ by default, so the pages the
unzipped skill builds need no network. Without network and without a cache, the build stops with
exit code 3; --no-offline builds without the libraries (pages then load them from the CDN).

Reproducible: entries sorted, every date set to 1980-01-01 00:00, permissions 0644 (files) and
0755 (folders), text files with LF line endings, fixed compression. Two builds of the same tree
give the same bytes.

Usage:
    python3 scripts/package.py                      build every zip into dist/
    python3 scripts/package.py --skill build-anki-deck   one skill (repeat for several; no bundle zip)
    python3 scripts/package.py --out DIR            another output folder (cache: DIR/.cache)
    python3 scripts/package.py --no-offline         without the offline libraries
    python3 scripts/package.py --check              build, then unzip each zip in a temporary folder
                                                    and run there check_frontmatter.py, every
                                                    script's --autotest and, with the offline
                                                    libraries, two pages checked by page_guard.py
                                                    with no CDN address left
    python3 scripts/package.py --autotest           self-test, no network
Windows: `py scripts\\package.py ...`.

Exit codes: 0 success, 1 a check or the self-test failed, 2 usage error, 3 offline libraries
unavailable (no network and no cache) or not the pinned files.
"""
import argparse
import base64
import hashlib
import json
import os
import re
import shutil
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "scripts"
TEMPLATE = SCRIPTS / "INSTALL.zip.md"
REPO_URL = "https://github.com/amberkite/tailored-course"
ZIP_DATE = (1980, 1, 1, 0, 0, 0)
FILE_MODE = 0o100644
DIR_MODE = 0o040755
TEXT_SUFFIXES = {".md", ".py", ".txt", ".json", ".css", ".html", ".svg", ".js", ".sh", ".ps1",
                 ".yml", ".yaml", ".csv", ".tsv", ".typ", ".toml", ""}
# A skill with a Typst engine (scripts/render_typst.py) renders offline only if its zip holds its
# templates (one per skin and the shared module), the Typst packages it loads (with their licences)
# and the fonts (text, box symbols) with their licences.
TYPST_NEEDS = ("skins/_common.typ", "skins/basic.typ", "skins/clean.typ", "skins/encre.typ", "skins/lisible.typ",
               "skins/encyclo.typ", "skins/tokens/encyclo.typ", "skins/tokens/encyclo.css",
               # the generated tokens of each skin: the .typ for Typst, the .css for the stylesheet (both engines)
               "skins/tokens/basic.typ", "skins/tokens/clean.typ", "skins/tokens/encre.typ", "skins/tokens/lisible.typ",
               "skins/tokens/basic.css", "skins/tokens/clean.css", "skins/tokens/encre.css", "skins/tokens/lisible.css",
               "assets/typst-packages/preview/cmarker/0.1.8/LICENSE",
               "assets/typst-packages/preview/cmarker/0.1.8/plugin.wasm",
               "assets/typst-packages/preview/mitex/0.2.8/LICENSE",
               "assets/typst-packages/preview/mitex/0.2.8/mitex.wasm",
               "assets/typst-packages/preview/droplet/0.3.1/LICENSE",
               "assets/typst-packages/preview/droplet/0.3.1/src/droplet.typ",
               "assets/fonts/texgyretermes-regular.otf", "assets/fonts/texgyretermes-bold.otf",
               "assets/fonts/texgyretermes-italic.otf", "assets/fonts/texgyretermes-bolditalic.otf",
               "assets/fonts/AtkinsonHyperlegible-Regular.ttf", "assets/fonts/OFL.txt",
               "assets/fonts/texgyreheros-regular.otf", "assets/fonts/texgyreheros-bold.otf",
               "assets/fonts/texgyreheros-italic.otf", "assets/fonts/texgyreheros-bolditalic.otf",
               "assets/fonts/GUST-FONT-LICENSE.txt", "assets/fonts/NotoEmoji.ttf",
               "assets/fonts/OFL-NotoEmoji.txt", "assets/fonts/SOURCES.txt")
# Left out everywhere: names, and suffixes.
SKIP_NAMES = {"__pycache__", ".DS_Store", ".pytest_cache", ".venv", "venv", "out", "output",
              "node_modules", "Thumbs.db", "desktop.ini"}
SKIP_SUFFIXES = {".pyc", ".pyo", ".log", ".apkg", ".tmp", ".swp"}
# Left out at the root of a skill folder: documentation for GitHub readers, not for the agent.
SKIP_AT_ROOT = re.compile(r"^(README|ROADMAP)(\.[a-z]{2})?\.md$")
# Kept from examples/: small text files the skill, its references or its self-tests name.
KEEP_EXAMPLES = {
    "flow-tailored-course": (
        "examples/fractions-fr/Components/practice.json",
        "examples/fractions-fr/Components/simulation.json",
        "examples/fractions-fr/Components/training.json",
        "examples/simulation-fractions-fr.json",
        "examples/simulation-physics-en.json",
        "examples/layout/Skins_showcase.pdf",
        "examples/layout/Layout_explorer.html",
    ),
}
OFFLINE_DIR = "assets/offline"
CDN = "https://cdn.jsdelivr.net/npm/"
# Files of the offline folder that cdn_assets.py does not pin itself (KaTeX fonts, licences),
# sha384 read on 2026-12-12 from the CDN at the versions pinned in cdn_assets.py.
# {katex} {marked} {paged} are replaced by those versions; a version change makes a hash
# mismatch, so the build stops instead of shipping an unchecked file.
EXTRA_FILES = {
    "LICENSE-katex.txt": ("katex@{katex}/LICENSE",
                          "sha384-8/FKNbIH5mozwy+sV5pgpgutNbMMGyLRBrS03uW5zky5crMM84tQVBEjiOEkDuqL"),
    "LICENSE-marked.md": ("marked@{marked}/LICENSE.md",
                          "sha384-61EZB/aHzoKVT71zYfgKtxFiu+RWPSi9UH34kVJPMyzaTcFdbvH0liFiUwpiBNqY"),
    "LICENSE-pagedjs.md": ("pagedjs@{paged}/LICENSE.md",
                           "sha384-ScdrHfp6VA2OJkUbolJNu90iRdZ5VAhW63H8XbF26hoiyybUkrtuxl/oEtQutZg4"),
}
KATEX_FONTS = {
    "KaTeX_AMS-Regular": "sha384-PY9KakbvJJoGRFr9TsImY6e9PzVmMRFtphQ0xTPhQj7VgIR9nnPXP2nA4P49sNux",
    "KaTeX_Caligraphic-Bold": "sha384-GhFwF3Lk94gRRX3fKvK8qVRIaPRKBawaOWoLpTeJCC1rYaTrY7A8sjVjyaJCdvb0",
    "KaTeX_Caligraphic-Regular": "sha384-0LpsQdZ8FRkW+0vIhMl+kNMsgYPhTA7pbCJDt43k6AHTpq7dv67sLl+bIaMuOiON",
    "KaTeX_Fraktur-Bold": "sha384-23N9yDc6628Shv+2pdeDIDYIXemJPKfZaANtneHGjhBoaxqeQsZQFBRLj+0/drG9",
    "KaTeX_Fraktur-Regular": "sha384-N4B5/o3aSwC8EE7MIGghu2mB6cSIwYHNyiY9bhuVnozyLoHpYT+VEEjdYqJ+7mN7",
    "KaTeX_Main-Bold": "sha384-MnzwPa3V5+Sly78huHTxfNszB+vQQmvhX4O4+m3UZ7LzQoA9wxEhsgxQsvW1y8dV",
    "KaTeX_Main-BoldItalic": "sha384-XtHiL6YLLShFl6oq2ZOcqTQBsloU+AvJDaGE7Xz/76bt4BWZuJn8tsj7dHnKndKi",
    "KaTeX_Main-Italic": "sha384-pZ+saBD2/qiUjsKqk1z1NqixWQMZGxYCRcit0Dqfscp5Mj2xUX8bxMm8iKOYsAsQ",
    "KaTeX_Main-Regular": "sha384-K4rU/m6R4ygdFA2s4iphVuNOm4ksiQlo7BPut2DKbuGQFsmOTsh1vie2QdS8+qD/",
    "KaTeX_Math-BoldItalic": "sha384-/bG/IuB65SsDidFgz28e7vwT1pxHih+EkPgQpjqmDVtOaSsPi/CXI7uT4nJnozAI",
    "KaTeX_Math-Italic": "sha384-ahAgpD3waV7F+QiHuM0WaQnVF/FMS0RXhS0dsThbGBuwv3RPHoxvT/8UGwzyOATH",
    "KaTeX_SansSerif-Bold": "sha384-FWRmzdMUcxpbgWzOqA1THk/7QOuMshS6cTUeprW3TVnzjVrGnO9oCvWhE9lEwgGX",
    "KaTeX_SansSerif-Italic": "sha384-cIAn4buHZvRkXL5LFuK8pAPVzxv0niY78zTOBRHvRmalHZh9IYFAzZQPwNnHj05g",
    "KaTeX_SansSerif-Regular": "sha384-hFb2fFUxKsM3r80syP3hRUPdmRjMS09eYDF7almTU926xWabYjc1wdbrC7CaV5N/",
    "KaTeX_Script-Regular": "sha384-A6AdZ/mywRJao07EiGdwk4swWZyx+X1pi9aYMAdEYNUcIzbZzbrOlEnIBFn2tUvI",
    "KaTeX_Size1-Regular": "sha384-vXXP3yBdT6+htUbz5gNLFqA/PE6AUmW++GDGZTnxOaHX2IFPIG1ie1qo3Ra6QXHy",
    "KaTeX_Size2-Regular": "sha384-hCKAtKJzh4FhbOKEWInGgZoaS+sek0VFv7B866K51w2+KRZ5E6GJcpWQHbEPGPZz",
    "KaTeX_Size3-Regular": "sha384-dJES0vnXQqt06SV8gVM87Qsddvp2jjMCSjJ/jfADNWOP1feq4AqxkHeo/HZRTeya",
    "KaTeX_Size4-Regular": "sha384-N0i7aW7M3/ioHKtRjR78Td+YATjbmUh0waMuUQOjBtv/bp4qTWd58I4etzZ71USy",
    "KaTeX_Typewriter-Regular": "sha384-EwGF1si4JOX2592vVUMe7CnToRBlq2lo+w+8tVWLrJW5ZiwBuSry7Ozgs+cGHjmB",
}
OFFLINE_README = """# Offline copies of the page libraries

Copied by `scripts/package.py` of {repo} from the jsDelivr CDN and checked against the
sha384 hashes pinned in `../../scripts/cdn_assets.py` (fonts and licences: in `package.py`).
`cdn_assets.py` takes this folder by default: the pages the skill builds embed these files and
need no network. Set `FLOW_TAILORED_COURSE_ASSETS=cdn` to load them from the CDN instead.

| File | Library | Licence |
|---|---|---|
| `katex.min.css`, `katex.min.js`, `fonts/KaTeX_*.woff2` | KaTeX {katex} | MIT, `LICENSE-katex.txt` |
| `marked.min.js` | marked {marked} | MIT, `LICENSE-marked.md` |
| `paged.min.js` | Paged.js {paged} | MIT, `LICENSE-pagedjs.md` |
"""
EXAMPLES_README = """# Examples

The complete examples (course PDFs, decks, mock exams, HTML pages, the layout explorer and the
skins showcase) are not in this zip, to keep it small. They are on GitHub:
{repo}/tree/main/skills/{skill}/examples

Kept here, because the skill or its self-tests read them: {kept}.
"""


class OfflineError(Exception):
    """The offline libraries cannot be fetched, or a file is not the pinned one."""


def sri(data):
    return "sha384-" + base64.b64encode(hashlib.sha384(data).digest()).decode("ascii")


def to_lf(data):
    return data.replace(b"\r\n", b"\n")


# ---------------------------------------------------------------- reading the repository

def read_version(skill_dir):
    """metadata.version of a SKILL.md, read with the parser of check_frontmatter.py."""
    sys.path.insert(0, str(SCRIPTS))
    try:
        import check_frontmatter
    finally:
        sys.path.pop(0)
    text = (skill_dir / "SKILL.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    data, errors = check_frontmatter.parse(text)
    meta = data.get("metadata") if isinstance(data.get("metadata"), dict) else {}
    version = str(meta.get("version", "")).strip()
    name = str(data.get("name", "")).strip()
    if errors or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+([.-][0-9A-Za-z.-]+)?", version):
        raise ValueError(f"{skill_dir.name}: no readable metadata.version in SKILL.md")
    if name != skill_dir.name:
        raise ValueError(f"{skill_dir.name}: name in SKILL.md is {name!r}, not the folder name")
    return version


def find_skills(skills_root):
    return sorted(p for p in skills_root.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())


def plugin_name_version(repo):
    path = repo / ".claude-plugin" / "plugin.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ValueError(f"{path.relative_to(repo).as_posix()} is missing or not valid JSON ({e})")
    name, version = (data.get("name"), data.get("version")) if isinstance(data, dict) else (None, None)
    if not (isinstance(name, str) and name.strip() and isinstance(version, str) and version.strip()):
        raise ValueError(f"{path.relative_to(repo).as_posix()} needs a non-empty \"name\" and \"version\"")
    return name.strip(), version.strip()


def skill_files(skill_dir):
    """(path inside the skill folder, Path) of every file to ship, sorted."""
    keep = set(KEEP_EXAMPLES.get(skill_dir.name, ()))
    out = []
    for path in sorted(skill_dir.rglob("*")):
        rel = path.relative_to(skill_dir).as_posix()
        parts = rel.split("/")
        if not path.is_file():
            continue
        if any(p in SKIP_NAMES or p.startswith(".") for p in parts):
            continue
        if path.suffix.lower() in SKIP_SUFFIXES:
            continue
        if len(parts) == 1 and SKIP_AT_ROOT.match(parts[0]):
            continue
        if rel == "INSTALL.md" or rel.startswith(OFFLINE_DIR + "/"):
            continue  # written by the build
        if parts[0] == "examples" and rel not in keep:
            continue
        out.append((rel, path))
    missing = keep - {r for r, _ in out}
    if missing:
        raise ValueError(f"{skill_dir.name}: kept examples missing: {', '.join(sorted(missing))}")
    return out


# ---------------------------------------------------------------- offline libraries

def offline_spec(skill_dir):
    """[(path in assets/offline, CDN path, sha384)] for a skill with scripts/cdn_assets.py, else []."""
    helper = skill_dir / "scripts" / "cdn_assets.py"
    if not helper.is_file():
        return []
    sys.path.insert(0, str(helper.parent))
    try:
        import importlib
        cdn_assets = importlib.import_module("cdn_assets")
        cdn_assets = importlib.reload(cdn_assets)
    finally:
        sys.path.pop(0)
    versions = {"katex": cdn_assets.KATEX_VERSION, "marked": cdn_assets.MARKED_VERSION,
                "paged": cdn_assets.PAGED_VERSION}
    spec = [(local, cdn_path, pinned) for cdn_path, pinned, local in cdn_assets.LIBS.values()]
    spec += [(f"fonts/{name}.woff2", f"katex@{versions['katex']}/dist/fonts/{name}.woff2", h)
             for name, h in KATEX_FONTS.items()]
    spec += [(local, cdn_path.format(**versions), h) for local, (cdn_path, h) in EXTRA_FILES.items()]
    return sorted(spec), versions


def ssl_context():
    try:
        import certifi  # optional: the python.org builds for macOS have no system certificates
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


def download(url, attempts=3):
    ctx = ssl_context()
    last = None
    for i in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "tailored-course-package"})
            with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
                return r.read()
        except (urllib.error.URLError, OSError) as e:
            last = e
            time.sleep(1 + i)
    raise OfflineError(f"cannot download {url}: {last}")


def fetch_offline(spec, cache, fetch=download):
    """{path in assets/offline: bytes}, from the cache or the CDN, each checked against its hash."""
    out = {}
    for local, cdn_path, pinned in spec:
        cached = cache / cdn_path
        data = cached.read_bytes() if cached.is_file() else None
        if data is not None and sri(data) != pinned:
            data = None  # a stale or altered cache entry is fetched again
        if data is None:
            data = fetch(CDN + cdn_path)
            if sri(data) != pinned:
                raise OfflineError(f"{cdn_path}: the downloaded file is not the pinned one "
                                   f"(sha384 differs); refusing it")
            cached.parent.mkdir(parents=True, exist_ok=True)
            cached.write_bytes(data)
        out[local] = data
    return out


# ---------------------------------------------------------------- writing the zips

def zip_entries(skill_dir, version, offline, template):
    """{path inside the zip: bytes} for one skill (folder name at the root)."""
    name = skill_dir.name
    entries = {}
    for rel, path in skill_files(skill_dir):
        data = path.read_bytes()
        if path.suffix.lower() in TEXT_SUFFIXES:
            data = to_lf(data)
        entries[f"{name}/{rel}"] = data
    entries[f"{name}/INSTALL.md"] = to_lf(template.replace("{{SKILL}}", name)
                                          .replace("{{VERSION}}", version).encode("utf-8"))
    kept = KEEP_EXAMPLES.get(name)
    if kept:
        entries[f"{name}/examples/README.md"] = EXAMPLES_README.format(
            repo=REPO_URL, skill=name, kept=", ".join(f"`{k}`" for k in kept)).encode("utf-8")
    if offline:
        files, versions = offline
        for local, data in files.items():
            entries[f"{name}/{OFFLINE_DIR}/{local}"] = data
        entries[f"{name}/{OFFLINE_DIR}/README.md"] = OFFLINE_README.format(
            repo=REPO_URL, **versions).encode("utf-8")
    return entries


def write_zip(target, entries):
    """Write a reproducible zip: sorted entries, folders listed, fixed dates and permissions."""
    folders = set()
    for path in entries:
        parts = path.split("/")[:-1]
        for i in range(1, len(parts) + 1):
            folders.add("/".join(parts[:i]) + "/")
    tmp = target.with_suffix(".zip.part")
    with zipfile.ZipFile(tmp, "w") as z:
        for path in sorted(folders | set(entries)):
            info = zipfile.ZipInfo(path, date_time=ZIP_DATE)
            info.create_system = 3  # Unix, so the permissions below are read
            if path.endswith("/"):
                info.external_attr = (DIR_MODE << 16) | 0x10
                info.compress_type = zipfile.ZIP_STORED
                z.writestr(info, b"")
            else:
                info.external_attr = FILE_MODE << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, entries[path], compresslevel=9)
    os.replace(tmp, target)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(repo, out, only=(), offline=True, fetch=download, quiet=False):
    """Build the zips; return the list of zip paths. Raises ValueError, OfflineError."""
    skills_root = repo / "skills"
    skills = find_skills(skills_root)
    names = [s.name for s in skills]
    for n in only:
        if n not in names:
            raise ValueError(f"unknown skill: {n} (skills: {', '.join(names)})")
    if only:
        skills = [s for s in skills if s.name in only]
    template = (repo / "scripts" / "INSTALL.zip.md").read_text(encoding="utf-8")
    out.mkdir(parents=True, exist_ok=True)
    cache = out / ".cache"
    per_skill, zips = {}, []
    for skill in skills:
        version = read_version(skill)
        off = None
        found = offline_spec(skill)
        if offline and found:
            spec, versions = found
            off = (fetch_offline(spec, cache, fetch), versions)
        entries = zip_entries(skill, version, off, template)
        per_skill[skill.name] = entries
        target = out / f"{skill.name}-{version}.zip"
        write_zip(target, entries)
        zips.append(target)
    if not only:
        plugin, version = plugin_name_version(repo)
        merged = {}
        for entries in per_skill.values():
            merged.update(entries)
        target = out / f"{plugin}-{version}.zip"
        write_zip(target, merged)
        zips.append(target)
    sums = "".join(f"{sha256(z)}  {z.name}\n" for z in sorted(zips))
    (out / "SHA256SUMS").write_bytes(sums.encode("ascii"))
    if not quiet:
        for z in sorted(zips):
            size = z.stat().st_size
            print(f"{z.name}: {size} bytes ({size / 1024 / 1024:.2f} MB)")
        print(f"SHA256SUMS: {len(zips)} lines, in {out}")
    return sorted(zips)


# ---------------------------------------------------------------- checking the zips

def run(cmd, cwd, env, quiet=True):
    r = subprocess.run(cmd, cwd=str(cwd), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, encoding="utf-8", errors="replace")
    if r.returncode and quiet:
        print(r.stdout[-3000:])
    return r.returncode


def check_env():
    env = {k: v for k, v in os.environ.items()
           if k not in ("FLOW_TAILORED_COURSE_ASSETS", "FLOW_TAILORED_COURSE_TEST_ASSETS")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    return env


CDN_ADDRESS = re.compile(r"""(?:src|href)\s*=\s*["']https?://""", re.I)


SKILL_ZIP = re.compile(r"^(.+)-[0-9]+\.[0-9]+\.[0-9]+(?:[.-][0-9A-Za-z.-]+)?\.zip$")
EXAMPLE_REF = re.compile(r"examples/[A-Za-z0-9_./-]*[A-Za-z0-9_/]")


def check_example_paths(top, skill):
    """Every examples/... path cited by SKILL.md or references/ exists in the unzipped skill,
    or its line says to take it from GitHub."""
    bad = []
    docs = [skill / "SKILL.md"] + sorted((skill / "references").rglob("*.md"))
    for doc in docs:
        if not doc.is_file():
            continue
        lines = doc.read_text(encoding="utf-8", errors="replace").splitlines()
        for i, line in enumerate(lines):
            for ref in EXAMPLE_REF.findall(line):
                if (skill / ref.rstrip("/")).exists():
                    continue
                around = " ".join(lines[max(0, i - 1):i + 2]).lower()
                if "github" in around:
                    continue
                bad.append(f"{top}: {doc.relative_to(skill).as_posix()}:{i + 1} cites {ref}, not in the zip, "
                           "no written fallback")
    return bad


def check_zip(zip_path, repo, run_scripts=True):
    """Problems found in one zip, unzipped in a temporary folder."""
    bad = []
    env = check_env()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:  # Windows: files held by a browser
        root = Path(d)
        with zipfile.ZipFile(zip_path) as z:
            names = z.namelist()
            for n in names:
                if n.startswith("/") or ".." in n.split("/") or "\\" in n:
                    bad.append(f"unsafe path in the zip: {n}")
            z.extractall(root)
        tops = sorted({n.split("/", 1)[0] for n in names})
        is_skill_zip = SKILL_ZIP.match(Path(zip_path).name)
        if is_skill_zip and (repo / "skills" / is_skill_zip.group(1)).is_dir() and tops != [is_skill_zip.group(1)]:
            bad.append(f"{Path(zip_path).name}: root folder is {tops}, expected {is_skill_zip.group(1)!r}")
        for top in tops:
            skill = root / top
            if not (skill / "SKILL.md").is_file():
                bad.append(f"{top}: no SKILL.md at the root of the folder")
                continue
            for needed in ("LICENSE", "requirements.txt", "INSTALL.md"):
                if not (skill / needed).is_file():
                    bad.append(f"{top}: {needed} missing")
            for p in skill.rglob("*"):
                rel = p.relative_to(skill).as_posix()
                if any(part in SKIP_NAMES for part in rel.split("/")) or p.suffix in SKIP_SUFFIXES:
                    bad.append(f"{top}: development file shipped: {rel}")
            bad += check_example_paths(top, skill)
            if (skill / "scripts" / "render_typst.py").is_file():
                bad += [f"{top}: Typst engine file missing: {n}" for n in TYPST_NEEDS if not (skill / n).is_file()]
            if (skill / "examples").is_dir():
                extra = [p for p in (skill / "examples").rglob("*") if p.is_file()
                         and p.relative_to(skill).as_posix() not in KEEP_EXAMPLES.get(top, ())
                         and p.name != "README.md"]
                if extra:
                    bad.append(f"{top}: heavy examples shipped: {len(extra)} files")
        if run_scripts:
            fm = run([sys.executable, str(repo / "scripts" / "check_frontmatter.py"), str(root)], root, env)
            if fm:
                bad.append(f"check_frontmatter.py: exit {fm}")
            for top in tops:
                skill = root / top
                for script in sorted((skill / "scripts").glob("*.py")):
                    if "--autotest" not in script.read_text(encoding="utf-8", errors="replace"):
                        continue
                    code = run([sys.executable, f"scripts/{script.name}", "--autotest"], skill, env)
                    print(f"  {top}/scripts/{script.name} --autotest: exit {code}")
                    if code:
                        bad.append(f"{top}/scripts/{script.name} --autotest: exit {code}")
                if (skill / OFFLINE_DIR).is_dir():
                    bad += check_offline_pages(skill, env)
    return bad


def check_offline_pages(skill, env):
    """Build two pages from the kept examples with the bundled libraries: no CDN, page_guard clean."""
    bad = []
    jobs = (("build_practice_html.py", "examples/fractions-fr/Components/practice.json"),
            ("build_simulation_html.py", "examples/simulation-physics-en.json"))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        for script, example in jobs:
            if not (skill / "scripts" / script).is_file() or not (skill / example).is_file():
                bad.append(f"offline check: {script} or {example} missing")
                continue
            page = Path(d) / (Path(script).stem + ".html")
            code = run([sys.executable, f"scripts/{script}", example, str(page)], skill, env)
            if code or not page.is_file():
                bad.append(f"offline check: {script} exit {code}")
                continue
            html = page.read_text(encoding="utf-8")
            if CDN_ADDRESS.search(html):
                bad.append(f"offline check: {script} left a network address in a src or href")
            guard = run([sys.executable, "scripts/page_guard.py", str(page)], skill, env)
            if guard:
                bad.append(f"offline check: page_guard.py refused the {script} page (exit {guard})")
            else:
                print(f"  offline page ok: {script} ({len(html)} characters, no network address)")
    return bad


def check_all(zips, out, repo):
    bad = []
    sums = (out / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    listed = dict(reversed(line.split("  ", 1)) for line in sums)
    for z in zips:
        if listed.get(z.name) != sha256(z):
            bad.append(f"SHA256SUMS: wrong or missing line for {z.name}")
    singles = [z for z in zips if any(z.name.startswith(s.name + "-") for s in find_skills(repo / "skills"))]
    bundles = [z for z in zips if z not in singles]
    for z in singles:
        print(f"checking {z.name}")
        bad += [f"{z.name}: {b}" for b in check_zip(z, repo)]
    for z in bundles:
        print(f"checking {z.name} (same entries as the skill zips)")
        bad += [f"{z.name}: {b}" for b in check_zip(z, repo, run_scripts=False)]
        with zipfile.ZipFile(z) as zb:
            merged = {n: zb.read(n) for n in zb.namelist() if not n.endswith("/")}
        union = {}
        for s in singles:
            with zipfile.ZipFile(s) as zs:
                union.update({n: zs.read(n) for n in zs.namelist() if not n.endswith("/")})
        if merged != union:
            bad.append(f"{z.name}: not the union of the skill zips")
    return bad


# ---------------------------------------------------------------- self-test

def autotest():
    bad = []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        d = Path(d)
        repo = d / "repo"
        (repo / "scripts").mkdir(parents=True)
        (repo / ".claude-plugin").mkdir()
        (repo / ".claude-plugin" / "plugin.json").write_text('{"name": "bundle", "version": "1.2.3"}', newline="")
        (repo / "scripts" / "INSTALL.zip.md").write_text("# {{SKILL}} {{VERSION}}\r\n", encoding="utf-8", newline="")
        shutil.copy(SCRIPTS / "check_frontmatter.py", repo / "scripts" / "check_frontmatter.py")
        for name, version in (("alpha-one", "0.1.0"), ("beta-two", "2.0.1")):
            s = repo / "skills" / name
            for sub in ("scripts/__pycache__", "examples/big", "references"):
                (s / sub).mkdir(parents=True)
            (s / "SKILL.md").write_text(f"---\nname: {name}\ndescription: test\nmetadata:\n"
                                        f"  version: '{version}'\n---\n# x\r\n", encoding="utf-8", newline="")
            (s / "LICENSE").write_text("MIT\n", newline="")
            (s / "requirements.txt").write_text("x\n", newline="")
            (s / "README.md").write_text("readme\n", newline="")
            (s / "README.fr.md").write_text("lisez-moi\n", newline="")
            (s / "references" / "README.md").write_text("kept: not at the root\n", newline="")
            (s / ".DS_Store").write_bytes(b"\0")
            (s / "scripts" / "__pycache__" / "x.pyc").write_bytes(b"\0")
            (s / "scripts" / "tool.py").write_text("print('ok')\r\n", encoding="utf-8", newline="")
            (s / "examples" / "big" / "course.pdf").write_bytes(b"%PDF" + b"\0" * 1000)
            (s / "assets").mkdir()
            (s / "assets" / "font.woff2").write_bytes(b"\r\n\0binary")
        # 1. versions, names
        if read_version(repo / "skills" / "beta-two") != "2.0.1":
            bad.append("metadata.version not read")
        (repo / "skills" / "beta-two" / "SKILL.md").write_text("---\nname: other\ndescription: t\n---\n", newline="")
        try:
            read_version(repo / "skills" / "beta-two")
            bad.append("a SKILL.md without version or with another name was accepted")
        except ValueError:
            pass
        (repo / "skills" / "beta-two" / "SKILL.md").write_text(
            "---\nname: beta-two\ndescription: test\nmetadata:\n  version: '2.0.1'\n---\n# x\n", newline="")
        # 2. two builds give the same bytes; contents filtered; fixed dates and modes
        out1, out2 = d / "o1", d / "o2"
        z1 = build(repo, out1, offline=False, quiet=True)
        time.sleep(1.1)
        os.utime(repo / "skills" / "alpha-one" / "LICENSE")
        z2 = build(repo, out2, offline=False, quiet=True)
        if [z.name for z in z1] != ["alpha-one-0.1.0.zip", "beta-two-2.0.1.zip", "bundle-1.2.3.zip"]:
            bad.append(f"zip names: {[z.name for z in z1]}")
        if [sha256(a) for a in z1] != [sha256(b) for b in z2]:
            bad.append("two builds of the same tree differ")
        if (out1 / "SHA256SUMS").read_bytes() != (out2 / "SHA256SUMS").read_bytes():
            bad.append("SHA256SUMS differ between two builds")
        with zipfile.ZipFile(z1[0]) as z:
            names = z.namelist()
            infos = z.infolist()
            want = {"alpha-one/", "alpha-one/SKILL.md", "alpha-one/LICENSE", "alpha-one/requirements.txt",
                    "alpha-one/INSTALL.md", "alpha-one/scripts/", "alpha-one/scripts/tool.py",
                    "alpha-one/references/", "alpha-one/references/README.md", "alpha-one/assets/",
                    "alpha-one/assets/font.woff2"}
            if set(names) != want:
                bad.append(f"zip contents: extra {sorted(set(names) - want)}, missing {sorted(want - set(names))}")
            if names != sorted(names):
                bad.append("entries not sorted")
            if any(i.date_time != ZIP_DATE for i in infos):
                bad.append("a date is not fixed")
            if any((i.external_attr >> 16) not in (FILE_MODE, DIR_MODE) for i in infos):
                bad.append("a permission is not normalised")
            if z.read("alpha-one/scripts/tool.py") != b"print('ok')\n":
                bad.append("a text file kept CRLF line endings")
            if z.read("alpha-one/assets/font.woff2") != b"\r\n\0binary":
                bad.append("a binary file was changed")
            if z.read("alpha-one/INSTALL.md") != b"# alpha-one 0.1.0\n":
                bad.append("INSTALL.md not rendered")
        # 3. --skill: one zip, no bundle; unknown skill refused
        z3 = build(repo, d / "o3", only=("beta-two",), offline=False, quiet=True)
        if [z.name for z in z3] != ["beta-two-2.0.1.zip"]:
            bad.append("--skill did not build exactly one zip")
        try:
            build(repo, d / "o4", only=("nope",), offline=False, quiet=True)
            bad.append("an unknown skill was accepted")
        except ValueError:
            pass
        # 4. offline libraries: checked, cached, refused when altered, clear error without network
        files = {"lib.js": b"var a = 1;", "fonts/f.woff2": b"\0\1"}
        spec = [(k, "pkg@1/" + k, sri(v)) for k, v in sorted(files.items())]
        calls = []

        def fake(url):
            calls.append(url)
            return files[url.split("pkg@1/", 1)[1]]
        cache = d / "cache"
        got = fetch_offline(spec, cache, fake)
        if got != files or len(calls) != 2:
            bad.append("offline files not fetched and checked")
        fetch_offline(spec, cache, fake)
        if len(calls) != 2:
            bad.append("the cache was not reused")
        (cache / "pkg@1" / "lib.js").write_bytes(b"altered")
        fetch_offline(spec, cache, fake)
        if len(calls) != 3:
            bad.append("an altered cache entry was not fetched again")
        try:
            fetch_offline([("x.js", "pkg@1/x.js", sri(b"pinned"))], d / "c2", lambda u: b"other")
            bad.append("a file that is not the pinned one was accepted")
        except OfflineError:
            pass

        def no_network(url):
            raise OfflineError(f"cannot download {url}: no network")
        try:
            fetch_offline(spec, d / "c3", no_network)
            bad.append("no network did not stop the build")
        except OfflineError as e:
            if "cannot download" not in str(e):
                bad.append("the no-network error is not clear")
        # 5. the zip check catches a development file and a heavy example
        good = check_zip(z1[0], repo, run_scripts=False)
        if good:
            bad.append("check_zip flags a clean zip: " + "; ".join(good))
        dirty = d / "dirty.zip"
        write_zip(dirty, {"alpha-one/SKILL.md": b"x", "alpha-one/scripts/__pycache__/a.pyc": b"\0"})
        if not check_zip(dirty, repo, run_scripts=False):
            bad.append("check_zip missed a development file and missing LICENSE")
    # 6. the real repository: every skill has a version; the offline spec is complete
    for skill in find_skills(REPO / "skills"):
        try:
            read_version(skill)
            skill_files(skill)
        except ValueError as e:
            bad.append(str(e))
        if (skill / "scripts" / "render_typst.py").is_file():
            try:
                shipped = {rel for rel, _ in skill_files(skill)}
            except ValueError:
                shipped = set()
            bad += [f"{skill.name}: the zip would miss {n}" for n in TYPST_NEEDS if n not in shipped]
        found = offline_spec(skill)
        if found:
            spec, _ = found
            locals_ = {s[0] for s in spec}
            if not {"katex.min.css", "katex.min.js", "marked.min.js", "paged.min.js"} <= locals_ \
                    or sum(1 for x in locals_ if x.startswith("fonts/")) != len(KATEX_FONTS):
                bad.append(f"{skill.name}: offline spec incomplete")
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print("autotest: ok")
    return 0


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Build the release zips of the skills.",
                                 epilog="Exit codes: 0 ok, 1 check failed, 2 usage, 3 offline libraries unavailable.")
    ap.add_argument("--skill", action="append", default=[], help="one skill only (repeat for several)")
    ap.add_argument("--out", default=str(REPO / "dist"), help="output folder (default: dist/)")
    ap.add_argument("--no-offline", action="store_true", help="leave out the offline libraries")
    ap.add_argument("--check", action="store_true", help="unzip and test each zip after the build")
    ap.add_argument("--autotest", action="store_true", help="self-test, no network")
    args = ap.parse_args()
    if args.autotest:
        return autotest()
    out = Path(args.out).resolve()
    try:
        zips = build(REPO, out, only=tuple(args.skill), offline=not args.no_offline)
    except ValueError as e:
        print(f"error: {e}")
        return 2
    except OfflineError as e:
        print(f"error: {e}\nThe offline libraries need the network once (then dist/.cache/ is reused). "
              "Retry with network, or build with --no-offline.")
        return 3
    if args.check:
        bad = check_all(zips, out, REPO)
        if bad:
            print("CHECK FAILED:\n  " + "\n  ".join(bad))
            return 1
        print("check: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
