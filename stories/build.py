"""Step 3 (no AI): build new story pages from data/<slug>.json + fields/<slug>.json.

Usage:  python -X utf8 stories/build.py FILE.html [FILE.html ...]
        python -X utf8 stories/build.py --all      # every page that has a fields file
Writes site/<same filename>. Never touches the two template pages.
"""
import hashlib, os, random, re, sys, json
from lib import *

TPL = read_text(os.path.join(SITE, TEMPLATE_VIDEO))
TPL_P = read_text(os.path.join(SITE, TEMPLATE_PHOTO))


def _svgs(s):
    out = []
    for m in re.finditer(r'<svg.*?</svg>', s, re.S):
        if m.group(0) not in out: out.append(m.group(0))
    return out


def _pick(lst, needle):
    for s in lst:
        if needle in s: return s
    raise SystemExit('template svg not found: ' + needle)


_story = re.search(r'<section class="sf-sec ps-story".*?</section>', TPL, re.S).group(0)
_hero = re.search(r'<section class="sf-hero3.*?</section>', TPL, re.S).group(0)
_cta = re.search(r'<section class="sf-cta">.*?</section>', TPL, re.S).group(0)
_pstory = re.search(r'<section class="sf-sec ps-story".*?</section>', TPL_P, re.S).group(0)
S = _svgs(_story); H = _svgs(_hero); C = _svgs(_cta); P = _svgs(_pstory)
SVG = {
    'play': _pick(S, 'M8 5v14l11-7z'), 'star': _pick(S, 'm12 2.6 2.9'), 'pull': _pick(S, 'M7 7h4v4c0 3'),
    'g_patient': _pick(S, 'cx="12" cy="8" r="4"'), 'g_from': _pick(S, 'M12 21s-7-6.2'),
    'g_treat': _pick(S, 'M6 3H4v6a5'), 'g_team': _pick(S, 'M4 21V5a2'), 'g_arr': _pick(S, 'M12 3 4.5 6v5.5'),
    'wa': _pick(S, 'M17.5 14.4'), 'eye': _pick(H, 'M7 17 17 7'), 'wa_gold': C[0], 'phone': _pick(C, 'M22 16.9'),
    'photo_q': re.search(r'<figcaption>(<svg.*?</svg>)', _pstory, re.S).group(1),
    'box': re.search(r'<div class="ps-box"><h3>(<svg.*?</svg>)', _pstory, re.S).group(1),
}
HEAD_SHELL = re.search(r'<link rel="shortcut icon".*?</script>\n', TPL, re.S).group(0)  # favicon, fonts, css, GA
BODY_TOP = re.search(r'<body class="n-page sf-page ps-page">\n<header.*?</header>\n', TPL, re.S).group(0)
FOOT = re.search(r'</main>\n.*', TPL, re.S).group(0)
MORE = re.search(r'<section class="sf-sec ps-moreS">.*?</section><script>.*?</script>', TPL, re.S).group(0)
PLAY_JS = (
    '<script>(function(){document.querySelectorAll(".ps-play").forEach(function(b){'
    'b.addEventListener("click",function(){var f=document.createElement("iframe");'
    'f.src="https://www.youtube.com/embed/"+b.getAttribute("data-yt")+"?rel=0&autoplay=1";'
    'f.title=b.getAttribute("data-title");f.allow="accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture";'
    'f.allowFullscreen=true;b.parentNode.replaceChild(f,b);f.focus()})})})();</script>'
)

CAT_WORDS = [('spine', r'spine|spinal|disc|lumbar|cervical|scoliosis|laminectomy|kyphoplasty|sciatica|back'),
             ('neuro', r'brain|neuro|tumou?r of the brain|epilep|parkinson|meningo|hydroceph|aneurysm'),
             ('joint', r'knee|hip|joint|shoulder|arthroscop|ligament|acl|orthop|elbow|ankle|contracture'),
             ('heart', r'heart|cardiac|bypass grafting|cabg|valve|angioplasty|coronary'),
             ('cancer', r'cancer|tumou?r|carcinoma|sarcoma|oncolog|chemo|leukemia|lymphoma|radiation'),
             ('obesity', r'obesity|weight loss|bariatric|gastric bypass|sleeve|lap band'),
             ('cosmetic', r'cosmetic|plastic|breast|liposuction|tummy|rhinoplasty|face ?lift|body lift|hair|abdominoplasty'),
             ('dental', r'dental|teeth|tooth|smile|implant dentistry'),
             ('eye', r'eye|lasik|cataract|retina|glaucoma|cornea'),
             ('urology', r'prostate|kidney stone|bph|urolog|vasectomy|bladder|green light'),
             ('gynae', r'hysterectomy|uter|ovar|fibroid|gynae|gynec'),
             ('fertility', r'ivf|fertility|infertil|surrogacy'),
             ('transplant', r'transplant'), ('liver', r'liver|hepat|gall'), ('kidney', r'kidney|renal|dialysis')]


