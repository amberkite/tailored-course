<p align="center"><a href="CONTRIBUTING.md">English</a> · <b>Français</b></p>

# Contribuer

Merci de votre aide. Règles du projet : [GOVERNANCE.fr.md](GOVERNANCE.fr.md) et [CODE_OF_CONDUCT.fr.md](CODE_OF_CONDUCT.fr.md).

```mermaid
flowchart LR
    A["Branche<br/>feat/... ou fix/..."] --> B["Pull request<br/>titre conventionnel"]
    B --> C["CI<br/>autotests et gitleaks"]
    C --> D["Relecture et fusion<br/>dans main"]
    D --> E["release-please<br/>version et changelog"]
```

1. **Signaler un problème** : ouvrir un ticket avec le formulaire (skill, version, demande
   faite à l'agent, résultat obtenu, résultat attendu). Aucune donnée personnelle sur un apprenant.
   Les questions vont dans les Discussions. Les problèmes de sécurité vont au signalement privé, voir [SECURITY.fr.md](SECURITY.fr.md).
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
   - la documentation en anglais et en français : mettre à jour les deux versions de chaque
     fichier touché (`X.md` en anglais, `X.fr.md` en français).

> [!TIP]
> Un autotest prend quelques secondes. Lancez-le avant de pousser : une CI rouge coûte un aller-retour.

<details>
<summary><b>Conventions de la documentation</b></summary>

<br>

- Chaque fichier lu par un humain existe deux fois : `X.md` en anglais et `X.fr.md` en français, au
  même contenu. Chacun commence par un sélecteur de langue (`English · Français`).
- `SKILL.md` et les dossiers `references/` restent en anglais seulement : c'est l'agent qui les lit.
- Les images vivent dans `docs/assets/`, sont rendues depuis les exemples du dépôt, et pèsent moins
  de 200 Ko chacune.

</details>
