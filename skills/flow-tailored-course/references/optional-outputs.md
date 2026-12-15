# Optional outputs - NotebookLM, HTML practice, Explore simulations, video

Read at step 8, only for options chosen in block F of the intake. None of them replaces the
course, the quizzes or the cards. References were checked on 2026-12-12 (log: `sources-verified.md`);
sources still marked "to verify" are those whose claim could not be confirmed.

**Rule for every HTML output (practice, Explore, video slideshows): self-contained and deterministic.**
The page runs without AI, without a key and without network at run time; the only allowed load is the
pinned KaTeX from the CDN with its integrity hash, or its offline copy (`--offline-assets`). No
randomness: numbers that vary come from a seeded generator. The same JSON gives the same page, byte for
byte. The builders check the page's own code (the course data left out, so a course about AI may name
an AI service) and refuse randomness (`Math.random`, `crypto.getRandomValues`), network calls (`fetch(`,
`XMLHttpRequest`, `WebSocket`, `sendBeacon`, `EventSource`, dynamic `import(`) and AI services
(`scripts/page_guard.py`); their autotests prove a trapped page is refused and that two builds are identical.

**Skins.** `--skin <name>` (or a top-level `"skin"` key in the JSON, or `skin:` in the course for the
video) gives the page the font and colours of the course's skin; `clean`, the default, leaves the page as
it is. The widget drawings keep their own palette, separated by dash patterns as well as colours.

## 1. NotebookLM sources (listen on the move)

- **When**: discovery before the notion, or recall after it (on a walk, on a commute).
  **Never as the course itself.**
- **How**:
  `python3 "$SKILL_DIR/scripts/export_notebooklm.py" Components/course.md notebooklm/ [--sections 2,3] [--redact "Name,word"]`.
  One Markdown source per selected section (default: notions, answer key, thesaurus), plus a
  `README` saying the generated conversation is produced by AI and can be wrong. Quizzes,
  writing zones, the fill-in cheat sheet and the Anki section are skipped.
- The **user** uploads the sources to NotebookLM (notebooklm.google.com) and generates the
  audio. You never upload anything.
- **Privacy**: the script drops the `for:` and `footer:` lines and every `companion` box;
  `--redact` replaces the learner's names with "the learner". It then lists the capitalised
  words left: read that list and check that no first name, age, school or interest list
  remains. For a minor this check is mandatory.
