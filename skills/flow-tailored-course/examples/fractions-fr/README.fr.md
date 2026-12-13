<p align="center"><a href="README.md">English</a> · <b>Français</b></p>

# Exemple de cours sur mesure : additionner des fractions (français)

Une livraison complète et **fictive** de la skill `flow-tailored-course` : un cours pour « Léa, 13 ans » sur l'addition
de fractions de dénominateurs différents. Aucune donnée d'un vrai apprenant. Le « programme » cité comme source est
inventé pour la démonstration (`Components/sources.md`) ; un vrai cours cite l'organisme émetteur, l'édition et la date
de consultation.

Rangée comme le demande l'étape 10 de la skill (`<AAMMJJ>_<Sujet>` : `261212_Fractions`) :

- Les sorties au premier niveau : `261212_Fractions_Course.pdf`, `261212_Fractions_Deck.apkg`, `261212_Fractions_MockExam.pdf`,
  `261212_Fractions_MockExam_Answers.pdf`, `261212_Fractions_Practice.html`, `261212_Fractions_Explore.html`,
  `notebooklm/` (prénom de l'apprenant masqué), `video/` (scénarios et diaporamas des trois notions).
- `Components/` : `course.md` (3 notions, mini-test des prérequis, annexes A et B), `mock-exam.md`, `mock-exam-answers.md`,
  `cards.json`, `practice.json`, `simulation.json`, `figures.py` et `figures/` (dessinées avec le `svg_kit` de la skill),
  `checks_writer.py` (sympy recalcule chaque nombre, code de sortie 0), `sources.md`, `learner.md`, `design.md`.
- `261212_Fractions_Components.zip` : le dossier `Components/`. Il contient la fiche (fictive) de l'apprenant : avec un
  vrai apprenant, à partager avec prudence.

## Tout refaire

Depuis ce dossier (`S` est le dossier `scripts/` de la skill) :

```bash
S=../../scripts; D=261212_Fractions
python3 Components/figures.py
python3 Components/checks_writer.py
python3 $S/render_pdf.py Components/course.md ${D}_Course.pdf
python3 $S/render_pdf.py Components/mock-exam.md ${D}_MockExam.pdf
python3 $S/render_pdf.py Components/mock-exam-answers.md ${D}_MockExam_Answers.pdf
python3 $S/build_deck.py Components/cards.json ${D}_Deck.apkg
python3 $S/build_practice_html.py Components/practice.json ${D}_Practice.html
python3 $S/build_simulation_html.py Components/simulation.json ${D}_Explore.html
python3 $S/export_notebooklm.py Components/course.md notebooklm/ --redact "Léa"
python3 $S/export_video_storyboard.py Components/course.md video/
python3 -c "import zipfile,pathlib,sys; z=zipfile.ZipFile(sys.argv[1],'w',zipfile.ZIP_DEFLATED); [z.writestr(zipfile.ZipInfo(p.as_posix(),(1980,1,1,0,0,0)),p.read_bytes(),zipfile.ZIP_DEFLATED) for p in sorted(pathlib.Path('Components').rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='.DS_Store']" ${D}_Components.zip
```

Ajouter `--offline-assets <dossier>` aux commandes de rendu, d'entraînement, de simulation et de vidéo pour intégrer des
copies locales de KaTeX et de marked au lieu de les charger depuis le CDN (voir `scripts/cdn_assets.py`).

Les PDF livrés ici ont été rendus par la version 0.9.0, aux 12 pt propres à l'habillage `clean`. Depuis 0.10.0 la mise
en page par défaut est le profil `eco` (10,5 pt, pleine largeur) : les mêmes commandes donnent un cours plus court
(22 pages au lieu de 28 avec Typst, mesuré le 2026-12-13 ; `references/print.md` §0). Pour un élève en difficulté de
lecture, écrire plutôt `profile: struggling-child` ou `pupil` dans l'en-tête.

À version égale, une reconstruction donne le même texte, les mêmes pages et les mêmes figures. Les PDF ne portent ni date de création ni
nom de producteur particulier, et les membres du `.apkg` et du zip portent une date fixe : seuls les horodatages des
notes dans la base Anki changent d'une construction à l'autre (Anki en a besoin pour mettre à jour les notes à la
réimportation).
