#!/usr/bin/env python3
"""The files the skill ships with: the language templates, the skins (stylesheets and Typst
templates), the fonts and the built taste kit.

Adapter of the shared context (docs/architecture.md): it reads, and decides nothing. Which skin is
valid, which token is required and how a font is embedded stay rules of skins.py; which labels a
command shows stays the caller's. Standard library only, so it runs under Pyodide too.

    python3 skill_files.py --autotest
"""
import json
import pathlib
import sys

SKILL = pathlib.Path(__file__).resolve().parent.parent
TEMPLATES = SKILL / "templates"
SKINS = SKILL / "skins"
FONTS = SKILL / "assets" / "fonts"
KIT_DIST = SKILL / "assets" / "taste-kit" / "dist"


def lang_template(lang):
    """templates/<lang>.json, or templates/en.json when the language has none."""
    path = TEMPLATES / f"{lang}.json"
    if not path.is_file():
        path = TEMPLATES / "en.json"
    return json.loads(path.read_text(encoding="utf-8"))


def skin_names():
    """The names of the skins that have a stylesheet (skins/<name>.css)."""
    return sorted(p.stem for p in SKINS.glob("*.css"))


def skin_text(name):
    """(generated tokens, stylesheet) of a skin; the tokens are None when tokens/<name>.css is missing."""
    generated = SKINS / "tokens" / f"{name}.css"
    tokens = generated.read_text(encoding="utf-8") if generated.is_file() else None
    return tokens, (SKINS / f"{name}.css").read_text(encoding="utf-8")


def typst_names():
    """The skins that have a Typst template (skins/<name>.typ), without the shared `_` files."""
    return sorted(p.stem for p in SKINS.glob("*.typ") if not p.stem.startswith("_"))


def typst_text(rel):
    """The text of a Typst file under skins/ (`clean.typ`, `tokens/clean.typ`, `_common.typ`), or None when it is missing."""
    path = SKINS / rel
    return path.read_text(encoding="utf-8") if path.is_file() else None


def kit_text(name):
    """A file of the built taste kit (assets/taste-kit/dist/<name>), as text."""
    return (KIT_DIST / name).read_text(encoding="utf-8")


def kit_bytes(name):
    return (KIT_DIST / name).read_bytes()


def font_bytes(file):
    """The bytes of a shipped font (assets/fonts/<file>), or None when it is missing."""
    path = FONTS / file
    return path.read_bytes() if path.is_file() else None


def autotest():
    fails = []

    def ok(cond, what):
        print(("ok   " if cond else "FAIL ") + what)
        if not cond:
            fails.append(what)

    ok(lang_template("fr")["layout"] != lang_template("en")["layout"], "a language reads its own template")
    ok(lang_template("xx") == lang_template("en"), "an unknown language falls back to English")
    names = skin_names()
    ok("basic" in names, "the skins are listed by their stylesheet")
    tokens, sheet = skin_text("basic")
    ok(bool(tokens) and bool(sheet), "a skin gives its generated tokens and its stylesheet")
    ok(font_bytes("no-such-font.woff2") is None, "a missing font is None, not an error")
    ok("basic" in typst_names() and "_common" not in typst_names(), "the Typst skins are listed without the shared files")
    ok(typst_text("_common.typ") is not None and typst_text("no-such.typ") is None, "a missing Typst file is None, not an error")
    ok(kit_bytes("MANIFEST.json").decode("utf-8") == kit_text("MANIFEST.json"), "the taste kit reads as text and as bytes")
    print("autotest: " + ("ok" if not fails else f"{len(fails)} failed"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(autotest() if sys.argv[1:] == ["--autotest"] else (print(__doc__) or 2))
