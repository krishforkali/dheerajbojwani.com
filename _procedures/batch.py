"""Build and check many labelled folders, 3 at a time. Prints one line per page.

Usage:  python _procedures/batch.py "_procedures/source/Neuro_01*" ...     (folders or patterns)
"""
import glob, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent


def one(folder):
    r = subprocess.run([sys.executable, str(HERE / "make.py"), folder], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    lines = [l for l in (r.stdout + r.stderr).splitlines()
             if l.strip() and not l.strip().startswith(("saved:", "built", "1/1", "Page:"))]
    return r.returncode, folder, lines


folders = sorted({f for a in sys.argv[1:] for f in glob.glob(a) if Path(f).is_dir()})
if not folders:
    sys.exit(__doc__)
bad = 0
with ThreadPoolExecutor(3) as pool:
    for code, folder, lines in pool.map(one, folders):
        bad += bool(code)
        print(Path(folder).name, "->", " | ".join(lines), flush=True)
print(f"{len(folders) - bad}/{len(folders)} finished")
sys.exit(bool(bad))
