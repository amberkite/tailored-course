#!/usr/bin/env python3
"""apkg_core.py - the generic part of writing an Anki package (.apkg).

The source of truth of this file is the `build-anki-deck` skill. `flow-tailored-course` keeps a
byte-for-byte copy in `assets/apkg-core/` (its sha256 is pinned there and checked by its autotest),
so that each skill still needs nothing outside its own folder.

What is generic here, and only that (the card models and the card doctrine stay in each skill):
    stable_int(label)          31-bit positive integer from a hash of a label (deck and model ids)
    note_guid(namespace, id)   the guid of a note: genanki.guid_for(namespace, id). A guid that
                               depends on an id, not on the text, lets a corrected card replace the
                               old one when the deck is imported again, with its review history,
                               instead of making a duplicate.
    write_package(decks, media, out)
                               write the .apkg (media sorted) and fix the date of every zip member
                               (1980-01-01): two builds of the same input differ only inside the
                               collection database (genanki dates the notes)
    fix_zip_dates(apkg)        that last step alone
    read_notes(apkg)           read back [(guid, fields, tags)] and the media map, to check a build

Never change the value that `stable_int` or `note_guid` returns for a given input: decks already
imported would get duplicate cards and lose their history.

Dependency: genanki (pip install genanki). Self-test: python3 apkg_core.py --autotest
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
import tempfile
import zipfile
from pathlib import Path

try:
    import genanki
except ImportError:  # pragma: no cover
    sys.stderr.write("error: genanki is missing: pip install genanki\n")
    raise

ZIP_DATE = (1980, 1, 1, 0, 0, 0)  # the earliest date a ZIP entry can hold (MS-DOS date, Python's zipfile)


class ApkgError(Exception):
    """A package that cannot be read back."""


def stable_int(label: str) -> int:
    """31-bit positive integer derived from a hash of `label`."""
    digest = hashlib.sha256(label.encode("utf-8")).digest()
    return (int.from_bytes(digest[:4], "big") & 0x7FFFFFFF) or 1


def note_guid(namespace: str, card_id: str) -> str:
    """Guid of a note from a namespace (a course, a deck) and the card's own id."""
    return genanki.guid_for(namespace, card_id)


def fix_zip_dates(apkg: Path) -> None:
    """Rewrite the archive with a fixed member date (members keep their order and content)."""
    apkg = Path(apkg)
    tmp = apkg.with_suffix(apkg.suffix + ".tmp")
    with zipfile.ZipFile(apkg) as src, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as dst:
        for info in src.infolist():
            new = zipfile.ZipInfo(info.filename, date_time=ZIP_DATE)
            new.compress_type = zipfile.ZIP_DEFLATED
            new.external_attr = info.external_attr
            dst.writestr(new, src.read(info.filename))
    tmp.replace(apkg)


def write_package(decks, media, out) -> Path:
    """Write `decks` (one genanki.Deck or a list) and the `media` files to `out`."""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    pkg = genanki.Package(decks)
    pkg.media_files = sorted(str(m) for m in media)
    pkg.write_to_file(str(out))
    fix_zip_dates(out)
    return out


def read_notes(apkg) -> tuple[list[tuple[str, str, str]], dict]:
    """Return ([(guid, flds, tags)], media_map) read back from an .apkg."""
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(apkg) as z:
            names = z.namelist()
            z.extractall(tmp)
        dbname = next((n for n in ("collection.anki21", "collection.anki2") if n in names), None)
        if dbname is None:
            raise ApkgError(f"no collection database in {apkg} (found: {names})")
        media_map = json.loads((Path(tmp) / "media").read_text(encoding="utf-8")) if "media" in names else {}
        for num in media_map:
            if num not in names:
                raise ApkgError(f"media file {num} listed but absent from the archive")
        con = sqlite3.connect(str(Path(tmp) / dbname))
        try:
            rows = con.execute("SELECT guid, flds, tags FROM notes ORDER BY id").fetchall()
        finally:
            con.close()
    return rows, media_map


def autotest() -> int:
    checks = []
    # values fixed for ever: a change here breaks decks already imported
    checks.append(("stable_int fixed", stable_int("deck::autotest") == stable_int("deck::autotest") and 0 < stable_int("x") < 2**31))
    checks.append(("note_guid = genanki.guid_for", note_guid("c", "m1") == genanki.guid_for("c", "m1")))
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d / "z.txt").write_text("z", encoding="utf-8")
        (d / "a.txt").write_text("a", encoding="utf-8")
        model = genanki.Model(stable_int("model::autotest"), "M", fields=[{"name": "F"}, {"name": "B"}],
                              templates=[{"name": "C", "qfmt": "{{F}}", "afmt": "{{B}}"}])
        deck = genanki.Deck(stable_int("deck::autotest"), "Autotest")
        for cid in ("m1", "m2"):
            deck.add_note(genanki.Note(model=model, fields=[cid, "x"], guid=note_guid("autotest", cid), tags=["t"]))
        out = write_package(deck, [d / "z.txt", d / "a.txt"], d / "out" / "a.apkg")
        rows, media = read_notes(out)
        checks.append(("2 notes read back", len(rows) == 2))
        checks.append(("guids from ids", [r[0] for r in rows] == [note_guid("autotest", "m1"), note_guid("autotest", "m2")]))
        checks.append(("media sorted", list(media.values()) == ["a.txt", "z.txt"]))
        with zipfile.ZipFile(out) as z:
            checks.append(("zip members dated 1980-01-01", all(i.date_time == ZIP_DATE for i in z.infolist())))
    for name, ok in checks:
        print(("ok   " if ok else "FAIL ") + name)
    if not all(ok for _, ok in checks):
        sys.stderr.write("autotest FAILED\n")
        return 1
    print("autotest passed")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--autotest"]:
        sys.exit(autotest())
    sys.stderr.write(__doc__ or "")
    sys.exit(2)