- **Critique and limits**: the audio is a passive, talkative conversation about the course.
  Listening is not retrieval, and the chatter adds material the learner does not need
  (Mayer's coherence principle, `presentation.md`). It may simplify or err. Use it to discover
  a notion before studying it, or to recall it after, then go back to the quizzes and cards.
  The service's terms and availability are Google's and may change.

## 2. The Training page (exercises and simulations, one file)

- **Deliver one page**, `<YYMMDD>_<Subject>_Training.html`:
  `python3 "$SKILL_DIR/scripts/build_training_html.py" Components/practice.json "<YYMMDD>_<Subject>_Training.html" --sim Components/simulation.json --training Components/training.json`
  (`--sim` only when the course has simulations). It holds the exercises of §2 and the simulations of §3,
  **each in its notion**, in the course order.
- **An application frame, not a long page:** the notions on the left (a row you swipe on a phone),
  the open notion on the right, **one step at a time** (a step = one exercise or one simulation; the
  last one = "I can do it alone"), with Previous / Next and numbered steps. Above 1280 px the frame
  fits the screen and its right pane scrolls inside, then hands the wheel back to the page at its
  end (`overscroll-behavior: auto`); below 1280 px the page alone scrolls. A link from the summary
  opens the notion and the step of its target. The open notion and step are kept with the answers.
  The summary below the frame has a free height.
- **The Taste design, by default** (`--design taste`; `--design plain` for the former look): the page
  carries the taste-kit (`assets/taste-kit`, Taste Skill v2.5.1, MIT): its style sheet in a cascade
  layer (the page's own rules win), its script, its fonts in base64 (Funnel Display, Funnel Sans,
  DM Mono, OFL), and a **seeded deal** of palette, ground, radius and font pair, so two courses look
  different and the same course always looks the same. Seed: `training.json` `"seed"`, else
  `"<title>|<date>"` (`"date"` in training.json or practice.json), else the title; `--seed` overrides it.
  Never today's date. The colour scheme follows the dealt palette; the exercise cards stay white and
  take the first dealt colour that reads on white (4.5:1). The PDF skin does not apply to this page.
- On every exercise and every simulation: the four Anki ratings (Again, Hard, Good, Easy). In every
  simulation: a "done" box under Predict, Manipulate and Explain. At the end of every notion: the
  "Remember" box (folded) and three **"I can do it alone"** boxes.
- `Components/training.json`: `notions.<id>.retenir` (the notion's "Remember" box) and
  `notions.<id>.sais` (three sentences "I can ..." taken from that box: an action the learner can
  check alone; show them to the user before the build); `sim_notion` (the notion of each simulation;
  default: the k-th simulation with the k-th notion); `intro_steps` optional; `"address": "vous"`
  for an adult in French (the page, its exercises and its simulations say « vous »; default « tu »;
  also read from `practice.json` or `simulation.json` when those are built alone).
- Numeric answers accept the French way of writing: `1 687,30`, `12 %`, `1 687,30 €`.
- **Summary** at the end, computed in the page and explained there: Again 3, Hard 2, Good 1, Easy 0
  points; an exercise checked wrong and not rated counts 3; per notion the mean, plus 1 when fewer
  than half of the "I can" boxes are ticked; priority 1 from 2 points, priority 2 from 1 point; equal
  points keep the course order. A "Copy my summary" button; "Erase everything" asks a second click.
- Stands alone: opened from the disk (`file://`), offline, no request at all (no module script, no
  file beside the page, no web font; checked by `page_guard.external()` and by a 0-request test in
  Chromium). Formulas are MathML made at build time (`latex2mathml`); a formula made in the page
  by a number generator shows as text. Light and dark (the exercise cards stay light), readable from
  320 px wide, skip link, landmarks, one scroll-driven animation (off with reduced motion).
- **Browsers:** Taste design from Safari and iPadOS 16.2, plain design from 15.4 (MDN compatibility
  data, not a live Safari test: `docs/compatibility-sources.md` of the repository). For an older iPad,
  build with `--design plain`.
- The answers, ratings and boxes stay in the browser (local storage), never sent.

## 2b. Exercises (the `practice.json` part)

- **When**: the learner works on screen and benefits from immediate correction.
- **How**: write `Components/practice.json`, then
  `python3 "$SKILL_DIR/scripts/build_practice_html.py" Components/practice.json "<YYMMDD>_<Subject>_Practice.html"`.
  Schema in the script's docstring (item types `numeric`, `fraction`, `choice`, `text`,
  optional number generators); a complete example ships in `examples/fractions-fr/Components/practice.json`.
  Run `--autotest` once.
- One self-contained file: no network call except KaTeX (loaded with an integrity hash, with a
  plain-text fallback), or no network call at all with `--offline-assets <folder>` (see "Libraries" below).
  Immediate correction, the four ratings, a computed gap map.
- **Generated numbers** come from a seeded generator (seed: `course_id`, or the title; the set number;
  the item): the page shows the same exercises at every opening, and "New set" / "Nouvelle série"
  moves to the next set, the same for everyone. The learner's answers and ratings stay in the
  browser (local storage), never sent. Kinds: fractions, whole numbers, proportions, and for finance
  `discount` (present or future value) and `npv_annuity` (NPV of an investment and a constant flow);
  the list and their variables are in the script's docstring. A subject with no generator says in
  the page intro that "New set" changes nothing.
- Questions: new wording, not the course quiz copied (same rule as the mock exam); every
  expected answer verified like the course.
- **Limits**: typed answers are matched literally or numerically; explanations and drawings
  stay on paper.

## 3. "Explore" simulations (guided exploration)

- **When**: only for a notion whose **parameters vary** and whose behaviour is the point: a
  function and its graph, fraction bars, a geometric figure, a projectile, a pendulum, Ohm's
  law in a circuit, a logic truth table, an algorithm step by step, a project's critical path, the
  sign of an expression and the solutions of an inequality.
  A notion without varying parameters gets no simulation.
- **How**: write `Components/simulation.json` with one declarative widget per notion that needs it
  (`function-plot`, `fraction-bars`, `geometry`, `projectile`, `pendulum`, `circuit-ohm`,
  `logic-truth-table`, `algorithm-stepper`, `critical-path`, `domain-partition`, `sign-chart`), then
  `python3 "$SKILL_DIR/scripts/build_simulation_html.py" Components/simulation.json "<YYMMDD>_<Subject>_Explore.html"`.
  **The simulations go in the Training page (§2), each in its notion.** The exact schema is in the
  script's docstring. `function-plot` with `"zeros": true` reads the zeros of one curve (an internal
  rate of return: where the NPV curve crosses 0), with no second curve "0" to add.
