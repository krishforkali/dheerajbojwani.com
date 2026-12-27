"""Turn a procedure PDF into structured JSON. Text is copied, never rewritten.

Usage:  python _procedures/tools/parse.py <file.pdf> [<file.pdf> ...]
        python _procedures/tools/parse.py _procedures/source/*.pdf
Writes  _procedures/content/<slug>.json
"""
import glob, hashlib, json, re, sys, tempfile
from pathlib import Path
import pymupdf

OUT = Path(__file__).resolve().parents[1] / "content"
HEADER_Y, FOOTER_Y = 50, 805          # running header / footer
TITLE_PT, SECTION_PT, SUB_PT = 15, 11.5, 9.45


def squash(t):
    t = re.sub(r"\s+", " ", (t or "").replace("­", "")).strip()
    return re.sub(r"(\w)- (?=\w)", r"\1-", t)


def inside(box, rects):
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    return any(r[0] <= cx <= r[2] and r[1] <= cy <= r[3] for r in rects)


def table_rows(page, table):
    """Rebuild rows from line spacing: a wrapped cell must stay ONE row."""
    edges = sorted({round(c[0]) for row in table.rows for c in row.cells if c})
    lines = []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            if inside(line["bbox"], [table.bbox]):
                col = max(0, sum(line["bbox"][0] >= e - 3 for e in edges) - 1)
                text = "".join(s["text"] for s in line["spans"])
                lines.append((line["bbox"][1], col, line["bbox"][0], text, line["spans"][0]["size"]))
    rows, last = [], None
    for y, col, _, text, size in sorted(lines, key=lambda l: (round(l[0]), l[2])):
        if last is None or y - last > size * 1.75:
            rows.append([""] * len(edges))
        rows[-1][col] += " " + text
        last = y
    return [[squash(c) for c in row] for row in rows]


def read(pdf):
    """Return a flat, ordered list of (kind, text) / ('table', rows) and the links."""
    doc = pymupdf.open(pdf)
    items, links = [], []
    for page in doc:
        tables = page.find_tables().tables
        rects = [t.bbox for t in tables]
        found = [(r[1], "table", table_rows(page, t)) for t, r in zip(tables, rects)]
        for block in page.get_text("dict")["blocks"]:
            run = None                                  # [y, kind, text]
            tops = [l["bbox"][1] for l in block.get("lines", []) if "".join(s["text"] for s in l["spans"]).strip()]
            steps = [b - a for a, b in zip(tops, tops[1:]) if b - a > 4]
            pitch, last_y = min(steps) if len(steps) > 1 else 0, None      # normal line distance in this block
            for line in block.get("lines", []):
                box = line["bbox"]
                if box[1] < HEADER_Y or box[1] > FOOTER_Y or inside(box, rects):
                    continue
                text = "".join(s["text"] for s in line["spans"]).strip()
                if not text:
                    continue
                span = line["spans"][0]
                size, bold = span["size"], "Bold" in span["font"]
                rest = ""
                if bold and SUB_PT <= size < SECTION_PT:             # "Heading. Text on the same line"
                    plain = next((i for i, s in enumerate(line["spans"]) if s["text"].strip() and "Bold" not in s["font"]), None)
                    if plain:
                        text = "".join(s["text"] for s in line["spans"][:plain]).strip().rstrip(".:")
                        rest = "".join(s["text"] for s in line["spans"][plain:]).strip()
                        rest = rest[:1].upper() + rest[1:]             # "Heading: text" now starts its own line
                kind = ("title" if size >= TITLE_PT else
                        "section" if bold and size >= SECTION_PT else
                        "sub" if bold and size >= SUB_PT else "p")
                new_ref = kind == "p" and re.match(r"\[\d+\]", text)
                if (kind == "p" and pitch and last_y is not None and box[1] - last_y > max(pitch * 1.2, pitch + 2)
                        and run and re.search(r"[.?!:\]]$", run[2])):
                    new_ref = True                       # a little extra space: a new paragraph (Neuro_125 to 130, 189)
                last_y = box[1]
                if run and run[1] == kind and not new_ref:
                    run[2] += " " + text
                else:
                    if run:
                        found.append(tuple(run))
                    run = [box[1], kind, text]
                if rest:
                    found.append(tuple(run))
                    run = [box[1] + .1, "p", rest]
            if run:
                found.append(tuple(run))
        for y, kind, val in sorted(found, key=lambda f: f[0]):
            items.append((kind, val if kind == "table" else squash(val)))
        links += [l["uri"] for l in sorted(page.get_links(), key=lambda l: (l["from"].y0, l["from"].x0))
                  if l.get("uri") and l["from"].y0 < FOOTER_Y]      # not the website link in the page footer (Neuro_192)
    seen = []
    for u in links:                                     # a link wrapped over 2 lines appears twice
        if not seen or seen[-1] != u:
            seen.append(u)
    return items, seen


