<p align="center"><a href="GOVERNANCE.md">English</a> · <b>Français</b></p>

# Gouvernance

- **Une seule personne décide.** Un seul mainteneur ou une seule mainteneuse décide de ce qui est fusionné.
- **Tri hebdomadaire.** Les tickets et pull requests sont triés une fois par semaine.
- **États de tri** (étiquettes) :

  | Étiquette | Sens |
  |---|---|
  | `needs-triage` | nouveau, pas encore regardé |
  | `needs-info` | en attente de l'auteur |
  | `ready-for-agent` | bien spécifié, un agent IA peut le prendre |
  | `ready-for-human` | demande un jugement humain |
  | `wontfix` | refusé |

- **Les refus sont consignés.** Un refus motivé s'écrit dans [`.out-of-scope/`](.out-of-scope/README.fr.md) pour ne pas
  rediscuter deux fois la même demande.
- **Les décisions** structurantes s'écrivent en ADR dans [`docs/adr/`](docs/adr/README.fr.md).
- Les termes du projet sont définis dans [GLOSSARY.fr.md](GLOSSARY.fr.md).

```mermaid
flowchart LR
    N["needs-triage"] --> I["needs-info"]
    I --> N
    N --> A["ready-for-agent"]
    N --> H["ready-for-human"]
    N --> W["wontfix<br/>consigné dans .out-of-scope/"]
```
