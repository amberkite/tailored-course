# Video storyboards

One storyboard per notion: `storyboard-NN.json` (for a tool), `storyboard-NN.md`
(to read) and `notion-NN.html` (a playable slideshow, no install needed).

## Make the video

**Option 1 - record the slideshow.** Open `notion-NN.html` in a browser, switch on
"Read aloud" (or "Lire a voix haute"), then record the screen with the recorder
built into your computer or phone (QuickTime on macOS, Xbox Game Bar on Windows)
while you press Play. Each notion lasts 60 to 90 seconds. Subtitles can be hidden.
The browser needs a connection only to draw the formulas (KaTeX from a CDN, loaded with an
integrity hash: an altered script is refused); without it the formulas show as plain LaTeX.
Rebuild with `--offline-assets <folder>` to embed local copies of KaTeX instead.

**Option 2 - import the JSON in a video tool.** `storyboard-NN.json` lists, for each
scene, its duration in seconds, the narration (cut from the course, never rewritten),
the visual (figure files from the course `figures/` folder, LaTeX formulas, a short
on-screen label) and an animation hint. Feed it to a video editor, to an
HTML-to-video generator (HyperFrames, Remotion) or to a recorded presentation:
one slide per scene, narration recorded by you or by a voice tool.

## Good to know

- **Synthetic voices may mispronounce formulas.** The narration spells formulas
  in a linear form (for example `1/2 + 1/3`); listen once and correct the text
  in the JSON if a reading is wrong.
- **Pauses.** When a notion is short, scenes are padded with pauses to reach
  60 seconds; use them to build the figure or to ask the viewer a question.
- **On-screen text is only a short label.** Narration and image carry the
  content together (multimedia principle): do not add the narration as text.

## Privacy

Only the notions section of the course is read. No learner profile goes into
these files: the `for:` and `footer:` header lines and the companion / parent
boxes are never exported. Before sharing a video, still check the figures and
the examples, which may carry a first name or a personal detail.
