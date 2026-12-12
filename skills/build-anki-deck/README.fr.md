<p align="center"><a href="README.md">English</a> · <b>Français</b></p>

# build-anki-deck

Une skill d'agent qui transforme un document d'étude (cours, livre, polycopié, photo de cahier) ou un sujet en deck Anki structuré : hiérarchie propre à 4 niveaux, plan de révision en PDF et prise en charge des langues étrangères.

```mermaid
flowchart LR
    A["Fichier source<br/>ou sujet"] --> B["Cadrage<br/>3 + 2 questions"]
    B --> C["Estimation<br/>nombre de cartes"]
    C --> D["Échantillon<br/>5 à 10 cartes à valider"]
    D --> E["Deck Anki<br/>.apkg"]
    D --> F["Plan de révision<br/>PDF"]
```

## Ce qu'elle produit

À partir d'un fichier source (PDF, DOCX, PPTX, EPUB, photo) **ou** d'un sujet écrit :

1. 🃏 **Un fichier `.apkg` Anki** - un seul deck avec des sous-decks imbriqués (Matière, Source, Chapitre, Section).
2. 📅 **Un PDF de plan de révision** - fiche récapitulative, puis calendrier daté ou liste séquentielle selon qu'une date d'examen est donnée.
3. 🧾 **Un TSV de plan d'étude** - technique, pour le débogage.

> [!NOTE]
> Le ZIP livré contient **APKG + PDF** uniquement (le TSV reste à part).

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

Pour obtenir la skill elle-même, le plus simple est le zip de la dernière release : voir
**[Installer](../../docs/install.fr.md)** (tous les agents, macOS, Windows, Linux, problèmes fréquents).

<details open>
<summary><b>Installer et vérifier</b></summary>

<br>

Utilisez un environnement virtuel :

```bash
cd build-anki-deck
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

ou, sans environnement virtuel : `pip install --user -r requirements.txt`. Python 3.10 ou plus.

Sous Windows (PowerShell), utilisez le lanceur `py` :

```powershell
cd build-anki-deck
py -m venv .venv; .venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
```

Pour placer la skill dans le dossier des skills de votre agent (Claude Code, OpenCode, Codex, Gemini CLI,
Cursor, Copilot ou tout autre agent), voir [Utiliser avec votre agent](../../docs/agents.fr.md).

Vérifier l'installation : chaque script a un autotest.

```bash
for s in build_deck build_apkg extract_content image_occlusion pdf_plan review_plan tag_utils; do
  python3 scripts/$s.py --autotest
done
```

```powershell
foreach ($s in 'build_deck','build_apkg','extract_content','image_occlusion','pdf_plan','review_plan','tag_utils') {
  py scripts\$s.py --autotest
}
```

</details>

## Lancement manuel (sans agent)

```bash
python3 scripts/build_deck.py \
    --input cards.json \
    --output-dir ./anki-output \
    --output-name "MaMatiere_MaSource" \
    --exam-date 2027-06-15      # facultatif
```

Sous Windows : `py scripts\build_deck.py --input cards.json --output-dir .\anki-output --output-name MaMatiere_MaSource`.

`cards.json` doit suivre `scripts/cards.schema.json` ; le format est détaillé dans `references/card-templates.md` (en anglais, comme toutes les références).

## Arborescence

<details>
<summary><b>Les fichiers de la skill</b></summary>

```
build-anki-deck/
├── SKILL.md                 # instructions de l'agent (point d'entrée)
├── README.md, README.fr.md  # ce fichier, en anglais et en français
├── CHANGELOG.md, ROADMAP.md, LICENSE, requirements.txt
├── references/              # références pédagogiques (en anglais)
│   ├── wozniak-rules.md
│   ├── card-templates.md
│   ├── subject-pedagogy.md
│   ├── bloom-by-subject.md
│   ├── subject-taxonomy.md
│   ├── volume-estimation.md
│   ├── iterative-generation.md
│   ├── review-plan.md
│   └── anki-desktop-settings.md
├── scripts/
│   ├── build_deck.py        # orchestration + main()
│   ├── build_apkg.py        # modèles Anki et construction des notes (bibliothèque)
│   ├── pdf_plan.py          # plan de révision en PDF
│   ├── review_plan.py       # calcul du plan daté (module pur)
│   ├── tag_utils.py         # aides pour les slugs et les tags (module pur)
│   ├── extract_content.py   # PDF, DOCX, PPTX, EPUB vers du texte JSON
│   ├── image_occlusion.py   # paires d'images masquées
│   └── cards.schema.json    # validation du JSON d'entrée
└── assets/card_styles.css   # styles communs des cartes
```

</details>

## Limites connues

- Le texte imprimé dans le PDF du plan de révision (libellés, jours de la semaine, avertissements) est en français. Les cartes, les tags et toute la documentation sont neutres ou en anglais. La localisation de `pdf_plan.py` et `review_plan.py` figure dans [`ROADMAP.fr.md`](ROADMAP.fr.md).
- Les noms de champs du JSON (`matiere_niveau`, `chapitre`, `trad_fr`, `phrase_fr`...) sont des identifiants historiques du format : `*_fr` désigne la langue maternelle de l'apprenant.
- EPUB : lu avec la bibliothèque standard (EPUB 2/3, ordre du « spine ») ; un livre protégé par DRM ne se lit pas.
- Image Occlusion : niveaux 1 (manuel) et 2 (semi-automatique) seulement.
- Pas de fusion dans un deck existant : régénérer tout le deck pour ajouter un chapitre.
- Pas de retour de qualité empirique : la skill ne sait pas si ses cartes sont bonnes à l'usage.

## Crédits

Inspirée des règles de formulation de Piotr Wozniak (SuperMemo) - voir `references/wozniak-rules.md`. Fichiers Anki générés avec [genanki](https://github.com/kerrickstaley/genanki) de Kerrick Staley. Licence MIT.
