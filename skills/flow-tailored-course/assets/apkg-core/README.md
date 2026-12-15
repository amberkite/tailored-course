# apkg-core (pinned copy)

`apkg_core.py` here is a byte-for-byte copy of `skills/build-anki-deck/scripts/apkg_core.py`, the
generic part of writing an Anki package: stable ids, note guids `guid_for(course_id, id)`, writing
with sorted media and fixed zip dates, reading back. `build-anki-deck` is the source of truth; this
skill keeps a copy so that it still needs nothing outside its folder.

- sha256 of this copy: `3f992c46b28c21d0c1dbfd59375494a6cc7e3c388cecb2b60a86794098a2910f`
  (`PINNED` in `scripts/build_deck.py`; `python3 scripts/build_deck.py --autotest` fails if the file
  differs by one byte).
- Dependency: genanki.

To update: copy the new file here unchanged, put its sha256 in this README and in `PINNED`, then run
the autotests of both skills. Never change what `stable_int` or `note_guid` returns: decks already
imported would get duplicate cards.
