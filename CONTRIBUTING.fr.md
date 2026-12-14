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
   Si vous touchez `scripts/install.sh`, lancez aussi `sh scripts/install.sh --autotest`.
5. **Les règles qu'un changement doit garder** :
   - le HTML produit reste déterministe et hors ligne : ni IA, ni clé, ni appel réseau ;
   - aucune donnée personnelle dans les exemples : des apprenants fictifs seulement ;
   - toute affirmation de sciences de l'apprentissage cite sa source dans `references/` ;
   - la documentation en anglais et en français : mettre à jour les deux versions de chaque
     fichier touché (`X.md` en anglais, `X.fr.md` en français) ;
   - les skills restent neutres vis-à-vis de l'agent : `SKILL.md` n'utilise que les champs d'en-tête
     d'Agent Skills (`name`, `description` de 1024 caractères au plus, `license`, `compatibility`,
     `metadata`, `allowed-tools` ; tout le reste sous `metadata`, en chaînes), et une étape qui demande
     une capacité absente de certains agents (outil de questions, sous-agents, recherche web, lecture
     d'images) dit quoi faire sans elle.
6. **Tester sur un autre agent quand c'est possible.** En plus de Claude Code, essayez le changement
   sur au moins un autre agent (OpenCode, Codex, Gemini CLI, Cursor, Copilot...) et nommez-le, avec sa
   version, dans la pull request. Un changement de [docs/agents.fr.md](docs/agents.fr.md) cite sa
   source dans [docs/compatibility-sources.md](docs/compatibility-sources.md).

> [!TIP]
> Un autotest prend quelques secondes. Lancez-le avant de pousser : une CI rouge coûte un aller-retour.

## Changer les couleurs d'un skin

Les couleurs d'un skin, la police de ses sorties HTML et deux nombres vivent dans
`skills/flow-tailored-course/skins/tokens/<nom>.json` ([W3C Design Tokens](https://www.designtokens.org/tr/2025.10/format/)).
Les variables CSS et le dictionnaire Typst placés à côté sont générés par
[Style Dictionary](https://styledictionary.com/) et versionnés : utiliser la skill ne demande que Python. La génération demande Node.js 22 ou plus et le réseau (npm).

```bash
cd tools/tokens
npm ci --ignore-scripts
npm run build      # écrit skins/tokens/<nom>.css et <nom>.typ
npm run check      # ce que lance la CI : échoue si un fichier généré n'est plus à jour
```

Versionnez ensemble le fichier de jetons et les deux fichiers générés. Ne modifiez jamais un fichier généré.

## Fabriquer les zips de release en local

Les zips joints à chaque release sont fabriqués par `scripts/package.py` (bibliothèque standard
seulement, macOS, Linux et Windows). Pour les fabriquer et les vérifier comme la CI :

```bash
python3 scripts/package.py --autotest      # autotest, sans réseau
python3 scripts/package.py --check         # fabrique dans dist/, puis dézippe et teste chaque zip
```

Windows : `py scripts\package.py --check`. La première fabrication télécharge une fois KaTeX, marked
et Paged.js dans `dist/.cache/` et les vérifie contre les empreintes épinglées ; sans réseau, utilisez
`--no-offline`. `--skill <nom>` fabrique une seule skill, `--out <dossier>` écrit ailleurs. Deux
fabrications du même arbre donnent les mêmes octets : comparez `dist/SHA256SUMS`. `dist/` est ignoré
par git. Quand une release est publiée, le workflow `release-assets` fabrique, vérifie, passe gitleaks
et joint les zips et `SHA256SUMS` à la release. Ce qu'en font les utilisateurs :
[docs/install.fr.md](docs/install.fr.md).

<details>
<summary><b>Conventions de la documentation</b></summary>

<br>

- Chaque fichier lu par un humain existe deux fois : `X.md` en anglais et `X.fr.md` en français, au
  même contenu. Chacun commence par un sélecteur de langue (`English · Français`).
- `SKILL.md` et les dossiers `references/` restent en anglais seulement : c'est l'agent qui les lit.
- Les images vivent dans `docs/assets/`, sont rendues depuis les exemples du dépôt, et pèsent moins
  de 200 Ko chacune.
- Une phrase qui dit que la recherche soutient quelque chose (« la recherche montre », « les études
  montrent ») nomme sa source juste à côté : un auteur et une année, ou un DOI. Sinon, l'écrire comme
  un choix de conception. `python3 scripts/check_claims.py` le vérifie en CI.

</details>
