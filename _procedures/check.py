"""Quality gate. A page is done only when this prints PASS.

Usage:  python _procedures/check.py [<slug> ...]
Checks: every sentence of the source is on the page, reference links, local files,
        duplicate ids, half-empty or uneven card rows, sideways scrolling at 320 / 375 / 768 / 1440 px (needs Chrome or Edge).
Missing images are listed as WAIT (not a failure) until you add them.
"""
import html, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parent / "site"
sys.path.insert(0, str(HERE))
from build import category, drop_staff_note  # noqa: E402


CITE = re.compile(r"\s*\[\d+(?:\s*[,–-]\s*\d+)*\]")   # owner: no bracket numbers on the page


def norm(t):
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"[^a-z0-9%]+", "", t.lower())


def source_strings(doc):
    for sec in doc["sections"]:
        for b in sec["blocks"]:
            if b["t"] == "table":
                for row in b["rows"]:
                    yield from row
            elif b["t"] == "h3":
                yield re.sub(r"^((?:Step|Stage|Phase) +\d+ *\W+|\d+\. *)", "", b["x"])
            elif not b["x"].startswith("["):
                yield drop_staff_note(b["x"]) if sec["n"] == 21 else b["x"]
    for r in doc["refs"]:
        yield r["text"]


def browser():
    for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              shutil.which("chrome"), shutil.which("chromium"), shutil.which("google-chrome")):
        if p and Path(p).exists():
            return p


def overflow(page, widths):
    """Load the page in one iframe per screen width and measure how wide it really gets. {width: (got, faults)}"""
    probe = page.with_name("_probe.html")
    probe.write_text(
        "".join(f'<iframe id="w{w}" src="index.html" style="width:{w}px;height:900px;border:0"></iframe>' for w in widths)
        + '<script>const R={},F=[...document.querySelectorAll("iframe")];'
        'for(const f of F)f.onload=()=>setTimeout(()=>{let d=f.contentDocument,w=d.documentElement.scrollWidth,bad=[];'
        'for(const e of d.querySelectorAll("main *")){const r=e.getBoundingClientRect();'
        'if(r.right>d.documentElement.clientWidth+1&&r.width>0&&!e.closest(".ds-tw,.ac-ftW"))'
        'bad.push(e.tagName+"."+e.getAttribute("class"))}'
        'for(const e of d.querySelectorAll(".ds-refs li,.sf-h3Txt h1,.ds-head h2,.ac-ft td"))'
        'if(e.clientWidth&&e.scrollWidth>e.clientWidth+2)bad.push("CUT-OFF "+e.textContent.slice(0,30))\n;'
        'if(d.documentElement.clientWidth>=700)'
        'for(const g of d.querySelectorAll(".ds-types,.ds-why,.ds-duo,.ds-journey,.ds-time,.ds-stats,.ds-trio")){'
        'const k=[...g.children].map(c=>c.getBoundingClientRect()).filter(r=>r.width);if(!k.length)continue;'
        'const top=Math.max(...k.map(r=>r.top)),end=Math.max(...k.filter(r=>r.top>top-5).map(r=>r.right));'
        'if(g.getBoundingClientRect().right-end>60)bad.push("GAP "+g.className+" in "+g.closest("section").id)}\n;'
        'if(d.documentElement.clientWidth>=700)'
        'for(const g of d.querySelectorAll(".ds-types,.ds-why,.ds-journey,#s11 .ds-duo,#s5 .ds-duo")){'
        'const rows={};if(!g.querySelector(".rm-cut"))continue;for(const i of g.children){const c=i.querySelector(".ds-card")||i,'
        'm=c.querySelector(".rm");if(!m||!m.querySelector(".rm-cut,p"))continue;'
        'const b=m.getBoundingClientRect().bottom;'
        '(rows[Math.round(i.getBoundingClientRect().top)]||=[]).push(b)}'
        'if(Object.values(rows).some(r=>Math.max(...r)-Math.min(...r)>8))bad.push("UNEVEN cards in "+g.closest("section").id)}\n;'
        'for(const b of d.querySelectorAll(".rm-cut:not(.rm-open)")){const cut=b.getBoundingClientRect().bottom;'
        'for(const q of b.querySelectorAll("p")){const r=q.getBoundingClientRect(),l=parseFloat(d.defaultView.getComputedStyle(q).lineHeight);'
        'if(r.top<cut-1&&r.bottom>cut+1){const x=(cut-r.top)%l;if(x>6&&x<l-6)bad.push("HALF LINE in "+(b.closest("section")||{}).id)}}}\n;'
        'if(d.documentElement.clientWidth>=1200)'
        'for(const h of d.querySelectorAll(".ds-head:not(.ds-head--c) h2,#facts h2"))'
        'if(h.offsetHeight>parseFloat(d.defaultView.getComputedStyle(h).lineHeight)*1.5)bad.push("TWO-LINE "+h.textContent.slice(0,40))\n;'
        'R[f.id]="W="+w+";"+bad.slice(0,4).join(",").replace(/[<>|]/g,"");'
        'if(Object.keys(R).length===F.length)document.title="ALL|"+F.map(f=>f.id+"|"+R[f.id]).join("|")},1500)</script>', encoding="utf-8")
    with tempfile.TemporaryDirectory() as profile:
        out = subprocess.run(
            [browser(), "--headless=new", "--disable-gpu", "--allow-file-access-from-files",
             f"--user-data-dir={profile}", "--window-size=1500,4000", "--virtual-time-budget=8000",
             "--dump-dom", probe.as_uri()],
            capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=90).stdout
    probe.unlink()
    m = re.search(r"<title>ALL\|(.*?)</title>", out, re.S)
    found = {int(w): (int(got), bad) for w, got, bad in re.findall(r"w(\d+)\|W=(\d+);([^|]*)", m[1])} if m else {}
    return {w: found.get(w, (None, "")) for w in widths}