def guess_cat(text):
    t = text.lower()
    for c, rx in CAT_WORDS:
        if re.search(rx, t): return c
    return 'general'


TITLES = re.compile(r'^(mr|mrs|ms|miss|dr|prof|master|baby|mst|sir)\.?$', re.I)


def initials(name):
    """'Ms. Lauren Gonzalez' -> 'LG', 'Mrs. Zang' -> 'Z', 'Mr. Chika Uko' -> 'CU'."""
    parts = [p for p in re.split(r'[\s.]+', name) if p and not TITLES.match(p) and p[0].isalpha()]
    if not parts:
        return '?'
    return (parts[0][0] + (parts[-1][0] if len(parts) > 1 else '')).upper()


def hl_split(text, hl):
    """'... <span>hl</span>' when hl is a suffix of text (case-insensitive), else plain text."""
    if hl and text.lower().endswith(hl.lower()) and len(hl) < len(text):
        return esc(text[:-len(hl)]) + '<span>' + esc(text[-len(hl):]) + '</span>'
    return esc(text)


ABBR = re.compile(r'(?:\b(?:Mr|Mrs|Ms|Dr|St|Prof|Sr|Jr|No|vs|etc|e\.g|i\.e)|\b[A-Z])\.$')


def split_long(h, target=85, limit=130):
    """Break a very long paragraph into ~85-word paragraphs at sentence ends (text is unchanged)."""
    if len(words(h)) <= limit:
        return [h]
    cuts = []
    for m in re.finditer(r'[.!?][”"’]?(?=\s+[“"A-Z])', h):
        pre = h[:m.end()]
        if ABBR.search(pre[:-1] if pre[-1] in '”"’' else pre): continue
        if len(re.findall(r'<(?!/|br)[a-z]', pre)) != pre.count('</'): continue  # inside <strong>/<a>
        cuts.append(m.end())
    parts, start = [], 0
    for c in cuts:
        n = len(words(h[start:c]))
        if n >= target and len(words(h[c:])) >= 35:
            parts.append(h[start:c].strip()); start = c
    parts.append(h[start:].strip())
    return [p for p in parts if p]


def img_dims(src, w=None, h=None):
    try:
        from PIL import Image
        w, h = Image.open(os.path.join(SITE, src)).size
    except Exception:
        pass
    return (' width="%s" height="%s"' % (w, h)) if w and h else ''


def story_fig_html(im):
    dims = img_dims(im['src'], im.get('w'), im.get('h'))
    alt = esc(im.get('alt') or '')
    cap = '<figcaption>%s</figcaption>' % alt if im.get('alt') else ''
    return '<figure class="ps-storyFig"><img src="%s"%s alt="%s" loading="lazy">%s</figure>' % (esc(im['src']), dims, alt, cap)


def body_html(d, fl):
    blocks = []
    for b in d['blocks']:
        if b['tag'] == 'p':
            blocks += [{'tag': 'p', 'html': x} for x in split_long(b['html'])]
        else:
            blocks.append(b)
    extra_imgs = list(d.get('extra_images') or [])
    out = []; pcount = 0; pulled = False; figs_placed = False
    pull = fl.get('pull_quote', '').strip()
    total_p = len([x for x in blocks if x['tag'] == 'p'])
    i = 0
    while i < len(blocks):
        b = blocks[i]
        if b['tag'] == 'h3':
            title = text_of(b['html'])
            # "About X" heading + its paragraphs -> info box (if any remained in blocks)
            if re.match(r'(?i)^about\b', title) and i + 1 < len(blocks) and blocks[i + 1]['tag'] == 'p':
                inner = []; j = i + 1
                while j < len(blocks) and blocks[j]['tag'] == 'p':
                    inner.append('<p>%s</p>' % blocks[j]['html']); j += 1
                out.append('<div class="ps-box"><h3>%s%s</h3>%s</div>' % (SVG['box'], esc(title), ''.join(inner)))
                i = j; continue
            out.append('<h3>%s</h3>' % b['html'])
        elif b['tag'] in ('ul', 'ol'):
            out.append('<%s>%s</%s>' % (b['tag'], b['html'], b['tag']))
        else:
            out.append('<p>%s</p>' % b['html']); pcount += 1
            if pcount == 1 and extra_imgs and not figs_placed:
                for im in extra_imgs:
                    out.append(story_fig_html(im))
                figs_placed = True
            if pcount == 2 and pull and not pulled and total_p >= 3:
                out.append('<aside class="ps-pull" aria-hidden="true">%s<p>%s</p></aside>' % (SVG['pull'], esc(pull)))
                pulled = True
        i += 1
    if extra_imgs and not figs_placed:
        for im in extra_imgs:
            out.append(story_fig_html(im))
    return ''.join(out)


