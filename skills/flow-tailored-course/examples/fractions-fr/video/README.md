# Storyboards vidéo

Un storyboard par notion : `storyboard-NN.json` (pour un outil), `storyboard-NN.md`
(à lire) et `notion-NN.html` (un diaporama jouable, sans installation).

## Faire la vidéo

**Option 1 - enregistrer le diaporama.** Ouvrez `notion-NN.html` dans un navigateur, activez
« Lire à voix haute », puis enregistrez l'écran avec l'enregistreur de votre ordinateur ou
de votre téléphone (QuickTime sur macOS, Xbox Game Bar sur Windows) pendant que vous lancez la lecture.
Chaque notion dure de 60 à 90 secondes. Les sous-titres peuvent être masqués.
Le navigateur n'a besoin d'une connexion que pour dessiner les formules (KaTeX depuis un CDN, chargé avec une
empreinte d'intégrité : un script modifié est refusé) ; sans elle, les formules s'affichent en LaTeX brut.
Reconstruisez avec `--offline-assets <dossier>` pour intégrer des copies locales de KaTeX.

**Option 2 - importer le JSON dans un outil vidéo.** `storyboard-NN.json` liste, pour chaque
scène, sa durée en secondes, la narration (coupée dans le cours, jamais réécrite),
le visuel (fichiers de figures du dossier `figures/` du cours, formules LaTeX, une courte
étiquette à l'écran) et une indication d'animation. Donnez-le à un éditeur vidéo, à un
générateur HTML vers vidéo (HyperFrames, Remotion) ou à une présentation enregistrée :
une diapositive par scène, narration enregistrée par vous ou par un outil de voix.

## À savoir

- **Les voix de synthèse peuvent mal prononcer les formules.** La narration écrit les formules
  sous forme linéaire (par exemple `1/2 + 1/3`) ; écoutez une fois et corrigez le texte
  dans le JSON si une lecture est fausse.
- **Pauses.** Quand une notion est courte, les scènes sont complétées par des pauses pour atteindre
  60 secondes ; servez-vous-en pour construire la figure ou poser une question au spectateur.
- **Le texte à l'écran n'est qu'une courte étiquette.** La narration et l'image portent
  le contenu ensemble (principe multimédia) : n'ajoutez pas la narration en texte.

## Confidentialité

Seule la section des notions du cours est lue. Aucun profil d'apprenant ne passe dans ces fichiers :
les lignes d'en-tête `for:` et `footer:` et les encadrés accompagnant / parent
ne sont jamais exportés. Avant de partager une vidéo, vérifiez quand même les figures et
les exemples, qui peuvent porter un prénom ou un détail personnel.
