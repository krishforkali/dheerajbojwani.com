"""One picture that shows the cut pictures of several folders, one row per folder (saves tokens: look once per 3 to 4 pages).

Usage:  python _procedures/tools/contact.py <out.jpg> "<folder>" ["<folder>" ...]
Row:    1 hero, 2 surgical, 3 before, 4 after, then steps 5 6 above 7 8.
"""
import glob, sys
from pathlib import Path
from PIL import Image, ImageDraw

BOX = {1: (0, 0, 290, 300), 2: (295, 0, 560, 300), 3: (860, 0, 430, 300), 4: (1295, 0, 430, 300),
       5: (1730, 0, 150, 149), 6: (1885, 0, 150, 149), 7: (1730, 151, 150, 149), 8: (1885, 151, 150, 149)}
folders = [Path(f) for a in sys.argv[2:] for f in sorted(glob.glob(a))]
sheet = Image.new("RGB", (2035, 306 * len(folders)), "black")
for row, folder in enumerate(folders):
    pictures = folder if (folder / "1.png").exists() else folder / "cut"
    for n, (x, y, w, h) in BOX.items():
        img = Image.open(pictures / f"{n}.png").convert("RGB")
        img.thumbnail((w, h), Image.LANCZOS)
        sheet.paste(img, (x, y + row * 306))
    ImageDraw.Draw(sheet).text((4, row * 306 + 2), folder.name[6:40], fill="red")
sheet.save(sys.argv[1], quality=88)