def vital_html(d):
    v = d.get('vital')
    if not v or not v.get('yt'):
        return ''
    yt = v['yt']
    title = v.get('video_title') or v.get('heading') or 'Procedure Guide Video'
    dur = ('<span class="ps-dur">%s</span>' % esc(v['duration'])) if v.get('duration') else ''
    return (
        '<aside class="ps-vital" aria-label="Vital Information and Procedure Guide">'
        '<div class="ps-vitalTop"><div><p class="sf-eye">%s</p></div></div>'
        '<figure class="ps-video ps-vitalVid"><div class="ps-frame">'
        '<button type="button" class="ps-play" data-yt="%s" data-title="%s" aria-label="Play video: %s">'
        '<img src="https://i.ytimg.com/vi/%s/hqdefault.jpg" width="480" height="360" alt="" loading="lazy">'
        '<span class="ps-pBtn">%s</span>%s</button>'
        '</div></figure></aside>'
    ) % (esc(v.get('heading') or 'Vital Information'),
         esc(yt), esc(title), esc(title), esc(yt), SVG['play'], dur)


def _dir_icon(kind):
    if kind in ('surgeons', 'services'):
        return SVG['g_treat']
    if kind in ('hospitals',):
        return SVG['g_team']
    if kind == 'about_city':
        return SVG['g_from']
    return SVG['g_arr']


def dir_section(d):
    secs = d.get('sections') or []
    cntry = d.get('countries')
    tbls = d.get('tables') or []
    if not secs and not cntry and not tbls:
        return ''
    dir_cards = []
    info_cards = []
    for s in secs:
        kind = s['kind']
        head = '<div class="ps-dirHead"><i>%s</i><h3>%s</h3></div>' % (_dir_icon(kind), esc(s['heading']))
        body = []
        if kind in ('surgeons', 'hospitals'):
            items = []
            extra_p = []
            for b in s['blocks']:
                if b['tag'] in ('ul', 'ol'):
                    items.extend(b.get('items') or [])
                elif b['tag'] == 'p' and '•' in b['html']:
                    items.extend([x.strip() for x in b['html'].split('•') if text_of(x).strip()])
                elif b['tag'] == 'p':
                    extra_p.append('<p>%s</p>' % b['html'])
            if items:
                body.append('<ul class="ps-dirList">%s</ul>' % ''.join('<li>%s</li>' % it for it in items))
            body.extend(extra_p)
            dir_cards.append('<article class="ps-dirCard">%s%s</article>' % (head, ''.join(body)))
        else:
            for b in s['blocks']:
                if b['tag'] in ('ul', 'ol'):
                    body.append('<%s class="ps-dirBul">%s</%s>' % (b['tag'], b['html'], b['tag']))
                else:
                    body.append('<p>%s</p>' % b['html'])
            if s.get('image'):
                im = s['image']
                dims = img_dims(im['src'], im.get('w'), im.get('h'))
                fig = '<figure class="ps-cityImg"><img src="%s"%s alt="%s" loading="lazy"></figure>' % (esc(im['src']), dims, esc(im.get('alt') or s['heading']))
                info_cards.append('<article class="ps-dirCard">%s<div class="ps-cityRow"><div>%s</div>%s</div></article>' % (head, ''.join(body), fig))
            else:
                info_cards.append('<article class="ps-dirCard">%s%s</article>' % (head, ''.join(body)))

    parts = []
    if dir_cards:
        parts.append('<div class="ps-dirGrid">%s</div>' % ''.join(dir_cards))
    if info_cards:
        parts.append('<div class="ps-infoGrid">%s</div>' % ''.join(info_cards))
    if cntry and cntry.get('items'):
        tags = ''.join('<li>%s</li>' % esc(x) for x in cntry['items'])
        parts.append('<div class="ps-countryBox"><h3>%s</h3><ul class="ps-countryTags">%s</ul></div>' % (esc(cntry['heading']), tags))
    for tb in tbls:
        rows = ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % esc(c) for c in r) for r in tb['rows'])
        h = '<h3>%s</h3>' % esc(tb['heading']) if tb.get('heading') else ''
        parts.append('<div class="ps-countryBox">%s<table class="sf-table">%s</table></div>' % (h, rows))
    return '<section class="sf-sec ps-dirSec"><div class="sf-w">%s</div></section>\n' % ''.join(parts)


