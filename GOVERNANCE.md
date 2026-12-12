<p align="center"><b>English</b> · <a href="GOVERNANCE.fr.md">Français</a></p>

# Governance

- **One maintainer decides.** A single maintainer decides what is merged and what is not.
- **Weekly triage.** New issues and pull requests are triaged once a week.
- **Triage states** (labels):

  | Label | Meaning |
  |---|---|
  | `needs-triage` | new, not looked at |
  | `needs-info` | waiting for the reporter |
  | `ready-for-agent` | well specified, an AI agent can take it |
  | `ready-for-human` | needs human judgment |
  | `wontfix` | declined |

- **Refusals are recorded.** A reasoned refusal is written in [`.out-of-scope/`](.out-of-scope/README.md) so the same
  request is not argued twice.
- **Decisions** that shape the project are recorded as ADRs in [`docs/adr/`](docs/adr/).
- Terms used in the project are defined in [GLOSSARY.md](GLOSSARY.md).

```mermaid
flowchart LR
    N["needs-triage"] --> I["needs-info"]
    I --> N
    N --> A["ready-for-agent"]
    N --> H["ready-for-human"]
    N --> W["wontfix<br/>recorded in .out-of-scope/"]
```
