# Agent skills

Skills for AI agents (Claude Code, Claude.ai, and any agent that reads the `SKILL.md`
format). Each skill is self-contained: its instructions, references, scripts, templates
and a complete worked example live in its own folder.

*Lire en français : [README.fr.md](README.fr.md).*

## Skills

| Skill | What it does |
|---|---|
| [`flow-tailored-course`](skills/flow-tailored-course/) | Builds a course for one learner (a struggling child, or an adult in professional training): a PDF paginated by section, an Anki deck and a mock exam; options: NotebookLM pack, HTML practice, guided simulations, video storyboards. |
| [`build-anki-deck`](skills/build-anki-deck/) | Builds a pedagogically structured Anki deck (`.apkg`) and a review plan from a PDF, DOCX, PPTX, EPUB, photo or topic. |

Each skill has its own README in English and French, with install steps and an example.

## Install

1. Copy the skill folder into your agent's skills folder, for example
   `~/.claude/skills/flow-tailored-course/` for Claude Code.
2. Install its Python dependencies: `pip install -r skills/<name>/requirements.txt`.
3. Follow the "Install" section of the skill's README (some skills need a headless browser:
   `playwright install chromium`).

On Claude.ai, zip the skill folder and upload it in Settings, Capabilities, Skills.

## Install as a plugin

In Claude Code:

```
/plugin marketplace add amberkite/tailored-course
/plugin install tailored-learning@tailored-course
```

The plugin exposes both skills from this repository. Python dependencies still need
`pip install -r skills/<name>/requirements.txt`.

## Principles

- **Deterministic outputs.** Every generated HTML page runs offline, without AI, keys or
  network calls; the same input gives the same page.
- **Privacy.** A learner's profile never leaves the machine. Exports meant for third-party
  services carry no personal data.
- **Sourced pedagogy.** The learning-science claims are cited, and their sources checked.
  See each skill's `references/`.
- **Copyright.** A protected source is reformulated and cited by section, never copied.

## Contributing

Issues and pull requests are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

MIT: see [LICENSE](LICENSE). Each skill also carries its own `LICENSE`.