def jsonld(d, fl):
    page = {"@context": "https://schema.org", "@type": "MedicalWebPage", "name": d['title'],
            "url": d['canonical'], "description": d['description'], "keywords": d['keywords'],
            "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "item": {"@id": LIVE + "/", "name": "Home"}},
                {"@type": "ListItem", "position": 2, "item": {"@id": LIVE + d['crumb_parent']['href'], "name": d['crumb_parent']['text']}},
                {"@type": "ListItem", "position": 3, "item": {"@id": d['canonical'], "name": d['crumb_current']}}]},
            "author": d['author'], "aspect": ["Diagnosis", "Treatment"],
            "audience": "https://schema.org/Patient", "specialty": "https://schema.org/Surgical"}
    blocks = [page] + [o for o in d['jsonld'] if not (isinstance(o, dict) and o.get('@type') == 'MedicalWebPage')]
    for yt_id, vname in (
        (d['media']['yt'] if d['media']['type'] == 'video' else '', '%s, %s - %s' % (fl['patient'], fl['country'], fl['treatment'])),
        ((d.get('vital') or {}).get('yt', ''), (d.get('vital') or {}).get('video_title') or (d.get('vital') or {}).get('heading') or fl['treatment']),
    ):
        if yt_id and not any(isinstance(o, dict) and o.get('@type') == 'VideoObject' and yt_id in (o.get('embedUrl') or '') for o in blocks):
            blocks.append({"@context": "https://schema.org", "@type": "VideoObject",
                           "name": vname,
                           "description": d['description'],
                           "thumbnailUrl": "https://i.ytimg.com/vi/%s/hqdefault.jpg" % yt_id,
                           "embedUrl": "https://www.youtube.com/embed/%s" % yt_id, "contentUrl": d['canonical']})
    return ''.join('<script type="application/ld+json">%s</script>\n' % json.dumps(o, ensure_ascii=False, indent=1).replace('</', '<\\/') for o in blocks)


CARD_ARROW = re.search(r'<span class="ps-cMore">Read Story(<svg.*?</svg>)</span>', MORE, re.S).group(1)


NON_PATIENT_CARD = {'ethiopia-patient-successfully-treated-deep-brain-stimulation-epilepsy-surgery-india.html', 'american-patient-successfully-undergoes-robotic-spine-surgery-india.html', 'dubai-patient-review-gets-rid-persistent-spinal-pain-after-5-years.html', 'south-african-patient-success-story-spinal-micro-decompression-india.html', 'iraq-patient-undergoes-lumbar-artificial-disc-replacement-india.html', 'low-cost-aortic-regurgitation-surgery-goa-india.html', 'france-patient-story-successfully-treated-scoliosis-surgery-india.html', 'patient-mauritius-underwent-successful-disc-replacement-surgery-india.html', 'american-patient-shares-acdf-spine-surgery-experience-india.html', 'cheap-hair-transplant-india.html', 'madagascar-patients-success-story-brain-surgery-for-epilepsy-in-india.html', 'cheap-health-check-up-american-patient-india.html', 'ivory-coast-patients-testimonial-successful-brain-craniotomy-surgery-in-india.html'}


def _load_story_pool():
    pool = []
    curated = {}
    for c in re.findall(r'<a class="ps-card" href="/([^"]+)">\s*<img src="([^"]+)"[^>]*>\s*<span class="ps-cTag">([^<]+)</span>\s*<h3>(.*?)</h3>', MORE, re.S):
        fn, img, tag, h3 = c
        curated[fn] = (img, tag, text_of(h3))
    try:
        from PIL import Image
    except Exception:
        Image = None
    for n in sorted(os.listdir(FIELDS)):
        if not n.endswith('.json'):
            continue
        f = n[:-5] + '.html'
        d = load_json(os.path.join(DATA, n))
        fl = load_json(os.path.join(FIELDS, n))
        if not d or not fl:
            continue
        cat = fl.get('category') or 'general'
        tag = '%s \u00b7 %s' % (fl['treatment'], fl['country'])
        title = d['h1']
        if f in NON_PATIENT_CARD:
            continue  # page photo is a graphic / stock image, not a patient photo
        if f in curated:
            c_img, c_tag, c_title = curated[f]
            if d['media']['type'] == 'photo':
                c_img = d['media']['src']  # always show the page's own patient photo on cards
            pool.append({'file': f, 'cat': cat, 'img': c_img, 'tag': c_tag, 'title': c_title, 'q': 3})
            continue
        m = d['media']
        if m['type'] == 'photo':
            src = m['src']
            ok = True
            if Image is not None:
                try:
                    w, h = Image.open(os.path.join(SITE, src)).size
                    ok = w >= 140 and h >= 100 and (w / h) <= 3.2 and (h / w) <= 2.5
                except Exception:
                    ok = False
            if ok:
                pool.append({'file': f, 'cat': cat, 'img': src, 'tag': tag, 'title': title, 'q': 2})
        elif m['type'] == 'video':
            pool.append({'file': f, 'cat': cat, 'img': 'https://i.ytimg.com/vi/%s/hqdefault.jpg' % m['yt'], 'tag': tag, 'title': title, 'q': 1})
    return pool


STORY_POOL = None
STORY_ORDER = None

AUTHOR_SEC = (
    '<section class="sf-sec ps-author"><div class="sf-w"><div class="sf-author">'
    '<img src="images/dr-Dheeraj-Bojwani.jpg" width="110" height="110" alt="Dr. Dheeraj Bojwani" loading="lazy">'
    '<div><p class="sf-aKick">About the author</p>'
    '<h3>Dr. Dheeraj Bojwani <i aria-label="Verified"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg></i></h3>'
    '<p class="sf-aRole">Medical Content Writer &amp; Reviewer</p>'
    '<p class="sf-aSub">Medical Travel Advisor &amp; International Patient Counsellor<br>24+ Years of Experience &bull; 5,000+ International Patients Assisted</p>'
    '<blockquote>Dr. Dheeraj Bojwani is a Medical Travel Advisor with over <b>24 years of experience</b> assisting international patients seeking treatment in India. He has helped more than <b>5,000 patients</b> from Africa, the Middle East, Europe, the USA, Asia, and other regions access treatment in leading hospitals across India.</blockquote>'
    '</div></div></div></section>\n'
)


