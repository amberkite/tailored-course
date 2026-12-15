# Compatibility sources

The facts behind [Use with your agent](agents.md) ([French](agents.fr.md)). Every page was read on
**2026-12-12**; "page date" is the date the page shows, when it shows one. Agents change fast:
check the page before you rely on a path, and update this file and both `agents` pages in the same
pull request. This list stays in English only, like `references/`.

A line marked **not verified** was looked for and not found on the official page; it is not in the
compatibility table as a fact.

## The standard

| Topic | Fact | Source |
|---|---|---|
| Agent Skills format | A skill is a folder with `SKILL.md` (YAML frontmatter, then Markdown); optional `scripts/`, `references/`, `assets/`. | https://agentskills.io/specification |
| Frontmatter fields | `name` (required, 1 to 64 characters, `a-z`, `0-9` and hyphens, no leading, trailing or double hyphen, equal to the folder name), `description` (required, 1 to 1024 characters), `license`, `compatibility` (1 to 500 characters), `metadata` (map of string keys to string values), `allowed-tools` (experimental). | https://agentskills.io/specification |
| Unknown fields | The specification lists no other field. Claude Code ignores unknown fields, but packaging or upload to claude.ai fails with "Unexpected key(s)" for any field outside these six. This repository therefore keeps its own fields under `metadata`. | https://code.claude.com/docs/en/skills |
| Size | Keep `SKILL.md` under 500 lines; about 5000 tokens recommended for the body. | https://agentskills.io/specification |
| Validator | `skills-ref validate ./my-skill`. Not run here: this repository checks the same rules with `scripts/check_frontmatter.py` (run in CI). | https://agentskills.io/specification |
| AGENTS.md | Open format for project instructions to coding agents. Listed as compatible: Codex, Jules, Factory, Aider, goose, opencode, Zed, Warp, VS Code, Devin, UiPath, Junie, Amp, Cursor, RooCode, Gemini CLI, Kilo Code, Phoenix, Semgrep, GitHub Copilot coding agent, Ona, Windsurf, Augment Code. Claude Code is not listed. | https://agents.md/ |

## Per agent

| Agent | Fact | Source |
|---|---|---|
| Claude Code | Personal `~/.claude/skills/<name>/SKILL.md`; project `.claude/skills/<name>/SKILL.md` (also read from parent folders up to the repository root); plugin `<plugin>/skills/<name>/SKILL.md`, invoked as `/plugin-name:skill-name`. | https://code.claude.com/docs/en/skills |
| Claude Code | Reads `.agents/skills`: **not verified** (the page does not mention it). | https://code.claude.com/docs/en/skills |
| Claude Code | Reads `AGENTS.md` as project instructions when there is no `CLAUDE.md` (or `.claude/CLAUDE.md`, `CLAUDE.local.md`) in the working folder or above it, from v2.1.277; otherwise import it from `CLAUDE.md` with `@AGENTS.md`. Nothing under a `.agents/` folder is read as instructions. | https://code.claude.com/docs/en/memory |
| OpenCode | Global `~/.config/opencode/skills`, `~/.claude/skills`, `~/.agents/skills`; project `.opencode/skills`, `.claude/skills`, `.agents/skills`, searched from the current folder up to the filesystem root. The model loads a skill through the `skill` tool; `@skill-id` loads it by hand. `license` and `compatibility` are accepted and not interpreted. How unknown fields are handled: **not verified**. | https://opencode.ai/docs/skills/ |
| OpenAI Codex (CLI and IDE extension) | Repository `.agents/skills` in every folder from the current one up to the repository root; user `$HOME/.agents/skills`; admin `/etc/codex/skills`; system skills bundled (`skill-creator`, `skill-installer`). Symlinked skill folders are followed. `name` and `description` required. `/skills` or `$` to mention a skill; implicit use when the task matches the description. Install from another repository with `$skill-installer`. Restart Codex if a new skill does not appear. `~/.codex/skills` is **not** listed. | https://learn.chatgpt.com/docs/build-skills (redirect target of https://developers.openai.com/codex/skills) |
| Gemini CLI | User `~/.gemini/skills/` or the alias `~/.agents/skills/`; workspace `.gemini/skills/` or `.agents/skills/` (the alias wins within a tier). `gemini skills install <git URL or local folder>` with `--scope user|workspace`, `--path <subfolder>`, `--consent`; `gemini skills list`, `uninstall`; `/skills link <path>` in a session. Whether skills are on by default: **not verified**. | https://geminicli.com/docs/cli/skills/ and https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills.md |
| Cursor | Project `.agents/skills/` and `.cursor/skills/`; user `~/.agents/skills/` and `~/.cursor/skills/`; compatibility folders `.claude/skills/`, `.codex/skills/`, `~/.claude/skills/`, `~/.codex/skills/`. Fields `name`, `description`, `paths`, `disable-model-invocation`, `metadata`. `/` in Agent chat to call a skill. **Caveat**: https://cursor.com/docs/skills answered with a 308 redirect to https://docs.grok.com/build/agents-window/skills, a page titled "Grok Build" that keeps Cursor's paths and names. The facts come from that page. | https://docs.grok.com/build/agents-window/skills |
| GitHub Copilot in VS Code (agent mode) | Project `.github/skills/`, `.claude/skills/`, `.agents/skills/`; personal `~/.copilot/skills/`, `~/.claude/skills/`, `~/.agents/skills/`. `name` at most 64 characters and equal to the folder name (an invalid name fails silently), `description` at most 1024 characters. Skills appear as `/` commands. Page date 12/9/2026. | https://code.visualstudio.com/docs/agents/reference/agent-skills-reference and https://code.visualstudio.com/docs/copilot/customization/agent-skills |
| GitHub Copilot (CLI, cloud agent, app, other IDEs) | Surfaces: the GitHub Copilot app, Copilot CLI, Copilot cloud agent and code review on GitHub.com, agent mode in VS Code, Visual Studio and JetBrains IDEs ("Supported locations depend on the surface"). Project `.github/skills`, `.claude/skills`, `.agents/skills`; personal `~/.copilot/skills`, `~/.agents/skills`. Personal skills reach the cloud agent only through the `.copilot/skills` folder of a dotfiles repository, never GitHub Actions sessions (as stated for this review; re-read the page before relying on it). | https://docs.github.com/en/copilot/concepts/agents/about-agent-skills |
| Claude.ai | Upload the skill folder as a ZIP: Plugins, Add, Upload plugin (older layout: Customize, Skills, +, Create skill, Upload a skill). Needs code execution ("Code execution and file creation" in Settings, Capabilities). Free, Pro, Max, Ultra, Team and Enterprise plans. A folder name that differs from the skill name makes the upload fail. Size limit: stated, number **not given**. Whether the container can install our Python packages and Chromium, and reach the network: **not verified**. | https://support.claude.com/en/articles/12512180-using-skills-in-claude |
| Claude API | `POST /v1/skills` with the skill files; use in the Messages API through `container.skills` (`type: "custom"`, `skill_id`, `version`) together with the code execution tool. Up to 20 skills per request; upload under 30 MB uncompressed; `name` must not contain `anthropic` or `claude`. Network and package limits of the container: **not verified** (not in the part of the page read). | https://platform.claude.com/docs/en/build-with-claude/skills-guide |
| `npx skills` (vercel-labs/skills) | `npx skills add <owner/repo or GitHub URL with subpath>` with `--skill`, `-a/--agent`, `-g/--global`, `--copy` (symlink otherwise), `-y`, `--list`. Needs Node.js 22.20 or later. Agent ids and paths: `claude-code` (`.claude/skills/`, `~/.claude/skills/`), `opencode` (`.agents/skills/`, `~/.config/opencode/skills/`), `codex` (`.agents/skills/`, `~/.agents/skills/`), `gemini-cli` (`.agents/skills/`, `~/.gemini/skills/`), `cursor` (`.agents/skills/`, `~/.cursor/skills/`), `github-copilot` (`.agents/skills/`, `~/.copilot/skills/`), `universal` (`.agents/skills/`, `~/.config/agents/skills/`). Not run on this repository. | https://github.com/vercel-labs/skills, https://github.com/vercel-labs/skills/blob/main/docs/commands.md, https://github.com/vercel-labs/skills/blob/main/docs/agents.md |

