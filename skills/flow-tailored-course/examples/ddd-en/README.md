<p align="center"><b>English</b> · <a href="README.fr.md">Français</a></p>

# Tailored course example: strategic domain-driven design (English, adult)

A complete, fictional output of `flow-tailored-course`: "Sam", 41, project manager in an invented logistics company, learns core/supporting/generic subdomains, the ubiquitous language, bounded contexts and the context map before a workshop with developers. No real person, company or place.

- Source: Eric Evans, *Domain-Driven Design Reference: Definitions and Pattern Summaries* (Domain Language, Inc., 2015), CC BY 4.0 (creativecommons.org/licenses/by/4.0), domainlanguage.com/ddd/reference. Quoted by section and page, mostly reformulated, fictional examples added; not endorsed by the author.
- Outputs (top level): `261212_DDD_Course.pdf`, `_Deck.apkg`, `_MockExam.pdf`, `_MockExam_Answers.pdf`, `_Practice.html`, `_Explore_subdomains.html` (widget `domain-partition`), `notebooklm/` (learner name redacted), `video/`, `261212_DDD_Components.zip`.
- `Components/`: `accueil.md` (intake and fictional recap), `plan.md`, `sources.md`, `learner.md`, `design.md`, `course.md`, `mock-exam*.md`, `cards.json`, `practice.json`, `sim-subdomains.json`, `figures.py` and `figures/`, `facts_A.md`, `facts_B.md`, `review.md`.
- The PDFs shipped here were rendered with version 0.9.0, at the `clean` skin's own 12 pt (the intake's F5 answer in `accueil.md`). Since 0.10.0 the default layout is the profile `eco` (10.5 pt, full width): the same commands give a 28-page course instead of 40 with Typst (measured on 2026-12-13; `references/print.md` §0).
- Regenerate from this folder, with `S=../../scripts`:
  `(cd Components && python3 figures.py)`; `python3 $S/render_pdf.py Components/course.md 261212_DDD_Course.pdf` (same for `mock-exam.md` and `mock-exam-answers.md`);
  `python3 $S/build_deck.py Components/cards.json 261212_DDD_Deck.apkg`; `python3 $S/build_practice_html.py Components/practice.json 261212_DDD_Practice.html`;
  `python3 $S/build_simulation_html.py Components/sim-subdomains.json 261212_DDD_Explore_subdomains.html`;
  `python3 $S/export_notebooklm.py Components/course.md notebooklm/ --redact "Sam"`; `python3 $S/export_video_storyboard.py Components/course.md video/`.
