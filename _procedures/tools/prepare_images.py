"""Resize/convert generated images and put them where the page looks for them.

Usage:  python _procedures/tools/prepare_images.py <slug>
Input:  _procedures/incoming/<slug>/{hero,surgical,before,after,step-1..4} or {1..8}.(png|jpg|jpeg|webp)
Output: site/assets/procedure/<slug>/<name>.webp  (exact size, nothing cropped, edges padded)
Then run build.py and check.py again.
"""
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
SIZES = {"hero": (900, 900), "surgical": (1560, 650), "before": (736, 494), "after": (792, 494),
         **{f"step-{i}": (346, 310) for i in range(1, 5)}}


def main(slug):
    src = HERE / "incoming" / slug
    out = HERE.parent / "site" / "assets" / "procedure" / slug
    out.mkdir(parents=True, exist_ok=True)
    for name, size in SIZES.items():
        number = list(SIZES).index(name) + 1                  # 1.png ... 8.png also work
        found = [p for p in [*src.glob(f"{name}.*"), *src.glob(f"{number}.*")] if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")]
        if not found:
            print("  waiting:", name)
            continue
        img = Image.open(found[0]).convert("RGB")
        if img.width < size[0] * 0.8 and img.height < size[1] * 0.8:
            print(f"  WARNING {name}: source {img.size} is small, it may look blurry")
        bg = img.getpixel((2, 2))
        img.thumbnail(size, Image.LANCZOS)
        canvas = Image.new("RGB", size, bg)
        canvas.paste(img, ((size[0] - img.width) // 2, (size[1] - img.height) // 2))
        canvas.save(out / f"{name}.webp", quality=84, method=6)
        print("  saved:", name)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
