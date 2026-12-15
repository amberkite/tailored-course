<p align="center"><b>English</b> · <a href="0004-shared-bricks.fr.md">Français</a></p>

# 0004. Shared bricks: one source, pinned copies, and what stays home

- Status: accepted; its point on the Chromium engine is superseded by ADR 0005
- Date: 2026-12-14

## Context

Ten parts of the skills are generic in the DDD sense: they solve a problem that other projects of the
author share (an offline page check, an Anki package writer, design tokens, document extraction, a
PDF form layer, SVG figures, packaging, a browser runtime, a fallback PDF engine). The repository is
public and each skill ships as a zip that must need nothing outside its folder (ADR 0001), so a skill
cannot load a brick from elsewhere at run time.

## Decision

- **One source, pinned copies.** A shared brick has one source of truth; a skill that needs it keeps
  a byte-for-byte copy, its sha256 pinned in the adapter and checked by the autotest, as the Typst
  packages already were. Done for the page check (`assets/page-guard/`) and the Anki package writer
  (`build-anki-deck/scripts/apkg_core.py`, copied to `flow-tailored-course/assets/apkg-core/`, also
  compared in CI), and on 2026-12-15 for the generic Typst PDF pieces (`assets/typst-pdf/`: the LaTeX
  checks and rewrites for mitex; the layout stays in `render_typst.py`).
- **Measure before adopting.** A maintained library replaces house code only when it keeps what the
  course needs. Measured on 2026-12-14:
  - markitdown 0.1.10 is **not** adopted for PDF: on a real 75-page course it lost every page break
    (the `Page::pNNN` tags of the cards need them) and merged table columns, at about 20 times the time
    of PyMuPDF.
  - The design tokens are **not** a duplicate to merge: the skins and the author's other design
    systems use the same pinned library (Style Dictionary 5.8.0) but write formats that share nothing.
    The pin is what they share.
  - The PDF form layer already stands on a library (pypdf); its own part is the PDF/UA-1 tagging of
    each widget, which no candidate library writes. It stays.
  - `svg_kit.py` stays in the skill: the agent writes figures with its small API, and a heavier
    plotting library would add a dependency for no visible gain.
- **The fallback PDF engine (Chromium) is kept for now.** It renders the LaTeX that Typst's mitex
  does not read (SKILL.md, step 8). It goes when a release of the course runs without ever needing it.

## Consequences

- To update a shared brick: change its source, copy it, update the pinned sha256, run both autotests.
- A change of `stable_int` or `note_guid` in the Anki writer would duplicate cards in decks already
  imported: those values never change.
- No brick of the public repository points to a private path.
