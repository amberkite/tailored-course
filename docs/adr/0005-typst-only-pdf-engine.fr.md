<p align="center"><a href="0005-typst-only-pdf-engine.md">English</a> · <b>Français</b></p>

# 0005. Typst est le seul moteur PDF : le moteur Chromium est retiré

- Statut : accepté
- Date : 2026-12-15

## Contexte et problème

Depuis 0.7.0, le PDF du cours avait deux moteurs : Typst (par défaut) et Chromium par Playwright
(le repli). L'ADR 0004 gardait Chromium « pour l'instant », pour le LaTeX que mitex, le lecteur
LaTeX de Typst, ne lit pas, et fixait la condition de son retrait : une version du cours qui tourne
sans jamais en avoir besoin.

Cette condition est remplie. En 0.15.0, `\overparen` et `alignat`, les deux formes trouvées par la
mesure, sont réécrites pour mitex ; toutes les formules des deux cours de test réels et des exemples
livrés se rendent avec Typst. Deux moteurs coûtent une seconde mise en page à tenir à l'identique
(pieds de page, cases, liens, mesure), un navigateur à installer et un test de parité. Un navigateur
ne tourne pas non plus dans le runtime Pyodide de l'Atelier (ADR 0003) : un seul moteur, c'est un
seul contrat partout.

## Options envisagées

1. Garder Chromium comme repli.
2. Retirer le moteur PDF Chromium ; garder le HTML du cours pour l'explorateur de mise en page.
3. Retirer Chromium et l'explorateur de mise en page avec lui.

## Décision

Option 2. `render_pdf.py` reste la ligne de commande et le lecteur du cours, et passe toujours la
main à `render_typst.py`. `--engine typst` est toujours accepté ; `--engine chromium` est une erreur
d'usage (code 2) qui dit que le moteur est retiré et comment réécrire une formule que mitex ne lit
pas. Le test de parité disparaît. L'explorateur de mise en page pagine toujours le HTML du cours avec
Paged.js dans le navigateur (une estimation, comme avant) ; son autotest mesure maintenant l'écart
au seul PDF Typst (cinq combinaisons : le même nombre de pages, mesuré le 2026-12-15).

## Conséquences

- Bien : une seule mise en page PDF à maintenir ; le PDF se passe de navigateur ; render_pdf.py
  perd environ 370 lignes.
- Moins bien : une commande LaTeX inconnue de mitex arrête maintenant le rendu (code 1, la commande
  nommée), sans autre issue que réécrire la formule. À surveiller : un nouveau cours réel qui en
  rencontre une ; la réponse est une réécriture dans la brique partagée typst-pdf, pas un second moteur.
- Playwright reste une dépendance de test : les pages HTML et l'explorateur de mise en page sont
  testés dans un navigateur.
