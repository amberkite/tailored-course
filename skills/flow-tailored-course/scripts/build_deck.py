#!/usr/bin/env python3
"""Build an Anki deck (.apkg) from a cards.json file.

Usage:
    build_deck.py <cards.json> <out.apkg> [--autotest]

cards.json:
    {
      "deck": "Fractions",
      "course_id": "fractions-2026",
      "lang": "fr",                       # "fr" or "en"
      "cards": [
        {"id": "c1",                      # unique within the file
         "front": "What is $1/2 + 1/3$?",
         "back": "$5/6$",
         "extra": "Hint or source",       # optional, shown small under the answer
         "tags": ["fractions"],           # optional
         "figure": "figures/x.svg",       # optional, relative to cards.json
         "figure_side": "back"}           # optional: "back" (default) or "front"
      ]
    }

Behaviour:
    - Deck id, model id and note GUIDs are derived from `course_id` (and the
      card id), so re-importing an updated .apkg updates notes and keeps the
      learner's progress.
    - Math: $$...$$ becomes \\[...\\] and $...$ becomes \\(...\\) (Anki MathJax).
    - Every note gets the tag `course::<course_id>` in addition to its own.

Exit codes: 0 success, 1 invalid input or build failure, 2 usage error.
Self-contained script: single dependency genanki, no import from any other skill or project.
The members of the .apkg archive carry a fixed date (1980-01-01), so the file does not reveal
the time zone of the machine that built it.
"""

from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import sqlite3
import sys
import tempfile
import zipfile
from pathlib import Path

try:
    import genanki
except ImportError:  # pragma: no cover
    sys.stderr.write("error: genanki is required (pip install genanki)\n")
    sys.exit(1)


CSS = """
.card {
  font-family: -apple-system, BlinkMacSystemFont, Inter, "Helvetica Neue", Helvetica, Arial, sans-serif;
  font-size: 20px;
  line-height: 1.5;
  color: #1d1d1f;
  background: #ffffff;
  text-align: center;
  max-width: 640px;
  margin: 0 auto;
  padding: 16px;
}
.card b, .card strong { color: #0066cc; }
.card a { color: #0066cc; }
.card img { max-width: 100%; height: auto; margin: 12px auto; display: block; }
hr#answer { border: none; border-top: 1px solid #d2d2d7; margin: 16px 0; }
.extra { font-size: 0.75em; color: #6e6e73; margin-top: 16px; }
code { font-family: Menlo, Consolas, monospace; font-size: 0.9em; }
"""

REQUIRED = ("id", "front", "back")


class DeckError(Exception):
    """Invalid input (exit code 1)."""


def stable_int(label: str) -> int:
    """31-bit positive integer derived from a hash of `label`."""
    digest = hashlib.sha256(label.encode("utf-8")).digest()
    return (int.from_bytes(digest[:4], "big") & 0x7FFFFFFF) or 1


def convert_math(text: str) -> str:
    """$$...$$ -> \\[...\\] ; $...$ -> \\(...\\) (escaped \\$ left alone)."""
    text = re.sub(r"(?<!\\)\$\$(.+?)(?<!\\)\$\$",
                  lambda m: "\\[" + m.group(1) + "\\]", text, flags=re.S)
    text = re.sub(r"(?<!\\)\$(?!\s)([^$\n]+?)(?<!\s)(?<!\\)\$",
                  lambda m: "\\(" + m.group(1) + "\\)", text)
    return text