def _load_story_order():
    items = []
    for n in sorted(os.listdir(FIELDS)):
        if not n.endswith('.json'):
            continue
        fl = load_json(os.path.join(FIELDS, n))
        if not fl:
            continue
        country = fl.get('country') or ''
        who = '%s: %s' % (fl['treatment'], fl['patient'])
        if country and country.lower() != 'international':
            who += ' from ' + country
        items.append((n[:-5] + '.html', who))
    return items


def pager_html(f):
    global STORY_ORDER
    if STORY_ORDER is None:
        STORY_ORDER = _load_story_order()
    idx = next((i for i, (fn, _) in enumerate(STORY_ORDER) if fn == f), -1)
    prev_item = STORY_ORDER[idx - 1] if idx > 0 else None
    next_item = STORY_ORDER[idx + 1] if 0 <= idx < len(STORY_ORDER) - 1 else None
    prev_svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>'
    next_svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
    all_svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>'
    if prev_item:
        prev_card = ('<a class="ps-pnCard" href="/%s" rel="prev"><span class="ps-pnIco">%s</span>'
                     '<span class="ps-pnTxt"><span class="ps-pnLbl">Previous<span class="ps-pnX"> story</span></span>'
                     '<span class="ps-pnTitle">%s</span></span></a>') % (esc(prev_item[0]), prev_svg, esc(prev_item[1]))
    else:
        prev_card = ('<span class="ps-pnCard is-disabled" aria-disabled="true"><span class="ps-pnIco">%s</span>'
                     '<span class="ps-pnTxt"><span class="ps-pnLbl">Previous<span class="ps-pnX"> story</span></span>'
                     '<span class="ps-pnTitle">You are at the first story</span></span></span>') % prev_svg
    all_btn = '<a class="ps-pnAll" href="/surgery-india-testimonials.html" aria-label="All Patient Stories">%sAll Patient Stories</a>' % all_svg
    if next_item:
        next_card = ('<a class="ps-pnCard ps-pnNext" href="/%s" rel="next"><span class="ps-pnIco">%s</span>'
                     '<span class="ps-pnTxt"><span class="ps-pnLbl">Next<span class="ps-pnX"> story</span></span>'
                     '<span class="ps-pnTitle">%s</span></span></a>') % (esc(next_item[0]), next_svg, esc(next_item[1]))
    else:
        next_card = ('<span class="ps-pnCard ps-pnNext is-disabled" aria-disabled="true"><span class="ps-pnIco">%s</span>'
                     '<span class="ps-pnTxt"><span class="ps-pnLbl">Next<span class="ps-pnX"> story</span></span>'
                     '<span class="ps-pnTitle">You are at the last story</span></span></span>') % next_svg
    return '<div class="sf-w ps-pn" role="navigation" aria-label="Previous and next patient story">%s%s%s</div>' % (prev_card, all_btn, next_card)


def hero_art_class(d, fl):
    t = (fl.get('treatment') or '').lower()
    cat = fl.get('category') or 'general'
    hv = 'ps-hv-%d' % (int(hashlib.sha256(d['file'].encode()).hexdigest()[:8], 16) % 4)
    if cat == 'spine':
        art = 'ps-art-cervical' if 'cervical' in t else 'ps-art-spine'
    elif cat == 'heart':
        art = 'ps-art-pacemaker' if any(k in t for k in ('pacemaker', 'aicd', 'icd')) else 'ps-art-heart'
    elif cat == 'joint':
        if any(k in t for k in ('hip', 'resurfacing')):
            art = 'ps-art-hip'
        elif any(k in t for k in ('shoulder', 'rotator', 'elbow')):
            art = 'ps-art-shoulder'
        else:
            art = 'ps-art-knee'
    elif cat == 'cosmetic':
        if any(k in t for k in ('abdominoplasty', 'tummy', 'liposuction', 'body lift', 'lipoplasty')):
            art = 'ps-art-tummy'
        elif any(k in t for k in ('breast', 'mammoplasty')):
            art = 'ps-art-breast'
        elif 'hair' in t:
            art = 'ps-art-hair'
        else:
            art = 'ps-art-face'
    elif cat == 'obesity':
        art = 'ps-art-stomach'
    elif cat == 'neuro':
        art = 'ps-art-cervical' if 'spine' in t else 'ps-art-neuro'
    elif cat == 'dental':
        art = 'ps-art-dental'
    elif cat == 'eye':
        art = 'ps-art-eye'
    elif cat in ('urology', 'kidney'):
        art = 'ps-art-kidney'
    elif cat == 'liver':
        art = 'ps-art-liver'
    elif cat in ('gynae', 'fertility'):
        art = 'ps-art-gynae'
    elif cat == 'cancer':
        if 'breast' in t:
            art = 'ps-art-breast'
        elif any(k in t for k in ('brain', 'pituitary', 'acoustic')):
            art = 'ps-art-neuro'
        elif any(k in t for k in ('thyroid', 'parotid')):
            art = 'ps-art-thyroid'
        elif any(k in t for k in ('renal', 'kidney', 'prostate', 'bladder')):
            art = 'ps-art-kidney'
        elif any(k in t for k in ('endometrial', 'ovarian', 'uter', 'cervical')):
            art = 'ps-art-gynae'
        elif any(k in t for k in ('oral', 'mouth', 'jaw', 'skin')):
            art = 'ps-art-face'
        else:
            art = 'ps-art-cancer'
    else:
        if any(k in t for k in ('thyroid', 'neck', 'parathyroid')):
            art = 'ps-art-thyroid'
        elif any(k in t for k in ('foot', 'ankle', 'diabetic foot')):
            art = 'ps-art-foot'
        elif any(k in t for k in ('breast', 'abscess')):
            art = 'ps-art-breast'
        elif any(k in t for k in ('gall', 'liver', 'biliary', 'pancrea')):
            art = 'ps-art-liver'
        elif any(k in t for k in ('kidney', 'renal', 'prostate', 'bladder', 'uro')):
            art = 'ps-art-kidney'
        else:
            art = 'ps-art-general'
    return '%s %s' % (art, hv)


