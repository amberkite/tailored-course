<p align="center"><a href="0006-style-chosen-after-content.md">English</a> · <b>Français</b></p>

# ADR-0006 : Le style se choisit une fois le contenu créé, comme une forme de sortie

- Statut : accepté
- Date : 2026-12-16

## Contexte et problème

Le style (skin et les quatre réglages de mise en page) est demandé au cadrage (F4, F5), avant que le
moindre contenu existe, et gardé dans le plan de sortie du Dossier. Le contexte `course` importe donc
le contexte `presentation` (`dossier` importe `styles`) : l'étape amont connaît l'aval
([architecture](../architecture.fr.md)).

## Options étudiées

1. Le style fait partie du cadrage : le Dossier garde les valeurs brutes, la page les nomme.
2. Le style est une forme de sortie, choisie une fois le contenu écrit.

## Décision

Option 2, tranchée par le mainteneur : le style est une forme de sortie, choisie une fois le contenu
créé. Le cadrage garde ce qu'est l'apprenant (âge, lecture, difficultés), que la recommandation de
style lit plus tard ; il ne demande plus le style.

## Conséquences

- F4 et F5 quittent l'étape 0 et se posent à l'étape de rendu (8), avant le premier PDF.
- Le plan de sortie (style par sortie) quitte `dossier.py` pour le contexte `presentation` ; le
  contexte `course` ne l'importe plus.
- Le moteur refuse toujours un en-tête sans style (code 2) : la question se déplace, elle ne saute pas.
- À faire après la fusion du travail en cours sur le cadrage de l'Atelier, pour éviter le conflit.
