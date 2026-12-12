# Contributing / Contribuer

*English first, then French.*

## English

Thank you for helping. Project rules: [GOVERNANCE.md](GOVERNANCE.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

1. **Report a problem**: open an issue with the form (skill, version, what you asked the
   agent, what you got, what you expected). Attach no personal data about a learner.
   Questions go to Discussions. Security problems go to the private report, see [SECURITY.md](SECURITY.md).
2. **Propose a change**: fork the repository, create a branch (`feat/short-name`,
   `fix/short-name`), change, then open a pull request. One change per pull request.
3. **Conventional commits**: `type(scope): summary`, with type `feat`, `fix`, `docs`,
   `refactor`, `test`, `chore` or `ci`; add `!` after the type for a breaking change
   (`feat!: ...`). release-please reads them to compute versions and the changelog.
4. **Before you submit**, run every script's self-test from the skill folder:
   `python3 scripts/<script>.py --autotest`. All must exit with code 0. CI runs them too.
5. **Rules a change must keep**:
   - generated HTML stays deterministic and offline: no AI, no keys, no network calls;
   - no personal data in examples: fictional learners only;
   - every learning-science claim cites its source in `references/`;
   - documentation in English and French: update both READMEs (and ROADMAP, GOVERNANCE if concerned).

## Français

Merci de votre aide. Règles du projet : [GOVERNANCE.md](GOVERNANCE.md) et [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

1. **Signaler un problème** : ouvrir un ticket avec le formulaire (skill, version, demande
   faite à l'agent, résultat obtenu, résultat attendu). Aucune donnée personnelle sur un apprenant.
   Les questions vont dans les Discussions. Les problèmes de sécurité vont au signalement privé, voir [SECURITY.md](SECURITY.md).
2. **Proposer un changement** : forker le dépôt, créer une branche (`feat/nom-court`,
   `fix/nom-court`), modifier, puis ouvrir une pull request. Un seul changement par pull request.
3. **Commits conventionnels** : `type(portée): résumé`, avec le type `feat`, `fix`, `docs`,
   `refactor`, `test`, `chore` ou `ci` ; ajouter `!` après le type pour une rupture
   (`feat!: ...`). release-please les lit pour calculer les versions et le changelog.
4. **Avant d'envoyer**, lancer l'autotest de chaque script depuis le dossier de la skill :
   `python3 scripts/<script>.py --autotest`. Tous doivent sortir en code 0. La CI les lance aussi.
5. **Les règles qu'un changement doit garder** :
   - le HTML produit reste déterministe et hors ligne : ni IA, ni clé, ni appel réseau ;
   - aucune donnée personnelle dans les exemples : des apprenants fictifs seulement ;
   - toute affirmation de sciences de l'apprentissage cite sa source dans `references/` ;
   - la documentation en anglais et en français : mettre à jour les deux README (et ROADMAP, GOVERNANCE si concernés).
