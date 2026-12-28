"""Doctor profile pages: python doctor.py [key ...]   (doctors/<key>.json -> site/<slug>/index.html)
Header, footer, section menu style, enquiry form, phone bar and buttons are taken from the doctor's hospital page, so they stay the same as there."""
import html, json, re, shutil, sys
from pathlib import Path
from urllib.parse import quote
from PIL import Image

HERE = Path(__file__).parent; SITE = HERE.parent
E = lambda x: html.escape(x, quote=True)
LIVE = "https://www.dheerajbojwani.com"


def ic(d, w=1.8): return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
PIN = ic('<path d="M12 21s7-6.200 7-11.500A7 7 0 0 0 5 9.500C5 14.800 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.500"/>')
AWARD = ic('<circle cx="12" cy="8.500" r="5.500"/><path d="m8.500 13-1.500 8 5-2.800 5 2.800-1.500-8"/>')
SPINE = ic('<rect x="8" y="2.500" width="8" height="4" rx="1.500"/><rect x="7" y="10" width="8" height="4" rx="1.500"/><rect x="8" y="17.500" width="8" height="4" rx="1.500"/><path d="M16 4.500h3M15 12h3M16 19.500h3M11.700 6.500 11 10m0 4 .7 3.500"/>')
ICONS = {"spine": SPINE, "tool": ic('<path d="m14 4 6 6L9.500 20.500 4 21l-.500-.500L4 15z"/><path d="m11.500 6.500 6 6"/>'),
         "fusion": ic('<rect x="7" y="3" width="10" height="5" rx="1.500"/><rect x="7" y="16" width="10" height="5" rx="1.500"/><path d="M9.500 8v8M14.500 8v8M9.500 12h5"/>'),
         "disc": ic('<rect x="5" y="3" width="11" height="5" rx="1.500"/><rect x="5" y="16" width="11" height="5" rx="1.500"/><path d="M6 12h11.500a2 2 0 0 1 2 2v1"/>')}
# phone hero only: cup for the record line, one icon per chip
CUP = ic('<path d="M7 4h10v5a5 5 0 0 1-10 0zM7 5.500H4V7a3 3 0 0 0 3.200 3M17 5.500h3V7a3 3 0 0 1-3.200 3M12 14v3.500M8.500 20.500h7M9.500 20.500c0-2 1-3 2.500-3s2.500 1 2.500 3"/>')
CHIP = [ic('<circle cx="12" cy="13.500" r="7.500"/><path d="M12 9.500v4l2.500 1.500M9.500 2.500h5M12 2.500V6"/>'),
        ic('<path d="M6 3H4.500v5.500a4.500 4.500 0 0 0 9 0V3H12M9 13v2.500a5 5 0 0 0 10 0V13"/><circle cx="19" cy="11" r="2"/>'),
        ic('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>')]
TICK = ic('<path d="m5 12.500 4.500 4.500L19 7.500"/>', 2)
PLUS = ic('<path class="v" d="M12 5v14"/><path d="M5 12h14"/>', 2)
GO = ic('<path d="m9 5 7 7-7 7"/>', 2.2)


def cut(t, a, b):
    i = t.index(a); return t[i:t.index(b, i) + len(b)]