- **Every simulation carries a guided mission in three moves**:
  1. **Predict**: "Before touching anything, write what will happen if ..." (a zone or a
     choice);
  2. **Manipulate**: change one parameter at a time, with a stated target ("make the
     ball land at 20 m");
  3. **Explain**: "In one sentence, why did it happen?", then compare with the course's
     takeaway, and rate with the four ratings.
- **Compare runs (control of variables)**: on the widgets with continuous settings (pendulum,
  projectile, function-plot, circuit-ohm, geometry, fraction-bars), "Pin this run" / "Figer cet essai"
  keeps the current run drawn pale and labelled with its settings (up to 3, each with its own colour and
  dash pattern); a difference line compares the last pinned run with the current one ("Period: 2.02 s →
  4.03 s (+100 %)"), and a table lists the runs (caption and headers, readable by keyboard and screen
  reader). "Clear runs" removes the pins; "Back to starting values" restores the spec values. The
  mission "Manipulate" can then ask: **"pin a run, change one setting only, compare"**: varying one
  variable at a time while holding the others is the control-of-variables strategy (Chen and Klahr
  1999, *Child Development* 70(5), 1098-1120: explicit teaching of the strategy helped 7 to 10 year
  olds design unconfounded experiments; reference from memory, to verify). Example in
  `examples/simulation-physics-en.json` (pendulum) and `examples/fractions-fr/Components/simulation.json`.
- **Why guided**: Kirschner, Sweller and Clark (2006), *Educational Psychologist* 41(2), 75-86,
  doi:10.1207/s15326985ep4102_1, argue that minimally guided instruction is less effective
  and less efficient than strongly guided instruction (a position paper, contested; abstract
  read through summaries). For simulations, de Jong, Linn and Zacharia (2013), *Science*
  340(6130), 305-308, doi:10.1126/science.1230579, review physical and virtual laboratories
  and recommend combining them; that structured, supported inquiry works better than free
  exploration is the design choice here, not a finding confirmed in that article (to verify). A simulation without a mission is a toy.
- **Limits**: a simulation illustrates a model, with its simplifications (no air resistance,
  ideal components): say so in the mission. It comes after the notion's worked example, not
  before.

## 4. Video (storyboards and slideshows)

- **When**: a notion is a **process** that unfolds in time (cutting a fraction into parts, a
  first-aid sequence from the scene to the handover, a sentence built word by word). For a static
  idea, the course figure is enough.
- **How**:
  `python3 "$SKILL_DIR/scripts/export_video_storyboard.py" Components/course.md video/ [--notion N]`.
  Per notion: `storyboard-NN.json` (machine-readable, to import in a video tool),
  `storyboard-NN.md` (readable) and `notion-NN.html`, a playable slideshow (inline SVG,
  subtitles, play, pause, next, optional read-aloud by the browser), plus a `README`.
  Scenes: hook (analogy), figure, worked example, why, pitfall, recap; a scene is skipped when
  the course has nothing for it. The narration is cut from the course text, never invented;
  on-screen text stays a short label (no text that doubles the narration). Only the notions
  section is read: the profile and companion boxes never reach the output.
- **Critique**: the evidence for animation over still pictures is mixed. Tversky, Morrison and
  Bétrancourt (2002), *Int. J. Human-Computer Studies* 57(4), 247-262,
  doi:10.1006/ijhc.2002.1017, find the advantage weak once information and interactivity are
  matched (abstract read through summaries); the Höffler and Leutner (2007) meta-analysis,
  *Learning and Instruction* 17(6), 722-738, doi:10.1016/j.learninstruc.2007.09.013 (26
  studies, 76 comparisons), found an overall advantage for animation, d = 0.37 as cited by later
  papers. Design choice, not a proof: prefer the course figures in sequence; animate only the
  process.
- **Privacy**: no learner profile in any prompt or file sent to a third-party video or voice
  service.
- **Limits**: the slideshow is a draft for a video, not a finished film; generated voices and
  images must be checked against the course before use.

## Libraries: where KaTeX and marked come from, and how to work offline

Rendering happens **on your machine** (the PDF by Typst, or by Chrome driven by Playwright with
`--engine chromium`; the HTML pages in your browser): the course (and, for the PDF,
the learner header) is read from a local file and never uploaded. The only network use is the
one-time fetch of two open-source libraries, KaTeX (formulas) and marked (Markdown), from the
jsDelivr CDN. Every `<script>` and `<link>` that loads them carries `integrity="sha384-..."` and
`crossorigin="anonymous"`: the browser refuses a file whose bytes differ from the pinned hash, so an
altered script never runs next to the course. One version of each is used by all scripts
(`scripts/cdn_assets.py`: KaTeX 0.16.11, marked 12.0.2). The layout explorer
(`scripts/build_layout_explorer.py`) also loads Paged.js 0.4.3 (MIT licence), pinned the same way, to
paginate the course in the browser; offline, add `paged.min.js` to the folder.

To work without the network, download the files once (steps and folder layout in the header of
`scripts/cdn_assets.py`) and pass the folder with `--offline-assets <folder>` to `render_pdf.py`,
`build_practice_html.py`, `build_simulation_html.py` or `export_video_storyboard.py`, or set the
environment variable `FLOW_TAILORED_COURSE_ASSETS`. The copies are checked against the same hashes
(a different file is refused) and **embedded in the page**, so the output is one file that never
touches the network.

The release zips (built by `scripts/package.py` of the repository) ship these copies in the skill's
`assets/offline/`, KaTeX fonts and licences included. When that folder holds them, it is the default:
no option to pass. Order: `--offline-assets`, then `FLOW_TAILORED_COURSE_ASSETS`, then
`assets/offline/`, then the CDN; `FLOW_TAILORED_COURSE_ASSETS=cdn` forces the CDN.
