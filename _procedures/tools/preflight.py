"""Test many folders before any page is written: PDF reads cleanly, poster cuts, slug is new, sections have a layout.

Usage:  python _procedures/tools/preflight.py "_procedures/source/<folder with folders>" [first last]
Prints one line per folder that has a problem, then the totals. Folders already built are only counted.
"""
import contextlib, io, re, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE / "tools"), str(HERE)]
from parse import parse                    # noqa: E402
from cut_poster import cut                 # noqa: E402
from build import Page, category         # noqa: E402


def test(folder):
    notes, slug, done = [], "", False
    try:
        doc, problems = parse(next(folder.glob("*.pdf")))
        notes += problems
        parts = doc["seo"].get("URL slug", "").replace(" ", "").strip("/").split("/")
        slug = parts[-1]
        if category(doc) != "neurosurgery":
            notes.append(f"category {category(doc)}")
        done = (HERE / "pages" / f"{slug}.json").exists()
        if done:
            return folder.name, slug, done, []
        for s in doc["sections"]:
            if not Page.kind(doc, s):
                notes.append(f"no layout for section {s['n']} '{s['title']}'")
        for s in doc["sections"]:
            if "facts" in s["title"].lower() and not any(b["t"] == "table" for b in s["blocks"]):
                notes.append("facts section has no table")
    except (Exception, SystemExit) as e:
        notes.append(f"PDF error {type(e).__name__}: {e}")
    if not (folder / "1.png").exists():
        said = io.StringIO()
        try:
            with contextlib.redirect_stdout(said):
                cut(next(folder.glob("*.png")), folder / "cut")
        except (Exception, SystemExit) as e:
            notes.append(f"POSTER: {e}")
        notes += [l.strip() for l in said.getvalue().splitlines() if "NOTE" in l]
    return folder.name, slug, done, notes


if __name__ == "__main__":
    if len(sys.argv) not in (2, 4):
        sys.exit(__doc__)
    folders = sorted(d for d in Path(sys.argv[1]).iterdir() if d.is_dir())
    if len(sys.argv) == 4:                                    # only some of the folders, to run in parts
        folders = folders[int(sys.argv[2]) - 1:int(sys.argv[3])]
    with ProcessPoolExecutor(4) as pool:
        rows = list(pool.map(test, folders))
    for name, slug, done, notes in rows:
        if notes:
            print(name[:60], "->", " | ".join(notes))

    twice = [s for s, n in Counter(r[1] for r in rows).items() if n > 1]
    print(f"{len(rows)} folders, {sum(r[2] for r in rows)} already built, "
          f"{sum(not r[2] and not r[3] for r in rows)} new and clean, {sum(bool(r[3]) for r in rows)} with notes")
    if twice:
        print("SAME SLUG TWICE:", twice)
