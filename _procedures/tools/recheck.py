"""Build again from the saved content and check, 3 at a time: use after a change in build.py, pages.css or pages.js.

Usage:  python _procedures/tools/recheck.py [first last]       (positions in the alphabetical list of pages, to run in parts)
"""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
slugs = sorted(p.stem for p in (HERE / "pages").glob("*.json") if (HERE / "content" / p.name).exists())
part = slugs[int(sys.argv[1]) - 1:int(sys.argv[2])] if len(sys.argv) == 3 else slugs


def one(slug):
    for script in ("build.py", "check.py"):
        r = subprocess.run([sys.executable, str(HERE / script), slug], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            return slug, (r.stdout + r.stderr).strip()
    return slug, ""


with ThreadPoolExecutor(3) as pool:
    rows = list(pool.map(one, part))
for slug, text in rows:
    if text:
        print(text)
print(f"{sum(not t for _, t in rows)}/{len(rows)} PASS (of {len(slugs)} pages)")
sys.exit(any(t for _, t in rows))
