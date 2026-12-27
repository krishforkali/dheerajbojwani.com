"""Everything needed to write pages/<slug>.json, in one small output (saves tokens).

Usage:  python _procedures/tools/brief.py "_procedures/source/<folder>" [<folder> ...]
Prints  slug, category, fact rows, surgery steps and anything unusual in each PDF.
Cuts    the poster of the folder into 8 pictures (folder "cut").
Saves   one picture sheet per folder (all 8 pictures) in the system temp folder; look at it once.
"""
import json, sys, tempfile
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE / "tools"), str(HERE)]
from parse import parse                    # noqa: E402
from cut_poster import cut                 # noqa: E402
from build import CATEGORIES, Page, category         # noqa: E402
import re                                  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
SLOTS = {1: (0, 0, 400, 400), 2: (410, 0, 940, 400), 3: (0, 410, 670, 380), 4: (680, 410, 670, 380),
         5: (0, 800, 330, 330), 6: (340, 800, 330, 330), 7: (680, 800, 330, 330), 8: (1020, 800, 330, 330)}


def sheet(folder):
    out, notes = Image.new("RGB", (1350, 1130), "white"), []
    poster = [f for f in folder.glob("*.png") if not f.stem.isdigit()]
    if len(poster) == 1 and not (folder / "1.png").exists():
        try:
            cut(poster[0], folder / "cut")
        except SystemExit as e:
            return poster[0], [f"poster could not be cut: {e}"]
        folder = folder / "cut"
    for n, (x, y, w, h) in SLOTS.items():
        found = [f for f in folder.glob(f"{n}.*") if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")]
        if not found:
            notes.append(f"picture {n} missing")
            continue
        img = Image.open(found[0]).convert("RGB")
        if img.width < 800 and n < 5 and folder.name != "cut":
            notes.append(f"picture {n} is small {img.size}")
        img.thumbnail((w, h))
        out.paste(img, (x, y))
    path = Path(tempfile.gettempdir()) / f"sheet-{(folder.parent if folder.name == 'cut' else folder).name[:40]}.jpg"
    out.save(path, quality=85)
    return path, notes


for arg in sys.argv[1:] or sys.exit(__doc__):
    folder = Path(arg)
    pdfs = list(folder.glob("*.pdf"))
    print(f"\n===== {folder.name}")
    if len(pdfs) != 1:
        print(f"  PROBLEM: needs exactly one PDF, found {len(pdfs)}")
        continue
    doc, notes = parse(pdfs[0])
    parts = doc["seo"].get("URL slug", "").replace(" ", "").strip("/").split("/")
    slug = parts[-1]
    try:
        cat = category(doc)
    except SystemExit as e:
        cat = str(e)
        notes.append(cat)
    for s in doc["sections"]:
        if not Page.kind(doc, s):
            notes.append(f"section {s['n']} '{s['title']}' has no layout yet (plain layout will be used)")
        for b in s["blocks"]:
            if b["t"] == "table" and any(len(r) != 2 or not all(r) for r in b["rows"]):
                notes.append(f"section {s['n']}: table with empty cells or more than 2 columns")
    (HERE / "content" / f"{slug}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    path, more = sheet(folder)
    print(f"  slug: {slug}   category: {cat}   settings: {'exist' if (HERE / 'pages' / f'{slug}.json').exists() else 'TO WRITE'}")
    print(f"  title: {doc['title']}\n  sheet: {path}")
    for n in notes + more:
        print("  NOTE:", n)
    for s in doc["sections"]:
        if "facts" in s["title"].lower():
            for b in s["blocks"]:
                for i, r in enumerate(b.get("rows", []), 1):
                    print(f"  fact {i}: {' :: '.join(r)}")
        if "performed" in s["title"].lower():
            print("  steps:")
            for b in s["blocks"]:
                print("   ", ("# " if b["t"] == "h3" else "") + b.get("x", ""))
