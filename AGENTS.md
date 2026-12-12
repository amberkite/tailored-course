# AGENTS.md

Instructions for coding agents working in this repository. *Français plus bas.*

## Use the skills

- Two skills, in the open Agent Skills format: `skills/flow-tailored-course/SKILL.md` (a tailored
  course, an Anki deck and a mock exam for one learner) and `skills/build-anki-deck/SKILL.md` (an Anki
  deck and a review plan). When a request matches a skill's `description`, read that `SKILL.md` and
  follow it; resolve its relative paths against the skill's folder.
- They need a shell and Python 3.10+: `python3 -m pip install -r skills/<skill>/requirements.txt`, ;
  Chromium for Playwright (`python3 -m playwright install chromium`) is optional, for the fallback
  PDF engine of `flow-tailored-course` (`--engine chromium`) and some self-tests.
- To install them in your agent's skills folder: `sh scripts/install.sh --agent <name> --dry-run`,
  then without `--dry-run`. Paths per agent: `docs/agents.md`.

## Change the repository

- Read `CONTRIBUTING.md`. Conventional commits (`feat:`, `fix:`, `docs:`, `refactor:`...).
- Before you finish, run every self-test from the skill folder:
  `python3 scripts/<script>.py --autotest` (all exit 0), `sh scripts/install.sh --autotest` and
  `python3 scripts/package.py --autotest` (the release zips; `--check` builds and tests them).
- `SKILL.md` frontmatter: only `name`, `description`, `license`, `compatibility`, `metadata`,
  `allowed-tools`; `description` at most 1024 characters. Other fields go under `metadata`, as strings.
- Human-facing docs exist twice: `X.md` (English) and `X.fr.md` (French), updated together.
  `SKILL.md` and `references/` stay in English.
- No personal data in examples; generated HTML stays offline and deterministic.

---

## Français, en bref

- Deux skills au format ouvert Agent Skills : `skills/flow-tailored-course/SKILL.md` et
  `skills/build-anki-deck/SKILL.md`. Quand une demande correspond à la `description` d'une skill, lire
  son `SKILL.md` et le suivre.
- Il faut un shell et Python 3.10 ou plus (`requirements.txt` de chaque skill ; Chromium pour
  Playwright est facultatif, pour le moteur PDF de repli de `flow-tailored-course` et quelques autotests). Installation par agent : `docs/agents.fr.md`.
- Pour modifier le dépôt : `CONTRIBUTING.fr.md`, commits conventionnels, tous les `--autotest` à 0,
  documentation dans les deux langues, aucune donnée personnelle dans les exemples.
