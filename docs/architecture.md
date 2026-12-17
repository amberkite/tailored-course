<p align="center"><b>English</b> · <a href="architecture.fr.md">Français</a></p>

# Architecture: contexts, debts and the ratchet

`flow-tailored-course` grew as a set of commands. This page maps its modules onto the value chain of
a course, counts the architecture debts of each context, and states the plan that pays them back.
No big rewrite: new code follows the rules, old code moves one context at a time, and a ratchet stops
any count from growing.

```sh
python scripts/audit_architecture.py           # the table below, measured now
python scripts/audit_architecture.py --check   # CI: fails if any count rose above the baseline
python scripts/audit_architecture.py --lower   # after a fix: the new, lower baseline
```

The baseline is [`architecture-baseline.json`](architecture-baseline.json). Lowering it goes in the
same commit as the fix. Raising it is never automatic: it needs a reason in the pull request.

## The value chain

| # | Context | What it holds | Modules |
|---|---|---|---|
| 1 | source | reading the learner's material, safely | `read_source` |
| 2 | course | the course and its rules: the Dossier, no quiz leak, every number computed, marks that add up, skeletons in step | `dossier`, `dossier_files` (adapter), `quiz_leak`, `mock_check`, `numbers_in`, `check_skeletons` |
| 3 | presentation | how a course looks: skins, the four layout settings, styles | `layout`, `skins`, `styles` |
| 4 | rendering | the course PDF and its navigation | `render_pdf`, `render_typst`, `course_prep`, `render_checks`, `autolinks`, `pdf_fields`, `svg_kit`, `taste_kit`, `page_guard` |
| 5 | practice | the HTML pages and the deck the learner trains with | `build_practice_html`, `build_simulation_html`, `build_training_html`, `build_deck` |
| 6 | exports | other uses of the same course | `export_notebooklm`, `export_video_storyboard`, `export_files` (adapter) |
| - | shared | infrastructure; imports no context | `cdn_assets`, `skill_files` (adapter: the language templates, the skins' stylesheets, the fonts), the pinned bricks under `assets/` (ADR 0004) |
| - | surfaces | outside the chain, may read everything | the Atelier (`workshop/`), `build_layout_explorer` |

A context may import itself, an earlier context and `shared`; never a later one.

## The counts (measured 2026-12-16)

| Context | Modules | upstream imports | cycles | network | disk | clock | unsourced numbers |
|---|---|---|---|---|---|---|---|
| source | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| course | 5 | 0 | 0 | 0 | 9 | 0 | 0 |
| presentation | 3 | 0 | 0 | 0 | 6 | 0 | 6 |
| rendering | 7 | 0 | 1 | 0 | 33 | 0 | 4 |
| practice | 4 | 0 | 0 | 0 | 25 | 0 | 0 |
| exports | 2 | 0 | 0 | 0 | 11 | 0 | 1 |
| shared | 6 | 0 | 0 | 0 | 11 | 0 | 2 |
| surfaces | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **total** | 31 | **0** | **1** | **0** | **95** | **0** | **14** |

- **upstream imports**: none left; `dossier` (course) used to import `styles` (presentation) to name
  the chosen style. Since ADR 0006 the style is chosen at the render step and `styles` reads the plan.
- **cycles**: `autolinks`, `render_pdf` and `render_typst` import each other.
- **disk**: file reads and writes outside a command's shell (`main`, `autotest`) and outside an
  adapter. Every script is still a command whose core is not split from its shell.
- **clock**: none left; `dossier` used to read `datetime.now` in its core, the command now passes the time in.
- **unsourced numbers**: module constants that set the output (`LINE_HEIGHT`, `SPACING`, `PAGE`,
  `ASCENT`...) with no source in the docstring or on their line.

Not counted by the tool, checked by hand:

- **Words.** `GLOSSARY.md` has one list for the whole skill. "Profile" means two things: the
  learner's profile (intake) and a layout profile (`eco`, `pupil`...); two layout profiles are named
  after learners (`pupil`, `struggling-child`). The Dossier's documents and fields keep French names
  (`cadrage`, `perimetre`, `partie`, `etat`) in an English repository.
- **Scenarios.** 32 scripts carry a self-test, none written as Given / When / Then.
- **The agent.** The method itself (intake, plan, writing) is carried out by the agent following
  `SKILL.md`; the code checks what the agent wrote. The rules that can be checked live in the
  course context, which is why it is the first to clean.

## The plan, most valuable first

1. **course**: `check_skeletons` now reads its templates in its shell (done in the commit that adds
   this page); the three other checks were already pure. What is left is `dossier`, to clean once the
   open Atelier work on it has landed: the style is no longer asked in the intake but at the render
   step, and the output plan moves to presentation ([ADR 0006](adr/0006-style-chosen-after-content.md); removes the upstream import); the time of an event is passed in, not read (clock); reading and writing
   files moves to the command shell (disk). The clock is done: the time of a journal entry or an exchange is passed in. The disk is done (2026-12-17): `dossier_files.py` (adapter) reads the skill's JSON files and a Components folder and writes a bundle's files; what is packed and which path is safe stay rules of `dossier`, and a pack is byte for byte the same. The course context has no disk access left.
2. **rendering**: break the `autolinks` / `render_pdf` / `render_typst` cycle by moving the shared
   course reader to its own module. Started 2026-12-16: `course_files.py` (adapter) reads the course
   file and the labels, and the answer-key rule has one home (`autolinks.ANSWER_KEY`, which
   `course_prep.BREAK_KEPT` names); `autolinks` no longer imports `render_pdf`. Done 2026-12-17: the
   cycle is broken. `course_prep.py` holds what the engine and the command line share (style guard,
   boxes, links, lists, figures, the footer's font chain and fit), `render_checks.py` the test courses
   and the checks of a PDF (they take a render function, never import the engine); `render_typst`
   imports neither `render_pdf` nor its tests, and the end-to-end checks of `pdf_fields` and
   `pdf_background` run in `render_typst --autotest`. `render_pdf` keeps every name for its callers.
   The four reference PDFs (two examples, a skin, a long footer on a tablet) are byte for byte the same.
   Disk, started 2026-12-17: the engine reads the skins' Typst templates, the shipped fonts, the
   language templates and the built taste kit through `skill_files` (adapter); which skin is valid
   and which labels a command shows stay where they were. Rendering disk 30 to 23; the four reference
   PDFs and the taste kit's parts are byte for byte the same. Test support, 2026-12-17:
   `render_checks` holds the test courses and the checks of a PDF, used by the autotests only, and
   now also `pdf_facts` and the layout priority checks that `render_typst` kept. The audit names it
   in TEST_SUPPORT: its disk calls (writing a test course, opening the PDF it makes) no longer count,
   as in the maintainer's other ratchets; the network, the clock, imports and unsourced numbers still
   do. Rendering disk 23 to 2: what is left is `svg_kit.save`, the writer of the figure scripts.
3. **presentation**: source the layout numbers (`references/print.md` or the maintainer's
   calibration, dated). `LINE_HEIGHT`, `PAGE` and `ZONE_FACTOR` now cite the table of print.md §5
   (2026-12-16); `SPACING` and `RULING` are settings of the skill, not measured: print.md §5
   gives the nearest references (Butterick, ruled paper) and how to calibrate them (2026-12-17);
   `LEGACY_RULING` is `RULING["normal"]`; `AGE_OF` is an age inside each band, read only against 16.
   The disk is done (2026-12-17): `skins`, `layout` and `styles` read the skill's files through
   `skill_files` (shared adapter), as `autolinks` does for its labels; same stylesheets and labels,
   byte for byte.
4. **practice** and **exports**: split core from shell, page by page, when a page is next changed.
   Exports, done 2026-12-17: `export_files.py` (adapter) reads the course and its figures and writes
   an export's files; which sections go out, what a storyboard holds and how a name is made safe stay
   in the two scripts. The exports of both examples (NotebookLM sources, storyboards, pages) are byte
   for byte the same. Exports disk 11 to 0.
5. **words**: one glossary section per context, "profile" split in two, the Dossier names in
   English with a reader that still accepts the old ones.

Each step lowers the baseline in the same commit.
