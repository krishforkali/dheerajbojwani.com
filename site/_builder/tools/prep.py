"""python prep.py <city folder> [city-name] : writes ../work/<key>.txt (full doc text), <key>-infra.jpg (numbered contact sheet) and manifest.json"""
import sys, re, json
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
import docx_text
IMG = (".jpg", ".jpeg", ".png", ".webp", ".jfif")
city = Path(sys.argv[1]); cname = sys.argv[2] if len(sys.argv) > 2 else city.name.title()
SUF = sys.argv[3] if len(sys.argv) > 3 else ""   # key suffix for cities after Mumbai, avoids key clashes
W = Path(__file__).parent.parent / "work"; W.mkdir(exist_ok=True)
docs_dir = next(p for p in city.iterdir() if p.is_dir() and list(p.glob("*.docx")))
norm = lambda s: re.sub(r"[^a-z0-9]+", "", s.lower())
slugify = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
folders = {norm(p.name): p for p in city.iterdir() if p.is_dir() and p != docs_dir}
man = []
for dx in sorted(docs_dir.glob("*.docx")):
    k = norm(dx.stem); hd = folders.get(k) or next((v for kk, v in folders.items() if kk in k or k in kk), None)
    base = re.sub(r"_?(mumbai|international|patients|2026|hospital)_?", " ", dx.stem, flags=re.I) if False else dx.stem
    key = slugify(re.sub(r",?\s*" + cname + r".*$", "", dx.stem, flags=re.I) or dx.stem)
    key = re.sub(r"-(max-hospital-)?international-patients-2026$", "", key)
    slug = key + ("" if cname.lower().split()[0] in key else "-" + slugify(cname)) + "-india"
    key = key + SUF
    text = "\n".join(("[TABLE ROW] " if kd == "T" else "") + t for kd, t in docx_text.read(dx))
    (W / f"{key}.txt").write_text(text, encoding="utf-8")
    ddir = next((hd / n for n in ("Doctor", "Doctors", "Doctos") if hd and (hd / n).exists()), None)
    docs = []
    if ddir:
        for f in sorted(ddir.iterdir()):
            if f.suffix.lower() in IMG:
                try: docs.append({"file": f.name, "size": list(Image.open(f).size)})
                except Exception: docs.append({"file": f.name, "size": None})
    infra = []
    idir = next((hd / n for n in ("infra", "infraa", "Infra") if hd and (hd / n).exists()), None)
    if idir:
        for f in sorted(idir.iterdir(), key=lambda p: p.name):
            if f.suffix.lower() in IMG and not f.name.startswith("Dr."):
                try: infra.append({"file": f.name, "rel": idir.name + "/" + f.name, "size": list(Image.open(f).size)})
                except Exception: pass
    m_infra_dir = idir
    man.append({"key": key, "slug": slug, "doc": dx.name, "folder": str(hd) if hd else None, "doctors_dir": ddir.name if ddir else None,
                "doctors": docs, "infra": infra, "chars": len(text), "_idir": str(idir) if idir else None})

# supplement thin infra folders with matching "Gallery Photos/<City>" photos, then draw contact sheets
GAL = city.parent / "Gallery Photos" / city.name.title()
if GAL.exists():
    toks = lambda t: [w for w in re.findall(r"[a-z]+", t.lower()) if w not in ("hospital", "hospitals", "research", "centre", "center", "and", "the")]
    for g in [p for p in GAL.iterdir() if p.is_dir()]:
        gt = toks(g.name)
        cands = [m for m in man if m["key"].startswith(gt[0])] if gt else []
        if len(cands) > 1: cands = [m for m in cands if any(t in m["key"] for t in gt[1:])]
        if len(cands) != 1: print("gallery not matched:", g.name); continue
        for f in sorted(g.iterdir()):
            if f.suffix.lower() in IMG:
                cands[0]["infra"].append({"file": f"gallery-{f.name}", "rel": "../../Gallery Photos/" + city.name.title() + "/" + g.name + "/" + f.name, "size": list(Image.open(f).size)})
for m in man:
    if not m["infra"]: continue
    base = Path(m["folder"])
    n = len(m["infra"]); cols = min(6, n); rows = (n + cols - 1) // cols; tw, th = 210, 280
    S = Image.new("RGB", (tw * cols, th * rows), "white")
    for i, it in enumerate(m["infra"]):
        im = Image.open((base / it["rel"]).resolve()).convert("RGB"); im.thumbnail((tw, th - 18))
        c = Image.new("RGB", (tw, th), "white"); c.paste(im, ((tw - im.width) // 2, 18)); d = ImageDraw.Draw(c)
        d.rectangle((0, 0, tw, 16), fill="black"); d.text((3, 2), f"{i+1}  {it['size'][0]}x{it['size'][1]}", fill="white")
        S.paste(c, ((i % cols) * tw, (i // cols) * th))
    S.save(W / f"{m['key']}-infra.jpg", quality=70)
# hospitals with no doctor photos: look for misfiled "Dr. ..." photos in other hospitals' infra folders whose names appear in this hospital's document
for m in man:
    if m["doctors"] or not m["folder"]: continue
    txt = (W / f"{m['key']}.txt").read_text(encoding="utf-8")
    for o in man:
        if o is m or not o["folder"]: continue
        idir = Path(o["folder"]) / "infra"
        hits = [f for f in idir.iterdir() if f.name.startswith("Dr.") and f.suffix.lower() in IMG and txt.count(f.stem) >= 2] if idir.exists() else []
        if len(hits) >= 3:
            m["doctors_dir"] = str(idir); m["doctors_misfiled_in"] = o["key"]
            m["doctors"] = [{"file": f.name, "size": list(Image.open(f).size)} for f in sorted(hits)]
(W / f"manifest-{slugify(cname)}.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
for m in man: print(m["key"], "|", m["slug"], "| doctors", len(m["doctors"]), "| infra", len(m["infra"]), "| chars", m["chars"])