def _card_html(c):
    return (
        '<a class="ps-card" href="/%s"><img src="%s" width="640" height="320" alt="" loading="lazy">'
        '<span class="ps-cTag">%s</span><h3>%s</h3><span class="ps-cMore">Read Story%s</span></a>'
    ) % (esc(c['file']), esc(c['img']), esc(c['tag']), esc(c['title']), CARD_ARROW)


def more_section(d, fl):
    global STORY_POOL
    if STORY_POOL is None:
        STORY_POOL = _load_story_pool()
    rng = random.Random(int(hashlib.sha256(d['file'].encode()).hexdigest()[:16], 16))
    cat = fl.get('category') or 'general'
    same_p = [c for c in STORY_POOL if c['file'] != d['file'] and c['cat'] == cat and c['q'] >= 2]
    same_v = [c for c in STORY_POOL if c['file'] != d['file'] and c['cat'] == cat and c['q'] == 1]
    other_p = [c for c in STORY_POOL if c['file'] != d['file'] and c['cat'] != cat and c['q'] >= 2]
    rng.shuffle(same_p); rng.shuffle(same_v); rng.shuffle(other_p)
    picked = (same_p[:6] + same_v[:max(0, 6 - len(same_p[:6]))] + other_p)[:17]
    if len(picked) < 17:
        used = {c['file'] for c in picked} | {d['file']}
        rest = [c for c in STORY_POOL if c['file'] not in used]
        rng.shuffle(rest)
        picked.extend(rest[:17 - len(picked)])
    track = re.search(r'(<div class="ps-track"[^>]*>).*?(</div><div class="ps-sctl")', MORE, re.S)
    return MORE[:track.start()] + track.group(1) + ''.join(_card_html(c) for c in picked) + track.group(2) + MORE[track.end():]


