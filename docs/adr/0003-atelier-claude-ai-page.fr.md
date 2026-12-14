<p align="center"><a href="0003-atelier-claude-ai-page.md">English</a> · <b>Français</b></p>

# 0003. Une page claude.ai facultative, l'Atelier, sur les mêmes étapes

- Statut : acceptée
- Date : 2026-12-13

## Contexte

Le mainteneur a abandonné l'app locale (trop compliquée) et demandé une page dans claude.ai : lire la
méthode, répondre au cadrage pas à pas, voir le style avant que le cours soit écrit, suivre l'agent,
télécharger les fichiers. Faits mesurés le 2026-12-13 (contrat d'exécution 0.2.110) : une page a une
base de données (256 Kio par document), des téléchargements (pas de `.apkg`), et peut envoyer un
commentaire à la session Claude qui l'a publiée (`comments.sendToClaude`). typst.ts 0.7.0 compile
Typst 0.14.2 dans le navigateur, mais la build npm n'écrit pas de PDF/UA-1 ; avec un patch de 5 lignes,
les PDF de la page sont identiques octet pour octet à ceux de `render_typst.py`.

## Décision

- L'Atelier est **facultatif** : la skill reste complète dans la conversation ; la page pose les mêmes
  questions, à partir des mêmes données (`templates/intake.json`, `templates/steps.json`, `scripts/styles.py`).
- L'agent écrit le cours ; la page cadre, montre le style, suit les étapes et produit les fichiers.
  Un **Dossier** par cours dans la base de la page (`schemas/`, `scripts/dossier.py`).
- La page envoie ses commandes à l'agent par `comments.sendToClaude` ; si elle ne peut pas, elle
  affiche les mots à écrire dans la conversation.
- **typst.ts est compilé dans ce dépôt** (`tools/typst-ts/` : le tag amont, son commit vérifié, le
  patch, la chaîne d'outils et wasm-opt épinglés), par la CI (`.github/workflows/typst-ts.yml`) et à
  chaque release (`release-assets.yml`, fichier `atelier-<version>.zip`). Le wasm de 28 Mo n'est
  jamais commité. Le patch est aussi à proposer en amont ; quand une version de typst.ts exposera le
  standard PDF, la build passera dessus et le patch disparaîtra.

## Conséquences

- Une compilation de plus à tenir (environ 6 minutes en CI), épinglée et reproductible ; aucun binaire dans git.
- La page garde le cours dans la base de claude.ai : les besoins de lecture (D4) n'y sont jamais écrits.
- `sample` (Claude appelé par la page) ne sert pas à rédiger : sans mémoire, sans recherche web, sans shell.
