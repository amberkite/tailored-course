#!/usr/bin/env python3
"""The skins of the skill: per look, one stylesheet (../skins/<name>.css) and one token file
(../skins/tokens/<name>.json).

Self-contained helper (standard library only), imported by render_pdf.py, build_practice_html.py,
build_simulation_html.py and export_video_storyboard.py.

A skin is a CSS file, the rules of the PDF page, and a token file, ../skins/tokens/<name>.json
(W3C Design Tokens): its colours, the font of the HTML outputs and two numbers. The maintainer tool
tools/tokens (Style Dictionary) turns the tokens into ../skins/tokens/<name>.css, the CSS variables
put in front of the stylesheet, and ../skins/tokens/<name>.typ, read by the Typst engine; both are
committed, so the skill needs Python only. Among the tokens, the scripts read:
    --footer-accent, --footer-text, --footer-rule (hex colours), --footer-size (pt)
        the footer that PyMuPDF draws on every page of the PDF;
    --page-bg (hex colour)
        the colour of the whole sheet, margins included (Chrome paints only the text area);
    --app-font, --app-ink, --app-muted, --app-accent, --app-panel, --app-line, --app-bg
        the HTML outputs (practice page, Explore page, video slideshow).
A font shipped with the skill is written `url("font:<file>.woff2")`: it is read from
../assets/fonts/ and embedded in the page (base64), so it works offline and never touches a CDN.

Choice of the skin: `--skin <name>` on the command line wins over `skin:` in the source
(course header or JSON), which wins over the skin of a layout profile (layout.py), which wins over
the default, `basic` (since 0.4.0; `clean` before).

`clean` is also the base look of the HTML templates: html_override("clean") is empty, so a page
built with `clean` stays byte for byte what it was before skins existed.

Usage:
    python3 skins.py --list
    python3 skins.py --autotest

Exit codes: 0 success, 1 failed autotest, 2 usage error.
"""
import base64
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
SKINS_DIR = HERE.parent / "skins"
FONTS_DIR = HERE.parent / "assets" / "fonts"
DEFAULT = "basic"
HTML_BASE = "clean"  # the look the HTML templates are written in: no override needed
REQUIRED = ("footer-accent", "footer-text", "footer-rule", "footer-size", "page-bg", "app-font", "app-ink",
            "app-muted", "app-accent", "app-panel", "app-line", "app-bg")
FONT_URL = re.compile(r'url\("font:([A-Za-z0-9._-]+\.woff2)"\)')


class SkinError(Exception):
    """Unknown skin, or a skin file that misses a token or a font."""


def available():
    return sorted(p.stem for p in SKINS_DIR.glob("*.css"))


def resolve(name=None):
    """Return a valid skin name (the default when name is empty); raise SkinError otherwise."""
    name = (name or DEFAULT).strip().lower()
    if name not in available():
        raise SkinError(f"unknown skin '{name}'; available skins: {', '.join(available())}")
    return name


def _raw(name):
    """The generated tokens of the skin (tokens/<name>.css), then its stylesheet."""
    name = resolve(name)
    generated = SKINS_DIR / "tokens" / f"{name}.css"
    if not generated.is_file():
        raise SkinError(f"skin '{name}' has no generated tokens ({generated.name}); run the build of tools/tokens")
    return generated.read_text(encoding="utf-8") + (SKINS_DIR / f"{name}.css").read_text(encoding="utf-8")


def _embed_fonts(css):
    def data(m):
        path = FONTS_DIR / m.group(1)
        if not path.is_file():
            raise SkinError(f"font not found: {path}")
        return 'url("data:font/woff2;base64,%s")' % base64.b64encode(path.read_bytes()).decode("ascii")
    return FONT_URL.sub(data, css)


def css(name=None):
    """The stylesheet of the skin, fonts embedded, ready for a <style> element."""
    return _embed_fonts(_raw(name))


def tokens(name=None):
    """The script tokens (`--footer-*`, `--app-*`) of the skin, as a dict of strings."""
    found = dict(re.findall(r"--((?:footer|app|page)-[a-z]+)\s*:\s*([^;]+);", _raw(name)))
    missing = [t for t in REQUIRED if t not in found]
    if missing:
        raise SkinError(f"skin '{resolve(name)}' misses the token(s): {', '.join('--' + t for t in missing)}")
    return {k: v.strip() for k, v in found.items()}


def rgb(hex_colour):
    """'#0066cc' -> (0.0, 0.4, 0.8); 'rgb(43% 43% 45%)' -> (0.43, 0.43, 0.45)."""
    m = re.fullmatch(r"rgb\(\s*([\d.]+)%\s+([\d.]+)%\s+([\d.]+)%\s*\)", hex_colour.strip())
    if m:
        return tuple(float(x) / 100 for x in m.groups())
    h = hex_colour.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        raise SkinError(f"not a hex colour: {hex_colour}")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def footer(name=None):
    """Colours (0-1 RGB) and size (pt) of the footer drawn on each PDF page."""
    t = tokens(name)
    return {"accent": rgb(t["footer-accent"]), "text": rgb(t["footer-text"]),
            "rule": rgb(t["footer-rule"]), "size": float(t["footer-size"]), "page": rgb(t["page-bg"])}


def font_faces(name=None):
    """The @font-face rules of the skin (fonts embedded), or ''."""
    return "\n".join(_embed_fonts(r) for r in re.findall(r"@font-face\s*\{[^}]*\}", _raw(name)))


