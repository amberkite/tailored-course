<p align="center"><b>English</b> · <a href="ROADMAP.fr.md">Français</a></p>

# Roadmap

Open ideas, none committed. Contributions welcome.

## Inputs
- Table-of-contents-aware chaptering for EPUB and PDF (use the navigation document or outline to propose the chapter level of the deck hierarchy automatically).

## Outputs
- Localised review-plan PDF: the labels of `scripts/pdf_plan.py` and the warnings of `scripts/review_plan.py` are French today. A small string table keyed by a `--lang` option would fix it.
- Optional summary sheet per chapter in the PDF.

## Cards
- Paragraph-length cloze for long quotations or definitions (explicit request only; keep the 5-blank ceiling in mind).
- Automatic zone detection for Image Occlusion (levels 1 and 2 exist; fully automatic detection has too many false positives for now).
- Merge into an existing deck instead of regenerating it whole.

## Quality
- Feedback loop: use review statistics exported from Anki to flag weak cards.
