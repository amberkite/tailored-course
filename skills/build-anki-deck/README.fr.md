# build-anki-deck

*English version: [README.md](README.md)*

Une skill d'agent qui transforme un document d'étude (cours, livre, polycopié, photo de cahier) ou un sujet en deck Anki structuré : hiérarchie propre à 4 niveaux, plan de révision en PDF et prise en charge des langues étrangères.

## Ce qu'elle produit

À partir d'un fichier source (PDF, DOCX, PPTX, EPUB, photo) **ou** d'un sujet écrit :

1. **Un fichier `.apkg` Anki** - un seul deck avec des sous-decks imbriqués (Matière, Source, Chapitre, Section).
2. **Un PDF de plan de révision** - fiche récapitulative, puis calendrier daté ou liste séquentielle selon qu'une date d'examen est donnée.
3. **Un TSV de plan d'étude** - technique, pour le débogage.

Le ZIP livré contient **APKG + PDF** uniquement (le TSV reste à part).

## Pour qui

- Élèves et étudiants, avec ou sans date d'examen.
- Adultes en formation professionnelle, candidats à une certification (finance, informatique, médecine, examens de langue...), ou apprentissage de loisir.
- Toute personne qui veut un deck pédagogiquement structuré plutôt qu'un tas de cartes à plat.

## Caractéristiques

| Aspect | Comportement |
|---|---|
| **Périmètre** | Tout le document est traité, jamais réduit en silence. Le paratexte d'édition (copyright, dédicace, index) est ignoré et listé. |
| **Cadrage** | 3 questions obligatoires (profil, objectif, niveau) et 2 conditionnelles (date butoir, langue du source). |
| **Estimation** | Un nombre de cartes annoncé avant la calibration, décomposé par catégorie d'unités atomiques. |
| **Multilingue** | Langue du source différente de celle de l'utilisateur : 3 stratégies (apprendre la langue, apprendre le sujet, hybride). |
| **Types de cartes** | Basic, Cloze (5 trous au plus), Reversed (bijection stricte), VocabL2 (deux sens + synthèse vocale native d'Anki), PhraseL2 (écoute + production), Image Occlusion. |
| **Hiérarchie** | `<Matière+Niveau> :: <Source> :: <Chapitre> :: <Section>`. |
| **Tags** | `Type::`, `Bloom::`, `Topic::`, `Page::`, `Exam::`, `Lang::`. |
| **Plan de révision** | PDF A4 paysage, toujours généré, adaptatif avec ou sans date d'examen. |

## Utilisation

Demandez à votre agent des flashcards, un deck Anki ou de l'aide pour mémoriser un chapitre. L'agent charge `SKILL.md`, cadre le travail par quelques questions courtes, annonce une estimation et montre un échantillon de 5 à 10 cartes à valider, puis génère le deck complet et le plan PDF. Importez le `.apkg` dans Anki (double-clic ou glisser-déposer) et suivez le plan.

## Installer les dépendances Python

Utilisez un environnement virtuel :

```bash
cd build-anki-deck
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

ou, sans environnement virtuel : `pip install --user -r requirements.txt`. Python 3.10 ou plus.

Vérifier l'installation : chaque script a un autotest.

```bash
for s in build_deck build_apkg extract_content image_occlusion pdf_plan review_plan tag_utils; do
  python3 scripts/$s.py --autotest
done
```

## Lancement manuel (sans agent)

```bash
python3 scripts/build_deck.py \
    --input cards.json \
    --output-dir ./anki-output \
    --output-name "MaMatiere_MaSource" \
    --exam-date 2027-06-15      # facultatif
```

`cards.json` doit suivre `scripts/cards.schema.json` ; le format est détaillé dans `references/card-templates.md` (en anglais, comme toutes les références).

## Limites connues

- Le texte imprimé dans le PDF du plan de révision (libellés, jours de la semaine, avertissements) est en français. Les cartes, les tags et toute la documentation sont neutres ou en anglais. La localisation de `pdf_plan.py` et `review_plan.py` figure dans `ROADMAP.md`.
- Les noms de champs du JSON (`matiere_niveau`, `chapitre`, `trad_fr`, `phrase_fr`...) sont des identifiants historiques du format : `*_fr` désigne la langue maternelle de l'apprenant.
- EPUB : lu avec la bibliothèque standard (EPUB 2/3, ordre du « spine ») ; un livre protégé par DRM ne se lit pas.
- Image Occlusion : niveaux 1 (manuel) et 2 (semi-automatique) seulement.
- Pas de fusion dans un deck existant : régénérer tout le deck pour ajouter un chapitre.
- Pas de retour de qualité empirique : la skill ne sait pas si ses cartes sont bonnes à l'usage.

## Crédits

Inspirée des règles de formulation de Piotr Wozniak (SuperMemo) - voir `references/wozniak-rules.md`. Fichiers Anki générés avec [genanki](https://github.com/kerrickstaley/genanki) de Kerrick Staley. Licence MIT.
