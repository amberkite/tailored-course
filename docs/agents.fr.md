<p align="center"><a href="agents.md">English</a> · <b>Français</b></p>

# Utiliser avec votre agent

Les deux skills suivent le format ouvert [Agent Skills](https://agentskills.io/specification) : un
dossier par skill, un `SKILL.md` limité aux champs standard de l'en-tête, puis `scripts/`,
`references/` et `templates/`. Elles ne nomment aucun outil propre à un agent. Un agent capable de
**lire des fichiers et de lancer des commandes shell** peut les faire tourner.

> [!IMPORTANT]
> Les chemins et commandes ci-dessous ont été lus sur les pages officielles des agents le 2026-12-12
> (sources : [compatibility-sources.md](compatibility-sources.md), en anglais). Ils n'ont **pas** été
> essayés dans une session réelle de chaque agent. Si quelque chose diffère chez vous, ouvrez une issue.

> [!TIP]
> Vous voulez seulement installer ? **[Installer](install.fr.md)** est le chemin court : télécharger le
> zip de la dernière release, le dézipper dans le dossier ci-dessous, installer les paquets Python.
> Cette page garde le détail et les sources, agent par agent.

## Ce qu'il faut pour tout agent

- **Python 3.10 ou plus** et `pip`. La CI tourne sous Python 3.11.
- Les paquets de chaque skill : `python3 -m pip install -r skills/<skill>/requirements.txt` (Windows : `py -m pip install -r skills\<skill>\requirements.txt`). `requirements.txt` fait foi ; la ligne `python-packages` de l'en-tête d'un `SKILL.md` n'en est qu'un résumé.
- Facultatif, pour `flow-tailored-course` seulement : Chromium pour Playwright, `python3 -m playwright install chromium`
  (Windows : `py -m playwright install chromium`). Les PDF sont mis en page par Typst ; Chromium sert au moteur
  de repli (`--engine chromium`) et à quelques autotests.
- Un shell que l'agent peut utiliser. Sans shell, les skills mènent encore le dialogue et la
  conception, mais ne produisent aucun fichier : elles le disent et s'arrêtent.

En option : la recherche web (pour trouver le programme officiel quand vous ne donnez que le nom du
cours), les sous-agents (deux rédacteurs en parallèle et un relecteur indépendant), un outil de
questions à choix, la lecture d'images (photos et pages scannées). Chaque skill a un repli écrit quand
l'un manque.

## Agent par agent

« Natif » veut dire que l'agent trouve seul les skills `SKILL.md` dans un dossier. Les dossiers
« utilisateur » servent tous les projets ; les dossiers « projet » vivent dans le dépôt où vous travaillez.

| Agent | Natif | Dossier utilisateur | Dossier projet | Installation | Limites connues |
|---|---|---|---|---|---|
| **Claude Code** | oui | `~/.claude/skills/` | `.claude/skills/` | Plugin (recommandé) : `/plugin marketplace add amberkite/tailored-course` puis `/plugin install tailored-learning@tailored-course`. Ou `sh scripts/install.sh --agent claude` | Lecture de `.agents/skills/` : non vérifiée, utilisez `.claude/skills/`. |
| **OpenCode** | oui | `~/.config/opencode/skills/` (lit aussi `~/.claude/skills/` et `~/.agents/skills/`) | `.opencode/skills/` (aussi `.claude/skills/`, `.agents/skills/`) | `sh scripts/install.sh --agent opencode` | Traitement des champs inconnus de l'en-tête : non documenté (ces skills n'en ont pas). **Testé** le 2026-12-12 avec le zip de release v0.2.0 : la skill s'est chargée et a produit un cours ; l'accueil a sauté les questions d'habillage et de mise en page et parlait anglais à un francophone, les deux corrigés dans flow-tailored-course 0.7.1 ; un essai suivant sautait encore la question de l'habillage : depuis 0.10.0 SKILL.md porte les questions mot pour mot et le rendu refuse un cours qui ne nomme ni `skin:` ni `profile:`. |
| **OpenAI Codex** (CLI, extension IDE) | oui | `~/.agents/skills/` | `.agents/skills/` (chaque dossier jusqu'à la racine du dépôt) | `sh scripts/install.sh --agent codex`, ou demander à `$skill-installer` | Relancer Codex si une nouvelle skill n'apparaît pas. `~/.codex/skills` n'est pas un emplacement documenté. |
| **Gemini CLI** | oui | `~/.gemini/skills/` ou `~/.agents/skills/` | `.gemini/skills/` ou `.agents/skills/` | `gemini skills install https://github.com/amberkite/tailored-course.git --path skills/flow-tailored-course` (options documentées, cette combinaison non essayée), ou `sh scripts/install.sh --agent gemini` | Activation par défaut des skills : non vérifiée. |
| **Cursor** | oui | `~/.cursor/skills/` ou `~/.agents/skills/` | `.cursor/skills/` ou `.agents/skills/` (lit aussi `.claude/skills/`) | `sh scripts/install.sh --agent cursor` | Faits lus sur la page vers laquelle `cursor.com/docs/skills` redirige (voir les sources). |
| **GitHub Copilot** (mode agent de VS Code, Copilot CLI, agent cloud) | oui | `~/.copilot/skills/` ou `~/.agents/skills/` | `.github/skills/` (aussi `.claude/skills/`, `.agents/skills/`) | `sh scripts/install.sh --agent copilot` | Les emplacements dépendent de la surface (doc GitHub) ; les paquets Python doivent être installés là où l'agent tourne. Les skills personnelles n'atteignent l'agent cloud que par le dossier `.copilot/skills` d'un dépôt de dotfiles, jamais dans les sessions GitHub Actions ([source](compatibility-sources.md)). |
| **Claude.ai** | oui, par téléversement | - | - | Téléverser le zip de release de la skill (`flow-tailored-course-<version>.zip`, [Installer](install.fr.md)), ou zipper vous-même le dossier de la skill (`cd skills && zip -r flow-tailored-course.zip flow-tailored-course` ; Windows : `Compress-Archive -Path flow-tailored-course -DestinationPath flow-tailored-course.zip`), puis Plugins, Add, Upload plugin (ancienne présentation : Customize, Skills, +, Create skill, Upload a skill). L'exécution de code doit être activée. | Installation des paquets Python et de Chromium dans le bac à sable, accès réseau : non vérifiés. |
| **API Claude** | oui, par téléversement | - | - | `POST /v1/skills` avec les fichiers du dossier, puis `container.skills` et l'outil d'exécution de code dans l'API Messages | 20 skills par requête, envoi de moins de 30 Mo (`flow-tailored-course` pèse 7,3 Mo avec ses exemples ; son zip de release, sans eux, fait moins de 1 Mo). Paquets et réseau du conteneur : non vérifiés. |
| **Tout autre agent** | non | - | - | Copier le dossier et le signaler dans `AGENTS.md`, ci-dessous | Marche si l'agent lit `AGENTS.md` (ou un fichier que vous lui donnez) et dispose d'un shell. |

<details>
<summary><b>Avec l'installateur générique <code>npx skills</code></b></summary>

<br>

[`vercel-labs/skills`](https://github.com/vercel-labs/skills) installe une skill pour de nombreux
agents (Node.js 22.20 ou plus). Non essayé sur ce dépôt ; la syntaxe est celle de sa documentation :

```bash
npx skills add https://github.com/amberkite/tailored-course/tree/main/skills/flow-tailored-course -a codex
npx skills add amberkite/tailored-course --skill build-anki-deck -a opencode -g
```

`-a` prend `claude-code`, `opencode`, `codex`, `gemini-cli`, `cursor`, `github-copilot` ; `-g` installe
pour l'utilisateur plutôt que pour le projet ; `--copy` copie au lieu de lier.

</details>

## Le script d'installation

`scripts/install.sh` (macOS, Linux, WSL) lie ou copie les skills dans le dossier de l'agent. Il
n'utilise pas le réseau, sauf `git clone` si vous le demandez.

```bash
git clone https://github.com/amberkite/tailored-course.git
cd tailored-course
sh scripts/install.sh --agent codex --dry-run       # montrer ce qu'il ferait
sh scripts/install.sh --agent codex                 # portée utilisateur : liens symboliques
sh scripts/install.sh --agent cursor --scope project --project-dir ~/mon-projet   # portée projet : copies
```

| Option | Effet |
|---|---|
| `--agent` | `claude`, `opencode`, `codex`, `gemini`, `cursor`, `copilot` ou `generic` (le dossier partagé `.agents/skills/`) |
| `--scope` | `user` (par défaut) ou `project` |
| `--project-dir` | le projet, pour `--scope project` (par défaut : le dossier courant) |
| `--skill` | une seule skill ; répéter l'option pour plusieurs (par défaut : toutes) |
| `--copy` | copier au lieu d'un lien symbolique (par défaut avec `--scope project`, où les fichiers sont en général versionnés ; à utiliser en portée utilisateur si votre agent ignore les liens) |
| `--link` | lien symbolique au lieu d'une copie (par défaut avec `--scope user` ; à choisir pour un projet seulement si vous ne versionnez pas le dossier) |
| `--force` | remplacer une installation existante ; un vrai dossier est déplacé vers `skills-backup/<skill>.<date>` à côté du dossier des skills (`~/.codex/skills-backup/`, `.agents/skills-backup/`...), jamais dedans, où l'agent chargerait la copie comme une seconde skill, et jamais supprimé |
| `--agents-md` | avec `--scope project` : ajouter une fois un court bloc de renvoi dans le `AGENTS.md` du projet (entre deux marqueurs de commentaire HTML : une seconde exécution ne change rien) |
| `--clone DOSSIER` | cloner d'abord ce dépôt dans `DOSSIER`, puis installer depuis ce clone |
| `--dry-run` | afficher chaque action, ne rien changer |
| `--autotest` | tester chaque agent et chaque portée dans un `HOME` temporaire |

Sous Windows, `scripts/install.ps1` fait la même chose en PowerShell, sans réseau :

```powershell
powershell -ExecutionPolicy Bypass -File scripts\install.ps1 -Agent codex -DryRun
powershell -ExecutionPolicy Bypass -File scripts\install.ps1 -Agent cursor -Scope project -ProjectDir C:\travail\mon-projet
```

Ses options sont `-Agent`, `-Scope`, `-ProjectDir`, `-Skill` (à répéter, ou plusieurs noms séparés par des virgules), `-Link`, `-Force`, `-AgentsMd` et `-DryRun`. Il copie par défaut, dans les deux portées (un lien symbolique demande le mode développeur ou un shell élevé : `-Link` en essaie un). Il n'a ni `-Clone` (faites d'abord `git clone`) ni autotest ; la CI le lance avec `-DryRun` sur un exécuteur Windows. Il n'a **pas été testé localement sous Windows**.

## Tout agent : copier le dossier et le signaler

Pour un agent qui ne découvre pas les skills de lui-même :

1. Copier le dossier de la skill dans votre projet, par exemple `.agents/skills/flow-tailored-course/`
   (ou lancer `sh scripts/install.sh --agent generic --scope project --agents-md`, sous Windows `install.ps1 -Agent generic -Scope project -AgentsMd`).
2. Dire à l'agent où elle se trouve. Ajouter au `AGENTS.md` du projet (ou au fichier d'instructions
   que lit votre agent) :

   ```markdown
   ## Skills

   This project has agent skills in `.agents/skills/`, one folder per skill.
   Before a task that matches a skill description, read `.agents/skills/<skill>/SKILL.md` and follow it.
   - `.agents/skills/flow-tailored-course/SKILL.md`: a tailored course for one learner
   - `.agents/skills/build-anki-deck/SKILL.md`: an Anki deck and a review plan
   ```

   Le bloc reste en anglais, comme les `SKILL.md` : il s'adresse à l'agent.
