<p align="center"><b>English</b> · <a href="README.fr.md">Français</a></p>

<p align="center">
  <img src="docs/assets/banner.svg" alt="Tailored course: a course built for one learner" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/github/license/amberkite/tailored-course" alt="License: MIT"></a>
  <a href="https://github.com/amberkite/tailored-course/actions/workflows/ci.yml"><img src="https://github.com/amberkite/tailored-course/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/amberkite/tailored-course/releases"><img src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Famberkite%2Ftailored-course%2Fmain%2F.claude-plugin%2Fplugin.json&query=%24.version&label=release&color=blue" alt="Latest release"></a>
</p>

# Agent skills for tailored learning

Skills for AI agents: Claude Code, OpenCode, OpenAI Codex, Gemini CLI, Cursor, GitHub Copilot,
Claude.ai, and any agent that reads the open `SKILL.md` format ([Works with](#works-with)). Each skill is self-contained: its instructions, references, scripts, templates
and a complete worked example live in its own folder.

| Skill | What it does |
|---|---|
| [`flow-tailored-course`](skills/flow-tailored-course/README.md) | Builds a course for one learner (a struggling child, or an adult in professional training): a PDF paginated by section, an Anki deck and a mock exam; options: NotebookLM pack, HTML practice, guided simulations, video storyboards. |
| [`build-anki-deck`](skills/build-anki-deck/README.md) | Builds a pedagogically structured Anki deck (`.apkg`) and a review plan from a PDF, DOCX, PPTX, EPUB, photo or topic. |

Each skill has its own README in English and French, with install steps and an example.

## Quick start in 3 steps

1. **Install the skills.** In Claude Code, the plugin (other agents: [Use with your agent](docs/agents.md)):
   ```
   /plugin marketplace add amberkite/tailored-course
   /plugin install tailored-learning@tailored-course
   ```
2. **Install the Python dependencies** of the skill:
   `pip install -r skills/flow-tailored-course/requirements.txt`, then `playwright install chromium`
   (Windows: `py -m pip install -r skills\flow-tailored-course\requirements.txt`, then `py -m playwright install chromium`).
3. **Ask your agent** in plain words, for example: *"My daughter is 13. She adds numerators and
   denominators when adding fractions. She loves horses. Can you make her a course?"*

> [!TIP]
> Nothing is produced before you say yes: the skill first asks a few grouped questions, then
> shows a one-page recap.

## How a course is built

```mermaid
flowchart LR
    A["Intake<br/>who, what, why, by when"] --> B["Prerequisites<br/>tested first, catch-up pages"]
    B --> C["Course PDF"]
    B --> D["Anki deck"]
    B --> E["Mock exam<br/>and answer key"]
    C --> F{"Options"}
    D --> F
    E --> F
    F --> G["NotebookLM pack"]
    F --> H["HTML practice"]
    F --> I["Guided simulations"]
    F --> J["Video storyboards"]
```

## What you get

| | Output | Use |
|---|---|---|
| 📘 | Course PDF | learn and measure oneself; each section paginated on its own, internal links, bookmarks, tagged PDF |
| 🃏 | Anki deck (`.apkg`) | remember over time; stable identifiers, so an updated deck keeps progress |
| 📝 | Mock exam and answer key (PDF) | rehearse exam conditions; separate answer key |
| 🎧 | NotebookLM pack (option) | one source per section worth listening to, without any learner profile |
| ✍️ | Practice page (option, HTML) | exercises with instant feedback, in a single offline file |
| 🔬 | Guided simulations (option, HTML) | predict, manipulate, explain, for the notions whose parameters vary |
| 🎬 | Video storyboards (option) | per notion, a storyboard and a playable slideshow with subtitles |
| 📦 | `Components/` and its zip | everything needed to rebuild or fix the course |

The recommended minimum is course + deck + mock exam.

## See it

Pages rendered from the fictional examples in
[`skills/flow-tailored-course/examples/`](skills/flow-tailored-course/examples/).

<table>
  <tr>
    <td align="center" width="25%"><img src="docs/assets/course-cover.png" alt="Course cover and contents, fractions example in French"><br><sub>Cover and contents</sub></td>
    <td align="center" width="25%"><img src="docs/assets/course-notion.png" alt="A notion page with an explanatory figure and a worked example"><br><sub>A notion and its figure</sub></td>
    <td align="center" width="25%"><img src="docs/assets/mock-exam-question.png" alt="A mock-exam question with a case box and answer zones"><br><sub>A mock-exam question</sub></td>
    <td align="center" width="25%"><img src="docs/assets/course-cheat-sheet.png" alt="The guided cheat sheet with hints, fractions example in French"><br><sub>The guided cheat sheet</sub></td>
  </tr>
</table>

<details>
<summary><b>Four skins and a layout explorer</b></summary>

<br>

The same short course in the four skins (`basic`, `clean`, `lisible`, `encre`):

<img src="docs/assets/skins-showcase.png" alt="The same course pages in the four skins">

The layout explorer paginates a course live in the browser at each change of profile, skin or setting:

<img src="docs/assets/layout-explorer.png" alt="The layout explorer: profiles and settings on the left, the paginated course and its page count on the right">

</details>

<details>
<summary><b>A guided simulation: the pendulum, with pinned runs</b></summary>

<br>

Pin a run, change one setting, compare: pinned runs stay drawn and the table gives the change.

<img src="docs/assets/simulation-pendulum.png" alt="Pendulum simulation with two pinned runs and a table comparing them" width="560">

</details>

## Works with

The skills use the open [Agent Skills](https://agentskills.io/specification) format and name no
tool of a particular agent: any agent that reads files and runs shell commands can use them.
Install paths, commands and limits, agent by agent: **[Use with your agent](docs/agents.md)**.

| Agent | Reads `SKILL.md` skills natively | Install |
|---|---|---|
| Claude Code | yes | plugin, or `sh scripts/install.sh --agent claude` |
| OpenCode | yes | `sh scripts/install.sh --agent opencode` |
| OpenAI Codex | yes | `sh scripts/install.sh --agent codex` |
| Gemini CLI | yes | `sh scripts/install.sh --agent gemini` |
| Cursor | yes | `sh scripts/install.sh --agent cursor` |
| GitHub Copilot | yes | `sh scripts/install.sh --agent copilot` |
| Claude.ai | yes, by upload | zip the skill folder and upload it ([steps](docs/agents.md)) |
| Claude API | yes, by upload | `POST /v1/skills` with the skill's files ([steps](docs/agents.md)) |
| Any other agent | no | copy the folder and point to it from `AGENTS.md` |

Support is read from each agent's official documentation on 2026-12-12
([sources](docs/compatibility-sources.md)): it reflects their documentation, not a live test of
each agent. Tried one? Tell us in an issue.

## Install

<details>
<summary><b>As a Claude Code plugin</b></summary>

<br>

```
/plugin marketplace add amberkite/tailored-course
/plugin install tailored-learning@tailored-course
```

The plugin exposes both skills from this repository. Python dependencies still need
`pip install -r skills/<name>/requirements.txt`.

</details>

<details>
<summary><b>By hand, for any agent</b></summary>

<br>

1. Copy or link the skill folder into your agent's skills folder: `sh scripts/install.sh --agent <name>`
   (`claude`, `opencode`, `codex`, `gemini`, `cursor`, `copilot`, `generic`; `--dry-run` to preview).
   Folders per agent: [Use with your agent](docs/agents.md).
2. Install its Python dependencies: `pip install -r skills/<name>/requirements.txt`.
3. Follow the "Install" section of the skill's README (some skills need a headless browser:
   `playwright install chromium`).

</details>

<details>
<summary><b>On Claude.ai</b></summary>

<br>

Turn on code execution, zip the skill folder, then upload it: Plugins, Add, Upload plugin (older
layout: Customize, Skills, Upload a skill). Details and limits: [Use with your agent](docs/agents.md).

</details>

## Principles

- **Deterministic outputs.** Every generated HTML page runs offline, without AI, keys or
  network calls; the same input gives the same page.
- **Privacy.** A learner's profile never leaves the machine. Exports meant for third-party
  services carry no personal data.
- **Sourced pedagogy.** The learning-science claims are cited, and their sources checked.
  See each skill's `references/`.
- **Copyright.** A protected source is reformulated and cited by section, never copied.

> [!NOTE]
> Every example in this repository is fictional: no real learner, school or company.

## Contributing

Issues and pull requests are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md),
[GOVERNANCE.md](GOVERNANCE.md), the [roadmap](ROADMAP.md) and the [glossary](GLOSSARY.md).

```mermaid
flowchart LR
    A["Branch<br/>feat/... or fix/..."] --> B["Pull request<br/>conventional title"]
    B --> C["CI<br/>self-tests and gitleaks"]
    C --> D["Review and merge<br/>into main"]
    D --> E["release-please<br/>version and changelog"]
```

Security problems go to the private report: see [SECURITY.md](SECURITY.md). Everyone follows the
[code of conduct](CODE_OF_CONDUCT.md). Design decisions are recorded in [`docs/adr/`](docs/adr/).

## License

MIT: see [LICENSE](LICENSE). Each skill also carries its own `LICENSE`.
