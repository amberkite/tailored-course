#!/usr/bin/env python3
"""
image_occlusion.py - Generate masked/original image pairs for Image Occlusion cards.

Usage:
    python3 scripts/image_occlusion.py \\
        --image cell.png \\
        --label "Mitochondrion" \\
        --bbox 340,220,480,260 \\
        --output-dir ./io_images/

Writes two files:
- <stem>_<label_slug>_q.png : image with an opaque rectangle over the bbox
- <stem>_<label_slug>_a.png : original image (copy)

and prints their paths as JSON on stdout for the build pipeline.
Self-test: python3 scripts/image_occlusion.py --autotest
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

def _sortie_console() -> None:
    """Force UTF-8 on stdout/stderr (a redirected stream would die on a non-cp1252 character)."""
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


try:
    from PIL import Image, ImageDraw
except ImportError:
    print("ERROR: Pillow missing. Install with: pip install Pillow", file=sys.stderr)
    sys.exit(1)


MASK_COLOR = (136, 136, 136)        # grey #888
MASK_OUTLINE = (60, 60, 60)         # darker frame
OUTLINE_WIDTH = 2


def slugify(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
    text = re.sub(r"[\s_-]+", "-", text)
    return text.strip("-")[:40] or "label"


def mask_region(image_path: Path, bbox: tuple[int, int, int, int], output: Path) -> None:
    """Write a copy of the image with an opaque filled rectangle over bbox=(x1, y1, x2, y2)."""
    img = Image.open(image_path).convert("RGB")
    draw = ImageDraw.Draw(img)
    # 100% opaque rectangle to hide the zone completely
    draw.rectangle(bbox, fill=MASK_COLOR, outline=MASK_OUTLINE, width=OUTLINE_WIDTH)
    output.parent.mkdir(parents=True, exist_ok=True)
    img.save(output, format="PNG")


def make_pair(image_path: Path, label: str, bbox: tuple[int, int, int, int],
              output_dir: Path) -> dict[str, str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    slug = slugify(label)
    stem = image_path.stem
    q_path = output_dir / f"{stem}_{slug}_q.png"
    a_path = output_dir / f"{stem}_{slug}_a.png"

    # Mask version
    mask_region(image_path, bbox, q_path)

    # Original copy (for the answer side)
    img = Image.open(image_path).convert("RGB")
    img.save(a_path, format="PNG")

    return {
        "label": label,
        "bbox": list(bbox),
        "image_question_path": str(q_path),
        "image_answer_path": str(a_path),
        "image_question_filename": q_path.name,
        "image_answer_filename": a_path.name,
    }


def main() -> None:
    _sortie_console()   # avant la 1re ligne imprimée
    parser = argparse.ArgumentParser(description="Generate masked image pair for Anki Image Occlusion.")
    parser.add_argument("--image", help="Path to source image")
    parser.add_argument("--label", help="Label being masked (used in slug)")
    parser.add_argument("--bbox", help="Bounding box x1,y1,x2,y2")
    parser.add_argument("--output-dir", help="Output dir for masked + original")
    parser.add_argument("--autotest", action="store_true", help="Mask a generated image and check the pair.")
    args = parser.parse_args()
    if args.autotest:
        sys.exit(_autotest())
    if not (args.image and args.label and args.bbox and args.output_dir):
        parser.error("--image, --label, --bbox and --output-dir are required (or use --autotest)")

    image_path = Path(args.image)
    if not image_path.exists():
        print(f"ERROR: image not found: {image_path}", file=sys.stderr)
        sys.exit(1)

    parts = [int(p.strip()) for p in args.bbox.split(",")]
    if len(parts) != 4:
        print(f"ERROR: bbox must be x1,y1,x2,y2 (4 integers), got: {args.bbox}", file=sys.stderr)
        sys.exit(1)
    bbox = tuple(parts)  # type: ignore[assignment]

    info = make_pair(image_path, args.label, bbox, Path(args.output_dir))
    print(json.dumps(info, ensure_ascii=False, indent=2))


def _autotest() -> int:
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        src = tmp_path / "diagram.png"
        Image.new("RGB", (200, 100), (255, 255, 255)).save(src)
        info = make_pair(src, "Label One", (20, 20, 80, 50), tmp_path / "out")
        q = Image.open(info["image_question_path"]).convert("RGB")
        a = Image.open(info["image_answer_path"]).convert("RGB")
        assert q.getpixel((50, 35)) == MASK_COLOR, "masked zone must be grey"
        assert a.getpixel((50, 35)) == (255, 255, 255), "answer image must be intact"
    print("OK - image_occlusion autotest")
    return 0


if __name__ == "__main__":
    main()
