<p align="center"><a href="README.md">English</a> · <b>Français</b></p>

# Vitrine des habillages et de la mise en page

Le même cours court, « Reading a slope » (lire une pente), montré dans chaque habillage et dans chaque mise en page. Il
contient une couverture et son sommaire, une notion avec une figure explicative, chaque type d'encadré (astuce,
question, pour aller plus loin, attention, piège, à retenir, exemple, citation, explique avec tes mots, pour la personne
qui aide), une formule KaTeX, un tableau, les quatre notes d'Anki, une question au format de l'interro blanche (titre
avec les points, encadré du cas, une consigne, des sous-questions chacune avec sa zone de réponse) et une partie d'une
cheat sheet guidée. Le contenu est neutre : aucun apprenant, aucun nom.

<img src="../../../../docs/assets/skins-showcase.png" alt="Les mêmes pages de cours dans les quatre habillages">

| Fichier | Ce que c'est |
|---|---|
| `Layout_explorer.html` | l'explorateur de mise en page : les cinq profils, l'habillage et les quatre réglages ; le cours paginé en direct dans le navigateur (Paged.js), toutes les pages et le nombre de pages |
| `Skins_showcase.pdf` | une feuille paysage par habillage : la première page de la notion et la première page de la question, côte à côte |
| `Skins_showcase_basic.pdf`, `_clean.pdf`, `_lisible.pdf`, `_encre.pdf` | le cours entier dans chaque habillage |
| `showcase.md` | la source |
| `figures.py`, `figures/slope.svg` | la figure, dessinée avec `scripts/svg_kit.py` |
| `build_showcase.py` | refait tout ce qui précède |

## Quel habillage pour qui

| Habillage | Pour qui | Ce qui change |
|---|---|---|
| `basic` (par défaut) | sans besoin particulier | Helvetica 12 pt, titres bleus soulignés d'un filet, une barre orange sur les titres de question, encadrés teintés avec une barre de couleur à gauche, tableaux bordés (l'aspect du premier prototype) |
| `clean` | l'écran, ou une impression couleur | sans-serif du système 12 pt, un seul bleu d'action, panneaux gris clair, espacement aéré |
| `lisible` | enfants, lecteurs en difficulté, lecteurs dyslexiques | Atkinson Hyperlegible 13 pt, interligne 1,5, espacement des lettres et des mots élargi, fond crème, le gras comme seule mise en relief, titres plus grands (d'après le guide de style de la British Dyslexia Association ; sources dans `references/presentation.md` §6) |
| `encre` | impression noir et blanc sur une laser monochrome ; adultes en formation professionnelle | Helvetica 12 pt, interligne 1,3, noir et gris seulement, encadrés tracés d'un style de trait par type et d'un pictogramme, figures imprimées en gris |

De 12 à 14 pt chaque habillage garde une colonne de texte de 45 à 70 caractères par ligne (`references/print.md` §4) ;
à 10 et 10,5 pt (le profil par défaut `eco`, §0) le texte prend toute la largeur. L'autotest du rendu la mesure dans
chaque habillage, support, taille et densité. Les PDF de ce dossier ont été rendus avant 0.10.0, aux 12 pt propres aux
habillages (13 pt pour `lisible`) ; les rendre à nouveau (`python3 build_showcase.py`) montre `eco`.

## L'explorateur de mise en page

<img src="../../../../docs/assets/layout-explorer.png" alt="L'explorateur de mise en page : profils et réglages à gauche, le cours paginé et son nombre de pages à droite">

Construit pour un apprenant fictif : 13 ans, sans besoin particulier, un cours imprimé. La recommandation est alors le
profil `pupil` (basic, A4, 13 pt, standard, zones normales), marqué d'une étoile. La page contient le cours tel que
`render_pdf.py` le construit, les quatre habillages et la mise en page des 432 combinaisons admises (une taille sous
12 pt est grisée avec `lisible`), et rien de déjà rendu : à
chaque changement de profil, d'habillage ou de réglage, le navigateur refait la feuille de style et remet le cours en
pages avec Paged.js (300 ms après le dernier changement ; environ 0,15 s sur ce cours, environ 2 s sur un cours de 80
pages). Chaque page s'affiche en vignette ; cliquer sur l'une d'elles, ou utiliser les flèches, pour l'agrandir. L'ouvrir
dans un navigateur qui a accès au réseau (les bibliothèques épinglées viennent du CDN avec des empreintes d'intégrité),
ou la construire avec `--offline-assets <dossier>` pour une page qui ne touche jamais au réseau. Sur un vrai cours :

```bash
python3 ../../scripts/build_layout_explorer.py ../../chemin/vers/Components/course.md Explorateur_mise_en_page.html --learner "age=13"
```

**Une estimation, le PDF fait foi.** Paged.js met en pages dans la fenêtre du navigateur, `render_pdf.py` imprime avec
Chrome. Écart mesuré le 2026-12-12 (Paged.js contre `render_pdf.py`) :

| Cours | Combinaison | Paged.js | PDF |
|---|---|---|---|
| ce cours | basic, A4, 10,5 pt, compact, normal (`eco`, mesuré le 2026-12-13, Typst 4 aussi) | 4 | 4 |
| ce cours | basic, A4, 12 pt, standard, normal | 5 | 5 |
| ce cours | lisible, A4, 14 pt, airy, large | 7 | 7 |
| ce cours | encre, A4, 12 pt, compact, normal | 5 | 5 |
| ce cours | clean, tablet, 12 pt, standard, small | 7 | 7 |
| un vrai cours de 80 pages | clean, A4, 12 pt, standard, normal | 82 | 83 |
| le même | basic, A4, 12 pt, standard, normal | 77 | 76 |
| le même | encre, A4, 12 pt, compact, normal | 70 | 70 |
| le même | lisible, A4, 14 pt, airy, large | 123 | 118 |
| le même | clean, tablet, 12 pt, standard, small | 100 | 98 |

Les cinq lignes de ce cours sont vérifiées par l'autotest de l'explorateur (écart admis : 1 page, ou 10 % sur un cours
de 20 pages ou plus). Le PDF livré du vrai cours a 80 pages : il a été rendu sans aucune clé de mise en page, il garde
donc l'espacement propre à l'habillage ; écrire les cinq réglages dans son en-tête donne 83.

## Tout refaire

```bash
python3 build_showcase.py
```

Ou un habillage à la main, depuis ce dossier : `python3 ../../scripts/render_pdf.py showcase.md out.pdf --skin encre`,
et une mise en page : `... --profile struggling-child`. Dans un vrai cours, écrire plutôt `skin: encre` ou
`profile: pupil` dans l'en-tête de `course.md`.
