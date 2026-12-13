# taste-kit (vendored)

The design kit of **Taste Skill v2.5.1** (github.com/Leonxlnx/taste-skill, MIT licence, (c) 2026
Leonxlnx; `LICENSE-taste-skill.txt`), built for a delivered page: one classic script, one style sheet,
the fonts in base64 (Funnel Display, Funnel Sans, DM Mono, SIL Open Font License, `fonts/`). No module,
no request, no unseeded randomness.

- `dist/`: built files, never edited by hand (`scripts/taste_kit.py` checks them against
  `dist/MANIFEST.json`). `catalogues.json` holds the palettes, heroes, moments and font pairs of the deal.
- `tirage.py`: the seeded deal (a port of Taste's `moments.mjs` generator; palette tokens as Taste's
  `start.mjs` computes them).

Origin: the engine `taste-kit` 1.0.0 of the author's own tooling, built from the Taste Skill files
(`construire.mjs`: each change is applied to the exact source text). To update: rebuild the engine,
then copy its `dist/`, `tirage.py`, `LICENSE-taste-skill.txt` and `fonts/OFL-*.txt` here, and run
`python3 scripts/taste_kit.py --autotest` and `python3 scripts/build_training_html.py --autotest`.