3. Installer les paquets Python (plus haut), puis demander en mots simples, par exemple *« Fais un
   cours sur les fractions pour ma fille de 13 ans »*.

Pas d'agent du tout ? Le README de chaque skill décrit un « lancement manuel » avec les mêmes scripts.

## Quand votre agent n'a pas une capacité

| Manque | Ce que fait la skill |
|---|---|
| Outil de questions à choix | Pose les questions en liste numérotée dans un seul message, valeur par défaut marquée ; vous répondez « 1b, 2a ». |
| Sous-agents | Rédige les deux parties l'une après l'autre et fait elle-même la relecture dans une passe séparée ; le récapitulatif dit que la relecture n'était pas indépendante. |
| Recherche web | Vous demande le programme ou le référentiel d'examen, et marque la liste des notions comme non vérifiée contre une source officielle. |
| Lecture d'images | Vous demande le texte d'une photo ou d'une page scannée ; vous demande de regarder la planche-contact du PDF. |
| Shell | Mène le dialogue et la conception, puis dit qu'elle ne peut pas produire les fichiers et s'arrête. |

## Dites-nous ce qui marche

Vous avez essayé une skill avec un agent ? Ouvrez une issue avec l'agent, sa version, la skill et ce
qui s'est passé. Le tableau ne change qu'avec une source ou un essai, jamais avec une supposition.
