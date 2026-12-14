<p align="center"><b>English</b> · <a href="ROADMAP.fr.md">Français</a></p>

# Roadmap

Dates are not promised; scope is tracked in the repository [Milestones](https://github.com/amberkite/tailored-course/milestones).

| When | Item |
|---|---|
| 🟢 **Now** | A second real test, with another kind of learner, to check the fixes on a case that did not shape them |
| 🔵 **Next** | Proof of the Training page on Safari and iPad; the Chromium fallback retired once a release never needs it ([ADR 0004](docs/adr/0004-shared-bricks.md)) |
| ⚪ **Later** | More simulation widgets; the typst.ts patch of the Atelier proposed upstream |

Done since 0.1.0: the Typst PDF engine (PDF/UA-1) and its styles, automatic links, an interactive PDF,
one offline Training page, and the optional Atelier page in claude.ai ([ADR 0003](docs/adr/0003-atelier-claude-ai-page.md)),
which replaces the web app on GitHub Pages once planned here. Since the first real test (13/12):
a shorter intake, a quiz-leak check, source PDFs read as images where formulas are, scope rules,
Typst layout fixes, sourced pedagogy checked in CI, one Anki package writer for both skills
([ADR 0004](docs/adr/0004-shared-bricks.md)).

Ideas specific to one skill live in its own roadmap, for example
[`skills/build-anki-deck/ROADMAP.md`](skills/build-anki-deck/ROADMAP.md).
