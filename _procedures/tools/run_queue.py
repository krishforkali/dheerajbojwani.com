"""Build and check many pages without waiting between batches of 10. Skips pages that already passed.

Usage:  python _procedures/tools/run_queue.py <first> <last>      (Neuro numbers; pages without settings are skipped)
Log:    _procedures/settings/queue.log   (one line per page: PASS or the problem)
"""
import glob, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
LOG = HERE / "settings" / "queue.log"
done = set(re.findall(r"^(Neuro_\d+).* PASS ", LOG.read_text(encoding="utf-8"), re.M)) if LOG.exists() else set()
todo = [n for n in range(int(sys.argv[1]), int(sys.argv[2]) + 1) if f"Neuro_{n:03d}" not in done]
for i in range(0, len(todo), 10):
    globs = [f"source/all the 212/Neuro_{n:03d}*" for n in todo[i:i + 10]]
    r = subprocess.run([sys.executable, "batch.py", *globs], cwd=HERE, capture_output=True, text=True, encoding="utf-8", errors="replace")
    lines = [re.sub(r"WARNING[^|]*\|", "", l) for l in (r.stdout + r.stderr).splitlines()]
    with LOG.open("a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(l[:400] for l in lines if " PASS " not in l), flush=True)
