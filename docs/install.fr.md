<p align="center"><a href="install.md">English</a> · <b>Français</b></p>

# Installer

Une seule page pour toutes les voies d'entrée. Le détail par agent, avec ses sources, est dans
[Utiliser avec votre agent](agents.fr.md).

## 1. Choisir sa voie

| Voie | Pour qui | Ce que vous faites |
|---|---|---|
| **Zip de la dernière release** (le plus simple) | tout le monde, tout agent, macOS, Windows, Linux | télécharger un zip, le dézipper dans le dossier des skills de l'agent ([section 3](#3-dézipper-là-où-lagent-regarde)) |
| **Plugin Claude Code** | utilisateurs de Claude Code | `/plugin marketplace add amberkite/tailored-course` puis `/plugin install tailored-learning@tailored-course` |
| **Script d'installation** | vous avez cloné le dépôt | `sh scripts/install.sh --agent <nom>` (macOS, Linux, WSL) ou `scripts\install.ps1 -Agent <nom>` (Windows) ([options](agents.fr.md#le-script-dinstallation)) |
| **Clone git** | vous voulez contribuer | `git clone https://github.com/amberkite/tailored-course.git`, puis [CONTRIBUTING](../CONTRIBUTING.fr.md) |

Les zips sont sur la [page des releases](https://github.com/amberkite/tailored-course/releases/latest) :

| Fichier | Contient |
|---|---|
| `flow-tailored-course-<version>.zip` | la skill de cours, avec les bibliothèques de ses pages pour travailler hors ligne (KaTeX, marked, Paged.js) |
| `build-anki-deck-<version>.zip` | la skill de deck Anki |
| `tailored-learning-<version>.zip` | les deux skills |
| `SHA256SUMS` | l'empreinte de chaque zip |

Chaque zip contient un dossier par skill, nommé exactement comme la skill, avec un `INSTALL.md` (cette
page en bref, en anglais puis en français). Les exemples lourds n'y sont pas ; ils restent sur GitHub.

Les empreintes de `SHA256SUMS` valent pour les zips téléchargés depuis la release. Un zip reconstruit
en local peut différer selon les versions de Python et de zlib.

Vérifier un téléchargement (facultatif), dans le dossier des fichiers :

```bash
shasum -a 256 -c SHA256SUMS --ignore-missing     # macOS
sha256sum -c SHA256SUMS --ignore-missing         # Linux
```

```powershell
Get-FileHash .\flow-tailored-course-<version>.zip -Algorithm SHA256   # Windows : comparer avec SHA256SUMS
```

## 2. Prérequis

Python 3.10 ou plus. Les paquets Python de chaque skill sont dans son `requirements.txt` ;
`flow-tailored-course` met ses PDF en page avec Typst (le paquet `typst` de `requirements.txt`, sans
navigateur ; rendu sur votre machine). Chromium pour Playwright est facultatif : le moteur de repli
(`--engine chromium`) et quelques autotests s'en servent.
Lancez ces commandes **dans le dossier de la skill** une fois celui-ci en place (section 3).

**macOS** (Terminal) :

```bash
python3 --version                                  # 3.10 ou plus
python3 -m pip install -r requirements.txt
python3 -m playwright install chromium             # facultatif, flow-tailored-course seulement
```

**Windows** (PowerShell ; Python de python.org ou du Microsoft Store fournit le lanceur `py`) :

```powershell
py --version                                       # 3.10 ou plus
py -m pip install -r requirements.txt
py -m playwright install chromium                  # facultatif, flow-tailored-course seulement
```

**Linux** (Debian, Ubuntu et autres) : `unzip` peut manquer, et sur Debian et Ubuntu Python demande
`python3-venv` et `python3-pip` :

```bash
sudo apt install unzip python3-venv python3-pip                     # Debian, Ubuntu
python3 -m venv ~/.venvs/skills && . ~/.venvs/skills/bin/activate   # évite « externally-managed-environment »
python3 -m pip install -r requirements.txt
python3 -m playwright install --with-deps chromium  # facultatif, flow-tailored-course seulement ; --with-deps ajoute les bibliothèques système
```

Avec un environnement virtuel, lancez l'agent depuis un shell où il est actif, pour que le `python3`
de l'agent trouve les paquets.

## 3. Dézipper là où l'agent regarde

Dézippez de sorte que le dossier de la skill arrive **directement** dans le dossier des skills :
`.../skills/flow-tailored-course/SKILL.md`, et non `.../skills/flow-tailored-course-<version>/flow-tailored-course/SKILL.md`.

| Agent | Dossier utilisateur (tous les projets) | Dossier projet |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| OpenCode | `~/.config/opencode/skills/` | `.opencode/skills/` |
| OpenAI Codex | `~/.agents/skills/` | `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` ou `~/.agents/skills/` | `.gemini/skills/` ou `.agents/skills/` |
| Cursor | `~/.cursor/skills/` ou `~/.agents/skills/` | `.cursor/skills/` ou `.agents/skills/` |
| GitHub Copilot | `~/.copilot/skills/` ou `~/.agents/skills/` | `.github/skills/` |
| Claude.ai | pas de dossier : téléverser le zip de la skill tel quel (Plugins, Add, Upload plugin), exécution de code activée | - |
| API Claude | pas de dossier : `POST /v1/skills` avec les fichiers du dossier | - |
| Tout autre agent | n'importe quel dossier, puis le signaler dans `AGENTS.md` ([comment](agents.fr.md#tout-agent--copier-le-dossier-et-le-signaler)) | |

Chemins lus dans la documentation officielle de chaque agent le 2026-12-12, non essayés dans une
session réelle de chaque agent : limites et sources dans [Utiliser avec votre agent](agents.fr.md).
`~` est votre dossier personnel :
`$HOME` dans un shell macOS ou Linux, et `$HOME` aussi dans PowerShell sous Windows.

Exemple pour Claude Code ; pour un autre agent, changez le dossier.

macOS et Linux :

```bash
mkdir -p ~/.claude/skills
unzip flow-tailored-course-<version>.zip -d ~/.claude/skills/
```

Windows (PowerShell) :

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Unblock-File .\flow-tailored-course-<version>.zip
Expand-Archive -Path .\flow-tailored-course-<version>.zip -DestinationPath "$HOME\.claude\skills"
```

Pour mettre à jour, supprimez d'abord l'ancien dossier de la skill, puis dézippez le nouveau zip
(écraser seul laisse les fichiers que la nouvelle version n'a plus). Redémarrez l'agent.

```bash
rm -rf ~/.claude/skills/flow-tailored-course                                    # macOS et Linux
```

```powershell
Remove-Item -Recurse -Force "$HOME\.claude\skills\flow-tailored-course"         # Windows
```

## 4. Vérifier

Lancez un autotest dans le dossier de la skill : il se termine sans erreur (code de sortie 0).

macOS et Linux :

```bash
cd ~/.claude/skills/build-anki-deck && python3 scripts/build_deck.py --autotest
cd ~/.claude/skills/flow-tailored-course && python3 scripts/render_typst.py --autotest
```

Windows (PowerShell) :

```powershell
cd "$HOME\.claude\skills\build-anki-deck"; py scripts\build_deck.py --autotest
cd "$HOME\.claude\skills\flow-tailored-course"; py scripts\render_typst.py --autotest
```

Puis demandez à l'agent, dans une nouvelle session :

- *« Fais-moi des cartes Anki de ce chapitre »* (PDF joint) : `build-anki-deck` doit commencer par quelques questions.
- *« Ma fille a 13 ans et confond les fractions. Tu peux lui faire un cours ? »* : `flow-tailored-course`
  doit poser des questions groupées, puis montrer un récapitulatif d'une page avant de produire quoi que ce soit.

## 5. Problèmes fréquents

| Symptôme | Cause et remède |
|---|---|
| `Executable doesn't exist` ou `playwright install` dans une erreur | Chromium manque : `python3 -m playwright install chromium` (Windows `py -m playwright install chromium` ; Linux ajouter `--with-deps`). Le moteur par défaut, Typst, se passe de navigateur : cette erreur ne vient qu'avec `--engine chromium` ou un autotest qui compare avec Chromium. |
| `the Python package typst is missing` | `python3 -m pip install -r requirements.txt` (Windows `py -m pip ...`) ; en attendant, `--engine chromium` rend le PDF. |
| `LaTeX macro(s) unknown to mitex` | Le moteur Typst ne connaît pas cette commande LaTeX : réécrivez la formule avec une commande courante, ou rendez avec `--engine chromium`. |
| `No module named ...` | Les paquets sont allés dans un autre Python : installez avec l'interpréteur qu'utilise l'agent (`python3 -m pip ...`, Windows `py -m pip ...`), ou activez l'environnement virtuel avant de lancer l'agent. |
| `externally-managed-environment` (Linux, Python de Homebrew) | Utilisez un environnement virtuel (section 2). |
| Formules dans une police de repli, ou la note `no fonts/KaTeX_*.woff2` | Les polices KaTeX sont dans `assets/offline/fonts/` du zip : vérifiez que ce dossier est là. Depuis un clone git, les pages chargent KaTeX depuis le CDN et demandent le réseau. |
| L'habillage `lisible` n'utilise pas Atkinson Hyperlegible | La police est livrée dans `assets/fonts/` avec sa licence (`OFL.txt`) : vérifiez que le dossier a été dézippé en entier. |
| L'agent ne voit pas la skill | Redémarrez l'agent (nouvelle session). Le dossier doit porter exactement le nom de la skill et contenir `SKILL.md` directement ; « Extraire tout » de Windows ajoute un dossier au nom du zip : remontez le dossier de la skill d'un niveau. |
| `UnicodeEncodeError` ou accents illisibles sous Windows | Utilisez PowerShell ou Windows Terminal, et mettez Python en UTF-8 : `$env:PYTHONUTF8 = "1"` (pour toutes les sessions : `setx PYTHONUTF8 1`). |
| SmartScreen, un antivirus ou des fichiers « bloqués » après le dézippage sous Windows | Le zip vient d'internet : lancez `Unblock-File` dessus **avant** de le dézipper. Un antivirus peut retenir les fichiers JavaScript de `assets/offline/` ; comparez le zip avec `SHA256SUMS`, puis autorisez-le. |
| Un chemin avec des espaces (par exemple un nom d'utilisateur qui contient une espace) | Mettez chaque chemin entre guillemets, comme ci-dessus (`"$HOME\.claude\skills"`, `"$HOME/Mes skills"` ; `~` ne se développe pas entre guillemets). |
| `py` introuvable sous Windows | Installez Python depuis python.org (cocher « py launcher »), ou écrivez `python` au lieu de `py`. |

Toujours bloqué ? Ouvrez une [issue](https://github.com/amberkite/tailored-course/issues) avec votre
système, votre agent et sa version, la commande et sa sortie. Ne joignez aucune donnée personnelle sur
un apprenant.
