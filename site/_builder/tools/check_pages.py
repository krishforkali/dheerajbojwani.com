"""python tools/check_pages.py [slug...]   (run from site/_builder)
Checks every hospital page in all-live-links.html against the ideal page
dr-l-h-hiranandani-hospital-mumbai-india: sections, order, counts, images, costs, doctors, links."""
import re, sys, json, html, hashlib, collections, pathlib
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import fixes

SITE = pathlib.Path(__file__).resolve().parents[2]
IDEAL = "dr-l-h-hiranandani-hospital-mumbai-india"

# heading that identifies each section, in the order of the ideal page
SECTIONS = [("Trust and Overview", r'id="about"'), ("Overview services", r'class="facts svc-facts'), ("Medical Specialities", r'id="specialities"'),
            ("Why Choose", r'aria-labelledby="why-title"'), ("Intl Patient Services", r'aria-labelledby="svc-title"'), ("Patient Journey", r'aria-labelledby="jr-title"'),
            ("International Patients", r'aria-labelledby="world-title"'), ("Treatment Cost", r'id="cost"'), ("Specialists + Doctors", r'id="surgeons"'),
            ("Case Studies", r'id="stories"'), ("Planning CTA", r'class="cta-band'), ("Images of hospital", r'class="photos"'), ("FAQ", r'id="faq"')]

def section(s, marker):
    m = re.search(r"<section\b[^>]*" + marker + r"[^>]*>.*?</section>", s, re.S)
    return (m.start(), m.group(0)) if m else (None, "")

def imgs(block):
    return re.findall(r'<img\b[^>]*\bsrc="([^"]+)"', block)

