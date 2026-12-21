"""Create hospitals/<key>.json skeletons (images, doctors list, paths) from work/manifest.json + chosen photo indices (1-based, contact-sheet order)."""
import json, sys
from pathlib import Path
H = Path(__file__).parent.parent
CITY = sys.argv[1] if len(sys.argv) > 1 else "Mumbai"
CS = CITY.lower().replace(" ", "-")
man = {m["key"]: m for m in json.load(open(H / "work" / f"manifest-{CS}.json", encoding="utf-8"))}
# key: (hero, about, [slides]) - indices read off the numbered contact sheets
SEL = json.load(open(H / "work" / f"selections-{CS}.json", encoding="utf-8"))
for key, (hero, about, slides) in SEL.items():
    if (H / "hospitals" / f"{key}.json").exists() and "--force" not in sys.argv: continue
    m = man[key]; inf = m["infra"]; f = lambda i: inf[i - 1].get("rel", "infra/" + inf[i - 1]["file"])
    d = {"slug": m["slug"], "src": m["folder"].replace("\\", "/"), "city": CITY, "doctors_dir": m["doctors_dir"].replace("\\", "/"),
         "images": {"hero": {"file": f(hero), "focus": 0.3}, "about": {"file": f(about), "focus": 0.5},
                    "slides": [{"file": f(i), "focus": 0.4, "alt": ""} for i in slides]},
         "featured_count": 2, "circle_count": 6, "doctor_role": "Consultant", "profile_url": "",
         "_photo_names": [x["file"].rsplit(".", 1)[0] for x in m["doctors"]]}
    (H / "hospitals" / f"{key}.json").write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
    print(key, d["slug"], len(d["_photo_names"]))