def check(slug):
    doc = json.loads((HERE / "content" / f"{slug}.json").read_text(encoding="utf-8"))
    cfg_file = HERE / "pages" / f"{slug}.json"
    new = json.loads(cfg_file.read_text(encoding="utf-8")).get("advantages") if cfg_file.exists() else None
    if new:                                        # owner-approved wording replaces the PDF text
        for sec in doc["sections"]:
            if "advantages" in sec["title"].lower():
                sec["blocks"] = [{"t": "p", "x": x} for x in new]
    page = SITE / category(doc) / slug / "index.html"
    if not page.exists():
        return [f"page not built: {page}"], []
    text = page.read_text(encoding="utf-8")
    main = text[text.index("<main>"): text.index("</main>")]
    flat, fails, waits = norm(main), [], []

    missing = [s for s in source_strings(doc) if norm(CITE.sub("", s)) and norm(CITE.sub("", s)) not in flat]
    fails += [f"source text not on page: {s[:90]}" for s in missing[:8]]
    fails += [f"reference link missing: [{r['n']}]" for r in doc["refs"] if html.escape(r["url"]) not in main]
    for f in (HERE / "pages" / f"{slug}.json", HERE / "prompts" / "scenes" / f"{slug}.json"):
        if f.exists() and "TODO" in f.read_text(encoding="utf-8"):
            fails.append(f"unfilled TODO in {f.relative_to(HERE)}")
    if re.search(r"before (website )?publication", main, re.I):
        fails.append("staff note about publication is visible on the page")
    if re.search(r'<p class="ds-note">\s*</p>', main):
        fails.append("empty note on the page")
    if "{{" in text:
        fails.append("unfilled {{placeholder}} left in page")
    ids = re.findall(r'<(?!symbol)[a-z]+[^>]*? id="([^"]+)"', text)
    fails += [f"duplicate id: {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    for ref in sorted(set(re.findall(r'(?:src|href)="(\.\./\.\./[^"#?]+)', text))):
        if not (page.parent / ref).resolve().exists() and not ref.endswith((".php", "favicon.ico")):
            fails.append(f"broken file link: {ref}")
    for name in ("hero", "surgical", "before", "after", "step-1", "step-2", "step-3", "step-4"):
        if not (SITE / "assets" / "procedure" / slug / f"{name}.webp").exists():
            waits.append(name)
    if browser():
        for width, (got, bad) in overflow(page, (320, 375, 768, 1440)).items():
            if got is None:
                fails.append(f"could not measure width {width}px")
            elif got > width or bad:
                fails.append(f"layout problem at {width}px (page is {got}px) {bad}")
    else:
        fails.append("no Chrome/Edge found, mobile check skipped")
    return fails, waits


if __name__ == "__main__":
    slugs = sys.argv[1:] or [f.stem for f in sorted((HERE / "content").glob("*.json"))]
    failed = 0
    for slug in slugs:
        fails, waits = check(slug)
        print(("FAIL " if fails else "PASS ") + slug)
        for f in fails:
            print("     -", f)
        if waits:
            print("     WAIT images:", ", ".join(waits))
        failed += bool(fails)
    print(f"{len(slugs) - failed}/{len(slugs)} passed")
    sys.exit(1 if failed else 0)
