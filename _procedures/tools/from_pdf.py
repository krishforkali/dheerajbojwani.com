"""Take the 8 pictures out of an image PDF (page order = hero, surgical, before, after, step-1..4).

Usage:  python _procedures/tools/from_pdf.py "images.pdf" <slug>
Writes  _procedures/incoming/<slug>/1.png ... 8.png. Refuses unless there are exactly 8.
LOOK at the pictures before building: check the anatomy and that none is a sample sent back.
"""
import io, sys
from pathlib import Path
import pymupdf
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
pdf, slug = sys.argv[1], sys.argv[2]
doc = pymupdf.open(pdf)
pics = [doc.extract_image(x[0])["image"] for page in doc for x in page.get_images()]
if len(pics) != 8:
    sys.exit(f"Found {len(pics)} pictures, need exactly 8. Nothing was written.")
out = HERE / "incoming" / slug
out.mkdir(parents=True, exist_ok=True)
for old in out.glob("*.*"):
    if old.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
        old.unlink()
for i, data in enumerate(pics, 1):
    img = Image.open(io.BytesIO(data)).convert("RGB")
    img.save(out / f"{i}.png")
    print(i, img.size)