def build(key):
    d = json.loads((HERE / "doctors" / f"{key}.json").read_text(encoding="utf-8"))
    h = json.loads((HERE / "hospitals" / f'{d["hospital"]}.json').read_text(encoding="utf-8"))
    hs = h["slug"]; hp = (SITE / hs / "index.html").read_text(encoding="utf-8")
    out = SITE / d["slug"]; (out / "images").mkdir(parents=True, exist_ok=True); (out / "css").mkdir(exist_ok=True)
    for f in ("css/chrome.css", "css/style.css", "jquery.min.js", "stickynote.js"): shutil.copyfile(SITE / hs / f, out / f)
    shutil.copyfile(HERE / "doctor.css", out / "css" / "doctor.css")
    pic = f"{key}.jpg"
    Image.open(HERE / "doctors" / d["photo"]).convert("RGB").crop(d["photo_box"]).resize((800, 800), Image.LANCZOS).save(out / "images" / pic, "JPEG", quality=84, optimize=True, progressive=True)

    head = cut(hp, '<header class="h-head">', "</header>").replace('<li class="active">', "<li>").replace('<li><a href="/medical-professionals-india.html">Medical Professionals<img', '<li class="active"><a href="/medical-professionals-india.html">Medical Professionals<img', 1)
    foot = cut(hp, "<footer>", "</footer>")
    menu = cut(hp, "<script>\ndocument.querySelectorAll('.h-head nav", "</script>") + "\n" + cut(hp, "<script>\ndocument.querySelectorAll('footer .dir", "</script>")
    wa = "https://wa.me/919860755000?text=" + quote(f'Hello, I would like an opinion from {d["name"]}, {d["hospital_name"]}.')
    sprite = cut(hp, '<svg width="0" height="0"', "</svg>\n")
    rail = cut(hp, '<aside class="rail"', "</div><!-- ends .rail-sticky -->\n</aside>")
    rail, k = re.subn(r'(name="hospitalname" value=")[^"]*"', lambda m: f'{m.group(1)}{E(d["hospital_name"])} - {E(d["name"])}"', rail); assert k == 1
    bar = cut(hp, '<div class="sheet-backdrop"', "</button>\n</div>")
    bar, k = re.subn(r'https://wa\.me/[^"]*', lambda m: E(wa), bar); assert k == 1
    spy = cut(hp, '<script>(function(){var nv=document.querySelector(".sf-nav")', "</script>")
    assert "-45% 0px -50% 0px" in spy; spy = spy.replace("-45% 0px -50% 0px", "-13% 0px -80% 0px")  # short sections: mark the one under the menu
    form_js = cut(hp, '<script>(function(){var f=document.getElementById("sfEnqForm")', "</script>").replace("\\\\", "\\")  # the hospital copy has doubled backslashes, which delete every "s" from emails
    g = "(window.grecaptcha&&grecaptcha.getResponse())"; assert form_js.count(g) == 1
    form_js = form_js.replace(g, "(window.grecaptcha&&grecaptcha.getResponse&&grecaptcha.getResponse())")  # Send pressed while the robot check still loads
    sheet_js = cut(hp, "<script>\n(function(){\n  var $ = window.jQuery", "</script>")
    sticky = cut(hp, "<script>\nvar mysticky2", "</script>")
    crumb_ic = '<svg class="ci" aria-hidden="true"><use href="#i-hospital"/></svg>'
    nav_ic = dict(zip(("about", "expertise", "cost", "education", "stories", "faq"), re.findall(r"<svg.*?</svg>", cut(hp, '<nav class="sf-nav"', "</nav>"))))
    nav_ic["education"], nav_ic["location"] = AWARD, PIN
    menu_items = "".join(f'<li><a href="#{i}">{nav_ic[i]}{t}</a></li>' for i, t in (("about", "Overview"), ("expertise", "Expertise"), ("education", "Education"), ("stories", "Patient stories"), ("location", "Practice Location"), ("faq", "FAQ")))
    wa_a = lambda cls, txt: f'<a class="btn {cls}" href="{E(wa)}" target="_blank" rel="noopener"><svg class="ic" aria-hidden="true"><use href="#i-wa"/></svg>{txt}</a>'
    n, hn = E(d["name"]), E(d["hospital_name"])

    for u in [x[2] for x in d["expertise"]] + [x["href"] for x in d["stories"]]: assert (SITE / u.lstrip("/")).exists(), u
    grid = {g["name"]: g for g in h["specialist_grid"]}
    links = dict(re.findall(r'alt="(Dr\.[^"]+)"[^>]*><div>.*?<a class="doc-prof" href="([^"]+)"', hp))
    others = ""
    for o in d["others"]:
        f = re.sub(r"[^a-z0-9]+", "-", o.replace("Dr.", "").lower()).strip("-") + "-face.jpg"
        assert (SITE / hs / "images/doctors" / f).exists(), f
        others += (f'<li><img src="/{hs}/images/doctors/{f}" alt="{E(o)}" width="72" height="72" loading="lazy"><div><h3>{E(o)}</h3><p>{E(grid[o]["role"])}</p>'
                   f'<a class="dp-more" href="{links[o]}" aria-label="View profile: {E(o)}">View profile {GO}</a></div></li>\n')
    sec = lambda i, eye, title, body, cls="": f'<section{cls} id="{i}" aria-labelledby="{i}-t"><p class="dp-eye">{eye}</p><h2 id="{i}-t">{title}</h2>\n{body}\n</section>\n'
    facts = "".join(f"<li><i>{i}</i><div><b>{E(a)}</b><span>{b}</span></div></li>" for i, a, b in
                    ((AWARD, d["years"], "Experience"), (SPINE, d["speciality"], "Primary Speciality"), (PIN, d["area"], "Practice Location")))
    main = f'<ul class="dp-facts">{facts}</ul>\n'
    main += sec("about", "About the Doctor", f"About {n}", "".join(f"<p>{E(p)}</p>" for p in d["about"]) + f'<p class="dp-note">{E(d["highlight"])}</p>', ' class="dp-about"')
    main += sec("expertise", "Areas of Expertise", "Specialised Spine Procedures", '<ul class="dp-proc">' + "".join(f'<li><a href="{u}"><i>{ICONS[k]}</i><span><b>{E(t)}</b>{E(x)}</span></a></li>' for t, x, u, k in d["expertise"]) + "</ul>")
    main += sec("education", "Credentials", "Education &amp; Training", '<ul class="dp-edu">' + "".join(f"<li><b>{E(a)}</b>" + (f"<span>{E(b)}</span>" if b else "") + "</li>" for a, b in d["education"]) + "</ul>")
    flags = out / "images"
    for x in d["stories"]:
        if not x["flag"].startswith("/"): shutil.copyfile(HERE / "flags" / x["flag"], flags / f'flag-{x["flag"]}'); x["flag"] = f'images/flag-{x["flag"]}'
    main += sec("stories", "Patient Stories", "Stories from Our Spine Patients", '<ul class="dp-sto">' + "".join(
        f'<li><a href="{x["href"]}"><b>{E(x["tag"])}</b><p>{E(x["text"])}</p><span class="dp-who">{E(x["who"])} <img src="{x["flag"]}" alt="" width="20" height="14" loading="lazy"></span><span class="dp-more">Read story {GO}</span></a></li>' for x in d["stories"]) + f'</ul><p class="dp-small">{E(d["stories_note"])}</p>')
    main += sec("conditions", "Conditions", "Conditions Treated", '<ul class="dp-ticks">' + "".join(f"<li>{TICK}{E(c)}</li>" for c in d["conditions"]) + "</ul>")
    main += sec("location", "Hospital", "Practice Location", f'<a class="dp-hosp" href="/{hs}/"><img src="/{hs}/images/slide-1.jpg" alt="" width="72" height="72" loading="lazy"><div><b>{hn}</b>{E(d["address"])}</div><span class="dp-more">View hospital details {GO}</span></a>')
    main += sec("faq", "FAQ", "Common Patient Questions", '<div class="dp-faq">' + "".join(f"<details><summary>{E(q)}{PLUS}</summary><p>{E(a)}</p></details>" for q, a in d["faq"]) + "</div>")

    url = f'{LIVE}/{d["slug"]}/'
    ld = [{"@context": "https://schema.org", "@type": "Physician", "name": d["name"], "url": url, "image": f"{url}images/{pic}", "medicalSpecialty": d["speciality"],
           "hospitalAffiliation": {"@type": "Hospital", "name": d["hospital_name"], "url": f"{LIVE}/{hs}/"}, "address": d["address"]},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d["faq"]]}]
    ld = "\n".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("</", "<\\/") + "</script>" for x in ld)
    q1, q2 = d["quals"].rsplit(", ", 1); q1 += ","
    page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{n} &ndash; Spine Surgeon in Mumbai, India</title>
