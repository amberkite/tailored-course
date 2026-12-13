<p align="center"><a href="README.md">English</a> · <b>Français</b></p>

# flow-tailored-course

Une skill Claude qui fabrique un cours pour **un** apprenant : un enfant ou un adolescent en
difficulté, ou un adulte en formation professionnelle. Elle part d'un document de cours, ou du
seul nom du cours (elle cherche alors le programme officiel ou le référentiel), pose quelques
questions d'accueil, et produit un cours qui part de ce que cet apprenant ne sait pas encore
et parle de ce qu'il aime.

```mermaid
flowchart LR
    A["Accueil<br/>pour qui, quoi, pourquoi, pour quand"] --> B["Prérequis<br/>testés d'abord, pages de rattrapage"]
    B --> C["Cours PDF"]
    B --> D["Deck Anki"]
    B --> E["Interro blanche<br/>et corrigé"]
    C --> F{"Options"}
    D --> F
    E --> F
    F --> G["Pack NotebookLM"]
    F --> H["Entraînement HTML"]
    F --> I["Simulations guidées"]
    F --> J["Storyboards vidéo"]
```

## Ce que vous obtenez

| | Sortie | Usage |
|---|---|---|
| 📘 | `<AAMMJJ>_<Sujet>_Course.pdf` | apprendre et se mesurer ; chaque section paginée à part, liens internes (énoncé et réponse reliés dans les deux sens), signets, PDF balisé |
| 🃏 | `<AAMMJJ>_<Sujet>_Deck.apkg` | retenir dans la durée avec Anki ; identifiants stables, une mise à jour garde la progression |
| 📝 | `<AAMMJJ>_<Sujet>_MockExam.pdf` et `_MockExam_Answers.pdf` | se mettre en conditions d'examen ; le corrigé à part |
| 🎧 | `notebooklm/` (option) | une source par section à écouter (notions, correctif, thésaurus par défaut), sans aucun profil de l'apprenant |
| ✍️ | `<AAMMJJ>_<Sujet>_Training.html` (option) | une page hors ligne : exercices et simulations guidées (prédire, manipuler, expliquer) notion par notion, notes façon Anki, cases « Je sais le faire seul », synthèse de ce qu'il faut revoir d'abord ; design Taste (kit MIT, polices intégrées, palette tirée du titre et de la date) |
| 🎬 | `video/` (option) | par notion, un scénario (JSON, Markdown) et un diaporama HTML jouable, sous-titré |
| 📦 | `Components/` et son zip | tout ce qu'il faut pour refaire ou corriger le cours |

Le minimum recommandé : cours, deck et interro blanche.

<table>
  <tr>
    <td align="center" width="25%"><img src="../../docs/assets/course-cover.png" alt="Couverture et sommaire du cours, exemple des fractions"><br><sub>Couverture et sommaire</sub></td>
    <td align="center" width="25%"><img src="../../docs/assets/course-notion.png" alt="Une page de notion avec une figure explicative et un exemple résolu, exemple en anglais"><br><sub>Une notion et sa figure</sub></td>
    <td align="center" width="25%"><img src="../../docs/assets/mock-exam-question.png" alt="Une question d'interro blanche avec un encadré de cas et des zones de réponse, exemple en anglais"><br><sub>Une question d'interro</sub></td>
    <td align="center" width="25%"><img src="../../docs/assets/course-cheat-sheet.png" alt="La cheat sheet guidée avec ses indices"><br><sub>La cheat sheet guidée</sub></td>
  </tr>
</table>

Le cours a neuf sections : comment fonctionne ce cours (la science, un principe par ligne, et
Anki avec ses options gratuites), autoévaluation d'entrée sur les quatre notes d'Anki, les
notions (analogie tirée des centres d'intérêt, figure explicative, exemple résolu, pourquoi,
piège, test de Feynman, à retenir), l'entraînement à guidage dégressif, l'autoévaluation de
sortie et le journal des erreurs, le correctif pas à pas, le mode d'emploi d'Anki, un
thésaurus, et une cheat sheet guidée avec sa version corrigée ; puis les annexes : une page de rattrapage par
prérequis (testé d'abord en section 1) et un calendrier de révision espacée et mêlée.

La structure s'inspire de Richard Feynman (ses propres textes, pas la « technique »
vulgarisée) et de *The Art of Learning* de Josh Waitzkin, et s'appuie sur des pratiques des
sciences de l'apprentissage cotées selon la force de leurs preuves (`references/principles.md`).

## Habillages (skins) : choisir l'aspect

L'accueil demande quel habillage utiliser ; l'en-tête du cours le porte (`skin: lisible`), ou
l'option `--skin <nom>` du rendu. Chaque habillage garde toutes les fonctions ; de 12 à 14 pt la colonne
de texte tient 45 à 70 caractères par ligne, aux 10,5 pt par défaut elle prend toute la largeur (voir Mise en page).

