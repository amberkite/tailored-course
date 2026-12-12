#!/usr/bin/env python3
"""The JavaScript libraries of the skill (KaTeX, marked, Paged.js), pinned and checked.

Self-contained helper (standard library only), imported by render_pdf.py, build_practice_html.py,
build_simulation_html.py, export_video_storyboard.py and build_layout_explorer.py, so that the whole
skill uses ONE version of each library and ONE integrity hash. Paged.js (MIT licence, 0.4.3) is used
by the layout explorer only, to paginate the course in the browser.

Online (default): the page loads the library from the jsDelivr CDN with a Subresource Integrity
attribute (`integrity="sha384-..."`, `crossorigin="anonymous"`). The browser refuses a script or a
stylesheet whose bytes differ from the pinned hash, so an altered copy never runs on a page that
holds the course (and, for the PDF, the learner header).

Offline: give a folder of local copies, either with `--offline-assets <folder>` on any of those
scripts or with the environment variable FLOW_TAILORED_COURSE_ASSETS. The copies are checked
against the same hashes (a different file is refused, exit 2) and written INTO the page (inline),
so the output stays a single file and never touches the network.

Bundled copies: when the skill folder holds `assets/offline/` with the core files (the release zips
ship it, built by `scripts/package.py` of the repository), it is the default, with no option to give.
Order: `--offline-assets <folder>`, then FLOW_TAILORED_COURSE_ASSETS, then `assets/offline/`, then
the CDN. FLOW_TAILORED_COURSE_ASSETS=cdn forces the CDN even when the bundled copies are present.

Folder layout:

    <folder>/katex.min.css
    <folder>/katex.min.js
    <folder>/marked.min.js
    <folder>/paged.min.js             (the layout explorer only)
    <folder>/fonts/KaTeX_*.woff2      (optional but needed for correct maths glyphs)

How to get them once (needs npm; the files are those served by the CDN):
    npm pack katex@0.16.11 marked@12.0.2 pagedjs@0.4.3
    mkdir -p assets/fonts
    tar -xzf katex-0.16.11.tgz   package/dist/katex.min.css package/dist/katex.min.js package/dist/fonts
    tar -xzf marked-12.0.2.tgz   package/marked.min.js
    cp package/dist/katex.min.* assets/ && cp package/dist/fonts/*.woff2 assets/fonts/ && cp package/marked.min.js assets/
    tar -xzf pagedjs-0.4.3.tgz   package/dist/paged.min.js && cp package/dist/paged.min.js assets/

Usage:
    python3 cdn_assets.py --autotest
    python3 cdn_assets.py --print-hashes          # recompute the pinned hashes from the CDN (needs network)

Exit codes: 0 success, 1 failed autotest or hash mismatch, 2 usage error or unusable offline folder.
"""
import base64
import hashlib
import os
import re
import sys
import tempfile
from pathlib import Path

KATEX_VERSION = "0.16.11"
MARKED_VERSION = "12.0.2"
PAGED_VERSION = "0.4.3"
CDN = "https://cdn.jsdelivr.net/npm/"
ENV_VAR = "FLOW_TAILORED_COURSE_ASSETS"

# name -> (path on the CDN, sha384 of the file, local file name in the offline folder)
LIBS = {
    "katex.css": (f"katex@{KATEX_VERSION}/dist/katex.min.css",
                  "sha384-nB0miv6/jRmo5UMMR1wu3Gz6NLsoTkbqJghGIsx//Rlm+ZU03BU6SQNC66uf4l5+", "katex.min.css"),
    "katex.js": (f"katex@{KATEX_VERSION}/dist/katex.min.js",
                 "sha384-7zkQWkzuo3B5mTepMUcHkMB5jZaolc2xDwL6VFqjFALcbeS9Ggm/Yr2r3Dy4lfFg", "katex.min.js"),
    "marked.js": (f"marked@{MARKED_VERSION}/marked.min.js",
                  "sha384-/TQbtLCAerC3jgaim+N78RZSDYV7ryeoBCVqTuzRrFec2akfBkHS7ACQ3PQhvMVi", "marked.min.js"),
    # Paged.js (MIT): the UMD build, which exposes `PagedModule` and does not paginate on its own.
    "paged.js": (f"pagedjs@{PAGED_VERSION}/dist/paged.min.js",
                 "sha384-SwZmajT9Dz2Y0WjQKp5vcmM0ubuG+svDcvAxhp7Pz/7qIbtBr00fqHx3Uug3yYZe", "paged.min.js"),
}
# What every offline folder must hold; Paged.js is required only by the page that uses it.
CORE = ("katex.css", "katex.js", "marked.js")
# Prefix any page built by the skill may load from (used by the generators' own static checks).
CDN_PREFIX = CDN
# The copies shipped inside the skill folder by the release zips (absent in a git checkout).
BUNDLED = Path(__file__).resolve().parent.parent / "assets" / "offline"
# Values of ENV_VAR that force the CDN.
CDN_WORDS = ("cdn", "online")

