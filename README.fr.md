# Skills pour agents

Des skills pour agents d'IA (Claude Code, Claude.ai, et tout agent qui lit le format
`SKILL.md`). Chaque skill est autonome : ses instructions, ses références, ses scripts,
ses modèles et un exemple complet vivent dans son propre dossier.

*Read in English: [README.md](README.md).*

## Les skills

| Skill | Ce qu'elle fait |
|---|---|
| [`flow-tailored-course`](skills/flow-tailored-course/) | Construit un cours pour un seul apprenant (un enfant en difficulté, ou un adulte en formation professionnelle) : un PDF paginé par section, un deck Anki et une interro blanche ; en option : un pack NotebookLM, un entraînement HTML, des simulations guidées, des storyboards vidéo. |
| [`build-anki-deck`](skills/build-anki-deck/) | Construit un deck Anki (`.apkg`) structuré selon la pédagogie, et un plan de révision, depuis un PDF, un DOCX, un PPTX, un EPUB, une photo ou un sujet. |

Chaque skill a son propre README en anglais et en français, avec l'installation et un exemple.

## Installation

1. Copier le dossier de la skill dans le dossier des skills de l'agent, par exemple
   `~/.claude/skills/flow-tailored-course/` pour Claude Code.
2. Installer ses dépendances Python : `pip install -r skills/<nom>/requirements.txt`.
3. Suivre la section « Installation » du README de la skill (certaines demandent un
   navigateur sans interface : `playwright install chromium`).

Sur Claude.ai, zipper le dossier de la skill et le téléverser dans Paramètres, Capacités, Skills.

## Installer comme plugin

Dans Claude Code :

```
/plugin marketplace add amberkite/tailored-course
/plugin install tailored-learning@tailored-course
```

Le plugin expose les deux skills de ce dépôt. Les dépendances Python s'installent toujours par
`pip install -r skills/<nom>/requirements.txt`.

## Principes

- **Des sorties déterministes.** Chaque page HTML produite tourne hors ligne, sans IA, sans
  clé ni appel réseau ; une même entrée donne la même page.
- **La vie privée.** Le profil d'un apprenant ne quitte jamais la machine. Les exports
  destinés à un service tiers ne portent aucune donnée personnelle.
- **Une pédagogie sourcée.** Les affirmations de sciences de l'apprentissage sont citées,
  et leurs sources vérifiées : voir le dossier `references/` de chaque skill.
- **Le droit d'auteur.** Une source protégée est reformulée et citée par section, jamais copiée.

## Contribuer

Les tickets et les pull requests sont bienvenus : voir [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

MIT : voir [LICENSE](LICENSE). Chaque skill porte aussi son propre `LICENSE`.
