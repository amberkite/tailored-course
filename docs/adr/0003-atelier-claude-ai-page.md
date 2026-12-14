<p align="center"><b>English</b> · <a href="0003-atelier-claude-ai-page.fr.md">Français</a></p>

# 0003. An optional claude.ai page, the Atelier, over the same steps

- Status: accepted
- Date: 2026-12-13

## Context

The maintainer dropped the local app (too complicated) and asked for a page in claude.ai: read the
method, answer the intake step by step, see the style before the course is written, follow the agent,
download the files. Facts measured on 2026-12-13 (runtime contract 0.2.110): a page has a database
(256 KiB per document), downloads (no `.apkg`), and can send a comment to the Claude session that
published it (`comments.sendToClaude`). typst.ts 0.7.0 compiles Typst 0.14.2 in the browser, but the
npm build writes no PDF/UA-1; with a 5-line patch, the page's PDFs are byte for byte those of
`render_typst.py`.

## Decision

- The Atelier is **optional**: the skill stays complete in the conversation; the page asks the same
  questions, from the same data (`templates/intake.json`, `templates/steps.json`, `scripts/styles.py`).
- The agent writes the course; the page frames, previews the style, follows the steps and renders
  the files. One **Dossier** per course in the page's database (`schemas/`, `scripts/dossier.py`).
- The page sends its commands to the agent with `comments.sendToClaude`; where it cannot, it shows
  the words to type in the conversation.
- **typst.ts is built in this repository** (`tools/typst-ts/`: the upstream tag, its commit checked,
  the patch, pinned toolchain and wasm-opt), by CI (`.github/workflows/typst-ts.yml`) and at each
  release (`release-assets.yml`, asset `atelier-<version>.zip`). The 28 MB wasm is never committed.
  The patch is also to be proposed upstream; once a release of typst.ts exposes the PDF standard, the
  build switches to it and the patch goes.

## Consequences

- One more build to keep (about 6 minutes in CI), pinned and reproducible; no binary in git.
- The page holds the course in claude.ai's database: the reading needs (D4) are never stored there.
- `sample` (Claude called by the page) is not used to write: it has no memory, no web search and no shell.
