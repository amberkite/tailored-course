<p align="center"><b>English</b> · <a href="install.fr.md">Français</a></p>

# Install

One page for every way in. The detail per agent, with its sources, is in
[Use with your agent](agents.md).

## 1. Choose your path

| Path | For whom | What you do |
|---|---|---|
| **Zip of the latest release** (simplest) | anyone, any agent, macOS, Windows, Linux | download a zip, unzip it into your agent's skills folder ([section 3](#3-unzip-where-your-agent-looks)) |
| **Claude Code plugin** | Claude Code users | `/plugin marketplace add amberkite/tailored-course` then `/plugin install tailored-learning@tailored-course` |
| **Install script** | you have cloned the repository | `sh scripts/install.sh --agent <name>` (macOS, Linux, WSL) or `scripts\install.ps1 -Agent <name>` (Windows) ([options](agents.md#the-install-script)) |
| **Git clone** | you want to contribute | `git clone https://github.com/amberkite/tailored-course.git`, then [CONTRIBUTING](../CONTRIBUTING.md) |

The zips are on the [releases page](https://github.com/amberkite/tailored-course/releases/latest):

| File | Holds |
|---|---|
| `flow-tailored-course-<version>.zip` | the course skill, with its page libraries for offline use (KaTeX, marked, Paged.js) |
| `build-anki-deck-<version>.zip` | the Anki deck skill |
| `tailored-learning-<version>.zip` | both skills |
| `SHA256SUMS` | the fingerprint of each zip |

Each zip holds one folder per skill, named exactly like the skill, with an `INSTALL.md` (this page in
short, English then French). The heavy examples are left out; they stay on GitHub.

The hashes in `SHA256SUMS` are those of the zips you download from the release. A zip you rebuild
locally can differ, depending on the Python and zlib versions.

Check a download (optional), in the folder of the files:

```bash
shasum -a 256 -c SHA256SUMS --ignore-missing     # macOS
sha256sum -c SHA256SUMS --ignore-missing         # Linux
```

```powershell
Get-FileHash .\flow-tailored-course-<version>.zip -Algorithm SHA256   # Windows: compare with SHA256SUMS
```

## 2. Prerequisites

Python 3.10 or later. The Python packages of each skill are in its `requirements.txt`;
`flow-tailored-course` lays its PDFs out with Typst (the `typst` package of `requirements.txt`, no
browser; rendered on your machine). Chromium for Playwright is optional: the fallback engine
(`--engine chromium`) and some self-tests use it.
Run these commands **in the skill folder** once it is in place (section 3).

**macOS** (Terminal):

```bash
python3 --version                                  # 3.10 or later
python3 -m pip install -r requirements.txt
python3 -m playwright install chromium             # optional, flow-tailored-course only
```

**Windows** (PowerShell; Python from python.org or the Microsoft Store gives the `py` launcher):

```powershell
py --version                                       # 3.10 or later
py -m pip install -r requirements.txt
py -m playwright install chromium                  # optional, flow-tailored-course only
```

**Linux** (Debian, Ubuntu and others): `unzip` may be missing, and on Debian and Ubuntu Python needs
`python3-venv` and `python3-pip`:

```bash
sudo apt install unzip python3-venv python3-pip                     # Debian, Ubuntu
python3 -m venv ~/.venvs/skills && . ~/.venvs/skills/bin/activate   # avoids "externally-managed-environment"
python3 -m pip install -r requirements.txt
python3 -m playwright install --with-deps chromium  # optional, flow-tailored-course only; --with-deps adds the system libraries
```

With a virtual environment, start your agent from a shell where it is active, so the agent's
`python3` finds the packages.

## 3. Unzip where your agent looks

Unzip so that the skill folder lands **directly** in the skills folder: `.../skills/flow-tailored-course/SKILL.md`,
not `.../skills/flow-tailored-course-<version>/flow-tailored-course/SKILL.md`.

| Agent | User folder (all projects) | Project folder |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| OpenCode | `~/.config/opencode/skills/` | `.opencode/skills/` |
| OpenAI Codex | `~/.agents/skills/` | `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` or `~/.agents/skills/` | `.gemini/skills/` or `.agents/skills/` |
| Cursor | `~/.cursor/skills/` or `~/.agents/skills/` | `.cursor/skills/` or `.agents/skills/` |
| GitHub Copilot | `~/.copilot/skills/` or `~/.agents/skills/` | `.github/skills/` |
| Claude.ai | no folder: upload the skill's zip as it is (Plugins, Add, Upload plugin), code execution on | - |
| Claude API | no folder: `POST /v1/skills` with the folder's files | - |
| Any other agent | any folder, then point to it from `AGENTS.md` ([how](agents.md#any-agent-copy-the-folder-and-point-to-it)) | |

Paths read on each agent's official documentation on 2026-12-12, not tried in a live session of each
agent: limits and sources in [Use with your agent](agents.md). `~` is your home folder:
`$HOME` in a macOS or Linux shell, and `$HOME` in Windows PowerShell too.

Example for Claude Code; for another agent, change the folder.

macOS and Linux:

```bash
mkdir -p ~/.claude/skills
unzip flow-tailored-course-<version>.zip -d ~/.claude/skills/
```

Windows (PowerShell):

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Unblock-File .\flow-tailored-course-<version>.zip
Expand-Archive -Path .\flow-tailored-course-<version>.zip -DestinationPath "$HOME\.claude\skills"
```

To update, delete the old skill folder first, then unzip the new zip (overwriting alone leaves files
the new version no longer has). Restart the agent.

```bash
rm -rf ~/.claude/skills/flow-tailored-course                                    # macOS and Linux
```

```powershell
Remove-Item -Recurse -Force "$HOME\.claude\skills\flow-tailored-course"         # Windows
```

## 4. Check

Run a self-test in the skill folder: it ends without error (exit code 0).

macOS and Linux:

```bash
cd ~/.claude/skills/build-anki-deck && python3 scripts/build_deck.py --autotest
cd ~/.claude/skills/flow-tailored-course && python3 scripts/render_typst.py --autotest
```

Windows (PowerShell):

```powershell
cd "$HOME\.claude\skills\build-anki-deck"; py scripts\build_deck.py --autotest
cd "$HOME\.claude\skills\flow-tailored-course"; py scripts\render_typst.py --autotest
```

Then ask your agent, in a new session:

- *"Make me Anki flashcards from this chapter"* (attach a PDF): `build-anki-deck` should start with a few questions.
- *"My daughter is 13 and mixes up fractions. Can you make her a course?"*: `flow-tailored-course` should
  ask grouped questions, then show a one-page recap before producing anything.

## 5. Common problems

| Symptom | Cause and fix |
|---|---|
| `Executable doesn't exist` or `playwright install` in an error | Chromium is missing: `python3 -m playwright install chromium` (Windows `py -m playwright install chromium`; Linux add `--with-deps`). The default engine, Typst, needs no browser: this error only comes with `--engine chromium` or a self-test that compares with Chromium. |
| `the Python package typst is missing` | `python3 -m pip install -r requirements.txt` (Windows `py -m pip ...`); meanwhile `--engine chromium` renders the PDF. |
| `LaTeX macro(s) unknown to mitex` | The Typst engine does not know that LaTeX command: rewrite the formula with a common one, or render with `--engine chromium`. |
| `No module named ...` | The packages went to another Python: install with the same interpreter the agent uses (`python3 -m pip ...`, Windows `py -m pip ...`), or activate the virtual environment before starting the agent. |
| `externally-managed-environment` (Linux, Homebrew Python) | Use a virtual environment (section 2). |
| Formulas in a fallback font, or the note `no fonts/KaTeX_*.woff2` | The KaTeX fonts are in `assets/offline/fonts/` of the zip: check that folder is there. From a git clone, the pages load KaTeX from the CDN and need the network. |
| The `lisible` skin does not use Atkinson Hyperlegible | The font ships in `assets/fonts/` with its licence (`OFL.txt`): check the folder was unzipped whole. |
| The agent does not see the skill | Restart the agent (new session). The folder must be named exactly like the skill and hold `SKILL.md` directly; Windows "Extract All" adds a folder named after the zip, so move the skill folder up one level. |
| `UnicodeEncodeError` or garbled accents on Windows | Use PowerShell or Windows Terminal, and set UTF-8 for Python: `$env:PYTHONUTF8 = "1"` (for every session: `setx PYTHONUTF8 1`). |
| SmartScreen, an antivirus or "blocked" files after unzipping on Windows | The zip came from the internet: run `Unblock-File` on it **before** unzipping. An antivirus may hold the JavaScript files of `assets/offline/`; compare the zip with `SHA256SUMS`, then allow it. |
| A path with spaces (for example a user name with a space in it) | Put every path in quotes, as above (`"$HOME\.claude\skills"`, `"$HOME/My Skills"`; `~` does not expand inside quotes). |
| `py` not found on Windows | Install Python from python.org (tick "py launcher"), or use `python` instead of `py`. |

Still stuck? Open an [issue](https://github.com/amberkite/tailored-course/issues) with your system,
your agent and its version, the command and its output. Attach no personal data about a learner.