_UNSET = object()
_offline = _UNSET


class AssetError(Exception):
    """The offline folder is missing a file or holds a file that is not the pinned one."""


def sri(data):
    return "sha384-" + base64.b64encode(hashlib.sha384(data).digest()).decode("ascii")


def url(name):
    return CDN + LIBS[name][0]


def set_offline(folder):
    """Select the offline folder for this process; None selects the CDN (bundled copies ignored)."""
    global _offline
    _offline = Path(folder).expanduser().resolve() if folder else None


def bundled_dir():
    """`assets/offline/` of the skill when it holds the core files, else None."""
    if all((BUNDLED / LIBS[name][2]).is_file() for name in CORE):
        return BUNDLED
    return None


def offline_dir():
    """The folder the pages take their libraries from, or None for the CDN."""
    if _offline is not _UNSET:
        return _offline
    env = os.environ.get(ENV_VAR, "").strip()
    if env.lower() in CDN_WORDS:
        return None
    if env:
        return Path(env).expanduser().resolve()
    return bundled_dir()


def pop_offline_arg(argv):
    """Remove `--offline-assets <folder>` (or `=<folder>`) from argv, select it, return the rest.

    Raises AssetError when the option has no value."""
    rest, i = [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--offline-assets":
            if i + 1 >= len(argv):
                raise AssetError("--offline-assets needs a folder")
            set_offline(argv[i + 1])
            i += 2
            continue
        if a.startswith("--offline-assets="):
            set_offline(a.split("=", 1)[1])
            i += 1
            continue
        rest.append(a)
        i += 1
    return rest


def _local_bytes(folder, name):
    path = folder / LIBS[name][2]
    if not path.is_file():
        raise AssetError(f"offline folder {folder}: missing {LIBS[name][2]}")
    data = path.read_bytes()
    if sri(data) != LIBS[name][1]:
        version = LIBS[name][0].split("/", 1)[0]
        raise AssetError(f"offline folder {folder}: {LIBS[name][2]} is not the pinned version "
                         f"({version}); "
                         "refusing it (its sha384 differs)")
    return data


def _inline_fonts(css, folder):
    """Embed the woff2 fonts in the stylesheet so the page needs no other file."""
    pattern = re.compile(r'src:url\(fonts/([^)]+?)\.woff2\) format\("woff2"\),'
                         r'url\(fonts/[^)]+\) format\("woff"\),url\(fonts/[^)]+\) format\("truetype"\)')

    def embed(m):
        font = folder / "fonts" / f"{m.group(1)}.woff2"
        if not font.is_file():
            return m.group(0)
        return 'src:url(data:font/woff2;base64,%s) format("woff2")' % base64.b64encode(font.read_bytes()).decode("ascii")
    return pattern.sub(embed, css)


def check_offline(folder=None, names=CORE):
    """Verify the offline folder; return the list of notes (non-fatal). Raise AssetError if unusable.

    names: the libraries the page needs (KaTeX and marked by default; add "paged.js" for the
    layout explorer)."""
    folder = folder or offline_dir()
    if not folder or not folder.is_dir():
        raise AssetError(f"offline folder not found: {folder}")
    for name in names:
        _local_bytes(folder, name)
    notes = []
    if not list((folder / "fonts").glob("KaTeX_*.woff2")):
        notes.append("no fonts/KaTeX_*.woff2 in the offline folder: formulas will use fallback glyphs")
    return notes


def tag(name, defer=False):
    """One <link> or <script> element for a library, online (with SRI) or offline (inline)."""
    is_css = name.endswith(".css")
    folder = offline_dir()
    if folder:
        data = _local_bytes(folder, name).decode("utf-8")
        if is_css:
            return "<style>" + _inline_fonts(data, folder) + "</style>"
        return "<script>" + data.replace("</script", "<\\/script") + "</script>"
    attrs = f'integrity="{LIBS[name][1]}" crossorigin="anonymous"'
    if is_css:
        return f'<link rel="stylesheet" href="{url(name)}" {attrs}>'
    return f'<script {"defer " if defer else ""}src="{url(name)}" {attrs}></script>'


def katex_tags(defer=False):
    return tag("katex.css") + "\n" + tag("katex.js", defer=defer)


def check_page_sri(html):
    """Problems found in a page: any CDN <script>/<link> without integrity and crossorigin."""
    problems = []
    for m in re.finditer(r"<(?:script|link)\b[^>]*(?:src|href)=\"(https://cdn\.[^\"]+)\"[^>]*>", html):
        t = m.group(0)
        if 'integrity="sha384-' not in t or 'crossorigin="anonymous"' not in t:
            problems.append("CDN resource without integrity/crossorigin: " + m.group(1))
    return problems


def print_hashes():
    import urllib.request
    code = 0
    for name, (path, pinned, _) in LIBS.items():
        with urllib.request.urlopen(CDN + path, timeout=30) as r:
            h = sri(r.read())
        flag = "ok" if h == pinned else "DIFFERENT"
        if h != pinned:
            code = 1
        print(f"{name}: {h} ({flag})")
    return code


def autotest():
    global _offline
    bad = []
    set_offline(None)
    saved_env = os.environ.pop(ENV_VAR, None)
    try:
        # 1. online tags carry SRI + crossorigin, versions are pinned once
        page = katex_tags(defer=True) + tag("marked.js")
        if len(re.findall(r'integrity="sha384-', page)) != 3 or page.count('crossorigin="anonymous"') != 3:
            bad.append("online tags: integrity/crossorigin missing")
        if check_page_sri(page):
            bad.append("check_page_sri flags a correct page")
        if check_page_sri('<script src="https://cdn.jsdelivr.net/npm/x.js"></script>') == []:
            bad.append("check_page_sri misses a bare CDN script")
        if len(set(re.findall(r"katex@([0-9.]+)", page))) != 1:
            bad.append("more than one KaTeX version")
        paged = tag("paged.js")
        if f"pagedjs@{PAGED_VERSION}/" not in paged or check_page_sri(paged):
            bad.append("Paged.js tag: not pinned or without integrity")
        # 2. argument handling
        rest = pop_offline_arg(["a", "--offline-assets", "/x", "b", "--offline-assets=/y", "c"])
        if rest != ["a", "b", "c"] or offline_dir() != Path("/y").resolve():
            bad.append("pop_offline_arg")
        set_offline(None)
        # 3. offline folder: refused when absent, when altered, accepted when exact
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            try:
                check_offline(d)
                bad.append("empty offline folder accepted")
            except AssetError:
                pass
            for name, (_, _, local) in LIBS.items():
                (d / local).write_text("/* not the real file */", encoding="utf-8")
            try:
                check_offline(d)
                bad.append("altered offline folder accepted")
            except AssetError as e:
                if "paged" in str(e):
                    bad.append("Paged.js checked although the page does not need it")
            try:
                set_offline(d)
                tag("katex.js")
                bad.append("altered local copy accepted")
            except AssetError:
                pass
            finally:
                set_offline(None)
    finally:
        if saved_env is not None:
            os.environ[ENV_VAR] = saved_env
    # 4. the default order: bundled copies when present, the CDN word, the env folder
    saved_env = os.environ.pop(ENV_VAR, None)
    try:
        _offline = _UNSET
        if offline_dir() != bundled_dir():
            bad.append("default: the bundled copies are not the default")
        os.environ[ENV_VAR] = "cdn"
        if offline_dir() is not None:
            bad.append(f"{ENV_VAR}=cdn does not force the CDN")
        os.environ[ENV_VAR] = "/z"
        if offline_dir() != Path("/z").resolve():
            bad.append(f"{ENV_VAR}=<folder> not used")
        set_offline(None)
        if offline_dir() is not None:
            bad.append("set_offline(None) does not select the CDN")
    finally:
        os.environ.pop(ENV_VAR, None)
        if saved_env is not None:
            os.environ[ENV_VAR] = saved_env
        _offline = _UNSET
    if bundled_dir():
        try:
            notes = check_offline(bundled_dir(), names=tuple(LIBS))
            if notes:
                bad.append("bundled copies: " + "; ".join(notes))
            else:
                print("bundled copies ok: " + str(BUNDLED))
        except AssetError as e:
            bad.append("bundled copies: " + str(e))
    # 5. offline inline path, with the real files when a copy is given in the environment
    folder = Path(os.environ.get("FLOW_TAILORED_COURSE_TEST_ASSETS", "")) if os.environ.get("FLOW_TAILORED_COURSE_TEST_ASSETS") else None
    if folder:
        try:
            set_offline(folder)
            notes = check_offline()
            inline = katex_tags() + tag("marked.js")
            if "<link" in inline or "cdn.jsdelivr.net" in inline.replace("https://cdn.jsdelivr.net/npm/", ""):
                bad.append("offline page still points to the CDN")
            if "url(fonts/" in inline.split("<script>")[0] and notes == []:
                bad.append("fonts present but not embedded")
            print("offline check ok" + (" (" + "; ".join(notes) + ")" if notes else ""))
        except AssetError as e:
            bad.append(str(e))
        finally:
            set_offline(None)
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print("autotest: ok")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    if args == ["--autotest"]:
        return autotest()
    if args == ["--print-hashes"]:
        return print_hashes()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
