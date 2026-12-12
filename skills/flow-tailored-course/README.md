# flow-tailored-course

A Claude skill that builds a course for **one** learner: a struggling child or teenager, or
an adult in professional training. It starts from a course document, or from the course name
alone (it then looks up the official programme or reference framework), asks a short intake
dialogue, and produces a course that starts from what this learner does not know yet and
speaks about what they like.

*Lire en français : [README.fr.md](README.fr.md).*

## What you get

| Output | Use |
|---|---|
| `<YYMMDD>_<Subject>_Course.pdf` | learn and measure oneself; each section paginated on its own, internal links, bookmarks, tagged PDF |
| `<YYMMDD>_<Subject>_Deck.apkg` | remember over time with Anki; stable identifiers, so an updated deck keeps progress |
| `<YYMMDD>_<Subject>_MockExam.pdf` and `_MockExam_Answers.pdf` | rehearse exam conditions; separate answer key |
| `notebooklm/` (option) | one source per section worth listening to (notions, answer key, thesaurus by default), without any learner profile |
| `<YYMMDD>_<Subject>_Practice.html` (option) | a single-file practice page with instant feedback |
| `<YYMMDD>_<Subject>_Explore.html` (option) | one file with the guided simulations (predict, manipulate, explain) of the notions whose parameters vary |
| `video/` (option) | per notion, a storyboard (JSON, Markdown) and a playable HTML slideshow with subtitles |
| `Components/` and its zip | everything needed to rebuild or fix the course |

The recommended minimum is course + deck + mock exam.

The course has nine sections: how this course works (the science, one principle per line,
and Anki with its free options), entry self-assessment on the four Anki ratings, the notions
(analogy from the learner's interests, explanatory figure, worked example, why, pitfall,
Feynman test, takeaway), practice with fading guidance, exit self-assessment and error log,
step-by-step answer key, how to use Anki, a thesaurus, and a guided cheat sheet with its
corrected version; then annexes: one catch-up page per prerequisite (tested first in
section 1) and a spaced, mixed review calendar.

The structure is inspired by Richard Feynman (his own texts, not the popularised "technique")
and Josh Waitzkin's *The Art of Learning*, and rests on learning-science practices rated by
strength of evidence (`references/principles.md`).

## Skins: choose the look

The intake asks which skin to use; the course header carries it (`skin: lisible`), or pass
`--skin <name>` to the renderer. Every skin keeps every feature, and a text column of 45 to 70
characters per line.

| Skin | For whom |
|---|---|
| `clean` (default) | most learners; calm, one accent colour, screen or colour print |
| `basic` | those who prefer the first prototype's look: blue titles, tinted boxes |
| `lisible` | children, struggling or dyslexic readers: Atkinson Hyperlegible 13 pt, cream sheet, line height 1.5, after the British Dyslexia Association style guide |
| `encre` | black-and-white laser print, adults in training: rules and symbols, no colour fill |

See them side by side: `examples/skins/Skins_showcase.pdf`. The practice, Explore and video pages
take the same font and colours. Every HTML page is deterministic and self-contained: no AI, no key,
no network at run time besides the pinned KaTeX, and the same JSON always gives the same page.

## Install

```bash
cp -R flow-tailored-course ~/.claude/skills/
cd ~/.claude/skills/flow-tailored-course
pip install -r requirements.txt
playwright install chromium
```
The PDF renderer uses Chrome through Playwright when available, Chromium otherwise. Rendering happens
on your machine: the course and the learner header are read from local files and never uploaded.
KaTeX and the Markdown parser load from the jsDelivr CDN, each with an integrity hash
(`integrity="sha384-..."`): a script whose bytes differ is refused by the browser. To avoid the CDN,
download the two libraries once (steps in `scripts/cdn_assets.py`) and pass `--offline-assets <folder>`
to the scripts, or set `FLOW_TAILORED_COURSE_ASSETS`; they are then checked against the same hashes
and embedded in the output.

Check the install:
```bash
python3 scripts/render_pdf.py --autotest
python3 scripts/build_deck.py --autotest
```

## Example request

> My daughter is 13. She adds numerators and denominators when adding fractions. She loves horses and baking and wants to become a vet.
> Here is her teacher's chapter. Can you make her a course?

The skill then asks a few grouped questions (who, what, why and by when, starting point,
who the learner is, how), shows a one-page recap, and produces nothing before you say yes.

Professional example:

> I am preparing a project management certification. Build me a course on scope and change
> control, with a mock exam in the real exam's format.

## Complete example

`examples/fractions-fr/` is a complete, fictional delivery (a French course on adding fractions for "Léa, 13"):
three notions, figures drawn with `scripts/svg_kit.py`, prerequisites with a made-up programme as source, every
output, `Components/` and its zip. Its README gives the commands to rebuild it. `examples/ddd-en/` is a
professional example in English (domain-driven design), and `examples/skins/` shows the four skins.

## Privacy

The learner's details (name, age, interests, difficulties) stay on your machine, in
`Components/`. Exports for third-party services (NotebookLM, video tools) carry the course
content only. The `Components` zip contains the profile: share it with care.

## Copyright

Protected guides and textbooks are reformulated and cited by section and edition, never
copied. Public legal texts may be quoted with their article.

## License

MIT. See [LICENSE](LICENSE).