def check(slug):
    f = SITE / slug / "index.html"
    if not f.exists(): return ["page file missing"]
    s = f.read_text(encoding="utf-8")
    e = []; sec = {}; pos = []
    for name, marker in SECTIONS:
        p, b = section(s, marker); sec[name] = b
        if p is None: e.append(f"section missing: {name}")
        else: pos.append((p, name))
    want = [n for n, _ in SECTIONS if sec[n]]
    if [n for _, n in sorted(pos)] != want: e.append("section order differs: " + " > ".join(n for _, n in sorted(pos)))

    def count(name, rx, lo, hi, what):
        if not sec[name]: return
        n = len(re.findall(rx, sec[name], re.S))
        if not lo <= n <= hi: e.append(f"{what}: {n} (need {lo}" + ("" if lo == hi else f"-{hi}" if hi < 99 else "+") + ")")

    count("Trust and Overview", r"<img\b", 1, 1, "overview image")
    count("Overview services", r'class="fact\b', 7, 7, "overview boxes")
    count("Medical Specialities", r"<li><figure><img", 6, 6, "speciality images")
    count("Why Choose", r"<li>", 6, 6, "why-choose points")
    count("Intl Patient Services", r"<article", 6, 6, "service cards")
    count("Patient Journey", r"<li\b", 6, 6, "journey steps")
    count("International Patients", r"<img\b", 1, 1, "international image")
    count("Treatment Cost", r"<tr><th scope=\"row\">", 5, 5, "cost rows")
    count("Specialists + Doctors", r'class="doc-card"', 2, 2, "specialist cards")
    count("Specialists + Doctors", r'class="doc-c"', 4, 6, "doctor circles")
    count("Case Studies", r"<article|<li", 3, 99, "case studies")
    count("Images of hospital", r'class="slide"', 4, 99, "hospital photos")
    count("FAQ", r"<details", 8, 8, "FAQ questions")

    for row in re.findall(r'<tr><th scope="row">.*?</th><td>(.*?)</td></tr>', sec["Treatment Cost"]):
        m = re.fullmatch(r"US\$([\d,]+) – ([\d,]+)", html.unescape(row))
        if not m or int(m[1].replace(",", "")) >= int(m[2].replace(",", "")): e.append(f"bad cost range: {row}")
    rows = re.findall(r'<tr><th scope="row">(.*?)</th>', sec["Treatment Cost"])
    if len(rows) != len(set(rows)): e.append("treatment listed twice")
    names = re.findall(r'class="doc-card">.*?<h3>(.*?)</h3>', sec["Specialists + Doctors"], re.S) + re.findall(r'class="doc-c">.*?<b>(.*?)</b>', sec["Specialists + Doctors"], re.S)
    if len(names) != len(set(names)): e.append("doctor listed twice")
    if sec["Specialists + Doctors"]:
        if not re.search(r"Best [^<]*(Surgeon|Specialists)", sec["Specialists + Doctors"]): e.append("specialist heading missing")
        if "Best Doctors in" not in re.sub(r"<[^>]+>", "", sec["Specialists + Doctors"]): e.append("doctors heading missing")

    # images: exist, open, big enough, described, not repeated
    seen = {}
    for name in ("Trust and Overview", "Medical Specialities", "International Patients", "Images of hospital", "Specialists + Doctors"):
        for u in imgs(sec[name]):
            p = SITE / u.lstrip("/") if u.startswith("/") else SITE / slug / u
            if not p.exists(): e.append(f"image missing: {u}"); continue
            with Image.open(p) as im: w = im.width
            if name in ("Medical Specialities", "Images of hospital") and w < 500: e.append(f"low resolution: {u} ({w}px wide)")
            if name != "Specialists + Doctors":
                h = hashlib.md5(p.read_bytes()).hexdigest()
                if name != "Images of hospital" and h in seen and seen[h] != u: e.append(f"same picture twice: {seen[h]} and {u}")
                seen[h] = u
    shots = [SITE / slug / u for u in imgs(sec["Images of hospital"])]
    for i, a in enumerate(shots):
        for b in shots[:i]:
            if a.exists() and b.exists() and fixes.same_photo(a, b): e.append(f"gallery photo repeated: {b.name} and {a.name}")
    if re.search(r'<img(?![^>]*\balt=)[^>]*>', s): e.append("image without description")

    # page head, text, links
    if s.count("<h1") != 1: e.append("page needs exactly one main heading")
    if not re.search(r"<title>[^<]{20,}</title>", s): e.append("title missing")
    if not re.search(r'name="description" content="[^"]{60,}', s): e.append("search description missing")
    for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try: json.loads(j)
        except Exception: e.append("broken structured data")
    body = re.sub(r"<(script|style|svg)\b.*?</\1>|<!--.*?-->", " ", s, flags=re.S)
    text = html.unescape(re.sub(r"<[^>]+>", "\n", body))
    for label, rx in [("unfilled placeholder", r"\{\{|\bundefined\b|lorem ipsum"), ("research-note wording", r"(?i)\b(this guide|the document|official website states|source document)\b"),
                      ("broken characters", r"Ã|â€|�"), ("doubled word", r"\b([A-Za-z]{4,}) \1\b")]:
        m = re.search(rx, text)
        if m: e.append(f"{label}: ...{text[max(0, m.start() - 30):m.end() + 30]!r}")
    ids = set(re.findall(r'\sid="([^"]+)"', s))
    for a in set(re.findall(r'href="#([^"]+)"', body)):
        if a not in ids: e.append(f"menu link goes nowhere: #{a}")
    for sym in set(re.findall(r'<use href="#([^"]+)"', s)):
        if sym not in ids: e.append(f"icon missing: {sym}")
    for tok in ('id="sfEnqForm"', 'class="sf-nav"', 'class="pill-ic"'):
        if tok not in s: e.append(f"missing: {tok}")
    return e

if __name__ == "__main__":
    links = (SITE / "all-live-links.html").read_text(encoding="utf-8")
    part = links[links.index('id="hospitals"'):links.index('id="h-doctors"')]
    pages = sys.argv[1:] or sorted({i.strip("/") for i in re.findall(r'data-id="([^"]+)"', part) if i.endswith("/")})
    pages = [p for p in pages if (SITE / p / "index.html").exists() and 'http-equiv="refresh"' not in (SITE / p / "index.html").read_text(encoding="utf-8")]
    res = {p: check(p) for p in pages}
    kinds = collections.defaultdict(list)
    for p, errs in res.items():
        for x in errs: kinds[re.sub(r":.*", "", x)].append((p, x))
    print(f"ideal page: {'PASS' if not check(IDEAL) else check(IDEAL)}")
    print(f"pages: {len(res)}  pass: {sum(not v for v in res.values())}  fail: {sum(bool(v) for v in res.values())}")
    for k, v in sorted(kinds.items(), key=lambda kv: -len(kv[1])):
        print(f"\n## {k}: {len(v)}")
        for p, x in v: print(f"  {p} | {x}")
