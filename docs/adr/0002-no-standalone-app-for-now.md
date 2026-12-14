<p align="center"><b>English</b> · <a href="0002-no-standalone-app-for-now.fr.md">Français</a></p>

# 0002. No standalone desktop app for now

- Status: accepted; complemented by [0003](0003-atelier-claude-ai-page.md) (2026-12-13)
- Date: 2026-12-12

## Context

People may ask for a standalone app for macOS and Windows that builds a course without an AI agent. The work splits in two parts:

- **Language work** (intake dialogue, choosing prerequisites, writing the lessons, analogies from the learner's interests, mock exam, review) needs a language model.
- **Rendering** (course PDF, Anki deck, practice page, simulations, layout explorer, zips) is deterministic and already runs offline.

A standalone app would have to connect to a model in one of three ways: the user's own API key (best quality, a cost per course, the learner profile leaves the machine), a local model (free and private, but slow, 16 to 32 GB of memory, weaker writing on a long course), or the agent the user already has (what the skills do today).

## Decision

No standalone app for now. The skills stay the product: the user's own agent does the language work, and the bundled scripts do the rendering. The release zips (`scripts/package.py`) make them installable by hand in any agent on macOS, Windows and Linux.

## Consequences

- No code signing, notarisation, Windows installer, auto-update or API-key storage to maintain.
- The rendering scripts stay deterministic and agent-agnostic, so an app can reuse them later unchanged.
- Revisit when users ask for it. A future app would be hybrid: deterministic rendering offline, the choice of an API key or a local model for writing, and the local model offered by default when the learner is a minor.
- 2026-12-13: the user-facing page this ADR left open is not a desktop app nor a web app on GitHub Pages, but an optional claude.ai page, the Atelier ([0003](0003-atelier-claude-ai-page.md)). This decision still holds for a standalone app.
