"""Write many pages/<slug>.json files from one short text file (saves tokens). Every rule is checked before writing.

Usage:  python _procedures/tools/settings.py <file.txt>
Format, one block per page, blank line between pages:
    = <slug> | <short_name>
    pills: one; for; each; fact row
    hero: <alt>
    surgical: <alt> | <caption>
    before: <alt> | <caption>
    after: <alt> | <caption>
    1: <PDF step number> | <caption> | <alt>         (step pictures 1 to 4)
    erase before: .10 .05 .20 .12, .70 .05 .80 .12   (optional: stray words, as fractions left top right bottom)
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
key_missing = lambda text, start: not text.startswith(start)
blocks = [b.strip().splitlines() for b in re.split(r"\n\s*\n", Path(sys.argv[1]).read_text(encoding="utf-8")) if b.strip()]
ready, bad = [], []
for lines in blocks:
    slug, short = (x.strip() for x in lines[0].lstrip("= ").split("|"))
    cfg = {"publish": False, "short_name": short, "fact_pills": [], "images": {}, "step_shots": []}
    steps, erase, wrong = {}, {}, []
    for line in lines[1:]:
        key, text = (x.strip() for x in line.split(":", 1))
        parts = [x.strip() for x in text.split("|")]
        if key == "pills":
            cfg["fact_pills"] = [x.strip() for x in text.split(";")]
        elif key.startswith("erase "):
            erase[key[6:]] = [[float(v) for v in box.split()] for box in text.split(",")]
        elif key in "1234":
            steps[key] = parts
        else:
            cfg["images"][key] = {"alt": parts[0], **({"caption": parts[1]} if len(parts) > 1 else {})}
    for k in "1234":
        n, caption, alt = steps[k]
        cfg["images"][f"step-{k}"] = {"alt": alt}
        cfg["step_shots"].append({"first_step": int(n), "label": f"Step {n}", "caption": caption})
        if len(caption) > 45:
            wrong.append(f"step caption {k} is {len(caption)} characters")
    if erase:
        cfg["erase"] = erase
    if set(cfg["images"]) != {"hero", "surgical", "before", "after", "step-1", "step-2", "step-3", "step-4"}:
        wrong.append("picture lines missing")
    for k, start in (("surgical", ("Surgical view:", "Treatment view:")), ("before", "Before "), ("after", "After ")):
        c = cfg["images"].get(k, {}).get("caption", "")
        if key_missing(c, start) or len(c) > 90:
            wrong.append(f"{k} caption must start with '{start}' and have at most 90 characters ({len(c)})")
    wrong += [f"pill too long: {p}" for p in cfg["fact_pills"] if len(p) > 22]
    if [s["first_step"] for s in cfg["step_shots"]] != sorted(s["first_step"] for s in cfg["step_shots"]):
        wrong.append("step numbers go backwards")
    doc = HERE / "content" / f"{slug}.json"
    if doc.exists():
        facts = json.loads(doc.read_text(encoding="utf-8"))["sections"][1]["blocks"]
        rows = next(b for b in facts if b["t"] == "table")["rows"]
        if len(rows) != len(cfg["fact_pills"]):
            wrong.append(f"{len(cfg['fact_pills'])} pills for {len(rows)} fact rows")
        for row, pill in zip(rows, cfg["fact_pills"]):
            if set(re.findall(r"\d+", pill)) - set(re.findall(r"\d+", " ".join(row))):
                wrong.append(f"pill '{pill}': number is not in the row")
    else:
        wrong.append("unknown slug: run brief.py for this folder first")
    bad += [f"{slug}: {w}" for w in wrong]
    ready.append((slug, cfg))
if bad:
    sys.exit("Nothing written.\n  " + "\n  ".join(bad))
for slug, cfg in ready:
    (HERE / "pages" / f"{slug}.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{len(ready)} settings written")