def parse(pdf):
    """Reading a PDF is slow (table search), so the result is kept until the PDF or this script changes."""
    key = hashlib.md5(Path(pdf).read_bytes() + Path(__file__).read_bytes() + pymupdf.VersionBind.encode()).hexdigest()
    kept = Path(tempfile.gettempdir()) / "procedure-pdf" / f"{key}.json"
    if kept.exists():
        return tuple(json.loads(kept.read_text(encoding="utf-8")))
    result = parse_now(pdf)
    kept.parent.mkdir(exist_ok=True)
    kept.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    return result


def parse_now(pdf):
    items, links = read(pdf)
    doc = {"source": Path(pdf).name, "series": "", "title": "", "subtitle": "", "sections": []}
    sec = None
    for kind, val in items:
        if kind == "title":
            doc["title"] = squash(doc["title"] + " " + val)
            continue
        m = kind == "section" and re.match(r"(\d+)\.\s+(.*)", val)
        if m:
            sec = {"n": int(m[1]), "title": m[2], "blocks": []}
            doc["sections"].append(sec)
            continue
        if sec is None:
            if "SERIES" in val:
                doc["series"] = val
            elif kind == "p":
                doc["subtitle"] = val
            continue
        blocks = sec["blocks"]
        prev = blocks[-1] if blocks else None
        if kind == "section":                           # second line of a wrapped heading
            sec["title"] += " " + val
        elif kind == "table":
            head, rows = val[0], val[1:]
            if prev and prev["t"] == "table" and prev["head"] == head:
                prev["rows"] += rows                    # table continued on the next page
            else:
                blocks.append({"t": "table", "head": head, "rows": rows})
        elif kind == "sub":
            blocks.append({"t": "h3", "x": val})
        elif (prev and prev["t"] == "p" and not re.search(r"[.?!:\]]$", prev["x"])
              and not val.startswith("[")):
            prev["x"] += " " + val                      # paragraph split by a page break
        else:
            blocks.append({"t": "p", "x": val})

    # SEO block and references get their own keys.
    doc["seo"], doc["refs"] = {}, []
    for s in list(doc["sections"]):
        title = s["title"].lower()
        if title.startswith("seo"):
            for b, after in zip(s["blocks"], s["blocks"][1:]):   # third PDF style: bold "Meta title:" then the text (Neuro_180 to 182)
                if b["t"] == "h3" and after["t"] == "p":
                    doc["seo"][b["x"].strip(" :")] = after["x"].strip()
            for b in s["blocks"]:
                if b["t"] == "table":
                    doc["seo"].update({r[0]: r[1] for r in b["rows"]})
                else:                                   # second PDF style: "Meta title: ..." as plain lines
                    keys = ("Meta title|H1|URL slug|Primary keyword|Secondary keywords?|Search intent|Meta description|"
                            "Suggested schema|Image alt text|Canonical URL")
                    bits = re.split(rf"(?:^|\s)({keys}):\s", b["x"])
                    doc["seo"].update({k: v.strip() for k, v in zip(bits[1::2], bits[2::2])})
            doc["sections"].remove(s)
        elif "references" in title:
            joined = " ".join(b.get("x", "") for b in s["blocks"])
            if s["blocks"] and not re.search(r"(^|\s)\[1\]", joined):    # second PDF style: "1. Author. Title."
                at, want, found = 0, 1, []
                while (m := re.search(rf"(?:^|\s){want}\. (?=\S)", joined[at:])):
                    found.append(at + m.end())
                    at, want = at + m.end(), want + 1
                for i, start in enumerate(found):
                    end = found[i + 1] - len(f" {i + 2}. ") if i + 1 < len(found) else None
                    doc["refs"].append({"n": i + 1, "text": joined[start:end].strip()})
                s["blocks"] = []
            for b in s["blocks"]:
                text = re.sub(r"\s*View (?:reference|source)\s*", " ", b.get("x", "")).strip()
                m = re.match(r"\[(\d+)\]\s*(.*)", text)
                if m:
                    doc["refs"].append({"n": int(m[1]), "text": m[2]})
            s["blocks"] = []
    for i, ref in enumerate(doc["refs"]):
        ref["url"] = links[i] if i < len(links) else ""

    problems = []
    nums = [s["n"] for s in doc["sections"]]
    if nums != list(range(1, len(nums) + 1)):
        problems.append(f"section numbers not continuous: {nums}")
    if len(doc["refs"]) != len(links):
        problems.append(f"{len(doc['refs'])} references but {len(links)} links")
    for key in ("Meta title", "URL slug", "Meta description", "H1"):
        if key not in doc["seo"]:
            problems.append(f"SEO field missing: {key}")
    return doc, problems


def main(args):
    files = [f for a in args for f in (glob.glob(a) or [a])]
    if not files:
        sys.exit(__doc__)
    OUT.mkdir(exist_ok=True)
    bad = 0
    for f in files:
        doc, problems = parse(f)
        slug = doc["seo"].get("URL slug", "").strip("/ ").split("/")[-1] or Path(f).stem.lower()
        slug = slug.replace(" ", "")
        (OUT / f"{slug}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{'CHECK' if problems else 'OK   '} {slug}: {len(doc['sections'])} sections, "
              f"{len(doc['refs'])} refs")
        for p in problems:
            print("      -", p)
        bad += bool(problems)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
