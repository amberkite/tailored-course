<p align="center"><a href="architecture.md">English</a> · <b>Français</b></p>

# Architecture : contextes, dettes et cliquet

`flow-tailored-course` a grandi comme un ensemble de commandes. Cette page range ses modules le long
de la chaîne de valeur d'un cours, compte les dettes d'architecture de chaque contexte et pose le plan
qui les rembourse. Pas de grande refonte : le code neuf suit les règles, l'existant migre contexte par
contexte, et un cliquet empêche tout compte de remonter.

```sh
python scripts/audit_architecture.py           # le tableau ci-dessous, mesuré maintenant
python scripts/audit_architecture.py --check   # CI : échoue si un compte dépasse la ligne de base
python scripts/audit_architecture.py --lower   # après une correction : la nouvelle ligne de base
```

La ligne de base est [`architecture-baseline.json`](architecture-baseline.json). On l'abaisse dans le
commit de la correction. On ne la relève jamais d'office : il faut une raison dans la pull request.

## La chaîne de valeur

| # | Contexte | Ce qu'il porte | Modules |
|---|---|---|---|
| 1 | source | lire sans erreur le support de l'apprenant | `read_source` |
| 2 | course | le cours et ses règles : le Dossier, aucune question d'interro dans le cours, chaque nombre calculé, des points qui s'additionnent, des squelettes alignés | `dossier`, `quiz_leak`, `mock_check`, `numbers_in`, `check_skeletons` |
| 3 | presentation | l'aspect d'un cours : skins, les quatre réglages de mise en page, styles | `layout`, `skins`, `styles` |
| 4 | rendering | le PDF du cours et sa navigation | `render_pdf`, `render_typst`, `autolinks`, `pdf_fields`, `svg_kit`, `taste_kit`, `page_guard` |
| 5 | practice | les pages HTML et le paquet de cartes pour s'entraîner | `build_practice_html`, `build_simulation_html`, `build_training_html`, `build_deck` |
| 6 | exports | les autres usages du même cours | `export_notebooklm`, `export_video_storyboard` |
| - | shared | l'infrastructure ; n'importe aucun contexte | `cdn_assets`, les briques épinglées sous `assets/` (ADR 0004) |
| - | surfaces | hors chaîne, peuvent tout lire | l'Atelier (`workshop/`), `build_layout_explorer` |

Un contexte peut importer lui-même, un contexte plus amont et `shared` ; jamais un contexte plus aval.

## Les comptes (mesurés le 2026-12-16)

Le tableau et les définitions sont ceux de la [version anglaise](architecture.md#the-counts-measured-2026-12-16) ;
total : 1 import vers l'aval, 1 cycle, 0 réseau, 95 accès disque, 0 horloge, 14 nombres sans source.

Hors outil, relevé à la main :

- **Mots.** `GLOSSARY.fr.md` tient une seule liste pour toute la skill. « Profil » y a deux sens : le
  profil de l'apprenant (cadrage) et le profil de mise en page (`eco`, `pupil`...) ; deux profils de
  mise en page portent le nom d'un apprenant (`pupil`, `struggling-child`). Les documents et champs
  du Dossier gardent des noms français (`cadrage`, `perimetre`, `partie`, `etat`) dans un dépôt anglais.
- **Scénarios.** 32 scripts portent un autotest, aucun écrit en Étant donné / Quand / Alors.
- **L'agent.** La méthode (cadrage, plan, rédaction) est exécutée par l'agent qui suit `SKILL.md` ;
  le code vérifie ce que l'agent a écrit. Les règles vérifiables vivent dans le contexte `course`,
  d'où son rang de premier à nettoyer.

## Le plan, du plus rentable au moins rentable

1. **course** : `check_skeletons` lit désormais ses gabarits dans sa coquille (fait dans le commit
   qui ajoute cette page) ; les trois autres contrôles étaient déjà purs. Reste `dossier`, à nettoyer
   une fois fusionné le travail en cours sur l'Atelier : le style ne se demande plus au cadrage mais à
   l'étape de rendu, et le plan de sortie passe dans `presentation` ([ADR 0006](adr/0006-style-chosen-after-content.fr.md) ; fin de l'import vers l'aval) ; l'heure d'un événement est passée en paramètre (horloge) ; lire et écrire
   les fichiers passe dans la coquille de la commande (disque). L'horloge est faite : l'heure d'une entrée du journal ou d'un échange est passée en paramètre. Les règles du cours deviennent des
   fonctions pures.
2. **rendering** : casser le cycle `autolinks` / `render_pdf` / `render_typst` en sortant le lecteur de
   cours commun dans son propre module.
3. **presentation** : sourcer les 6 nombres de mise en page (`references/print.md` ou calibration
   datée du mainteneur).
4. **practice** et **exports** : séparer cœur et coquille, page par page, à la prochaine modification.
5. **mots** : une section de glossaire par contexte, « profil » scindé en deux, les noms du Dossier en
   anglais avec un lecteur qui accepte encore les anciens.

Chaque étape abaisse la ligne de base dans le même commit.