<meta name="description" content="{E(d["description"])}">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="shortcut icon" href="/dheerajbojwani.com-images/favicon.ico">
<link rel="stylesheet" href="css/chrome.css">
<link rel="stylesheet" href="css/style.css">
<link rel="stylesheet" href="css/doctor.css">
<link rel="canonical" href="<!--#include virtual="../includes/desktop-link.php" -->/{d["slug"]}/">
<script async src="https://www.googletagmanager.com/gtag/js?id=UA-28692928-1"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','UA-28692928-1');</script>
<script src="jquery.min.js"></script>
<script src="stickynote.js"></script>
{sticky}
{ld}
</head>
<body class="n-page sf-page sf-flat">
{sprite}
<a class="skip" href="#main">Skip to content</a>
{head}

<div class="bcx dp">
<div class="crumbs" role="navigation" aria-label="Breadcrumb">
<a href="/">{crumb_ic}Home</a><span aria-hidden="true">/</span>
<a href="/medical-professionals-india.html">Specialists</a><span aria-hidden="true">/</span>
<a href="/Spine-Surgeons-and-Doctors-India.html">{E(d["speciality"])}</a><span aria-hidden="true">/</span>
<span aria-current="page">{n}</span>
</div>

<div class="dp-hero"><div class="dp-w">
<div class="dp-pic"><img class="dp-photo" src="images/{pic}" alt="{n}, {E(d["role"])}" width="800" height="800" fetchpriority="high"></div>
<div class="dp-id">
<p class="dp-eye">{E(d["eyebrow"]).replace("L H H", "L&nbsp;H&nbsp;H").replace("Dr. ", "Dr.&nbsp;")}</p>
<h1>{n}</h1>
</div>
<div class="dp-info">
<p class="dp-role">{E(q1)} <span>{E(q2)}</span></p>
<p class="dp-loc">{PIN}<span>{E(d["role"])}</span><i>&bull;</i><span>{E(d["area"])}, India</span></p>
<p class="dp-rec">{CUP}<b>{E(d["record"])}</b></p>
<ul class="dp-chips">{"".join(f"<li>{i}{E(c)}</li>" for i, c in zip(CHIP, d["chips"], strict=True))}</ul>
<div class="dp-acts"><a class="btn btn-primary" href="#enquiry" data-open-enquiry><span>Book Appointment<span class="dp-lg"> / Consultation</span></span></a>{wa_a("btn-wa", "<span>WhatsApp<span class=\"dp-lg\"> Specialist</span></span>")}</div>
</div></div></div>

<nav class="sf-nav" aria-label="On this page"><div class="sf-nw"><ul>{menu_items}</ul></div></nav>

<div class="page">
<main id="main" class="dp-main">
{main}</main>

{rail}
</div>

<section class="dp-band" aria-labelledby="band"><div class="dp-w"><h2 id="band">Consult {n}</h2><div class="dp-acts"><a class="btn btn-primary" href="#enquiry" data-open-enquiry>Get Free Opinion</a>{wa_a("btn-wa", "WhatsApp")}</div></div></section>

<section class="dp-oth" aria-labelledby="others"><div class="dp-w"><p class="dp-eye">Doctors</p><h2 id="others">Other Specialists at This Hospital</h2>
<ul>
{others}</ul></div></section>

{bar}
{spy}
</div>

{foot}
{menu}
<script src="https://www.google.com/recaptcha/api.js" async defer></script>
{form_js}
{sheet_js}
</body>
</html>
'''
    (out / "index.html").write_text(page, encoding="utf-8", newline="\n")
    print("built", d["slug"], len(page))


if __name__ == "__main__":
    for k in sys.argv[1:] or [p.stem for p in (HERE / "doctors").glob("*.json")]: build(k)
