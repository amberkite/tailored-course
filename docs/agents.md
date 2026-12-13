<p align="center"><b>English</b> · <a href="agents.fr.md">Français</a></p>

# Use with your agent

The two skills follow the open [Agent Skills](https://agentskills.io/specification) format: one
folder per skill, a `SKILL.md` with only the standard frontmatter fields, then `scripts/`,
`references/` and `templates/`. They name no tool of a particular agent. An agent that can **read
files and run shell commands** can run them.

> [!IMPORTANT]
> Paths and commands below were read on the agents' official pages on 2026-12-12 (sources:
> [compatibility-sources.md](compatibility-sources.md)). They were **not** tried in a live session of
> each agent. If something differs on your side, open an issue.

> [!TIP]
> Just want to install? **[Install](install.md)** is the short path: download the zip of the latest
> release, unzip it into the folder below, install the Python packages. This page holds the detail
> and the sources, agent by agent.

## What every agent needs

- **Python 3.10 or later** and `pip`. CI runs Python 3.11.
- The packages of each skill: `python3 -m pip install -r skills/<skill>/requirements.txt` (Windows: `py -m pip install -r skills\<skill>\requirements.txt`). `requirements.txt` is the source of truth; the `python-packages` line in a `SKILL.md` header only summarises it.
- Optional, for `flow-tailored-course` only: Chromium for Playwright, `python3 -m playwright install chromium`
  (Windows: `py -m playwright install chromium`). The PDFs are laid out by Typst; Chromium serves the fallback
  engine (`--engine chromium`) and some self-tests.
- A shell the agent may use. Without one, the skills can still run the dialogue and the design, but
  produce no file: they say so and stop.

Optional: web search (to find the official programme when you give only a course name), subagents
(two writers in parallel and an independent reviewer), a multiple-choice question tool, image input
(photos and scanned pages). Each skill has a written fallback when one is missing.

## Agent by agent

"Native" means the agent finds `SKILL.md` skills in a folder by itself. "User" folders serve every
project; "project" folders live in the repository you work in.

| Agent | Native | User folder | Project folder | Install | Known limits |
|---|---|---|---|---|---|
| **Claude Code** | yes | `~/.claude/skills/` | `.claude/skills/` | Plugin (recommended): `/plugin marketplace add amberkite/tailored-course` then `/plugin install tailored-learning@tailored-course`. Or `sh scripts/install.sh --agent claude` | Reading `.agents/skills/`: not verified, use `.claude/skills/`. |
| **OpenCode** | yes | `~/.config/opencode/skills/` (also reads `~/.claude/skills/` and `~/.agents/skills/`) | `.opencode/skills/` (also `.claude/skills/`, `.agents/skills/`) | `sh scripts/install.sh --agent opencode` | Unknown frontmatter fields: handling not documented (these skills have none). **Tested** on 2026-12-12 with the release zip v0.2.0: the skill loaded and produced a course; the intake skipped the style and layout questions and spoke English to a French speaker, both fixed in flow-tailored-course 0.7.1; a later try still skipped the style question: since 0.10.0 SKILL.md holds the questions word for word and the renderers refuse a course that names neither `skin:` nor `profile:`. |
| **OpenAI Codex** (CLI, IDE extension) | yes | `~/.agents/skills/` | `.agents/skills/` (each folder up to the repository root) | `sh scripts/install.sh --agent codex`, or ask `$skill-installer` | Restart Codex if a new skill does not appear. `~/.codex/skills` is not a documented location. |
| **Gemini CLI** | yes | `~/.gemini/skills/` or `~/.agents/skills/` | `.gemini/skills/` or `.agents/skills/` | `gemini skills install https://github.com/amberkite/tailored-course.git --path skills/flow-tailored-course` (options documented, this combination not tried), or `sh scripts/install.sh --agent gemini` | Whether skills are on by default: not verified. |
| **Cursor** | yes | `~/.cursor/skills/` or `~/.agents/skills/` | `.cursor/skills/` or `.agents/skills/` (also reads `.claude/skills/`) | `sh scripts/install.sh --agent cursor` | Facts read on the page `cursor.com/docs/skills` redirects to (see sources). |
| **GitHub Copilot** (VS Code agent mode, Copilot CLI, cloud agent) | yes | `~/.copilot/skills/` or `~/.agents/skills/` | `.github/skills/` (also `.claude/skills/`, `.agents/skills/`) | `sh scripts/install.sh --agent copilot` | Supported locations depend on the surface (GitHub docs); the Python packages must be installed where the agent runs. Personal skills reach the cloud agent only through the `.copilot/skills` folder of a dotfiles repository, never in GitHub Actions sessions ([source](compatibility-sources.md)). |
| **Claude.ai** | yes, by upload | - | - | Upload the release zip of the skill (`flow-tailored-course-<version>.zip`, [Install](install.md)), or zip the skill folder yourself (`cd skills && zip -r flow-tailored-course.zip flow-tailored-course`; Windows: `Compress-Archive -Path flow-tailored-course -DestinationPath flow-tailored-course.zip`), then Plugins, Add, Upload plugin (older layout: Customize, Skills, +, Create skill, Upload a skill). Needs code execution on. | Whether the sandbox can install the Python packages and Chromium, and reach the network: not verified. |
| **Claude API** | yes, by upload | - | - | `POST /v1/skills` with the folder's files, then `container.skills` and the code execution tool in the Messages API | 20 skills per request, upload under 30 MB (`flow-tailored-course` is 7.3 MB with its examples; its release zip, without them, is under 1 MB). Container packages and network: not verified. |
| **Any other agent** | no | - | - | Copy the folder and point to it from `AGENTS.md`, below | Works if the agent reads `AGENTS.md` (or a file you give it) and can run a shell. |

