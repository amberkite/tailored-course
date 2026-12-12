<p align="center"><a href="README.md">English</a> · <b>Français</b></p>

<p align="center">
  <img src="docs/assets/banner.svg" alt="Tailored course : un cours taillé pour un apprenant" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/github/license/amberkite/tailored-course" alt="Licence : MIT"></a>
  <a href="https://github.com/amberkite/tailored-course/actions/workflows/ci.yml"><img src="https://github.com/amberkite/tailored-course/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/amberkite/tailored-course/releases"><img src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Famberkite%2Ftailored-course%2Fmain%2F.claude-plugin%2Fplugin.json&query=%24.version&label=release&color=blue" alt="Dernière version"></a>
</p>

# Skills d'agent pour un apprentissage sur mesure

Des skills pour agents d'IA : Claude Code, OpenCode, OpenAI Codex, Gemini CLI, Cursor, GitHub Copilot,
Claude.ai, et tout agent qui lit le format ouvert `SKILL.md` ([Fonctionne avec](#fonctionne-avec)). Chaque skill est autonome : ses instructions, ses références, ses scripts,
ses modèles et un exemple complet vivent dans son propre dossier.

| Skill | Ce qu'elle fait |
|---|---|
| [`flow-tailored-course`](skills/flow-tailored-course/README.fr.md) | Construit un cours pour un seul apprenant (un enfant en difficulté, ou un adulte en formation professionnelle) : un PDF paginé par section, un deck Anki et une interro blanche ; en option : un pack NotebookLM, un entraînement HTML, des simulations guidées, des storyboards vidéo. |
| [`build-anki-deck`](skills/build-anki-deck/README.fr.md) | Construit un deck Anki (`.apkg`) structuré selon la pédagogie, et un plan de révision, depuis un PDF, un DOCX, un PPTX, un EPUB, une photo ou un sujet. |

Chaque skill a son propre README en anglais et en français, avec l'installation et un exemple.

## Démarrage en 3 étapes

1. **Installer les skills.** Dans Claude Code, le plugin (autres agents : [Utiliser avec votre agent](docs/agents.fr.md)) :
   ```
   /plugin marketplace add amberkite/tailored-course
   /plugin install tailored-learning@tailored-course
   ```
2. **Installer les dépendances Python** de la skill :
   `pip install -r skills/flow-tailored-course/requirements.txt`, puis `playwright install chromium`
   (Windows : `py -m pip install -r skills\flow-tailored-course\requirements.txt`, puis `py -m playwright install chromium`).
3. **Demander à l'agent** avec vos mots, par exemple : *« Ma fille a 13 ans. Elle additionne les
   numérateurs et les dénominateurs. Elle adore les chevaux. Tu peux lui faire un cours ? »*

> [!TIP]
> Rien n'est produit avant votre « oui » : la skill pose d'abord quelques questions groupées,
> puis affiche un récapitulatif d'une page.

## Comment un cours se construit

```mermaid
flowchart LR
    A["Accueil<br/>pour qui, quoi, pourquoi, pour quand"] --> B["Prérequis<br/>testés d'abord, pages de rattrapage"]
    B --> C["Cours PDF"]
    B --> D["Deck Anki"]
    B --> E["Interro blanche<br/>et corrigé"]
    C --> F{"Options"}
    D --> F
    E --> F
    F --> G["Pack NotebookLM"]
    F --> H["Entraînement HTML"]
    F --> I["Simulations guidées"]
    F --> J["Storyboards vidéo"]
```

## Ce que vous obtenez

| | Sortie | Usage |
|---|---|---|
| 📘 | Cours PDF | apprendre et se mesurer ; chaque section paginée à part, liens internes, signets, PDF balisé |
| 🃏 | Deck Anki (`.apkg`) | retenir dans la durée ; identifiants stables, une mise à jour garde la progression |
| 📝 | Interro blanche et corrigé (PDF) | se mettre en conditions d'examen ; le corrigé à part |
| 🎧 | Pack NotebookLM (option) | une source par section à écouter, sans aucun profil de l'apprenant |
| ✍️ | Page d'entraînement (option, HTML) | des exercices corrigés aussitôt, dans un seul fichier hors ligne |
| 🔬 | Simulations guidées (option, HTML) | prédire, manipuler, expliquer, pour les notions dont les paramètres varient |
| 🎬 | Storyboards vidéo (option) | par notion, un scénario et un diaporama jouable, sous-titré |
| 📦 | `Components/` et son zip | tout ce qu'il faut pour refaire ou corriger le cours |

Le minimum recommandé : cours, deck et interro blanche.

## Aperçu

Des pages rendues depuis les exemples fictifs de
[`skills/flow-tailored-course/examples/`](skills/flow-tailored-course/examples/).

<table>
  <tr>
    <td align="center" width="25%"><img src="docs/assets/course-cover.png" alt="Couverture et sommaire du cours, exemple des fractions"><br><sub>Couverture et sommaire</sub></td>
    <td align="center" width="25%"><img src="docs/assets/course-notion.png" alt="Une page de notion avec une figure explicative et un exemple résolu, exemple en anglais"><br><sub>Une notion et sa figure</sub></td>
    <td align="center" width="25%"><img src="docs/assets/mock-exam-question.png" alt="Une question d'interro blanche avec un encadré de cas et des zones de réponse, exemple en anglais"><br><sub>Une question d'interro</sub></td>
    <td align="center" width="25%"><img src="docs/assets/course-cheat-sheet.png" alt="La cheat sheet guidée avec ses indices"><br><sub>La cheat sheet guidée</sub></td>
  </tr>
</table>

<details>
<summary><b>Quatre habillages et un explorateur de mise en page</b></summary>

<br>

Le même cours court dans les quatre habillages (`basic`, `clean`, `lisible`, `encre`) :

<img src="docs/assets/skins-showcase.png" alt="Les mêmes pages de cours dans les quatre habillages">

L'explorateur de mise en page remet le cours en pages dans le navigateur à chaque changement de profil,
d'habillage ou de réglage :

<img src="docs/assets/layout-explorer.png" alt="L'explorateur de mise en page : profils et réglages à gauche, le cours paginé et son nombre de pages à droite">

</details>

<details>
<summary><b>Une simulation guidée : le pendule, avec des essais figés</b></summary>

<br>

Figer un essai, changer un seul réglage, comparer : les essais figés restent tracés et le tableau donne l'écart.

<img src="docs/assets/simulation-pendulum.png" alt="Simulation du pendule avec deux essais figés et un tableau qui les compare" width="560">

</details>

## Fonctionne avec

Les skills suivent le format ouvert [Agent Skills](https://agentskills.io/specification) et ne
nomment aucun outil propre à un agent : tout agent qui lit des fichiers et lance des commandes shell
peut s'en servir. Chemins, commandes et limites, agent par agent : **[Utiliser avec votre agent](docs/agents.fr.md)**.

| Agent | Lit nativement les skills `SKILL.md` | Installation |
|---|---|---|
| Claude Code | oui | plugin, ou `sh scripts/install.sh --agent claude` |
| OpenCode | oui | `sh scripts/install.sh --agent opencode` |
| OpenAI Codex | oui | `sh scripts/install.sh --agent codex` |
| Gemini CLI | oui | `sh scripts/install.sh --agent gemini` |
| Cursor | oui | `sh scripts/install.sh --agent cursor` |
| GitHub Copilot | oui | `sh scripts/install.sh --agent copilot` |
| Claude.ai | oui, par téléversement | zipper le dossier de la skill et le téléverser ([étapes](docs/agents.fr.md)) |
| API Claude | oui, par téléversement | `POST /v1/skills` avec les fichiers de la skill ([étapes](docs/agents.fr.md)) |
| Tout autre agent | non | copier le dossier et le signaler dans `AGENTS.md` |

Le support est lu dans la documentation officielle de chaque agent le 2026-12-12
([sources](docs/compatibility-sources.md), en anglais) : il reflète leur documentation, pas un essai
réel de chaque agent. Vous en avez essayé un ? Dites-le dans une issue.

## Installation

<details>
<summary><b>Comme plugin Claude Code</b></summary>

<br>

```
/plugin marketplace add amberkite/tailored-course
/plugin install tailored-learning@tailored-course
```

Le plugin expose les deux skills de ce dépôt. Les dépendances Python s'installent toujours par
`pip install -r skills/<nom>/requirements.txt`.

</details>

<details>
<summary><b>À la main, pour tout agent</b></summary>

<br>

1. Copier ou lier le dossier de la skill dans le dossier des skills de l'agent : `sh scripts/install.sh --agent <nom>`
   (`claude`, `opencode`, `codex`, `gemini`, `cursor`, `copilot`, `generic` ; `--dry-run` pour prévisualiser).
   Dossiers par agent : [Utiliser avec votre agent](docs/agents.fr.md).
2. Installer ses dépendances Python : `pip install -r skills/<nom>/requirements.txt`.
3. Suivre la section « Installation » du README de la skill (certaines demandent un
   navigateur sans interface : `playwright install chromium`).

</details>

<details>
<summary><b>Sur Claude.ai</b></summary>

<br>

Activer l'exécution de code, zipper le dossier de la skill, puis le téléverser : Plugins, Add, Upload
plugin (ancienne présentation : Customize, Skills, Upload a skill). Détails et limites :
[Utiliser avec votre agent](docs/agents.fr.md).

</details>

## Principes

- **Des sorties déterministes.** Chaque page HTML produite tourne hors ligne, sans IA, sans
  clé ni appel réseau ; une même entrée donne la même page.
- **La vie privée.** Le profil d'un apprenant ne quitte jamais la machine. Les exports
  destinés à un service tiers ne portent aucune donnée personnelle.
- **Une pédagogie sourcée.** Les affirmations de sciences de l'apprentissage sont citées,
  et leurs sources vérifiées : voir le dossier `references/` de chaque skill.
- **Le droit d'auteur.** Une source protégée est reformulée et citée par section, jamais copiée.

> [!NOTE]
> Tous les exemples de ce dépôt sont fictifs : aucun apprenant, aucune école ni entreprise réels.

## Contribuer

Les tickets et les pull requests sont bienvenus : voir [CONTRIBUTING.fr.md](CONTRIBUTING.fr.md),
[GOVERNANCE.fr.md](GOVERNANCE.fr.md), la [feuille de route](ROADMAP.fr.md) et le [glossaire](GLOSSARY.fr.md).

```mermaid
flowchart LR
    A["Branche<br/>feat/... ou fix/..."] --> B["Pull request<br/>titre conventionnel"]
    B --> C["CI<br/>autotests et gitleaks"]
    C --> D["Relecture et fusion<br/>dans main"]
    D --> E["release-please<br/>version et changelog"]
```

Les problèmes de sécurité vont au signalement privé : voir [SECURITY.fr.md](SECURITY.fr.md). Chacun
suit le [code de conduite](CODE_OF_CONDUCT.fr.md). Les décisions de conception s'écrivent dans
[`docs/adr/`](docs/adr/README.fr.md).

## Licence

MIT : voir [LICENSE](LICENSE). Chaque skill porte aussi son propre `LICENSE`.
