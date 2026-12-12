<p align="center"><a href="0001-repository-is-source-of-truth.md">English</a> · <b>Français</b></p>

# 0001. Le dépôt fait foi

- Statut : accepté
- Date : 2026-12-12

## Contexte

Les skills de ce dépôt ont d'abord été écrites dans un espace de travail privé, puis copiées ici par un export à sens unique. Dès que le dépôt accepte des tickets, des pull requests et des décisions de conception venues d'autres personnes, un export à sens unique écraserait toute contribution acceptée à la copie suivante.

## Décision

Ce dépôt est le seul endroit où les skills publiques se modifient. Les tickets, les pull requests, les décisions consignées (`docs/adr/`) et la feuille de route vivent ici. Les adaptations privées d'un mainteneur (profils d'apprenants, règles propres à une famille) restent hors du dépôt et dépendent des skills publiées ; elles n'y reviennent jamais.

## Conséquences

- Les contributions passent par un fork et une pull request vers `main`.
- L'espace de travail privé installe les skills depuis un clone de travail de ce dépôt au lieu de les exporter.
- Chaque changement passe la relecture et les contrôles automatiques avant d'atteindre `main`.
