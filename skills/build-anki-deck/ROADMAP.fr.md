<p align="center"><a href="ROADMAP.md">English</a> · <b>Français</b></p>

# Feuille de route

Des idées ouvertes, aucune engagée. Les contributions sont bienvenues.

## Entrées
- Découpage en chapitres guidé par la table des matières pour l'EPUB et le PDF (utiliser le document de navigation ou le plan pour proposer automatiquement le niveau « chapitre » de la hiérarchie du deck).

## Sorties
- PDF du plan de révision localisé : les libellés de `scripts/pdf_plan.py` et les avertissements de `scripts/review_plan.py` sont en français aujourd'hui. Une petite table de chaînes indexée par une option `--lang` réglerait cela.
- Fiche récapitulative facultative par chapitre dans le PDF.

## Cartes
- Cloze de la longueur d'un paragraphe pour les longues citations ou définitions (sur demande explicite seulement ; garder en tête le plafond de 5 trous).
- Détection automatique des zones pour l'Image Occlusion (les niveaux 1 et 2 existent ; la détection entièrement automatique donne encore trop de faux positifs).
- Fusion dans un deck existant au lieu de le régénérer en entier.

## Qualité
- Boucle de retour : utiliser les statistiques de révision exportées d'Anki pour signaler les cartes faibles.