def build(f):
    if f in PROTECTED:
        raise SystemExit('refusing to overwrite template ' + f)
    d = load_json(os.path.join(DATA, slug(f) + '.json'))
    fl = load_json(os.path.join(FIELDS, slug(f) + '.json'))
    if not d or not fl:
        raise SystemExit('missing data or fields for ' + f)
    his = {'his': 'His', 'her': 'Her', 'their': 'Their'}[fl.get('pronoun', 'his')]
    name, country, treat = fl['patient'], fl['country'], fl['treatment']
    sign = dict(d.get('sign') or {}); sign.update(fl.get('sign') or {})
    sign_name = sign.get('name') or name
    sign_place = sign.get('place') or country
    closing = (sign.get('closing') or 'Thank you').rstrip(',') + ','
    m = d['media']
    has_vital_yt = bool((d.get('vital') or {}).get('yt'))
    og_image = d['og_image'] or (('https://i.ytimg.com/vi/%s/hqdefault.jpg' % m['yt']) if m['type'] == 'video'
                                 else (LIVE + '/' + m['src']) if m['type'] == 'photo' else LIVE + '/assets/home/logo.png')
    amp = ('<link rel="amphtml" href="%s">\n' % esc(d['amphtml'])) if d['amphtml'] else ''
    head = ('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="UTF-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n<meta name="keywords" content="%s">\n'
            '<meta name="robots" content="%s">\n<meta name="author" content="%s">\n'
            '<meta itemprop="url" name="twitter:url" property="og:url" content="%s">\n'
            '<meta itemprop="name" name="twitter:title" property="og:title" content="%s">\n'
            '<meta itemprop="description" name="twitter:description" property="og:description" content="%s">\n'
            '<meta itemprop="image" name="twitter:image" property="og:image" content="%s">\n'
            '<meta property="og:type" content="article">\n<meta name="twitter:card" content="summary">\n'
            '<meta name="twitter:site" content="@dheeraj_bojwani">\n<link rel="canonical" href="%s">\n%s'
            ) % (esc(d['title']), esc(d['description']), esc(d['keywords']), esc(d['robots']), esc(d['author']),
                 esc(d['canonical']), esc(d['og_title']), esc(d['og_description']), esc(og_image), esc(d['canonical']), amp)
    head += HEAD_SHELL + jsonld(d, fl) + '</head>\n'
    par = d['crumb_parent']
    crumb = ('<div class="n-crumb" role="navigation" aria-label="Breadcrumb"><ol class="n-wrap"><li><a href="/" aria-label="Home">'
             '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 10v9.5h4.5V14h4v5.5h4.5V10"/></svg>'
             'Home</a></li><li><a href="%s">%s</a></li><li aria-current="page">%s</li></ol></div>\n'
             ) % (esc(par['href']), esc(par['text']), esc(d['crumb_current']))
    h1 = d['h1']; em = fl.get('h1_em', '')
    h1_html = (esc(h1[:-len(em)]) + '<em>' + esc(h1[-len(em):]) + '</em>') if em and h1.endswith(em) and len(em) < len(h1) else esc(h1)
    wa_btn = '<a class="n-btn sf-waSolid" href="%s" target="_blank" rel="noopener">%sWhatsApp Us</a>' % (WA_LINK, SVG['wa'])
    gold_ic = SVG['g_treat'].replace('stroke-width="2"', 'stroke-width="1.9"')
    hero = ('<section class="sf-hero3 ps-hero %s ps-halftone ps-ht-soft"><div class="sf-w ps-hGrid"><div class="ps-hTxt">'
            '<a class="sf-h3Eye" href="%s">Patient Success Story%s</a><h1>%s</h1><p class="sf-h3Sub">%s</p>'
            '<p class="sf-h3Btns"><a class="n-btn gold" href="/quote.html">%sGet Expert Opinion<i class="ar">&rarr;</i></a>'
            '<a class="sf-h3Wa" href="%s" target="_blank" rel="noopener">%sWhatsApp Us</a></p></div></div></section>\n'
            ) % (hero_art_class(d, fl), esc(par['href']), SVG['eye'], h1_html, esc(fl['hero_lead']), gold_ic, WA_LINK, SVG['wa'])
    # media row
    who = '%s, %s' % (name, country)
    if m['type'] == 'video':
        r_pool = ('4.6', '4.7', '4.8', '4.9', '5.0', '4.8', '4.9', '4.7', '4.5', '4.9')
        r_str = str(fl.get('rating') or r_pool[int(hashlib.sha256(f.encode()).hexdigest()[:8], 16) % len(r_pool)])
        r_val = float(r_str)
        r_full = int(r_val)
        r_frac = round((r_val - r_full) * 100)
        stars = SVG['star'] * r_full
        if r_frac > 0:
            stars += '<span class="ps-rPart"><span class="ps-rBg">%s</span><span class="ps-rFg" style="width:%d%%">%s</span></span>' % (SVG['star'], r_frac, SVG['star'])
        media = ('<div class="ps-mediaRow"><figure class="ps-video"><div class="ps-frame"><button type="button" class="ps-play" data-yt="%s" data-title="%s" aria-label="Play video: %s">'
                 '<img src="https://i.ytimg.com/vi/%s/hqdefault.jpg" width="480" height="360" alt="" fetchpriority="high"><span class="ps-pBtn">%s</span></button></div>'
                 '<figcaption><div class="ps-cap"><b>%s</b><span>%s · Watch %s Video</span></div>'
                 '<p class="ps-rate" aria-label="Patient feedback: %s out of 5 stars"><span class="ps-rStars" aria-hidden="true">%s</span>'
                 '<span class="ps-rTxt"><b>%s</b><small>Patient Feedback</small></span></p></figcaption></figure></div>'
                 ) % (m['yt'], esc(who + ' – ' + treat), esc(who + ', ' + treat), m['yt'], SVG['play'], esc(who), esc(treat), his, esc(r_str), stars, esc(r_str))
    elif m['type'] == 'photo':
        dims = img_dims(m['src'], m.get('w'), m.get('h'))
        alt = fl.get('photo_alt') or '%s from %s during %s treatment in India' % (name, country, treat)
        pquote = fl.get('photo_quote') or fl['pull_quote']
        media = ('<div class="ps-mediaRow"><figure class="ps-photo"><img src="%s"%s alt="%s" fetchpriority="high">'
                 '<figcaption>%s<p>%s</p><b>%s</b></figcaption></figure></div>'
                 ) % (esc(m['src']), dims, esc(alt), SVG['photo_q'], esc(pquote), esc(who))
    else:
        media = ''
    por_html = '<span class="ps-init" aria-hidden="true">%s</span>' % esc(initials(sign_name if sign.get('name') else name))
    ver_html = ('<span class="ps-ver"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="#16A34A"/>'
                '<path d="m8.2 12.4 2.5 2.5 5.3-5.6" fill="none" stroke="#fff" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/>'
                '</svg>Verified Patient</span>')
    sign_html = ('<div class="ps-ownCard"><div class="ps-endHead"><p class="sf-eye">In %s Own Words</p></div>'
                 '<div class="ps-sign ps-signQ ps-signE%s">%s<div class="ps-signT">'
                 '<h2>“%s”</h2><div class="ps-signFoot"><div class="ps-signWho"><span class="ps-signSay">%s</span>'
                 '<p class="ps-signMeta"><b>%s</b><span class="ps-signDot" aria-hidden="true">&middot;</span><span>%s</span></p></div>'
                 '%s</div></div></div></div>'
                 ) % (his, ' ps-signW' if len(fl['own_words']) > 36 else '', por_html,
                      hl_split(fl['own_words'], fl.get('own_words_hl', '')),
                      esc(closing), esc(sign_name), esc(sign_place), ver_html)
    gl = [('g_patient', 'Patient', name), ('g_from', 'From', country), ('g_treat', 'Treatment', treat)]
    for row in (fl.get('glance') or [])[:2]:
        gl.append(('g_team' if len(gl) == 3 else 'g_arr', row['label'], row['value']))
    if len(gl) < 5:
        gl.append(('g_arr', 'Arranged By', 'Dheeraj Bojwani Consultants'))
    dl = ''.join('<div><dt><i>%s</i>%s</dt><dd>%s</dd></div>' % (SVG[k], esc(l), esc(v)) for k, l, v in gl)
    vital = vital_html(d)
    left_col = '<article class="ps-letter">%s<div class="ps-body">%s</div>%s</article>' % (media, body_html(d, fl), sign_html)
    if vital:
        left_col = '<div class="ps-col">%s%s</div>' % (left_col, vital)
    story = ('<section class="sf-sec ps-story" id="story"><div class="sf-w ps-mGrid">%s'
             '<aside class="ps-side"><div class="ps-glance"><h3>Story at a Glance</h3><dl>%s</dl></div>'
             '<div class="ps-ask"><h3>Need the Same Treatment?</h3><p>Send your reports and get a no-obligation medical opinion from senior surgeons in India.</p>'
             '<a class="n-btn gold" href="/quote.html">Get Expert Opinion<i class="ar">&rarr;</i></a>%s</div></aside></div>%s</section>\n'
             ) % (left_col, dl, wa_btn, pager_html(f))
    steps = ''.join('<li><b>%d</b><h3>%s</h3><p>%s</p></li>' % (i + 1, esc(s['t']), esc(s['d'])) for i, s in enumerate(fl['steps'][:5]))
    first = fl.get('first_name') or name
    jour = ('<section class="sf-sec sf-tint ps-jour"><div class="sf-w"><div class="sf-h sf-hc"><p class="sf-eye">The Journey</p>'
            '<h2>%s’s Path to <span>%s</span></h2></div><ol class="ps-steps">%s</ol></div></section>\n'
            ) % (esc(first), esc(fl['journey_hl']), steps)
    dirs = dir_section(d)
    cta_phrase = 'No-Obligation Expert Medical Opinion'
    cta = ('<section class="sf-cta"><div class="sf-w sf-ctaGrid"><div><h2>Get a <em>%s</em> for %s in India</h2>'
           '<ul class="sf-phones"><li><a class="sf-wg" href="%s" target="_blank" rel="noopener" aria-label="WhatsApp" title="WhatsApp">%s</a>%s<span>India &amp; International</span>'
           '<a href="tel:+919860755000">+91-9860755000</a> / <a href="tel:+919371136499">+91-9371136499</a></li></ul></div>'
           '<p class="sf-ctaBtns"><a class="n-btn gold" href="/quote.html">Click Here for Expert Opinion<i class="ar">&rarr;</i></a>%s</p></div></section>\n'
           ) % (cta_phrase, esc(fl.get('cta_treatment') or treat), WA_LINK, SVG['wa_gold'], SVG['phone'], wa_btn)
    body_top = BODY_TOP.replace('ps-page">', 'ps-page ps-lt">', 1)
    page = (head + body_top + '<main>\n' + crumb + hero + story + jour + dirs + cta + more_section(d, fl)
            + ('\n' + PLAY_JS if (m['type'] == 'video' or has_vital_yt) else '') + '\n' + AUTHOR_SEC + FOOT)
    with open(os.path.join(SITE, f), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(page)
    return f


if __name__ == '__main__':
    args = sys.argv[1:]
    if args == ['--all']:
        args = [n[:-5] + '.html' for n in sorted(os.listdir(FIELDS)) if n.endswith('.json')]
    for a in args:
        print('built', build(os.path.basename(a)))
