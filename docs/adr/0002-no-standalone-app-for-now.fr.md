<p align="center"><a href="0002-no-standalone-app-for-now.md">English</a> · <b>Français</b></p>

# 0002. Pas d'application de bureau autonome pour l'instant

- Statut : accepté ; complété par [0003](0003-atelier-claude-ai-page.fr.md) (2026-12-13)
- Date : 2026-12-12

## Contexte

On peut demander une application autonome pour macOS et Windows qui fabrique un cours sans agent IA. Le travail se partage en deux :

- **Le travail de langage** (dialogue d'accueil, choix des prérequis, rédaction des leçons, analogies tirées des goûts de l'apprenant, interro blanche, relecture) a besoin d'un modèle de langage.
- **Le rendu** (cours PDF, deck Anki, page d'entraînement, simulations, explorateur de mise en page, zips) est déterministe et tourne déjà hors ligne.

Une application autonome devrait se brancher à un modèle de l'une de trois façons : la clé API de l'utilisateur (meilleure qualité, un coût par cours, le profil de l'apprenant quitte la machine), un modèle local (gratuit et privé, mais lent, 16 à 32 Go de mémoire, écriture plus faible sur un long cours), ou l'agent que l'utilisateur a déjà (ce que font les skills aujourd'hui).

## Décision

Pas d'application autonome pour l'instant. Les skills restent le produit : l'agent de l'utilisateur fait le travail de langage, les scripts fournis font le rendu. Les zips des releases (`scripts/package.py`) les rendent installables à la main dans n'importe quel agent, sous macOS, Windows et Linux.

## Conséquences

- Ni signature de code, ni notarisation, ni installateur Windows, ni mise à jour automatique, ni stockage de clé API à maintenir.
- Les scripts de rendu restent déterministes et indépendants de l'agent : une application pourra les reprendre tels quels.
- À revoir si des utilisateurs le demandent. Une future application serait hybride : rendu déterministe hors ligne, choix entre clé API et modèle local pour l'écriture, et modèle local proposé d'office quand l'apprenant est mineur.
- 2026-12-13 : la page pour l'utilisateur que cet ADR laissait ouverte n'est ni une application de bureau ni une application web sur GitHub Pages, mais une page claude.ai facultative, l'Atelier ([0003](0003-atelier-claude-ai-page.fr.md)). Cette décision reste valable pour une application autonome.