def validate(data: object) -> None:
    if not isinstance(data, dict):
        raise DeckError("cards.json must be a JSON object")
    for key in ("deck", "course_id"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise DeckError(f"missing or empty field: {key}")
    if data.get("lang", "en") not in ("fr", "en"):
        raise DeckError('field "lang" must be "fr" or "en"')
    cards = data.get("cards")
    if not isinstance(cards, list) or not cards:
        raise DeckError('"cards" must be a non-empty list')
    seen: set[str] = set()
    for i, card in enumerate(cards):
        where = f"card #{i + 1}"
        if not isinstance(card, dict):
            raise DeckError(f"{where}: must be an object")
        for key in REQUIRED:
            if not isinstance(card.get(key), str) or not card[key].strip():
                raise DeckError(f"{where}: missing or empty field: {key}")
        cid = card["id"]
        if cid in seen:
            raise DeckError(f"{where}: duplicate id: {cid}")
        seen.add(cid)
        if "tags" in card and not (isinstance(card["tags"], list)
                                   and all(isinstance(t, str) for t in card["tags"])):
            raise DeckError(f"{where} ({cid}): tags must be a list of strings")
        if card.get("figure_side", "back") not in ("front", "back"):
            raise DeckError(f'{where} ({cid}): figure_side must be "front" or "back"')
        if "figure" in card and not isinstance(card["figure"], str):
            raise DeckError(f"{where} ({cid}): figure must be a string path")


def card_css(skin=None):
    """The card stylesheet: the default one, or with the font and colours of a skin of the course
    (`"skin"` in cards.json: the style chosen for the cards in the Atelier). Anki keeps its own
    text size settings on each device."""
    if not skin:
        return CSS
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import skins  # noqa: E402  (same folder: the skin's tokens)
    t = skins.tokens(skins.resolve(skin))
    out = CSS.replace('-apple-system, BlinkMacSystemFont, Inter, "Helvetica Neue", Helvetica, Arial, sans-serif', t["app-font"])
    out = out.replace("color: #1d1d1f;", f"color: {t['app-ink']};").replace("background: #ffffff;", f"background: {t['app-bg']};")
    out = out.replace("#0066cc", t["app-accent"]).replace("color: #6e6e73;", f"color: {t['app-muted']};")
    return out


def make_model(course_id: str, skin=None) -> genanki.Model:
    return genanki.Model(
        stable_int("model::" + course_id),
        "Course Basic",
        fields=[{"name": "Front"}, {"name": "Back"}, {"name": "Extra"}],
        templates=[{
            "name": "Card 1",
            "qfmt": "{{Front}}",
            "afmt": ('{{FrontSide}}<hr id="answer">{{Back}}'
                     '{{#Extra}}<div class="extra">{{Extra}}</div>{{/Extra}}'),
        }],
        css=card_css(skin),
    )


def safe_tag(tag: str) -> str:
    return re.sub(r"\s+", "_", tag.strip())


def build(cards_path: Path, out_path: Path) -> int:
    try:
        data = json.loads(cards_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise DeckError(f"file not found: {cards_path}")
    except json.JSONDecodeError as exc:
        raise DeckError(f"invalid JSON in {cards_path}: {exc}")
    validate(data)

    course_id = data["course_id"]
    base = cards_path.resolve().parent
    model = make_model(course_id, data.get("skin"))
    deck = genanki.Deck(stable_int("deck::" + course_id), data["deck"])

    stage = Path(tempfile.mkdtemp(prefix="deck_media_"))
    media: list[str] = []
    try:
        for card in data["cards"]:
            front = convert_math(card["front"])
            back = convert_math(card["back"])
            extra = convert_math(card.get("extra", "") or "")
            fig = card.get("figure")
            if fig:
                src = (base / fig).resolve()
                if not src.is_file():
                    raise DeckError(f"card {card['id']}: figure not found: {src}")
                # unique media name per course and card, avoids collisions in the collection
                cid = re.sub(r"[^A-Za-z0-9_-]", "_", card["id"])
                name = f"{stable_int(course_id):x}_{cid}_{src.name}".replace(" ", "_")
                shutil.copyfile(src, stage / name)
                media.append(str(stage / name))
                img = f'<img src="{html.escape(name, quote=True)}">'
                if card.get("figure_side", "back") == "front":
                    front = front + "<br>" + img
                else:
                    back = back + "<br>" + img
            tags = [safe_tag(t) for t in card.get("tags", []) if t.strip()]
            tags.append(safe_tag("course::" + course_id))
            deck.add_note(genanki.Note(
                model=model,
                fields=[front, back, extra],
                guid=genanki.guid_for(course_id, card["id"]),
                tags=tags,
            ))
        out_path.parent.mkdir(parents=True, exist_ok=True)
        pkg = genanki.Package(deck)
        pkg.media_files = media
        pkg.write_to_file(str(out_path))
        _fix_zip_dates(out_path)
    finally:
        shutil.rmtree(stage, ignore_errors=True)
    return len(data["cards"])


def _fix_zip_dates(apkg: Path) -> None:
    """Rewrite the archive with a fixed member date (members keep their order and content)."""
    tmp = apkg.with_suffix(apkg.suffix + ".tmp")
    with zipfile.ZipFile(apkg) as src, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as dst:
        for info in src.infolist():
            new = zipfile.ZipInfo(info.filename, date_time=(1980, 1, 1, 0, 0, 0))
            new.compress_type = zipfile.ZIP_DEFLATED
            new.external_attr = info.external_attr
            dst.writestr(new, src.read(info.filename))
    tmp.replace(apkg)


def read_notes(apkg: Path) -> tuple[list[tuple[str, str, str]], dict]:
    """Return ([(guid, flds, tags)], media_map) read back from an .apkg."""
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(apkg) as z:
            names = z.namelist()
            z.extractall(tmp)
        dbname = next((n for n in ("collection.anki21", "collection.anki2") if n in names), None)
        if dbname is None:
            raise DeckError(f"no collection database in {apkg} (found: {names})")
        media_map = json.loads((Path(tmp) / "media").read_text(encoding="utf-8")) if "media" in names else {}
        for num in media_map:
            if num not in names:
                raise DeckError(f"media file {num} listed but absent from the archive")
        con = sqlite3.connect(str(Path(tmp) / dbname))
        try:
            rows = con.execute("SELECT guid, flds, tags FROM notes ORDER BY id").fetchall()
        finally:
            con.close()
    return rows, media_map


def autotest() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d / "figures").mkdir()
        (d / "figures" / "bar.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="40" height="20">'
            '<rect width="40" height="20" fill="#0066cc"/></svg>', encoding="utf-8")
        spec = {
            "deck": "Autotest", "course_id": "autotest-course", "lang": "en",
            "cards": [
                {"id": "m1", "front": "Sum: $1/2 + 1/3$ and $$x^2$$", "back": "$5/6$", "tags": ["maths"]},
                {"id": "f1", "front": "Which colour?", "back": "Blue", "figure": "figures/bar.svg"},
                {"id": "e1", "front": "Capital of France?", "back": "Paris", "extra": "Source: atlas"},
            ],
        }
        cj = d / "cards.json"
        cj.write_text(json.dumps(spec), encoding="utf-8")
        out1, out2 = d / "a.apkg", d / "b.apkg"
        try:
            build(cj, out1)
            build(cj, out2)
            notes1, media = read_notes(out1)
            notes2, _ = read_notes(out2)
        except DeckError as exc:
            sys.stderr.write(f"autotest FAILED: {exc}\n")
            return 1
        checks = []
        checks.append(("3 notes", len(notes1) == 3))
        guids = [n[0] for n in notes1]
        checks.append(("guid = guid_for(course_id, id)",
                       set(guids) == {genanki.guid_for("autotest-course", i) for i in ("m1", "f1", "e1")}))
        checks.append(("guids stable across builds", guids == [n[0] for n in notes2]))
        flds = [n[1] for n in notes1]
        checks.append(("math converted", "\\(1/2 + 1/3\\)" in flds[0] and "\\[x^2\\]" in flds[0] and "$" not in flds[0]))
        checks.append(("figure referenced in back", "<img src=" in flds[1]))
        checks.append(("media file present", len(media) == 1 and list(media.values())[0].endswith("bar.svg")))
        checks.append(("extra field filled", flds[2].split("\x1f")[2] == "Source: atlas"))
        with zipfile.ZipFile(out1) as z:
            checks.append(("zip members dated 1980-01-01", all(i.date_time == (1980, 1, 1, 0, 0, 0) for i in z.infolist())))
        checks.append(("course tag", all("course::autotest-course" in n[2] for n in notes1)))
        # invalid input must be rejected
        bad = d / "bad.json"
        bad.write_text(json.dumps({**spec, "cards": [spec["cards"][0], spec["cards"][0]]}), encoding="utf-8")
        try:
            build(bad, d / "c.apkg")
            checks.append(("duplicate ids rejected", False))
        except DeckError:
            checks.append(("duplicate ids rejected", True))
        failed = [name for name, ok in checks if not ok]
        for name, ok in checks:
            print(("ok   " if ok else "FAIL ") + name)
        if failed:
            sys.stderr.write("autotest FAILED: " + ", ".join(failed) + "\n")
            return 1
    print("autotest passed")
    return 0


def main(argv: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    args = argv[1:]
    if args == ["--autotest"]:
        return autotest()
    if len(args) != 2 or any(a.startswith("--") for a in args):
        sys.stderr.write(__doc__ or "")
        return 2
    try:
        n = build(Path(args[0]), Path(args[1]))
    except DeckError as exc:
        sys.stderr.write(f"error: {exc}\n")
        return 1
    except Exception as exc:  # noqa: BLE001
        sys.stderr.write(f"error: build failed: {exc}\n")
        return 1
    print(f"wrote {args[1]} ({n} cards)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
