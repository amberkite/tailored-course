<p align="center"><a href="ROADMAP.md">English</a> · <b>Français</b></p>

# Feuille de route

Aucune date n'est promise ; le périmètre se suit dans les [Milestones](https://github.com/amberkite/tailored-course/milestones) du dépôt.

| Quand | Élément |
|---|---|
| 🟢 **Maintenant** | Un deuxième test réel, avec un autre profil d'apprenant, pour vérifier les corrections sur un cas qui ne les a pas inspirées |
| 🔵 **Ensuite** | Preuve de la page Entraînement sur un vrai iPad (les données MDN donnent Safari 16.2 pour le design Taste, 15.4 pour le design simple : [sources](docs/compatibility-sources.md#browsers-the-html-outputs), en anglais) ; le repli Chromium retiré quand une version n'en a plus jamais besoin ([ADR 0004](docs/adr/0004-shared-bricks.fr.md)) |
| ⚪ **Plus tard** | D'autres widgets de simulation quand un vrai cours en a besoin (`sign-chart`, pour les inéquations, est arrivé en 0.14.0) ; le correctif typst.ts de l'Atelier proposé en amont |

Fait depuis la 0.1.0 : le moteur PDF Typst (PDF/UA-1) et ses styles, les liens automatiques, un PDF
interactif, une page Entraînement hors ligne, et la page facultative Atelier dans claude.ai ([ADR 0003](docs/adr/0003-atelier-claude-ai-page.fr.md)),
qui remplace l'application web sur GitHub Pages prévue ici auparavant. Depuis le premier test réel
(13/12) : un accueil plus court, un contrôle des fuites du quiz, les PDF sources lus en image là où
sont les formules, des règles de périmètre, des corrections Typst, une pédagogie sourcée contrôlée en
CI, une seule écriture de paquet Anki pour les deux skills ([ADR 0004](docs/adr/0004-shared-bricks.fr.md)), une simulation pour les inéquations.

Les idées propres à une skill vivent dans sa propre feuille de route, par exemple
[`skills/build-anki-deck/ROADMAP.fr.md`](skills/build-anki-deck/ROADMAP.fr.md).
