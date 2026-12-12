# Contributing / Contribuer

*English first, then French.*

## English

Thank you for helping.

1. **Report a problem**: open an issue with the skill name, what you asked the agent, what
   you got, and what you expected. Attach no personal data about a learner.
2. **Propose a change**: fork, branch, change, then open a pull request. Keep one change
   per pull request.
3. **Before you submit**, run every script's self-test from the skill folder:
   `python3 scripts/<script>.py --autotest`. All must exit with code 0.
4. **Rules a change must keep**:
   - generated HTML stays deterministic and offline: no AI, no keys, no network calls;
   - no personal data in examples: fictional learners only;
   - every learning-science claim cites its source in `references/`;
   - documentation in English and French: update both READMEs.

## Français

Merci de votre aide.

1. **Signaler un problème** : ouvrir un ticket avec le nom de la skill, la demande faite à
   l'agent, le résultat obtenu et le résultat attendu. Aucune donnée personnelle sur un apprenant.
2. **Proposer un changement** : forker, créer une branche, modifier, puis ouvrir une pull
   request. Un seul changement par pull request.
3. **Avant d'envoyer**, lancer l'autotest de chaque script depuis le dossier de la skill :
   `python3 scripts/<script>.py --autotest`. Tous doivent sortir en code 0.
4. **Les règles qu'un changement doit garder** :
   - le HTML produit reste déterministe et hors ligne : ni IA, ni clé, ni appel réseau ;
   - aucune donnée personnelle dans les exemples : des apprenants fictifs seulement ;
   - toute affirmation de sciences de l'apprentissage cite sa source dans `references/` ;
   - la documentation en anglais et en français : mettre à jour les deux README.
