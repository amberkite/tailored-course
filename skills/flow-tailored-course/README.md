<p align="center"><b>English</b> · <a href="README.fr.md">Français</a></p>

# flow-tailored-course

A Claude skill that builds a course for **one** learner: a struggling child or teenager, or
an adult in professional training. It starts from a course document, or from the course name
alone (it then looks up the official programme or reference framework), asks a short intake
dialogue, and produces a course that starts from what this learner does not know yet and
speaks about what they like.

```mermaid
flowchart LR
    A["Intake<br/>who, what, why, by when"] --> B["Prerequisites<br/>tested first, catch-up pages"]
    B --> C["Course PDF"]
    B --> D["Anki deck"]
    B --> E["Mock exam<br/>and answer key"]
    C --> F{"Options"}
    D --> F
    E --> F
    F --> G["NotebookLM pack"]
    F --> H["HTML practice"]
    F --> I["Guided simulations"]
    F --> J["Video storyboards"]
```

## What you get

| | Output | Use |
|---|---|---|
| 📘 | `<YYMMDD>_<Subject>_Course.pdf` | learn and measure oneself; each section paginated on its own, internal links (statement and answer linked both ways), bookmarks, tagged PDF |
| 🃏 | `<YYMMDD>_<Subject>_Deck.apkg` | remember over time with Anki; stable identifiers, so an updated deck keeps progress |
| 📝 | `<YYMMDD>_<Subject>_MockExam.pdf` and `_MockExam_Answers.pdf` | rehearse exam conditions; separate answer key |
| 🎧 | `notebooklm/` (option) | one source per section worth listening to (notions, answer key, thesaurus by default), without any learner profile |
| ✍️ | `<YYMMDD>_<Subject>_Training.html` (option) | one offline page: exercises and guided simulations (predict, manipulate, explain) notion by notion, Anki-style ratings, "I can do it alone" boxes, a summary of what to review first; Taste design (MIT kit, embedded fonts, a palette dealt from the title and date) |
| 🎬 | `video/` (option) | per notion, a storyboard (JSON, Markdown) and a playable HTML slideshow with subtitles |
| 📦 | `Components/` and its zip | everything needed to rebuild or fix the course |

The recommended minimum is course + deck + mock exam.

<table>
  <tr>
    <td align="center" width="25%"><img src="../../docs/assets/course-cover.png" alt="Course cover and contents, fractions example in French"><br><sub>Cover and contents</sub></td>
    <td align="center" width="25%"><img src="../../docs/assets/course-notion.png" alt="A notion page with an explanatory figure and a worked example"><br><sub>A notion and its figure</sub></td>
    <td align="center" width="25%"><img src="../../docs/assets/mock-exam-question.png" alt="A mock-exam question with a case box and answer zones"><br><sub>A mock-exam question</sub></td>
    <td align="center" width="25%"><img src="../../docs/assets/course-cheat-sheet.png" alt="The guided cheat sheet with hints, fractions example in French"><br><sub>The guided cheat sheet</sub></td>
  </tr>
</table>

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
`--skin <name>` to the renderer. Every skin keeps every feature; at 12 to 14 pt the text column holds
45 to 70 characters per line, at the default 10.5 pt it runs the full width (see Layout).

