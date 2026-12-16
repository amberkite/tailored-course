<p align="center"><b>English</b> · <a href="0006-style-chosen-after-content.fr.md">Français</a></p>

# ADR-0006: The style is chosen once the content exists, as a choice of output

- Status: accepted
- Date: 2026-12-16

## Context and problem

The style (skin and the four layout settings) is asked in the intake (F4, F5), before any content
exists, and kept in the Dossier's output plan. The course context therefore imports the presentation
context (`dossier` imports `styles`): the earlier step knows the later one
([architecture](../architecture.md)).

## Considered options

1. The style is part of the intake: the Dossier keeps raw values, the page names them.
2. The style is a form of output, chosen once the content is written.

## Decision

Option 2, the maintainer's call: the style is a form of output, chosen once the content is created.
The intake keeps what the learner is (age, reading, struggles), which the style recommendation reads
later; it no longer asks the style.

## Consequences

- F4 and F5 leave step 0 and are asked at the render step (8), before the first PDF.
- The output plan (style per output) leaves `dossier.py` for the presentation context; the course
  context no longer imports it.
- The renderer still refuses a header with no style (exit 2): the question moves, it is not skipped.
- To do after the Atelier work in progress on the intake has landed, so the two do not conflict.
