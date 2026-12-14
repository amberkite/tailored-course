# page-guard (pinned copy)

`page_guard.py` here is a byte-for-byte copy of the shared **page-guard** engine of the author's own
tooling, which was itself taken from this skill's `scripts/page_guard.py` (commit `2c355b6`). The
engine is the source of truth; this repository keeps a pinned copy so that the skill still needs
nothing outside its folder.

- sha256 of this copy: `3fb257fee0c9380e7cbb7ccc6f536246d9580fe30c07adb347c550da38034ebb`
  (`PINNED` in `scripts/page_guard.py`; `python3 scripts/page_guard.py --autotest` fails if the file
  differs by one byte).
- Its messages and docstring are in French. `scripts/page_guard.py` is the skill's adapter: it gives
  the engine the library hashes of `cdn_assets.py` and keeps the messages in English.
- Standard library only.

To update: copy the new engine file here unchanged, put its sha256 in this README and in `PINNED`,
then run every autotest of the skill.