| Skin | For whom |
|---|---|
| `basic` (default) | no particular need: blue titles, tinted boxes with a coloured bar (the first prototype's look) |
| `clean` | calm, one accent colour; made for the screen, or a colour print |
| `lisible` | children, struggling or dyslexic readers: Atkinson Hyperlegible 13 pt, cream sheet, line height 1.5, after the British Dyslexia Association style guide |
| `encre` | black-and-white laser print, adults in training: rules and symbols, no colour fill |

See them side by side: [`examples/layout/Skins_showcase.pdf`](examples/layout/Skins_showcase.pdf).

<img src="../../docs/assets/skins-showcase.png" alt="The same course pages in the four skins">

The practice, Explore and video pages
take the same font and colours. Every HTML page is deterministic and self-contained: no AI, no key,
no network at run time besides the pinned KaTeX, and the same JSON always gives the same page.

## Layout: how much fits on a page

**The default is the profile `eco`** (since 0.10.0): skin `basic`, A4, 10.5 pt, the text the full width
between margins of 14 mm (16 mm at the bottom), line height 1.3, sections following each other. It is the
first prototype's sheet, chosen again to spare paper: the DDD example goes from 40 pages to 28, the
fractions example from 28 to 22 (Typst, measured on 2026-12-13, `references/print.md` §0). The readability
rules (12 pt at least, 45 to 70 characters per line, line height 1.3 to 1.5) stay the recommendation for a struggling
child, a dyslexic or low-vision reader and the `lisible` skin: a size under 12 pt is advised against there, with a warning, and rendered all the same.

Four settings, orthogonal to the skin, a few steps each (not too much, not too little); default in bold:

| Setting | Values (default in bold) | What it changes |
|---|---|---|
| `support` | **`paper`** (A4), `tablet` | a 180 x 240 mm screen page (4:3 portrait), thin margins, links and contents unchanged |
| `size` | `10`, **`10.5`**, `12`, `13`, `14` | point size of the running text; headings follow; at 10 and 10.5 the text runs the full width and tables and captions keep their size |
| `density` | `airy`, `standard`, **`compact`**, `dense` | line height 1.5 / 1.4 / 1.3 / 1.2 and space between blocks; in compact and dense the sections follow each other (cover, cheat sheet and answer key keep their page break); dense also widens the line to about 68 characters at 12 to 14 pt, for a long course printed for a confident adult |
| `writing` | `small`, **`normal`**, `large` | answer zones 0.75 / 1 / 1.5 times as high, with wider ruling |

Margins are not a setting: at 12 to 14 pt the text column follows the size and the support so that a
line holds 45 to 70 characters; at 10 and 10.5 pt it is the full width. Six profiles set everything,
skin included: `eco` (basic, 10.5, compact, normal: the default), `struggling-child` (lisible, 14, airy,
large), `pupil` (basic, 13, standard, normal), `adult-paper` (encre, 12, compact, normal),
`adult-tablet` (clean, tablet, 12, standard, small), `quick-review` (basic, 12, compact, small). Write
`skin:` and `profile:` (and any setting to override) in the course header, or pass `--skin`, `--profile`,
`--support`, `--size`, `--density`, `--writing` to the renderer: option, then header, then profile, then
default. The intake asks both (F4, F5) and recommends a profile with one reason per setting
(`scripts/layout.py`, sources in `references/print.md`): `eco` when nothing points elsewhere. **A header
with neither `skin:` nor `profile:` is refused** (exit 2): the style and the layout are the user's
choice; `--defaults` renders it anyway with `eco` and says so.

To see the effect on a real course before printing it, build the layout explorer: one HTML page that
paginates the course live in the browser (Paged.js, MIT) at each change of profile, skin or setting,
shows every page and the page count compared with `eco`, with the advice of each setting.
The count is an estimate; the PDF is the reference.
```bash
python3 scripts/build_layout_explorer.py Components/course.md Layout_explorer.html --learner "age=13"
```
Example: [`examples/layout/Layout_explorer.html`](examples/layout/Layout_explorer.html).

<img src="../../docs/assets/layout-explorer.png" alt="The layout explorer: profiles and settings on the left, the paginated course and its page count on the right">

## The Atelier (optional)

A claude.ai page over the same steps: read the method and its precautions, answer the intake step by
step, choose the style on a sample page rendered by the same engine, follow the agent step by step
(AI steps and calculation steps), then download the course PDF, the Anki deck and the mock exam. The
page sends its commands to the agent; the conversation stays complete without it. Protocol:
[`references/workshop.md`](references/workshop.md); decision: [ADR 0003](../../docs/adr/0003-atelier-claude-ai-page.md).

## Install

The simplest way is the zip of the latest release, ready to unzip into your agent's skills folder:
see **[Install](../../docs/install.md)** (every agent, macOS, Windows, Linux, common problems).

<details open>
<summary><b>Install and check</b></summary>

```bash
cp -R flow-tailored-course ~/.claude/skills/
cd ~/.claude/skills/flow-tailored-course
pip install -r requirements.txt
playwright install chromium
```

The last line is optional: Chromium only serves the fallback engine (`--engine chromium`) and some self-tests.

On Windows (PowerShell):

```powershell
Copy-Item -Recurse flow-tailored-course "$HOME\.claude\skills\"
cd "$HOME\.claude\skills\flow-tailored-course"
py -m pip install -r requirements.txt
py -m playwright install chromium
```
The `~/.claude/skills/` folder is Claude Code's. For OpenCode, Codex, Gemini CLI, Cursor, Copilot or any
other agent, see [Use with your agent](../../docs/agents.md), or run `sh scripts/install.sh --agent <name>`
from the repository root.

The PDF is laid out by Typst; the fallback engine (`--engine chromium`) uses Chrome through Playwright when available, Chromium otherwise. Rendering happens
on your machine: the course and the learner header are read from local files and never uploaded.
KaTeX and the Markdown parser load from the jsDelivr CDN, each with an integrity hash
(`integrity="sha384-..."`): a script whose bytes differ is refused by the browser. To avoid the CDN,
download the two libraries once (steps in `scripts/cdn_assets.py`) and pass `--offline-assets <folder>`
to the scripts, or set `FLOW_TAILORED_COURSE_ASSETS`; they are then checked against the same hashes
and embedded in the output. The release zip already ships them in `assets/offline/`, used by default:
see [Install](../../docs/install.md).

**Typst engine (default since 0.7.0).** `render_pdf.py` lays the PDF out with Typst
(`scripts/render_typst.py`, same options): every skin, no browser, no network (Markdown and LaTeX
packages and the fonts ship in `assets/`), the same PDF on every system, and a PDF/UA-1 file for
screen readers. The `typst` Python package installs with `requirements.txt`. Chromium stays as the
fallback: `--engine chromium` (it needs `playwright install chromium`). `render_typst.py --parity`
compares both engines skin by skin (pages within 10 %, the line length of the layout: full width with `eco`,
45 to 70 characters per line at 12 to 14 pt).

**Automatic links (since 0.8.0).** Before either engine sees the course, `scripts/autolinks.py` links
each exercise or quiz question to its answer in the answer key and back (`→ answer`, `← statement`),
turns a mention such as "exercise 3" or "Q2" into a link to it, and links the key terms listed in a
`<!-- links: term = target -->` marker to where they are explained. `autolinks: no` in the course
header turns it off. Details: `references/course-structure.md` §8.

Check the install:
```bash
python3 scripts/render_pdf.py --autotest
python3 scripts/render_typst.py --autotest
python3 scripts/render_typst.py --parity     # Typst against Chromium, needs Playwright
python3 scripts/layout.py --autotest
python3 scripts/build_deck.py --autotest
```

</details>

> [!TIP]
> Rendering happens on your machine: nothing about the learner is uploaded.

## Manual run (without an agent)

The skill writes the course, the cards and the exam with an agent; the scripts below turn those
files into outputs and need no agent. From the skill folder, with the files of a course in
`Components/` (see [`examples/fractions-fr/`](examples/fractions-fr/README.md) for a full set):

```bash
python3 scripts/render_pdf.py Components/course.md Course.pdf
python3 scripts/render_pdf.py Components/mock-exam.md MockExam.pdf
python3 scripts/render_pdf.py Components/mock-exam-answers.md MockExam_Answers.pdf
python3 scripts/build_deck.py Components/cards.json Deck.apkg
# the fallback engine, Chromium (Playwright)
python3 scripts/render_pdf.py Components/course.md Course.pdf --engine chromium
# options, if you wrote the matching file
python3 scripts/build_training_html.py Components/practice.json Training.html --sim Components/simulation.json --training Components/training.json
python3 scripts/export_notebooklm.py Components/course.md notebooklm/ --redact "<first name>"
python3 scripts/export_video_storyboard.py Components/course.md video/
python3 scripts/build_layout_explorer.py Components/course.md Layout_explorer.html --learner "age=13"
```

On Windows (PowerShell), replace `python3` with `py` and `/` with `\` in paths (the forward slash also works):
`py scripts\render_pdf.py Components\course.md Course.pdf`. Skin and layout come from the course header
or from `--skin`, `--profile`, `--support`, `--size`, `--density`, `--writing`; a header with neither
`skin:` nor `profile:` needs `--defaults`. Each script has `--autotest`.

## Example request

> My daughter is 13. She adds numerators and denominators when adding fractions. She loves horses and baking and wants to become a vet.
> Here is her teacher's chapter. Can you make her a course?

The skill then asks a few grouped questions (who, what, why and by when, starting point,
who the learner is, how), shows a one-page recap, and produces nothing before you say yes.

Professional example:

> I am preparing a cloud certification. Build me a course on storage and networking, with a
> mock exam in the real exam's format.

## Complete example

`examples/fractions-fr/` is a complete, fictional delivery (a French course on adding fractions for "Léa, 13"):
three notions, figures drawn with `scripts/svg_kit.py`, prerequisites with a made-up programme as source, every
output, `Components/` and its zip. Its README gives the commands to rebuild it. `examples/ddd-en/` is a
professional example in English (domain-driven design), and `examples/layout/` shows the four skins and the layout explorer.

| Example | Language | Learner |
|---|---|---|
| [`examples/fractions-fr/`](examples/fractions-fr/README.md) | French | a fictional pupil, 13 |
| [`examples/ddd-en/`](examples/ddd-en/README.md) | English | a fictional adult in training |
| [`examples/layout/`](examples/layout/README.md) | English | none: skins and layout |

<details>
<summary><b>A guided simulation: the pendulum, with pinned runs</b></summary>

<br>

Built from [`examples/simulation-physics-en.json`](examples/simulation-physics-en.json) with `scripts/build_simulation_html.py`. Pin a run, change one setting, compare: pinned runs stay drawn and the table gives the change.

<img src="../../docs/assets/simulation-pendulum.png" alt="Pendulum simulation with two pinned runs and a table comparing them" width="560">

</details>

## Privacy

> [!IMPORTANT]
> The `Components` zip contains the learner profile: share it with care.

The learner's details (name, age, interests, difficulties) stay on your machine, in
`Components/`. Exports for third-party services (NotebookLM, video tools) carry the course
content only. The `Components` zip contains the profile: share it with care.

## Copyright

Protected guides and textbooks are reformulated and cited by section and edition, never
copied. Public legal texts may be quoted with their article.

## License

MIT. See [LICENSE](LICENSE).
