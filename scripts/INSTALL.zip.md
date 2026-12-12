# Install {{SKILL}} {{VERSION}}

*English first. Français plus bas.*

Full guide, kept up to date: https://github.com/amberkite/tailored-course/blob/main/docs/install.md

## 1. Put the folder where your agent looks

Keep the folder name `{{SKILL}}` as it is: the agent finds the skill by it.

| Agent | Folder (user scope) |
|---|---|
| Claude Code | `~/.claude/skills/{{SKILL}}/` |
| OpenCode | `~/.config/opencode/skills/{{SKILL}}/` |
| OpenAI Codex | `~/.agents/skills/{{SKILL}}/` |
| Gemini CLI | `~/.gemini/skills/{{SKILL}}/` |
| Cursor | `~/.cursor/skills/{{SKILL}}/` |
| GitHub Copilot | `~/.copilot/skills/{{SKILL}}/` |
| Claude.ai | upload the zip itself (Plugins, Add, Upload plugin), code execution on |
| Any other agent | any folder, then name `{{SKILL}}/SKILL.md` in your `AGENTS.md` |

`~` is your home folder (`$HOME`; in Windows PowerShell, `$HOME` too).
Restart the agent after copying.

## 2. Install the Python packages (Python 3.10 or later)

macOS and Linux, from the skill folder:

```bash
python3 -m pip install -r requirements.txt
python3 -m playwright install chromium     # optional, flow-tailored-course only (fallback engine)
```

Windows (PowerShell), from the skill folder:

```powershell
py -m pip install -r requirements.txt
py -m playwright install chromium          # optional, flow-tailored-course only (fallback engine)
```

## 3. Check

Every script has a self-test, for example `python3 scripts/build_deck.py --autotest`
(Windows: `py scripts\build_deck.py --autotest`); it ends without error (exit code 0). Then ask your agent,
for example: *"Make flashcards from this chapter"* or *"Make a course on fractions for my
13-year-old daughter"*.

The page libraries (KaTeX, marked, Paged.js) ship in `assets/offline/` when present: the pages work
without network. Licences: `LICENSE`, `assets/fonts/OFL.txt`, `assets/offline/LICENSE-*`.

---

# Installer {{SKILL}} {{VERSION}}

Guide complet, tenu à jour : https://github.com/amberkite/tailored-course/blob/main/docs/install.fr.md

## 1. Placer le dossier là où l'agent regarde

Gardez le nom du dossier `{{SKILL}}` tel quel : l'agent trouve la skill par lui.

| Agent | Dossier (portée utilisateur) |
|---|---|
| Claude Code | `~/.claude/skills/{{SKILL}}/` |
| OpenCode | `~/.config/opencode/skills/{{SKILL}}/` |
| OpenAI Codex | `~/.agents/skills/{{SKILL}}/` |
| Gemini CLI | `~/.gemini/skills/{{SKILL}}/` |
| Cursor | `~/.cursor/skills/{{SKILL}}/` |
| GitHub Copilot | `~/.copilot/skills/{{SKILL}}/` |
| Claude.ai | téléverser le zip lui-même (Plugins, Add, Upload plugin), exécution de code activée |
| Tout autre agent | n'importe quel dossier, puis citer `{{SKILL}}/SKILL.md` dans votre `AGENTS.md` |

`~` est votre dossier personnel (`$HOME` ; dans PowerShell sous Windows, `$HOME` aussi).
Redémarrez l'agent après la copie.

## 2. Installer les paquets Python (Python 3.10 ou plus)

macOS et Linux, depuis le dossier de la skill :

```bash
python3 -m pip install -r requirements.txt
python3 -m playwright install chromium     # facultatif, flow-tailored-course seulement (moteur de repli)
```

Windows (PowerShell), depuis le dossier de la skill :

```powershell
py -m pip install -r requirements.txt
py -m playwright install chromium          # facultatif, flow-tailored-course seulement (moteur de repli)
```

## 3. Vérifier

Chaque script a un autotest, par exemple `python3 scripts/build_deck.py --autotest`
(Windows : `py scripts\build_deck.py --autotest`) ; il se termine sans erreur (code de sortie 0). Puis demandez à
l'agent, par exemple : *« Fais-moi des flashcards de ce chapitre »* ou *« Fais un cours sur les
fractions pour ma fille de 13 ans »*.

Les bibliothèques des pages (KaTeX, marked, Paged.js) sont livrées dans `assets/offline/` quand ce
dossier est présent : les pages marchent sans réseau. Licences : `LICENSE`, `assets/fonts/OFL.txt`,
`assets/offline/LICENSE-*`.
