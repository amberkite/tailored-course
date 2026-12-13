<p align="center"><a href="README.md">English</a> · <b>Français</b></p>

# Exemple de cours sur mesure : le domain-driven design stratégique (anglais, adulte)

Une sortie complète et fictive de `flow-tailored-course` : « Sam », 41 ans, chef de projet dans une entreprise de logistique inventée, apprend les sous-domaines cœur, de soutien et génériques, le langage omniprésent, les contextes délimités et la carte des contextes avant un atelier avec des développeurs. Aucune personne, entreprise ni lieu réels.

- Source : Eric Evans, *Domain-Driven Design Reference: Definitions and Pattern Summaries* (Domain Language, Inc., 2015), CC BY 4.0 (creativecommons.org/licenses/by/4.0), domainlanguage.com/ddd/reference. Citée par section et par page, surtout reformulée, avec des exemples fictifs ajoutés ; sans approbation de l'auteur.
- Sorties (au premier niveau) : `261212_DDD_Course.pdf`, `_Deck.apkg`, `_MockExam.pdf`, `_MockExam_Answers.pdf`, `_Practice.html`, `_Explore_subdomains.html` (widget `domain-partition`), `notebooklm/` (prénom de l'apprenant masqué), `video/`, `261212_DDD_Components.zip`.
- `Components/` : `accueil.md` (accueil et récapitulatif fictif), `plan.md`, `sources.md`, `learner.md`, `design.md`, `course.md`, `mock-exam*.md`, `cards.json`, `practice.json`, `sim-subdomains.json`, `figures.py` et `figures/`, `facts_A.md`, `facts_B.md`, `review.md`.
- Les PDF livrés ici ont été rendus par la version 0.9.0, aux 12 pt propres à l'habillage `clean` (la réponse F5 de l'accueil, `accueil.md`). Depuis 0.10.0 la mise en page par défaut est le profil `eco` (10,5 pt, pleine largeur) : les mêmes commandes donnent un cours de 28 pages au lieu de 40 avec Typst (mesuré le 2026-12-13 ; `references/print.md` §0).
- Tout refaire depuis ce dossier, avec `S=../../scripts` :
  `(cd Components && python3 figures.py)` ; `python3 $S/render_pdf.py Components/course.md 261212_DDD_Course.pdf` (de même pour `mock-exam.md` et `mock-exam-answers.md`) ;
  `python3 $S/build_deck.py Components/cards.json 261212_DDD_Deck.apkg` ; `python3 $S/build_practice_html.py Components/practice.json 261212_DDD_Practice.html` ;
  `python3 $S/build_simulation_html.py Components/sim-subdomains.json 261212_DDD_Explore_subdomains.html` ;
  `python3 $S/export_notebooklm.py Components/course.md notebooklm/ --redact "Sam"` ; `python3 $S/export_video_storyboard.py Components/course.md video/`.
