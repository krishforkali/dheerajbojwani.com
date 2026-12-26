"""Shared content fixes, used by build.py and by the one-time patch of the built pages."""
import html, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# internal research notes that must not be shown to patients
REWORD = {
 "Liver transplant director profile states participation in more than 1,200 liver transplants.": "The liver transplant director has taken part in more than 1,200 liver transplants.",
 "Profile states 1,200+ liver transplants": "1,200+ liver transplants",
 "Profile states 800+ liver transplants": "800+ liver transplants",
 "Profile states 30,000+ cardiac surgeries": "30,000+ cardiac surgeries",
 "The document does not list a robotic system.": "Please ask the hospital whether robotic surgery is available.",
 "The document does not describe an interpreter service.": "Please ask the hospital about interpreter help before you travel.",
 "Carry a valid passport and visa; the hospital describes no visa service.": "Carry a valid passport and visa, and ask the hospital whether it can help with visa papers.",
 "A robotic surgery programme should not be assumed at ApexCare.": "Please ask ApexCare whether robotic surgery is available.",
 "Confirm airport transport directly; it should not be assumed.": "Please confirm airport transport with the hospital before you travel.",
 "Confirm airport transfer directly; it should not be assumed.": "Please confirm airport transfer with the hospital before you travel.",
 "These services should not be assumed to be included.": "Please confirm whether these services are included.",
 "These should not be assumed unless the hospital confirms them.": "Please confirm these with the hospital.",
 "It should not be assumed to offer a private international patient concierge service.": "Please do not expect a private international patient service; confirm what help is available.",
 "It is a government hospital, so a fixed private-style international package should not be assumed.": "It is a government hospital, so please do not expect a fixed international package.",
 "This government hospital should not be assumed to offer airport pickup or accommodation booking.": "Please arrange airport pickup and accommodation yourself unless this government hospital confirms them.",
 "No airport pickup is listed; arrange travel yourself unless the hospital confirms.": "Please arrange your own travel from the airport unless the hospital confirms a pickup.",
 "Ask about language assistance before you arrive; it is not listed as a service.": "Please ask about language help before you arrive.",
 "Its profile lists": "The hospital lists",
 "its international profile lists": "the hospital lists",
 "Its international profile lists": "The hospital lists",
 "specialities listed in its profile.": "specialities.",
 ", listed in university information.": ".",
 ", as listed in the Max Healthcare profile.": ", according to Max Healthcare.",
 "listed in the international profile.": "listed for international patients.",
 "listed in its international profile.": "listed for international patients.",
 "The hospital's public profile lists": "The hospital lists",
}

def reword(text):
    for old, new in REWORD.items():
        for f in (lambda s: s, html.escape, lambda s: s.replace("'", "&#x27;")):
            text = text.replace(f(old), f(new))
    return text

def initials_card(name, dst):
    """used when there is no photo of a doctor: never show another person's face"""
    words = [w for w in re.split(r"[\s._()]+", name) if w and w.lower() not in ("dr", "prof", "brig")]
    ini = (words[0][0] + (words[-1][0] if len(words) > 1 else "")).upper()
    im = Image.new("RGB", (320, 256), "#E8F0F7"); d = ImageDraw.Draw(im)
    d.ellipse((80, 48, 240, 208), fill="#123B5D")
    d.text((160, 128), ini, font=ImageFont.truetype("arialbd.ttf", 60), fill="#FFFFFF", anchor="mm")
    im.save(dst, "JPEG", quality=90)

# photos that show a different organisation (hospital key -> source file names are matched in build.py)
BAD_SLIDES = {"fortis-malar-hospital-chennai-india": [2], "rg-stone-urology-laparoscopy-hospital-goa-india": [4]}

def ahash(path):
    px = list(Image.open(path).convert("L").resize((16, 16)).getdata()); m = sum(px) / len(px)
    return [p > m for p in px]

def same_photo(a, b):
    return sum(x != y for x, y in zip(ahash(a), ahash(b))) <= 8