| Habillage | Pour qui |
|---|---|
| `basic` (par défaut) | sans besoin particulier : titres bleus, encadrés teintés avec une barre de couleur (l'aspect du premier prototype) |
| `clean` | sobre, une couleur d'accent ; fait pour l'écran, ou une impression couleur |
| `lisible` | enfant, lecteur en difficulté ou dyslexique : Atkinson Hyperlegible 13 pt, fond crème, interligne 1,5, d'après le guide de style de la British Dyslexia Association |
| `encre` | impression noir et blanc sur laser, adulte en formation : filets et pictogrammes, aucun aplat de couleur |

Les quatre côte à côte : [`examples/layout/Skins_showcase.pdf`](examples/layout/Skins_showcase.pdf).

<img src="../../docs/assets/skins-showcase.png" alt="Les mêmes pages de cours dans les quatre habillages">

Les pages d'entraînement, Explore et
vidéo prennent la même police et les mêmes couleurs. Toute page HTML est déterministe et autonome :
sans IA, sans clé, sans réseau à l'exécution hormis KaTeX épinglé, et un même JSON donne toujours la
même page.

## Mise en page : combien tient sur une page

**Le défaut est le profil `eco`** (depuis 0.10.0) : habillage `basic`, A4, 10,5 pt, le texte sur toute la
largeur entre des marges de 14 mm (16 mm en bas), interligne 1,3, sections enchaînées. C'est la feuille du
premier prototype, reprise pour épargner le papier : l'exemple DDD passe de 40 pages à 28, l'exemple des
fractions de 28 à 22 (Typst, mesuré le 2026-12-13, `references/print.md` §0). Les règles de lisibilité
(12 pt au moins, 45 à 70 caractères par ligne, interligne 1,3 à 1,5) restent la recommandation pour un enfant
en difficulté, un lecteur dyslexique ou malvoyant et l'habillage `lisible` : une taille sous 12 pt y est
déconseillée, avec un avertissement, et rendue quand même.

Quatre réglages, indépendants de l'habillage, quelques crans chacun (ni trop, ni trop peu) ; défaut en gras :

| Réglage | Valeurs (défaut en gras) | Ce qu'il change |
|---|---|---|
| `support` | **`paper`** (A4), `tablet` | une page écran de 180 x 240 mm (4:3 portrait), marges minces, liens et sommaire inchangés |
| `size` | `10`, **`10.5`**, `12`, `13`, `14` | taille en points du texte courant ; les titres suivent ; à 10 et 10,5 le texte prend toute la largeur, tableaux et légendes gardent leur taille |
| `density` | `airy` (aérée), `standard`, **`compact`**, `dense` | interligne 1,5 / 1,4 / 1,3 / 1,2 et espace entre les blocs ; en compact et en dense les sections s'enchaînent (couverture, aide-mémoire et corrigé gardent leur saut de page) ; dense allonge aussi la ligne à environ 68 caractères de 12 à 14 pt, pour un long cours imprimé par un adulte à l'aise |
| `writing` | `small`, **`normal`**, `large` | zones de réponse 0,75 / 1 / 1,5 fois plus hautes, lignes plus espacées |

Les marges ne sont pas un réglage : de 12 à 14 pt la colonne de texte suit la taille et le support pour
qu'une ligne tienne 45 à 70 caractères ; à 10 et 10,5 pt elle prend toute la largeur. Six profils posent
tout, habillage compris : `eco` (basic, 10,5, compacte, normales : le défaut), `struggling-child`
(lisible, 14, aérée, grandes zones), `pupil` (basic, 13, standard, normales), `adult-paper` (encre, 12,
compacte, normales), `adult-tablet` (clean, tablette, 12, standard, petites), `quick-review` (basic, 12,
compacte, petites). Écrire `skin:` et `profile:` (et tout réglage à forcer) dans l'en-tête du cours, ou
passer `--skin`, `--profile`, `--support`, `--size`, `--density`, `--writing` au rendu : option, puis
en-tête, puis profil, puis défaut. L'accueil pose les deux questions (F4, F5) et recommande un profil
avec une raison par réglage (`scripts/layout.py`, sources dans `references/print.md`) : `eco` quand rien
n'oriente ailleurs. **Un en-tête sans `skin:` ni `profile:` est refusé** (code 2) : l'habillage et la mise
en page sont le choix de l'utilisateur ; `--defaults` le rend quand même avec `eco` et le dit.

Pour voir l'effet sur un vrai cours avant de l'imprimer, construire l'explorateur de mise en page : une
page HTML qui remet le cours en pages dans le navigateur (Paged.js, licence MIT) à chaque changement de
profil, d'habillage ou de réglage, montre toutes les pages et le nombre de pages par rapport à `eco`,
avec le conseil de chaque réglage. Ce nombre est une estimation : le PDF fait foi.
```bash
python3 scripts/build_layout_explorer.py Components/course.md Explorateur_mise_en_page.html --learner "age=13"
```
Exemple : [`examples/layout/Layout_explorer.html`](examples/layout/Layout_explorer.html).

<img src="../../docs/assets/layout-explorer.png" alt="L'explorateur de mise en page : profils et réglages à gauche, le cours paginé et son nombre de pages à droite">

## L'Atelier (facultatif)

Une page claude.ai sur les mêmes étapes : lire la méthode et ses précautions, répondre au cadrage pas à
pas, choisir le style sur une page témoin rendue par le même moteur, suivre l'agent étape par étape
(étapes IA et étapes de calcul), puis télécharger le cours PDF, les cartes Anki et l'interro blanche.
La page envoie ses commandes à l'agent ; la conversation reste complète sans elle. Protocole :
[`references/workshop.md`](references/workshop.md) ; décision : [ADR 0003](../../docs/adr/0003-atelier-claude-ai-page.fr.md).

## Installation

Le plus simple est le zip de la dernière release, prêt à dézipper dans le dossier des skills de votre
agent : voir **[Installer](../../docs/install.fr.md)** (tous les agents, macOS, Windows, Linux, problèmes fréquents).

<details open>
<summary><b>Installer et vérifier</b></summary>

```bash
cp -R flow-tailored-course ~/.claude/skills/
cd ~/.claude/skills/flow-tailored-course
pip install -r requirements.txt
playwright install chromium
```

La dernière ligne est facultative : Chromium ne sert qu'au moteur de repli (`--engine chromium`) et à quelques autotests.

Sous Windows (PowerShell) :

```powershell
Copy-Item -Recurse flow-tailored-course "$HOME\.claude\skills\"
cd "$HOME\.claude\skills\flow-tailored-course"
py -m pip install -r requirements.txt
py -m playwright install chromium
```
Le dossier `~/.claude/skills/` est celui de Claude Code. Pour OpenCode, Codex, Gemini CLI, Cursor, Copilot ou
tout autre agent, voir [Utiliser avec votre agent](../../docs/agents.fr.md), ou lancer
`sh scripts/install.sh --agent <nom>` depuis la racine du dépôt.

Le PDF est mis en page par Typst ; le moteur de repli (`--engine chromium`) utilise Chrome par Playwright s'il est présent, Chromium sinon. Le rendu se fait sur votre
machine : le cours et l'en-tête de l'apprenant sont lus dans des fichiers locaux et ne sont jamais envoyés.
KaTeX et le lecteur Markdown se chargent depuis le CDN jsDelivr, chacun avec une empreinte d'intégrité
(`integrity="sha384-..."`) : le navigateur refuse un script dont le contenu diffère. Pour se passer du CDN,
téléchargez les deux bibliothèques une fois (étapes dans `scripts/cdn_assets.py`) et passez
`--offline-assets <dossier>` aux scripts, ou posez la variable `FLOW_TAILORED_COURSE_ASSETS` : elles sont
alors vérifiées contre les mêmes empreintes et intégrées à la sortie. Le zip de la release les livre déjà
dans `assets/offline/`, pris par défaut : voir [Installer](../../docs/install.fr.md).

**Moteur Typst (par défaut depuis 0.7.0).** `render_pdf.py` met le PDF en page avec Typst
(`scripts/render_typst.py`, mêmes options) : tous les habillages, sans navigateur, sans réseau (les
paquets Markdown et LaTeX et les polices sont livrés dans `assets/`), le même PDF sur chaque système,
et un fichier PDF/UA-1 pour les lecteurs d'écran. Le paquet Python `typst` s'installe avec
`requirements.txt`. Chromium reste le repli : `--engine chromium` (il demande `playwright install
chromium`). `render_typst.py --parity` compare les deux moteurs habillage par habillage (pages à 10 %
près, la longueur de ligne de la mise en page : pleine largeur avec `eco`, 45 à 70 caractères par ligne de
12 à 14 pt).

**Liens automatiques (depuis 0.8.0).** Avant que l'un ou l'autre moteur ne lise le cours,
`scripts/autolinks.py` relie chaque exercice ou question du quiz à sa réponse dans le correctif et
retour (`→ correctif`, `← énoncé`), fait d'une mention comme « exercice 3 » ou « Q2 » un lien vers lui,
et relie les termes clés listés dans un marqueur `<!-- liens: terme = cible -->` à l'endroit où ils sont
expliqués. `autolinks: no` dans l'en-tête du cours les coupe. Détail : `references/course-structure.md` §8.

Vérifier l'installation :
```bash
python3 scripts/render_pdf.py --autotest
python3 scripts/render_typst.py --autotest
python3 scripts/render_typst.py --parity     # Typst contre Chromium, demande Playwright
python3 scripts/layout.py --autotest
python3 scripts/build_deck.py --autotest
```

</details>

> [!TIP]
> Le rendu se fait sur votre machine : rien de l'apprenant n'est envoyé.

## Lancement manuel (sans agent)

La skill écrit le cours, les cartes et l'interro avec un agent ; les scripts ci-dessous transforment ces
fichiers en sorties et n'ont pas besoin d'agent. Depuis le dossier de la skill, avec les fichiers d'un cours
dans `Components/` (voir [`examples/fractions-fr/`](examples/fractions-fr/README.fr.md) pour un jeu complet) :

```bash
python3 scripts/render_pdf.py Components/course.md Cours.pdf
python3 scripts/render_pdf.py Components/mock-exam.md Interro.pdf
python3 scripts/render_pdf.py Components/mock-exam-answers.md Interro_Corrige.pdf
python3 scripts/build_deck.py Components/cards.json Deck.apkg
# le moteur de repli, Chromium (Playwright)
python3 scripts/render_pdf.py Components/course.md Cours.pdf --engine chromium
# options, si vous avez écrit le fichier correspondant
python3 scripts/build_training_html.py Components/practice.json Entrainement.html --sim Components/simulation.json --training Components/training.json
python3 scripts/export_notebooklm.py Components/course.md notebooklm/ --redact "<prénom>"
python3 scripts/export_video_storyboard.py Components/course.md video/
python3 scripts/build_layout_explorer.py Components/course.md Explorateur_mise_en_page.html --learner "age=13"
```

Sous Windows (PowerShell), remplacez `python3` par `py` et `/` par `\` dans les chemins (la barre oblique
fonctionne aussi) : `py scripts\render_pdf.py Components\course.md Cours.pdf`. L'habillage et la mise en page
viennent de l'en-tête du cours ou de `--skin`, `--profile`, `--support`, `--size`, `--density`, `--writing` ;
un en-tête sans `skin:` ni `profile:` demande `--defaults`. Chaque script a `--autotest`.

## Exemple de demande

> Ma fille a 13 ans. Elle additionne les numérateurs et les
> dénominateurs. Elle adore les chevaux et la pâtisserie, et veut devenir vétérinaire. Voici
> le chapitre de son professeur. Tu peux lui faire un cours ?

La skill pose alors quelques questions groupées (pour qui, quoi, pourquoi et pour quand, point
de départ, qui est l'apprenant, comment), affiche un récapitulatif d'une page, et ne produit
rien avant votre « oui ».

Exemple professionnel :

> Je prépare une certification cloud. Fais-moi un cours sur le stockage et le réseau, avec
> une interro blanche au format de l'examen.

## Exemple complet

`examples/fractions-fr/` est une livraison complète et fictive (un cours en français sur l'addition des fractions
pour « Léa, 13 ans ») : trois notions, des figures dessinées avec `scripts/svg_kit.py`, des prérequis sourcés
sur un programme inventé, toutes les sorties, `Components/` et son zip. Son README donne les commandes pour le
refaire. `examples/ddd-en/` est un exemple professionnel en anglais (domain-driven design), et
`examples/layout/` montre les quatre habillages et l'explorateur de mise en page.

| Exemple | Langue | Apprenant |
|---|---|---|
| [`examples/fractions-fr/`](examples/fractions-fr/README.fr.md) | français | une élève fictive, 13 ans |
| [`examples/ddd-en/`](examples/ddd-en/README.fr.md) | anglais | un adulte fictif en formation |
| [`examples/layout/`](examples/layout/README.fr.md) | anglais | aucun : habillages et mise en page |

<details>
<summary><b>Une simulation guidée : le pendule, avec des essais figés</b></summary>

<br>

Construite depuis [`examples/simulation-physics-en.json`](examples/simulation-physics-en.json) avec `scripts/build_simulation_html.py`. Figer un essai, changer un seul réglage, comparer : les essais figés restent tracés et le tableau donne l'écart.

<img src="../../docs/assets/simulation-pendulum.png" alt="Simulation du pendule avec deux essais figés et un tableau qui les compare" width="560">

</details>

## Confidentialité

> [!IMPORTANT]
> Le zip de `Components` contient le profil de l'apprenant : à partager avec prudence.

Les informations sur l'apprenant (prénom, âge, centres d'intérêt, difficultés) restent sur
votre machine, dans `Components/`. Les exports vers des services tiers (NotebookLM, outils
vidéo) ne portent que le contenu du cours. Le zip de `Components` contient le profil : à
partager avec prudence.

## Droit d'auteur

Un guide ou un manuel protégé se reformule et se cite par section et édition, jamais recopié.
Un texte juridique public peut se citer avec son article.

## Licence

MIT. Voir [LICENSE](LICENSE).