<details>
<summary><b>With the generic <code>npx skills</code> installer</b></summary>

<br>

[`vercel-labs/skills`](https://github.com/vercel-labs/skills) installs a skill for many agents
(Node.js 22.20 or later). Not tried on this repository; the syntax is the one of its docs:

```bash
npx skills add https://github.com/amberkite/tailored-course/tree/main/skills/flow-tailored-course -a codex
npx skills add amberkite/tailored-course --skill build-anki-deck -a opencode -g
```

`-a` takes `claude-code`, `opencode`, `codex`, `gemini-cli`, `cursor`, `github-copilot`; `-g` installs
for the user instead of the project; `--copy` copies instead of linking.

</details>

## The install script

`scripts/install.sh` (macOS, Linux, WSL) links or copies the skills into the agent's folder. It uses no
network, except `git clone` when you ask for it.

```bash
git clone https://github.com/amberkite/tailored-course.git
cd tailored-course
sh scripts/install.sh --agent codex --dry-run       # show what it would do
sh scripts/install.sh --agent codex                 # user scope: symbolic links
sh scripts/install.sh --agent cursor --scope project --project-dir ~/my-project   # project scope: copies
```

| Option | Effect |
|---|---|
| `--agent` | `claude`, `opencode`, `codex`, `gemini`, `cursor`, `copilot` or `generic` (the shared `.agents/skills/`) |
| `--scope` | `user` (default) or `project` |
| `--project-dir` | the project, for `--scope project` (default: the current folder) |
| `--skill` | one skill only; repeat for several (default: all) |
| `--copy` | copy instead of a symbolic link (the default in `--scope project`, where the files are usually committed; use it in user scope if your agent ignores links) |
| `--link` | symbolic link instead of a copy (the default in `--scope user`; choose it for a project only if you do not commit the folder) |
| `--force` | replace an existing install; a real folder is moved to `skills-backup/<skill>.<date>` next to the skills folder (`~/.codex/skills-backup/`, `.agents/skills-backup/`...), never inside it, where the agent would load the copy as a second skill, and never deleted |
| `--agents-md` | with `--scope project`: add a short pointer block to the project's `AGENTS.md`, once (between two HTML comment markers, so a second run changes nothing) |
| `--clone DIR` | clone this repository into `DIR` first, then install from it |
| `--dry-run` | print every action, change nothing |
| `--autotest` | test every agent and scope in a temporary `HOME` |

On Windows, `scripts/install.ps1` does the same in PowerShell, with no network:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\install.ps1 -Agent codex -DryRun
powershell -ExecutionPolicy Bypass -File scripts\install.ps1 -Agent cursor -Scope project -ProjectDir C:\work\my-project
```

Its options are `-Agent`, `-Scope`, `-ProjectDir`, `-Skill` (repeat it, or give names separated by commas), `-Link`, `-Force`, `-AgentsMd` and `-DryRun`. It copies by default, in both scopes (a symbolic link needs Developer Mode or an elevated shell: `-Link` tries one). It has no `-Clone` (use `git clone` first) and no self-test; CI runs it with `-DryRun` on a Windows runner. It has **not been tested locally on Windows**.

## Any agent: copy the folder and point to it

For an agent that does not discover skills on its own:

1. Copy the skill folder into your project, for example `.agents/skills/flow-tailored-course/`
   (or run `sh scripts/install.sh --agent generic --scope project --agents-md`, on Windows `install.ps1 -Agent generic -Scope project -AgentsMd`).
2. Tell the agent where it is. Add to the project's `AGENTS.md` (or the instruction file your agent
   reads):

   ```markdown
   ## Skills

   This project has agent skills in `.agents/skills/`, one folder per skill.
   Before a task that matches a skill description, read `.agents/skills/<skill>/SKILL.md` and follow it.
   - `.agents/skills/flow-tailored-course/SKILL.md`: a tailored course for one learner
   - `.agents/skills/build-anki-deck/SKILL.md`: an Anki deck and a review plan
   ```

3. Install the Python packages (above), then ask in plain words, for example *"Make a course on
   fractions for my 13-year-old daughter"*.

No agent at all? Each skill's README has a "manual run" with the same scripts.

## When your agent lacks a capability

| Missing | What the skill does |
|---|---|
| Multiple-choice question tool | Asks the questions as a numbered list in one message, the default marked; you answer "1b, 2a". |
| Subagents | Writes the two parts one after the other, and does the review itself in a separate pass; the recap says the review was not independent. |
| Web search | Asks you for the programme or the exam outline, and marks the notion list as not checked against an official source. |
| Image input | Asks you for the text of a photo or a scanned page; asks you to look at the contact sheet of the PDF. |
| Shell | Runs the dialogue and the design, then says it cannot build files and stops. |

## Tell us what works

Tried a skill with an agent? Open an issue with the agent, its version, the skill and what happened.
The table above changes only with a source or a test, never with a guess.