# ---- specialities in the order of the hospital's own "major strengths" ----
STRENGTH = [("cardiac", r"cardi|heart"), ("cancer", r"oncolog|cancer"), ("neuro", r"neuro"), ("ortho", r"ortho|joint"),
            ("kidney", r"nephro|kidney|renal"), ("gi", r"gastro|digestive|\bgi\b"), ("liver", r"liver|hepat"), ("spine", r"spine"),
            ("robotic", r"robotic"), ("urology", r"\burolog"), ("bariatric", r"bariatric|obesity"), ("pulmo", r"pulmo|lung|respirat|chest"),
            ("eye", r"ophthal|\beye"), ("ent", r"\bent\b"), ("maternity", r"maternity|obstet"), ("womens", r"women|gyn"),
            ("paeds", r"paediatric|pediatric"), ("neonatal", r"neonat"), ("fertility", r"fertility|\bivf\b")]

def order_specialities(current, doc_text, available):
    """current: keys on the page. available(key): a real photo exists for it"""
    m = re.search(r"(?:Major|Key|Main|Core) (?:strengths|specialit\w+)\s*\|\s*([^\n]+)", doc_text, re.I)
    first = []
    for part in re.split(r"[,;&]| and ", m.group(1) if m else ""):
        for key, pat in STRENGTH:
            if re.search(pat, part, re.I) and key not in first and (key in current or available(key)):
                first.append(key)
    return (first + [k for k in current if k not in first])[:len(current)]

# ---- the two surgeon cards and the headings above them ----
SURGEON = [("Spine", r"spine"), ("Neuro", r"neuro ?surg|neurosciences.*surg"), ("Orthopaedic", r"orthop|joint|knee"),
           ("Heart", r"(cardi|heart|cardiothoracic|ctvs).*surg|surg.*(cardi|heart)"), ("Cancer", r"onco.*surg|surg.*onco"),
           ("Liver Transplant", r"(liver|hpb).*(transplant|surg)"), ("Kidney Transplant", r"(kidney|renal).*(transplant|surg)"),
           ("Urology", r"\burolog|\burosurg"), ("GI", r"(\bgi\b|gastro\w*).*surg|surg.*(\bgi\b|gastro)"), ("Bariatric", r"bariatric.*surg|surg.*bariatric"),
           ("Gynaecology", r"(gyna?e|obstet).*(surg|laparo)"), ("Eye", r"(ophthal|eye|retina).*surg"), ("ENT", r"\bent\b"),
           ("Paediatric", r"pa?ediatric surg"), ("Plastic", r"plastic|cosmetic"), ("General", r"surg")]

def surgeon_type(role):
    return next((i for i, (_, pat) in enumerate(SURGEON) if re.search(pat, role, re.I)), None)

def feature(doctors):
    """put the best surgeons first: spine, then neuro, then the next surgical speciality.
    Returns (doctors, label); label is None when the two cards are not both surgeons."""
    ranked = sorted((t, n) for n, d in enumerate(doctors) if (t := surgeon_type(d.get("role", ""))) is not None)
    picked = []
    for t, n in ranked:                       # two different specialities where possible
        if len(picked) < 2 and t not in [p[0] for p in picked]: picked.append((t, n))
    for t, n in ranked:
        if len(picked) < 2 and (t, n) not in picked: picked.append((t, n))
    if len(picked) < 2: return doctors, None
    idx = [n for _, n in picked]
    labels = list(dict.fromkeys(SURGEON[t][0] for t, _ in picked))
    return [doctors[n] for n in idx] + [d for n, d in enumerate(doctors) if n not in idx], " and ".join(labels)

def headings(name, city, label):
    top = f"Best {label} Surgeon {name}" if label else f"Best Specialists at {name}"
    if name.endswith(" " + city): docs = f"Best Doctors in {name[:-len(city) - 1].rstrip(' ,')} in {city}"
    elif city in name: docs = f"Best Doctors in {name}"
    else: docs = f"Best Doctors in {name} in {city}"
    return top, docs

def plain_tile(dst):
    """speciality with no photo yet: a plain panel, never a second copy of another photo"""
    im = Image.new("RGB", (1200, 800), "#DCE8F3"); d = ImageDraw.Draw(im)
    d.ellipse((420, 190, 780, 550), fill="#C5D8EA")
    im.save(dst, "JPEG", quality=85)
