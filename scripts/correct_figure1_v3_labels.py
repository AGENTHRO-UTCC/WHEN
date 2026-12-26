"""Targeted correction of stale v2 numbers embedded in the supplied Figure 1 PNG.

The repository has no editable source for the supplied overview. This script
backs up the input, inpaints only the three numeric text rectangles in the
Results & Audit panel, redraws the verified v3 values, and writes a change
record with before/after hashes. No other panel or pixel region is intentionally
modified.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FIGURE = ROOT / "paper/ssdbm2027/figures/figure1.png"
BACKUP = ROOT / "paper/ssdbm2027/figures/figure1_original_v3_backup.png"
RECORD = ROOT / "paper/ssdbm2027/FIGURE1_V3_CORRECTION_RECORD.json"

# Bounding boxes are full-image coordinates for the three stale numeric labels.
PATCHES = [
    {"field": "P3-P1 Brier contrast", "old": "+0.01454", "new": "-0.00379533", "box": (2130, 108, 2257, 154), "font_size": 18, "text_xy": (2140, 118)},
    {"field": "Sensitivity interval", "old": "[-0.01845, 0.04470]", "new": "[-0.01621627, 0.00773933]", "box": (2060, 180, 2257, 224), "font_size": 11, "text_xy": (2118, 187)},
    {"field": "Fresh action agreement", "old": "0.4844", "new": "0.47395833", "box": (2158, 261, 2257, 307), "font_size": 18, "text_xy": (2145, 272)},
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    before = sha256(FIGURE)
    if not BACKUP.exists():
        raise RuntimeError("The byte-identical original backup is required")
    if sha256(BACKUP) != "136bb24846f5c642a8355561551b14d5f0588241016499b1213fc91c9c97aad6":
        raise RuntimeError("Figure backup is not the verified original input")
    # Always reconstruct from the untouched original so reruns do not compound edits.
    before = sha256(BACKUP)

    bgr = cv2.imread(str(BACKUP), cv2.IMREAD_UNCHANGED)
    if bgr is None:
        raise RuntimeError(f"Cannot read {FIGURE}")
    rgb = cv2.cvtColor(bgr[:, :, :3], cv2.COLOR_BGR2RGB)
    alpha = bgr[:, :, 3] if bgr.shape[2] == 4 else None

    mask = np.zeros(rgb.shape[:2], dtype=np.uint8)
    for patch in PATCHES:
        x0, y0, x1, y1 = patch["box"]
        mask[y0:y1, x0:x1] = 255
    repaired = cv2.inpaint(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), mask, 3, cv2.INPAINT_TELEA)
    repaired = cv2.cvtColor(repaired, cv2.COLOR_BGR2RGB)
    image = Image.fromarray(repaired, mode="RGB")
    draw = ImageDraw.Draw(image)
    # The interval row has a very light uniform fill; use a nearby untouched
    # background sample to prevent inpainting from smearing the label edge.
    draw.rectangle((2060, 180, 2257, 224), fill=(248, 249, 253))
    font_path = Path("C:/Windows/Fonts/arialbd.ttf")
    if not font_path.exists():
        raise RuntimeError("Expected Arial Bold font is unavailable")
    for patch in PATCHES:
        font = ImageFont.truetype(str(font_path), patch["font_size"])
        draw.text(patch["text_xy"], patch["new"], fill=(0, 0, 0), font=font)

    if alpha is not None:
        out = Image.fromarray(np.dstack([np.asarray(image), alpha]), mode="RGBA")
    else:
        out = image
    out.save(FIGURE, format="PNG", optimize=False)
    after = sha256(FIGURE)
    record = {
        "input": str(FIGURE.relative_to(ROOT)),
        "backup": str(BACKUP.relative_to(ROOT)),
        "before_sha256": before,
        "after_sha256": after,
        "backup_sha256": sha256(BACKUP),
        "method": "targeted inpainting of three numeric text rectangles and Arial Bold redraw; no editable source was present",
        "patches": PATCHES,
        "unchanged_design": "five-stage overview structure, colors, labels, arrows, and embedded imagery were not intentionally changed",
        "rights_note": "The embedded film still's redistribution/licensing status was not established by the project records and remains an author approval gate.",
    }
    RECORD.write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
