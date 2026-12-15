<p align="center"><b>English</b> · <a href="README.fr.md">Français</a></p>

# Architecture decision records

One file per decision that shapes the project, numbered in order. Copy [`0000-template.md`](0000-template.md)
(and its French twin) to record a new one.

| # | Decision | Status |
|---|---|---|
| [0001](0001-repository-is-source-of-truth.md) | The repository is the source of truth | accepted |
| [0002](0002-no-standalone-app-for-now.md) | No standalone desktop app for now | accepted, complemented by 0003 |
| [0003](0003-atelier-claude-ai-page.md) | An optional claude.ai page, the Atelier, over the same steps | accepted |
| [0004](0004-shared-bricks.md) | Shared bricks: one source, pinned copies, and what stays home | accepted; its Chromium point superseded by 0005 |
| [0005](0005-typst-only-pdf-engine.md) | Typst is the only PDF engine: the Chromium engine is retired | accepted |
| [0006](0006-style-chosen-after-content.md) | The style is chosen once the content exists, as a choice of output | accepted |
