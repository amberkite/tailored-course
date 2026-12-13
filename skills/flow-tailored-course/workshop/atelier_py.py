"""The Python side of the Atelier page (under Pyodide): the repository's own scripts, called the way
the agent calls them. Every function returns JSON text for atelier.js.

    render(md, skin, options_json)  -> {"code", "out", "info"}; the PDF is at /w/out.pdf
    deck(cards_json, apkg, skin)    -> {"code", "out"}; build_deck.py of the skill (skin: the cards' style, or "")
    styles(lang)                    -> styles.catalogue()
    recommend(learner_json, lang)   -> styles.recommend()
    describe(choice_json, base, lang)
    join(manifest_json, parts_json, out_dir) -> {"files": [...]}: dossier.join() then unpack()
    unpack(bundle_json, out_dir)    -> {"files": [...]}
    zip_components(dir, prefix, header_json) -> bytes at /w/out.zip (the style written in course.md)
    zip_one(path, name)             -> bytes at /w/out.zip
"""
import contextlib
import io
import json
import pathlib
import runpy
import sys

import dossier
import render_typst
import styles


class _Buf(io.StringIO):
    def reconfigure(self, **k):  # build_deck.py calls sys.stdout.reconfigure()
        pass


def render(md, skin, options_json):
    buf = _Buf()
    opts = json.loads(options_json or "{}")
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            code, info = render_typst.render(md, "/w/out.pdf", skin or None, opts)
        except Exception as e:  # never let a Python error look like a blank page
            code, info = 1, {}
            print(f"FAILED: {type(e).__name__}: {e}")
    return json.dumps({"code": code, "out": buf.getvalue(), "info": info}, ensure_ascii=False, default=str)


def deck(cards, apkg, skin=""):
    buf = _Buf()
    if skin:  # the style chosen for the cards: their font and colours (build_deck.py, "skin")
        data = json.loads(pathlib.Path(cards).read_text(encoding="utf-8"))
        data["skin"] = skin
        cards = str(pathlib.Path(cards).with_name("cards-styled.json"))  # next to it: figure paths stay valid
        pathlib.Path(cards).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    old_argv, old_out, old_err = sys.argv, sys.stdout, sys.stderr
    sys.argv = ["build_deck.py", cards, apkg]
    sys.stdout = sys.stderr = buf
    code = 0
    try:
        runpy.run_path(str(pathlib.Path(dossier.HERE) / "build_deck.py"), run_name="__main__")
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    except Exception as e:
        code = 1
        buf.write(f"FAILED: {type(e).__name__}: {e}")
    finally:
        sys.argv, sys.stdout, sys.stderr = old_argv, old_out, old_err
    return json.dumps({"code": code, "out": buf.getvalue()}, ensure_ascii=False)


def catalogue(lang):
    return json.dumps(styles.catalogue(lang), ensure_ascii=False)


def recommend(learner_json, lang):
    return json.dumps(styles.recommend(json.loads(learner_json), lang), ensure_ascii=False)


def describe(choice_json, base, lang):
    return json.dumps(styles.describe(json.loads(choice_json), lang, base or None), ensure_ascii=False)


def header(choice_json, base):
    return json.dumps(styles.header(json.loads(choice_json), base or None))


def join(manifest_json, parts_json, out_dir):
    files = dossier.join(json.loads(manifest_json), json.loads(parts_json))
    return json.dumps({"files": dossier.unpack(files, out_dir)})


def unpack(bundle_json, out_dir):
    return json.dumps({"files": dossier.unpack(json.loads(bundle_json), out_dir)})


def zip_components(directory, prefix, header_json):
    root = pathlib.Path(directory)
    files = {}
    for p in sorted(root.rglob("*")):
        if p.is_file():
            rel = p.relative_to(root).as_posix()
            data = p.read_bytes()
            try:
                files[rel] = data.decode("utf-8")
            except UnicodeDecodeError:
                import base64
                files[rel] = {"b64": base64.b64encode(data).decode("ascii")}
    lines = json.loads(header_json or "[]")
    for name in ("course.md", "mock-exam.md", "mock-exam-answers.md"):
        if lines and name in files:
            files[name] = dossier.apply_header(files[name], lines)
    pathlib.Path("/w/out.zip").write_bytes(dossier.components_zip(files, prefix))
    return json.dumps({"files": sorted(files)})


def zip_one(path, name):
    pathlib.Path("/w/out.zip").write_bytes(dossier.single_zip(name, pathlib.Path(path).read_bytes()))
    return "{}"