def html_override(name=None, kind="page"):
    """A <style> element that gives an HTML output the colours and font of the skin.

    kind="page" (practice and Explore pages, light background) maps the tokens onto their CSS
    variables; kind="video" (dark slideshow made for a screen) takes the font and the accent only.
    `clean`, the look the templates are written in, returns '' so its pages stay byte for byte
    what they were."""
    name = resolve(name)
    if name == HTML_BASE:
        return ""
    t = tokens(name)
    faces = font_faces(name)
    if kind == "video":
        rules = (f"body{{font-family:{t['app-font']}}}#bar{{background:{t['app-accent']}}}"
                 f"button{{background:{t['app-accent']}}}")
    else:
        rules = (f":root{{--ink:{t['app-ink']};--muted:{t['app-muted']};--blue:{t['app-accent']};"
                 f"--box:{t['app-panel']};--line:{t['app-line']};}}"
                 f"body{{font-family:{t['app-font']};background:{t['app-bg']};}}"
                 f".top{{background:{t['app-bg']};}}")
    return f'<style id="skin-{name}">\n{faces}\n{rules}\n</style>'


def pop_skin_arg(argv):
    """Remove `--skin <name>` (or `--skin=<name>`) from argv; return (name or None, rest)."""
    rest, name, i = [], None, 0
    while i < len(argv):
        a = argv[i]
        if a == "--skin":
            if i + 1 >= len(argv):
                raise SkinError(f"--skin needs a name; available skins: {', '.join(available())}")
            name, i = argv[i + 1], i + 2
            continue
        if a.startswith("--skin="):
            name, i = a.split("=", 1)[1], i + 1
            continue
        rest.append(a)
        i += 1
    return name, rest


def autotest():
    import json
    bad = []
    names = available()
    for want in ("clean", "basic", "lisible", "encre"):
        if want not in names:
            bad.append(f"skin missing: {want}")
    for n in names:
        try:
            tokens(n)
            footer(n)
            text = css(n)
            if 'url("font:' in text:
                bad.append(f"{n}: font left unembedded")
            if re.search(r"https?://", text):
                bad.append(f"{n}: the skin loads something from the network")
            if n != HTML_BASE and "<style" not in html_override(n):
                bad.append(f"{n}: no HTML override")
            # Every token of tokens/<n>.json is in the generated files (tools/tokens checks the values).
            src = json.loads((SKINS_DIR / "tokens" / f"{n}.json").read_text(encoding="utf-8"))
            toks = [k for g in src.values() if isinstance(g, dict) for k in g if not k.startswith("$")]
            gen_css = (SKINS_DIR / "tokens" / f"{n}.css").read_text(encoding="utf-8")
            gen_typ = (SKINS_DIR / "tokens" / f"{n}.typ").read_text(encoding="utf-8")
            lost = [k for k in toks if not re.search(r"[ {]--%s:" % re.escape(k), gen_css)
                    or (k != "app-font" and f"\n  {k}: " not in gen_typ)]
            if lost or not toks:
                bad.append(f"{n}: token(s) missing from the generated files ({', '.join(lost)}); run the build of tools/tokens")
            if ":root" in (SKINS_DIR / f"{n}.css").read_text(encoding="utf-8"):
                bad.append(f"{n}: the stylesheet declares variables itself; they belong in tokens/{n}.json")
        except SkinError as e:
            bad.append(str(e))
    for tpl in sorted((HERE.parent / "templates").glob("*.json")):
        labels = json.loads(tpl.read_text(encoding="utf-8")).get("skins", {})
        missing = [n for n in names + ["question", "recommend"] if n not in labels]
        if missing:
            bad.append(f"{tpl.name}: no intake label for {', '.join(missing)}")
    # SKILL.md step 0 carries the questions F4 and F5 word for word (an agent that reads SKILL.md alone
    # must have them before its eyes): every label of `skins` and of `layout.profiles`, in every template.
    skill_md = (HERE.parent / "SKILL.md").read_text(encoding="utf-8")
    for tpl in sorted((HERE.parent / "templates").glob("*.json")):
        data = json.loads(tpl.read_text(encoding="utf-8"))
        want = [data["skins"][k] for k in ["question", "recommend"] + names]
        want += [data["layout"]["question"], data["layout"]["recommend"]] + list(data["layout"]["profiles"].values())
        lost = [w for w in want if w not in skill_md]
        if lost:
            bad.append(f"SKILL.md step 0 misses the {tpl.stem} wording of F4 or F5: {lost[0]!r}")
    if html_override(HTML_BASE) != "":
        bad.append("the base skin (clean) must not change the HTML outputs")
    if resolve(None) != "basic":
        bad.append("the default skin must be basic")
    try:
        resolve("nope")
        bad.append("an unknown skin was accepted")
    except SkinError as e:
        if "basic" not in str(e) or "clean" not in str(e):
            bad.append("the error on an unknown skin does not list the skins")
    if pop_skin_arg(["a", "--skin", "encre", "b"]) != ("encre", ["a", "b"]):
        bad.append("pop_skin_arg")
    if rgb("#0066cc") != (0.0, 0.4, 0.8):
        bad.append("rgb")
    if bad:
        print("AUTOTEST FAILED:\n  " + "\n  ".join(bad))
        return 1
    print(f"autotest: ok ({', '.join(names)})")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    if args == ["--autotest"]:
        return autotest()
    if args == ["--list"]:
        print("\n".join(available()))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
