<p align="center"><b>English</b> · <a href="README.fr.md">Français</a></p>

# Tailored course example: adding fractions (French)

A complete, **fictional** delivery of the `flow-tailored-course` skill: a course for "Léa, 13" on adding fractions
with different denominators. No real learner data. The "programme" cited as source is made up for the demonstration
(`Components/sources.md`); a real course cites the issuing body, the edition and the date of consultation.

Laid out as step 10 of the skill asks (`<YYMMDD>_<Subject>`: `261212_Fractions`):

- Outputs at top level: `261212_Fractions_Course.pdf`, `261212_Fractions_Deck.apkg`, `261212_Fractions_MockExam.pdf`,
  `261212_Fractions_MockExam_Answers.pdf`, `261212_Fractions_Practice.html`, `261212_Fractions_Explore.html`,
  `notebooklm/` (learner name redacted), `video/` (storyboards and slideshows for the three notions).
- `Components/`: `course.md` (3 notions, prerequisite mini-test, annexes A and B), `mock-exam.md`, `mock-exam-answers.md`,
  `cards.json`, `practice.json`, `simulation.json`, `figures.py` and `figures/` (drawn with the skill's `svg_kit`),
  `checks_writer.py` (sympy recomputes every number, exit 0), `sources.md`, `learner.md`, `design.md`.
- `261212_Fractions_Components.zip`: the `Components/` folder. It holds the (fictional) learner sheet: with a real
  learner, share it with care.

## Rebuild everything

From this folder (`S` is the skill's `scripts/` folder):

```bash
S=../../scripts; D=261212_Fractions
python3 Components/figures.py
python3 Components/checks_writer.py
python3 $S/render_pdf.py Components/course.md ${D}_Course.pdf
python3 $S/render_pdf.py Components/mock-exam.md ${D}_MockExam.pdf
python3 $S/render_pdf.py Components/mock-exam-answers.md ${D}_MockExam_Answers.pdf
python3 $S/build_deck.py Components/cards.json ${D}_Deck.apkg
python3 $S/build_practice_html.py Components/practice.json ${D}_Practice.html
python3 $S/build_simulation_html.py Components/simulation.json ${D}_Explore.html
python3 $S/export_notebooklm.py Components/course.md notebooklm/ --redact "Léa"
python3 $S/export_video_storyboard.py Components/course.md video/
python3 -c "import zipfile,pathlib,sys; z=zipfile.ZipFile(sys.argv[1],'w',zipfile.ZIP_DEFLATED); [z.writestr(zipfile.ZipInfo(p.as_posix(),(1980,1,1,0,0,0)),p.read_bytes(),zipfile.ZIP_DEFLATED) for p in sorted(pathlib.Path('Components').rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='.DS_Store']" ${D}_Components.zip
```

Add `--offline-assets <folder>` to the render, practice, simulation and video commands to embed local copies of
KaTeX and marked instead of loading them from the CDN (see `scripts/cdn_assets.py`).

The PDFs shipped here were rendered with version 0.9.0, at the `clean` skin's own 12 pt. Since 0.10.0 the default
layout is the profile `eco` (10.5 pt, full width): the same commands give a shorter course (22 pages instead of 28 with
Typst, measured on 2026-12-13; `references/print.md` §0). For a pupil who struggles with reading,
write `profile: struggling-child` or `pupil` in the header instead.

With the same version, a rebuild gives the same text, the same pages and the same figures. The PDFs carry no creation date and a neutral
producer name, and the `.apkg` and zip members carry a fixed date, so only the note timestamps inside the Anki database
differ from one build to the next (Anki needs them to update notes on re-import).
