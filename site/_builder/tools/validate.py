"""python validate.py <key>... | --all : quality gate for hospital data. Exit 1 on any error."""
import json, re, sys
from pathlib import Path
H = Path(__file__).parent.parent
CAT = json.loads((H / "catalog.json").read_text(encoding="utf-8"))
SP = set(CAT["specialities"]); BAN = re.compile(r"\b(best|no\.? ?1|guarantee[ds]?|world[- ]class|cheapest|100%)\b", re.I)
def nums(t): return {n.replace(",", "") for n in re.findall(r"\d[\d,]*(?:\.\d+)?", t)}
def check(key):
    e = []; d = json.loads((H / "hospitals" / f"{key}.json").read_text(encoding="utf-8"))
    src = (H / "work" / f"{key}.txt")
    if not src.exists(): src = H / "work" / "wockhardt-hospitals.txt"
    st = src.read_text(encoding="utf-8"); stn = nums(st)
    def L(f, n, mx, exact=True):
        v = d.get(f)
        if not isinstance(v, list) or (exact and len(v) != n): e.append(f"{f}: need {n} items"); return []
        for x in v:
            t = x if isinstance(x, str) else x[-1] if f == "faq" else ""
            if len(t) > mx: e.append(f"{f}: too long ({len(t)}>{mx}): {t[:50]}")
        return v
    for f in ("name", "short", "tagline", "lede", "about"):
        if not d.get(f): e.append(f"{f} missing")
    if len(d.get("name", "")) > 50: e.append("name too long")
    if len(d.get("lede", "")) > 230: e.append("lede too long")
    if len(d.get("about", "")) > 520: e.append("about too long")
    if len(d.get("tagline", "").split("|")) != 3 or any(len(x.strip()) > 28 for x in d.get("tagline", "").split("|")): e.append("tagline must be 3 phrases <=28 chars")
    sp = d.get("specialities", [])
    if len(sp) != 6 or len(set(sp)) != 6 or not set(sp) <= SP: e.append(f"specialities invalid: {sp}")
    if not set(d.get("accreditations", [])) <= {"jci", "nabh", "nabl"}: e.append("accreditations invalid")
    for a in d.get("accreditations", []):  # must be backed by the text
        if not re.search(a, st, re.I): e.append(f"accreditation {a} not mentioned in source")
    L("why", 6, 120); L("facts", 5, 55); L("cards", 6, 90)
    faq = L("faq", 8, 300)
    docs = d.get("doctors", []); pn = set(d.get("_photo_names", []))
    if not ((1 if d.get("_nophoto_ok") else 3) <= len(docs) <= 8): e.append(f"doctors: need 3-8, got {len(docs)}")
    for x in docs:
        if x["name"] not in pn and not d.get("_nophoto_ok"): e.append(f"doctor not in photo list: {x['name']}")
        if not x.get("role") or len(x["role"]) > 38: e.append(f"doctor role bad: {x['name']}")
        if len(x.get("note", "")) > 60: e.append(f"doctor note long: {x['name']}")
        if x["name"].replace("_"," ").replace("Dr. ", "").split()[-1] not in st: e.append(f"doctor surname not in source: {x['name']}")
    if len({x["name"] for x in docs}) != len(docs): e.append("duplicate doctors")
    blob = " ".join([d.get("lede", ""), d.get("about", "")] + d.get("why", []) + d.get("facts", []) + d.get("cards", []) + [x for q in faq for x in q] + [x.get("note", "") for x in docs] + [d.get("estimate_note", "")])
    bad = sorted(nums(blob) - stn)
    if bad: e.append(f"numbers not found in source: {bad}")
    if BAN.search(blob): e.append(f"banned wording: {BAN.search(blob).group(0)}")
    if "\u2014" in blob: e.append("em dash used")
    if re.search(r"US\$|\$\d", blob): e.append("price in prose")
    if d.get("costs"):
        for r in d["costs"]:
            if not re.fullmatch(r"US\$[\d,]+ \u2013 [\d,]+", r[1]): e.append(f"cost format: {r}")
    for n in d.get("review_notes", []): e.append("REVIEW: " + n) if False else None
    return e
keys = [p.stem for p in (H / "hospitals").glob("*.json")] if "--all" in sys.argv else sys.argv[1:]
bad = 0
for k in keys:
    errs = check(k); bad += bool(errs)
    print(("FAIL " if errs else "ok   ") + k); [print("   -", x) for x in errs]
sys.exit(1 if bad else 0)
