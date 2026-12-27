"""PDF + Gemini's files -> finished page, with no AI model needed.

Usage:  python _procedures/make.py "path/to/Content.pdf"
1st run: reads the PDF and creates _procedures/incoming/<slug>/
Put there: 1.png ... 8.png and page.json (both from Gemini, see GEMINI-PROMPT.md)
2nd run (same command): builds and checks the page.

Or give one labelled folder that already holds the PDF and its pictures (ONE poster PNG with 8 numbered
panels, or 1.png ... 8.png), and page.json:
        python _procedures/make.py "_procedures/source/<folder>"
page.json is not needed when _procedures/pages/<slug>.json exists. Missing pictures show "Image coming soon".
"""
import json, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "tools"))
from parse import parse  # noqa: E402
sys.path.insert(0, str(HERE))
from build import category  # noqa: E402


SLOTS = ("hero", "surgical", "before", "after", "step-1", "step-2", "step-3", "step-4")


def run(script, *args):
    return subprocess.run([sys.executable, str(HERE / script), *map(str, args)]).returncode


def page_problems(cfg, doc):
    """Gemini writes the short labels, so verify them against the document."""
    facts = next(s for s in doc["sections"] if "facts" in s["title"].lower())
    rows = next(b for b in facts["blocks"] if b["t"] == "table")["rows"]
    pills, out = cfg.get("fact_pills", []), []
    if len(pills) != len(rows):
        return [f"fact_pills has {len(pills)} items, the facts table has {len(rows)} rows"]
    for row, pill in zip(rows, pills):
        extra = set(re.findall(r"\d+", pill)) - set(re.findall(r"\d+", " ".join(row)))
        if extra or len(pill) > 24:
            out.append(f"label '{pill}' for '{row[0]}': " + ("number not in the document" if extra else "too long"))
    for key in ("short_name", "images", "step_shots"):
        if key not in cfg:
            out.append(f"missing key: {key}")
    missing = {"hero", "surgical", "before", "after", "step-1", "step-2", "step-3", "step-4"} - set(cfg.get("images", {}))
    if missing:
        out.append(f"images text missing for: {', '.join(sorted(missing))}")
    if len(cfg.get("step_shots", [])) != 4:
        out.append("step_shots must have exactly 4 items")
    return out


def main(pdf):
    folder = Path(pdf) if Path(pdf).is_dir() else None
    if folder:
        pdfs = list(folder.glob("*.pdf"))
        if len(pdfs) != 1:
            sys.exit(f"{folder} must hold exactly one PDF, found {len(pdfs)}")
        pdf = pdfs[0]
    doc, problems = parse(pdf)
    if problems:
        sys.exit("The PDF did not read cleanly. Ask Claude.\n  " + "\n  ".join(problems))
    slug = doc["seo"]["URL slug"].strip("/ ").split("/")[-1].replace(" ", "")
    (HERE / "content").mkdir(exist_ok=True)
    (HERE / "content" / f"{slug}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    inbox = folder or HERE / "incoming" / slug
    inbox.mkdir(parents=True, exist_ok=True)
    config = HERE / "pages" / f"{slug}.json"
    given = inbox / "page.json"
    if given.exists() and not config.exists():               # checked settings win over an older page.json
        text = given.read_text(encoding="utf-8-sig").strip()
        text = text[text.find("{"): text.rfind("}") + 1]                # ignore ``` fences
        try:
            cfg = json.loads(text)
        except ValueError as e:
            sys.exit(f"{given} is not valid JSON ({e}). Ask Gemini to send it again.")
        issues = page_problems(cfg, doc)
        if issues:
            sys.exit("page.json needs fixing (paste this to Gemini):\n  " + "\n  ".join(issues))
        cfg["publish"] = False
        config.write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    elif not config.exists():
        sys.exit(f"Now put 1.png ... 8.png and page.json into:\n  {inbox}\nthen run the same command again.")
    pictures = inbox
    poster = [f for f in inbox.glob("*.png") if not f.stem.isdigit() and f.stem not in SLOTS]
    if len(poster) == 1 and not (inbox / "1.png").exists():
        pictures = inbox / "cut"
        if run("tools/cut_poster.py", poster[0], pictures):
            sys.exit(f"The poster could not be cut: {poster[0].name}")
    run("tools/prepare_images.py", slug, pictures)
    if run("build.py", slug) or run("check.py", slug):
        sys.exit("Not finished. Ask Claude and paste the lines above.")
    print(f"\nPage: site/{category(doc)}/{slug}/index.html  (open it and look before publishing)")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
