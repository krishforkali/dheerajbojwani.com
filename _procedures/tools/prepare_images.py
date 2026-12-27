"""Resize/convert generated images and put them where the page looks for them.

Usage:  python _procedures/tools/prepare_images.py <slug> [<folder with the pictures>]
Input:  _procedures/incoming/<slug>/{hero,surgical,before,after,step-1..4} or {1..8}.(png|jpg|jpeg|webp)
Output: site/assets/procedure/<slug>/<name>.webp  (exact size, nothing cropped, edges padded)
Then run build.py and check.py again.
"""
import json
import sys
import numpy as np
import cv2
from pathlib import Path
from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parents[1]
SIZES = {"hero": (900, 900), "surgical": (1560, 650), "before": (736, 494), "after": (792, 494),
         **{f"step-{i}": (346, 310) for i in range(1, 5)}}


def pad(img, size):
    """Centre the picture; continue its own background colour into the empty sides."""
    a = np.asarray(img)
    top, left = (size[1] - img.height) // 2, (size[0] - img.width) // 2
    out = np.empty((size[1], size[0], 3), np.uint8)
    if left or size[0] > img.width:
        out[:] = np.median(a, axis=(0, 1))
        for part, cols in ((a[:, :6], slice(0, left)), (a[:, -6:], slice(left + img.width, None))):
            line = cv2.medianBlur(np.median(part, axis=1).astype(np.uint8)[:, None], 101)
            out[top:top + img.height, cols] = cv2.GaussianBlur(line, (1, 101), 0)
    if top or size[1] > img.height:
        for part, rows in ((a[:6], slice(0, top)), (a[-6:], slice(top + img.height, None))):
            line = cv2.medianBlur(np.median(part, axis=0).astype(np.uint8)[None], 101)
            out[rows, left:left + img.width] = cv2.GaussianBlur(line, (101, 1), 0)
        out[:top, :left], out[:top, left + img.width:] = out[top, 0], out[top, -1]
        out[top + img.height:, :left], out[top + img.height:, left + img.width:] = out[top + img.height - 1, 0], out[top + img.height - 1, -1]
    out[top:top + img.height, left:left + img.width] = a
    return Image.fromarray(out)


def main(slug, folder=None):
    src = Path(folder) if folder else HERE / "incoming" / slug
    out = HERE.parent / "site" / "assets" / "procedure" / slug
    out.mkdir(parents=True, exist_ok=True)
    config = HERE / "pages" / f"{slug}.json"                  # "erase": stray words on the plain background, as 0-1 fractions
    erase = json.loads(config.read_text(encoding="utf-8")).get("erase", {}) if config.exists() else {}
    crop = json.loads(config.read_text(encoding="utf-8")).get("crop", {}) if config.exists() else {}   # "crop": keep only this box, 0-1 fractions
    for name, size in SIZES.items():
        number = list(SIZES).index(name) + 1                  # 1.png ... 8.png also work
        found = [p for p in [*src.glob(f"{name}.*"), *src.glob(f"{number}.*")] if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")]
        if not found:
            print("  waiting:", name)
            continue
        img = Image.open(found[0]).convert("RGB")
        for a, b, c, d in erase.get(name, []):
            mask = np.zeros((img.height, img.width), np.uint8)
            mask[int(b * img.height):int(d * img.height), int(a * img.width):int(c * img.width)] = 255
            img = Image.fromarray(cv2.inpaint(np.asarray(img), mask, 5, cv2.INPAINT_TELEA))
        if name in crop:
            a, b, c, d = crop[name]
            img = img.crop((round(a * img.width), round(b * img.height), round(c * img.width), round(d * img.height)))
        if img.width < size[0] * 0.8 and img.height < size[1] * 0.8:
            print(f"  WARNING {name}: source {img.size} is small, it may look blurry")
        img = ImageOps.contain(img, size, Image.LANCZOS)      # small pictures are enlarged to fill the frame
        canvas = pad(img, size)
        canvas.save(out / f"{name}.webp", quality=84, method=6)
        print("  saved:", name)


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    main(*sys.argv[1:])
