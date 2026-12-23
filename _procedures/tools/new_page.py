"""Create the two files a new page needs, with TODO blanks to fill.

Usage:  python _procedures/tools/new_page.py <slug>   (after parse.py)
Creates pages/<slug>.json and prompts/scenes/<slug>.json. Never overwrites.
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
NAMES = ("hero", "surgical", "before", "after", "step-1", "step-2", "step-3", "step-4")


def save(path, data):
    if path.exists():
        return print("kept existing", path.relative_to(HERE))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    print("created", path.relative_to(HERE))


def main(slug):
    doc = json.loads((HERE / "content" / f"{slug}.json").read_text(encoding="utf-8"))
    facts = next(s for s in doc["sections"] if "facts" in s["title"].lower())
    rows = next(b for b in facts["blocks"] if b["t"] == "table")["rows"]
    steps = [b["x"] for s in doc["sections"] if "performed" in s["title"].lower()
             for b in s["blocks"] if b["t"] == "h3"]
    images = {n: {"alt": "TODO describe the picture in one sentence"} for n in NAMES}
    images["surgical"]["caption"] = "TODO one sentence"
    images["before"]["caption"] = "Before surgery: TODO"
    images["after"]["caption"] = "After surgery: TODO"
    short = re.sub(r" (Surgery )?in India.*$", "", doc["title"])
    save(HERE / "pages" / f"{slug}.json", {
        "publish": False,
        "short_name": short,
        "_fact_rows_for_reference": [f"{r[0]}: {r[1]}" for r in rows],
        "fact_pills": ["TODO"] * len(rows),
        "_steps_for_reference": steps,
        "images": images,
        "step_shots": [{"first_step": n, "label": f"Step {n}", "caption": "TODO"} for n in (2, 3, 4, 5)],
    })
    save(HERE / "prompts" / "scenes" / f"{slug}.json",
         {n: ({"scene": "TODO", "labels": ["TODO"], "checks": ["TODO"]} if n in ("surgical", "before", "after")
              else {"scene": "TODO", "checks": ["TODO"]}) for n in NAMES})


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
