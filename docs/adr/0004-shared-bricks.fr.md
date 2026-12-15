<p align="center"><a href="0004-shared-bricks.md">English</a> · <b>Français</b></p>

# 0004. Briques partagées : une source, des copies épinglées, et ce qui reste à la maison

- Statut : accepté ; son point sur le moteur Chromium est remplacé par l'ADR 0005
- Date : 2026-12-14

## Contexte

Dix parties des skills sont génériques au sens DDD : elles résolvent un problème que partagent
d'autres projets de l'auteur (contrôle de page hors ligne, écriture d'un paquet Anki, design tokens,
extraction de documents, couche de formulaire PDF, figures SVG, paquetage, environnement d'exécution
dans le navigateur, moteur PDF de repli). Le dépôt est public et chaque skill part en zip qui ne doit
rien demander hors de son dossier (ADR 0001) : une skill ne peut pas charger une brique d'ailleurs à
l'exécution.

## Décision

- **Une source, des copies épinglées.** Une brique partagée a une seule source ; une skill qui en a
  besoin en garde une copie octet pour octet, son sha256 épinglé dans l'adaptateur et vérifié par
  l'autotest, comme les paquets Typst. Fait pour le contrôle de page (`assets/page-guard/`) et
  l'écriture du paquet Anki (`build-anki-deck/scripts/apkg_core.py`, copié dans
  `flow-tailored-course/assets/apkg-core/`, comparé aussi en CI), et le 2026-12-15 pour les pièces
  génériques du PDF Typst (`assets/typst-pdf/` : contrôles et réécritures LaTeX pour mitex ; la mise
  en page reste dans `render_typst.py`).
- **Mesurer avant d'adopter.** Une bibliothèque maintenue remplace le code maison seulement si elle
  garde ce dont le cours a besoin. Mesuré le 2026-12-14 :
  - markitdown 0.1.10 n'est **pas** adopté pour les PDF : sur un vrai cours de 75 pages, il a perdu
    tous les sauts de page (les étiquettes `Page::pNNN` des cartes en dépendent) et mêlé les colonnes
    des tableaux, en environ 20 fois le temps de PyMuPDF.
  - Les design tokens ne sont **pas** un doublon à fusionner : les habillages et les autres design
    systems de l'auteur utilisent la même bibliothèque épinglée (Style Dictionary 5.8.0) mais écrivent
    des formats qui n'ont rien en commun. Ce qu'ils partagent, c'est l'épingle.
  - La couche de formulaire PDF s'appuie déjà sur une bibliothèque (pypdf) ; sa part propre est le
    balisage PDF/UA-1 de chaque widget, qu'aucune bibliothèque candidate n'écrit. Elle reste.
  - `svg_kit.py` reste dans la skill : l'agent écrit les figures avec sa petite API, et une
    bibliothèque de tracé plus lourde ajouterait une dépendance sans gain visible.
- **Le moteur PDF de repli (Chromium) est gardé pour l'instant.** Il rend le LaTeX que mitex ne lit
  pas (SKILL.md, étape 8). Il partira quand une version du cours tournera sans jamais en avoir besoin.

## Conséquences

- Pour mettre à jour une brique partagée : changer sa source, la copier, mettre à jour le sha256
  épinglé, lancer les deux autotests.
- Changer `stable_int` ou `note_guid` dans l'écriture Anki dupliquerait les cartes des paquets déjà
  importés : ces valeurs ne changent jamais.
- Aucune brique du dépôt public ne pointe vers un chemin privé.
