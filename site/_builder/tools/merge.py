"""python merge.py <key>... : merge work/content/<key>.json into hospitals/<key>.json"""
import json, sys
from pathlib import Path
H = Path(__file__).parent.parent
for key in sys.argv[1:]:
    sk = json.loads((H / "hospitals" / f"{key}.json").read_text(encoding="utf-8"))
    c = json.loads((H / "work" / "content" / f"{key}.json").read_text(encoding="utf-8"))
    sk.update({k: v for k, v in c.items() if k != "costs" or v})
    for i, s in enumerate(sk["images"]["slides"]): s["alt"] = f"{sk['name']}, photo {i+1}"
    sk["featured_count"] = 2; sk["circle_count"] = min(6, len(sk["doctors"]))
    (H / "hospitals" / f"{key}.json").write_text(json.dumps(sk, indent=2, ensure_ascii=False), encoding="utf-8")
    print("merged", key)
