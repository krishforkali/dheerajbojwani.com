"""python inventory.py <city folder> : match docx to image folders, report problems."""
import sys, re, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import docx_text
city = Path(sys.argv[1]); docs_dir = next(p for p in city.iterdir() if p.is_dir() and list(p.glob("*.docx")))
norm = lambda s: re.sub(r"[^a-z0-9]+", "", s.lower())
hosp_dirs = {norm(p.name): p for p in city.iterdir() if p.is_dir() and p != docs_dir and (p / "infra").exists() or (p.is_dir() and (p / "Doctor").exists())}
rows = []
for dx in sorted(docs_dir.glob("*.docx")):
    k = norm(dx.stem); hd = hosp_dirs.get(k)
    if not hd:
        cand = [v for kk, v in hosp_dirs.items() if kk in k or k in kk]
        hd = cand[0] if cand else None
    d = docx_text.read(dx)
    heads = [t for kd, t in d if kd == "H"]
    imgs = lambda sub: [f.name for f in (hd / sub).glob("*") if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".jfif")] if hd and (hd / sub).exists() else []
    rows.append({"doc": dx.name, "folder": hd.name if hd else None, "doctors": len(imgs("Doctor")), "infra": len(imgs("infra")), "paras": len(d), "headings": len(heads)})
for r in rows: print(r)
print("unmatched folders:", [v.name for v in hosp_dirs.values() if v.name not in {r["folder"] for r in rows}])