## Measured in this repository (2026-12-12)

- Both `SKILL.md` files use only the six specification fields; `description` lengths: 966
  (`flow-tailored-course`) and 842 (`build-anki-deck`) characters, under 1024.
- Folder sizes on disk: `flow-tailored-course` 7.3 MB (6.5 MB of examples), `build-anki-deck` 276 KB.
- `scripts/check_frontmatter.py` (and its `--autotest`): exit 0 on both skills.
- `scripts/install.sh --autotest`: 14 dry runs (7 agents, 2 scopes), a link, a copy, the
  `AGENTS.md` block, skip and force, in a temporary `HOME`; exit 0 under `sh` and `dash` on macOS.
- Tried in a live session of OpenCode on 2026-12-12 (release zip v0.2.0, reported by the maintainer):
  the skill loaded and produced a course; the intake skipped the style and layout questions and spoke English to a French speaker
  (fixed in flow-tailored-course 0.7.1). A later try in OpenCode still skipped the style question; since
  flow-tailored-course 0.10.0 the questions F4 and F5 stand word for word in SKILL.md step 0 and the
  renderers refuse a course whose header names neither `skin:` nor `profile:` (exit 2).
- Not tried in a live session of Codex, Gemini CLI, Cursor, Copilot, Claude.ai or the
  Claude API: only the files and paths were checked. Reports are welcome.

## Browsers (the HTML outputs)

Read on **2026-12-15** from the MDN browser-compat-data package **8.1.13** (npm
`@mdn/browser-compat-data`), against the Training page built from `examples/fractions-fr` in both
designs and a simulation page. **No real Safari was run**: this is what the data says, not a live test.

| Feature in the page | Safari / iPadOS | If missing |
|---|---|---|
| `color-mix()` (171 uses in the Taste kit, 1 in the plain design) | 16.2 | Taste design: colours of the dealt palette lost. Plain design: a solid top bar (fallback in place). |
| `light-dark()` | 17.5 | Fallback in place since 0.14.0: the same colours by the system's light or dark setting. |
| `@container`, `container-type` (Taste) | 16 | The Taste layout stays in its narrow form. |
| `:has()`, `oklch()`, `svh`/`dvh`, `@layer`, `inert`, `scroll-behavior` | 15.4 to 15.5 | Minor. |
| `backdrop-filter` | 18 (`-webkit-` prefix earlier, now written) | The top bar is not blurred. |
| `text-wrap: balance` / `pretty`, `animation-timeline`, `accent-color`, `content-visibility` | 17.5 to 26.2 | Ignored: plain wrapping, no scroll animation, default control colour. |
| `requestIdleCallback` | not supported | Guarded in the Taste kit (`setTimeout` instead). |
| MathML `<math>` | 5.1 | Shown. |

**Result:** plain design from Safari and iPadOS **15.4**; Taste design (the default) from **16.2**.
The simulation page asks nothing beyond 14.1.
