"""Step 1 (no AI): read old English testimonial pages and write stories/data/<slug>.json.

Usage:  python -X utf8 stories/extract.py            # all candidates
        python -X utf8 stories/extract.py FILE.html  # just these
Writes stories/data/_index.json  (file -> status, media, words, flags).
A page that was already converted (has class "ps-page") is read from
stories/originals/ instead, so extraction can be re-run safely.
"""
import os, re, sys, shutil, json
from bs4 import BeautifulSoup, NavigableString, Comment
from lib import *

HUB_PARENTS = ('experience-treatment-patients-india.html', 'International-Patient-Video-India1.html',
               'International-Patient-Video-India2.html', 'International-Patient-Video-India3.html',
               'surgery-india-testimonials.html', 'surgery-videos.html')
NAME_RX = re.compile(r'patient|testimonial|experience|success-story|story', re.I)
LANG_RX = re.compile(r'^(ar|fr|bn|ru|arabic|french|bangla|russian)[-_]', re.I)
YT_RX = re.compile(r'(?:youtube(?:-nocookie)?\.com/(?:embed/|v/|watch\?v=)|youtu\.be/)([A-Za-z0-9_-]{11})')
SSI_RX = re.compile(r'<!--#include virtual="/?includes/(?:desktop|mobile)-link\.php" ?-->')
ALLOWED = {'a', 'strong', 'b', 'em', 'i', 'br', 'h2', 'h3', 'h4', 'ul', 'ol', 'li', 'p'}
CLOSINGS = re.compile(r"^(thank(s| you)[^\w]*|yours'?[’']?\s*(faithfully|sincerely|truly)|regards|best regards|kind regards|with regards|sincerely|warm regards|gratefully)[,.!\s]*$", re.I)
JUNK_IMG_RX = re.compile(r'(?i)(arrow|icon|logo|button|whatsapp|download|banner|star|quote|spacer|bullet|down-thumb)')

SEC_PATTERNS = (
    ('surgeons', re.compile(r'(?i)^(?:list of (?:top|best)|top|best)\b.*?(?:surgeon|doctor|cardiologist)')),
    ('hospitals', re.compile(r'(?i)^(?:list of (?:top|best)|top|best)\b.*?(?:hospital|center|centre|clinic)')),
    ('services', re.compile(r'(?i)^special services\b')),
    ('why', re.compile(r'(?i)^why (?:choose|get)\b')),
    ('about_city', re.compile(r'(?i)^about\b')),
)
STORY_START_RX = re.compile(r'(?i)^international patient experiences?\b')
COUNTRY_HEAD_RX = re.compile(r'(?i)some of the common countries|common countries from which patients')


def candidates():
    out = []
    for f in sorted(os.listdir(SITE)):
        if not f.endswith('.html') or LANG_RX.match(f) or f.endswith('-mock1.html') or f.endswith('-mock2.html'):
            continue
        path = os.path.join(SITE, f)
        if NAME_RX.search(f):
            out.append(f); continue
        head = read_text(path)[:12000]
        m = re.search(r'class="breadcrumb".{0,600}', head, re.S)
        if m and any(h in m.group(0) for h in HUB_PARENTS):
            out.append(f)
    return out


def source_html(f):
    """Original markup: the snapshot if we have one, else the live file (snapshotting it)."""
    snap = os.path.join(ORIG, f)
    live = os.path.join(SITE, f)
    if os.path.exists(snap):
        return read_text(snap)
    t = read_text(live)
    if 'ps-page' in t[:6000]:
        return None  # converted and no snapshot (e.g. the two templates)
    shutil.copyfile(live, snap)
    return t


def fix_url(u):
    u = SSI_RX.sub(LIVE, u or '').strip()
    u = re.sub(r'^https?://www\.dheerajbojwani\.com//+', LIVE + '/', u)
    if u.startswith('//'):
        u = 'https:' + u
    return u


def meta(soup, **attrs):
    t = soup.find('meta', attrs=attrs)
    return (t.get('content') or '').strip() if t else ''


def clean_fragment(tag):
    """Return cleaned inner HTML of a <p>/<li> etc: only ALLOWED tags, attrs stripped (href kept)."""
    for c in tag.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()
    for t in tag.find_all(True):
        if t.name in ('img', 'input'):
            t.unwrap(); continue
        if t.name in ('iframe', 'object', 'embed', 'script', 'style', 'param', 'video', 'form', 'button'):
            t.decompose(); continue
    for t in tag.find_all(True):
        if t.name not in ALLOWED or t.name == 'p':
            t.unwrap(); continue
        href = t.get('href') if t.name == 'a' else None
        t.attrs = {}
        if href:
            href = fix_url(href)
            if href.startswith(LIVE + '/'):
                href = '/' + href[len(LIVE) + 1:]
            t['href'] = href
        if t.name == 'b': t.name = 'strong'
        if t.name == 'i': t.name = 'em'
    s = tag.decode_contents()
    s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r'^(<br/?>\s*)+|(\s*<br/?>)+$', '', s)
    s = re.sub(r'<(strong|em)>\s*</\1>', '', s)
    return s.replace('<br/>', '<br>').strip()


def find_yt_in(node):
    if node is None:
        return None
    for t in node.find_all(['iframe', 'embed', 'object', 'param', 'a', 'video', 'source']):
        for attr in ('src', 'data', 'value', 'href'):
            m = YT_RX.search(t.get(attr) or '')
            if m:
                return m.group(1)
    m = YT_RX.search(str(node))
    return m.group(1) if m else None


def fmt_iso_dur(dur):
    if not dur:
        return ''
    m = re.match(r'^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$', dur.strip(), re.I)
    if not m:
        return ''
    h, mn, s = (int(x or 0) for x in m.groups())
    if h:
        return '%d:%02d:%02d' % (h, mn, s)
    return '%d:%02d' % (mn, s)


def find_sign(blocks):
    """Look at the last few blocks for 'Thank You,<br>Name<br>Country'. Returns (sign, index) or (None, None)."""
    for i in range(len(blocks) - 1, max(-1, len(blocks) - 4), -1):
        b = blocks[i]
        if b['tag'] != 'p':
            continue
        parts = [text_of(x).strip(' ,') for x in re.split(r'<br>', b['html'])]
        parts = [p for p in parts if p]
        if not parts or len(parts) > 5 or len(text_of(b['html'])) > 160:
            continue
        closing = ''
        if CLOSINGS.match(parts[0]) or (len(parts[0]) < 30 and re.match(r'(?i)thank', parts[0])):
            closing = parts.pop(0)
        if not parts or len(parts) > 3:
            continue
        name = parts[0]
        place = ', '.join(parts[1:]) if len(parts) > 1 else ''
        if len(name) > 60 or len(place) > 60:
            continue
        if not closing and not place:
            continue
        return {'closing': closing, 'name': name, 'place': place}, i
    return None, None


def extract_vital(content, jsonld):
    """Extract the 'Vital Information' heading + .block-content1 guide video, removing them from content."""
    b1 = content.find(class_='block-content1')
    vhead = None
    for h in content.find_all(['h2', 'h3', 'h4']):
        if re.search(r'(?i)vital information', h.get_text(' ', strip=True)):
            vhead = h
            break
    if not b1 and not vhead:
        return None
    vi_yt = find_yt_in(b1)
    heading = ''
    phone = '+91-9371136499'
    wa = ''
    iframe_title = ''
    if b1:
        fr = b1.find('iframe')
        if fr and fr.get('title'):
            iframe_title = fr.get('title').strip()
    if vhead:
        raw_t = vhead.get_text('\n', strip=True)
        lines = [re.sub(r'\s+', ' ', x).strip() for x in raw_t.split('\n') if x.strip()]
        keep = [l for l in lines if not re.match(r'(?i)^(phone\b|/?\s*whatsapp\b|chat$|\+?[\d\s-]+$)', l)]
        heading = ' — '.join(keep) if keep else 'Vital Information'
        tel_a = vhead.find('a', href=re.compile(r'^tel:', re.I))
        if tel_a and tel_a.get_text(strip=True):
            phone = tel_a.get_text(strip=True)
        wa_a = vhead.find('a', href=re.compile(r'whatsapp|wa\.me', re.I))
        if wa_a and wa_a.get('href'):
            wa = fix_url(wa_a['href'])
        vhead.decompose()
    if b1:
        b1.decompose()
    if not vi_yt and not heading:
        return None
    video_title = iframe_title
    duration = ''
    for o in jsonld:
        if isinstance(o, dict) and o.get('@type') == 'VideoObject' and vi_yt and vi_yt in (o.get('embedUrl') or ''):
            video_title = o.get('name') or video_title
            duration = fmt_iso_dur(o.get('duration'))
            break
    return {
        'heading': heading or 'Vital Information',
        'yt': vi_yt or '',
        'video_title': video_title,
        'duration': duration,
        'phone': phone,
        'wa': wa,
    }


def extract_images(content):
    """Collect all real images in #content with section context ('top', 'story', 'city')."""
    imgs = []
    seen = set()
    for img in content.find_all('img'):
        src = (img.get('src') or '').strip()
        if not src or JUNK_IMG_RX.search(src):
            continue
        src = fix_url(src)
        if src.startswith(LIVE + '/'):
            src = src[len(LIVE) + 1:]
        src = src.lstrip('/')
        if src in seen:
            continue
        seen.add(src)
        ctx = 'top'
        if img.find_parent(class_='block-content') is not None:
            ctx = 'story'
        else:
            prev_h = img.find_previous(['h2', 'h3', 'h4'])
            if prev_h and re.match(r'(?i)^about\b', prev_h.get_text(' ', strip=True)):
                ctx = 'city'
        imgs.append({
            'src': src,
            'alt': (img.get('alt') or '').strip(),
            'w': img.get('width'),
            'h': img.get('height'),
            'ctx': ctx,
        })
    return imgs


def extract_tables(content):
    """Extract tables (especially country tables) before cleanup."""
    countries = None
    tables = []
    for tbl in list(content.find_all('table')):
        cells = []
        for c in tbl.find_all(['td', 'th']):
            t = re.sub(r'\s+', ' ', c.get_text(' ', strip=True)).strip()
            if t and t not in cells:
                cells.append(t)
        prev_h = tbl.find_previous(['h2', 'h3', 'h4', 'p'])
        head_txt = re.sub(r'\s+', ' ', prev_h.get_text(' ', strip=True)) if prev_h else ''
        if cells and (COUNTRY_HEAD_RX.search(head_txt) or (len(cells) >= 6 and all(len(c) <= 35 for c in cells) and not tbl.find('th'))):
            countries = {'heading': head_txt or 'Common Countries Patients Travel From', 'items': cells}
            if prev_h and COUNTRY_HEAD_RX.search(head_txt):
                prev_h.decompose()
        elif cells:
            rows = []
            for tr in tbl.find_all('tr'):
                row = [re.sub(r'\s+', ' ', td.get_text(' ', strip=True)).strip() for td in tr.find_all(['th', 'td'])]
                if any(row):
                    rows.append(row)
            if rows:
                tables.append({'heading': head_txt, 'rows': rows})
        tbl.decompose()
    return countries, tables


def partition_sections(blocks, imgs):
    """Separate directory/service/why/about-city sections from patient story narrative blocks."""
    story_blocks = []
    sections = []
    cur = None
    used_srcs = set()
    city_img = next((im for im in imgs if im['ctx'] == 'city'), None)

    for b in blocks:
        t = text_of(b['html']).strip()
        if b['tag'] == 'h3':
            if STORY_START_RX.match(t):
                cur = None
                continue
            matched = None
            for kind, rx in SEC_PATTERNS:
                if rx.match(t):
                    matched = kind
                    break
            if matched:
                cur = {'kind': matched, 'heading': t, 'blocks': []}
                if matched == 'about_city' and city_img and city_img['src'] not in used_srcs:
                    cur['image'] = {k: city_img[k] for k in ('src', 'alt', 'w', 'h')}
                    used_srcs.add(city_img['src'])
                sections.append(cur)
                continue
            else:
                cur = None
        if cur is not None:
            cur['blocks'].append(b)
        else:
            story_blocks.append(b)

    return story_blocks, sections, used_srcs


def extract(f):
    html_src = source_html(f)
    if html_src is None:
        return {'file': f, 'status': 'skip', 'flags': ['already converted (template)']}
    raw = SSI_RX.sub(LIVE, html_src)
    soup = BeautifulSoup(raw, 'html.parser')
    d = {'file': f, 'slug': slug(f), 'flags': []}
    d['title'] = text_of(str(soup.title)) if soup.title else ''
    d['description'] = meta(soup, name='description')
    d['keywords'] = meta(soup, name='keywords')
    d['robots'] = meta(soup, name='robots') or 'index,follow'
    d['author'] = meta(soup, name='author') or 'Mr. Ankit Sharma'
    d['og_title'] = meta(soup, property='og:title') or d['title']
    d['og_description'] = meta(soup, property='og:description') or d['description']
    d['og_image'] = fix_url(meta(soup, property='og:image'))
    can = soup.find('link', rel='canonical')
    amp = soup.find('link', rel='amphtml')
    d['canonical'] = fix_url(can['href']) if can and can.get('href') else LIVE + '/' + f
    d['amphtml'] = fix_url(amp['href']) if amp and amp.get('href') else ''
    d['jsonld'] = []
    for s in soup.find_all('script', type='application/ld+json'):
        txt = s.string or s.get_text()
        txt = re.sub(r'https?://www\.dheerajbojwani\.com//+', LIVE + '/', txt)
        obj = None
        for fix in (lambda x: x, lambda x: re.sub(r',\s*([}\]])', r'\1', x),
                    lambda x: re.sub(r'([}\]"0-9])(\s*\n\s*)(")', r'\1,\2\3', re.sub(r',\s*([}\]])', r'\1', x))):
            try:
                obj = json.loads(fix(txt)); break
            except Exception:
                pass
        if obj is None:
            d['flags'].append('jsonld unparsable (dropped)')
        else:
            d['jsonld'].append(obj)
    h1 = soup.find('h1')
    d['h1'] = re.sub(r'\s+', ' ', h1.get_text(' ', strip=True)) if h1 else d['title']
    # breadcrumb
    bc = soup.find(class_='breadcrumb')
    d['crumb_parent'] = {'href': '/experience-treatment-patients-india.html', 'text': "Patient's Experience in India"}
    d['crumb_current'] = d['h1']
    if bc:
        links = bc.find_all('a')
        if len(links) >= 2:
            href = fix_url(links[-1].get('href', ''))
            if href.startswith(LIVE): href = href[len(LIVE):] or '/'
            d['crumb_parent'] = {'href': href, 'text': links[-1].get_text(' ', strip=True)}
        last = bc.get_text(' ', strip=True).split('>>')[-1].replace('»', '').strip()
        if last and len(last) < 200: d['crumb_current'] = last
    content = soup.find(id='content')
    if content is None:
        d['status'] = 'manual'; d['flags'].append('no #content section')
        d['blocks'] = []; d['media'] = {'type': 'none'}
        return d

    # 1. Extract images before decomposing anything
    imgs = extract_images(content)
    # 2. Extract Vital Information + secondary procedure guide video before decomposing block-content1
    vital = extract_vital(content, d['jsonld'])
    # 3. Primary patient media (YouTube outside block-content1, and/or real images)
    yt = find_yt_in(content)
    photo = {k: imgs[0][k] for k in ('src', 'alt', 'w', 'h')} if imgs else None
    if yt:
        d['media'] = {'type': 'video', 'yt': yt}
        if photo:
            d['media']['photo'] = photo
    elif photo:
        d['media'] = {'type': 'photo', **photo}
        if not os.path.exists(os.path.join(SITE, photo['src'])):
            d['flags'].append('photo file missing: ' + photo['src'])
    elif vital and vital.get('yt'):
        # Video-only page whose only video was inside block-content1
        d['media'] = {'type': 'video', 'yt': vital['yt']}
        vital['yt'] = ''
    else:
        d['media'] = {'type': 'none'}
    if vital:
        d['vital'] = vital

    if content.find(['object', 'embed'], attrs={'data': re.compile(r'\.swf', re.I)}) or re.search(r'\.swf', str(content), re.I):
        d['flags'].append('had flash .swf')
    # hint: treatment named in the old CTA box ("Quote For Cancer Surgery in India")
    d['cta_hint'] = ''
    cb = content.find(class_=re.compile(r'clikhere'))
    if cb:
        m = re.search(r'(?i)quote\s+for\s+(.+?)(?:\s+in\s+[A-Z][\w ]*)?\s*:?\s*$', cb.find(['h3', 'h2', 'p']).get_text(' ', strip=True) if cb.find(['h3', 'h2', 'p']) else '')
        if m: d['cta_hint'] = m.group(1).strip()
    # drop junk before walking
    for t in content.find_all(class_=re.compile(r'fullwidth-to-actn|clikhere|dbright|keywords|cfa-|title-phn|download')):
        t.decompose()
    countries, tables = extract_tables(content)
    if countries:
        d['countries'] = countries
    if tables:
        d['tables'] = tables
        d['flags'].append('had data table')
    for t in content.find_all(['script', 'style', 'form', 'iframe', 'object', 'embed', 'noscript']):
        t.decompose()
    for a in content.find_all('a', href=re.compile(r'experience-treatment-patients-india|International-Patient-Video-India\d|surgery-india-testimonials|contact-dheerajbojwani|quote\.html')):
        if len(a.get_text(strip=True)) < 60 and (a.parent.name in ('p', 'div') and len(a.parent.get_text(strip=True)) < 70):
            a.parent.decompose()
    blocks = []
    for el in content.find_all(['p', 'h2', 'h3', 'h4', 'ul', 'ol', 'div']):
        if el.find_parent(['p', 'ul', 'ol']) is not None:
            continue
        if el.name == 'div':
            if el.find(['p', 'h2', 'h3', 'h4', 'ul', 'ol', 'div']):
                continue
        tag = 'p' if el.name in ('p', 'div') else ('h3' if el.name in ('h2', 'h3', 'h4') else el.name)
        if tag in ('ul', 'ol'):
            items = [clean_fragment(li) for li in el.find_all('li')]
            items = [i for i in items if text_of(i).strip()]
            if items: blocks.append({'tag': tag, 'items': items, 'html': ''.join('<li>%s</li>' % i for i in items)})
            continue
        h = clean_fragment(el)
        if not text_of(h).strip():
            continue
        blocks.append({'tag': tag, 'html': h})
    # loose text directly inside #content (not in any block)
    loose = ''.join(str(x) for x in content.children if isinstance(x, NavigableString) and not isinstance(x, Comment)).strip()
    if len(loose) > 40:
        d['flags'].append('loose text outside <p> (%d chars)' % len(loose))
    # split <p> blocks holding several paragraphs separated by double <br>
    out = []
    for b in blocks:
        if b['tag'] == 'p' and re.search(r'<br>\s*<br>', b['html']) and len(text_of(b['html'])) > 200:
            for part in re.split(r'(?:\s*<br>\s*){2,}', b['html']):
                if text_of(part).strip(): out.append({'tag': 'p', 'html': part.strip()})
        else:
            out.append(b)
    blocks = out
    # join paragraphs that were cut mid-sentence ("...charge very high" / "fees and ...")
    out = []
    for b in blocks:
        if out and b['tag'] == 'p' and out[-1]['tag'] == 'p' and re.match(r'^[a-z]', text_of(b['html'])) \
                and not re.search(r'[.!?:”"\)]\s*$', text_of(out[-1]['html'])):
            out[-1] = {'tag': 'p', 'html': out[-1]['html'].rstrip() + ' ' + b['html'].lstrip()}
        else:
            out.append(b)
    blocks = out
    # boiler lines anywhere: "See All Our Patient Testimonials", "Back to ..."
    blocks = [b for b in blocks if not re.match(r'(?i)^(see all( our)? patient|« ?back to|back to (patient|surgery|all))', text_of(b.get('html', '')))]
    # video pages often open with an h3 "Name, Country<br>Treatment"
    d['video_head'] = None
    if blocks and blocks[0]['tag'] == 'h3' and '<br>' in blocks[0]['html'] and len(text_of(blocks[0]['html'])) < 140:
        parts = [text_of(x).strip(' ,-') for x in blocks[0]['html'].split('<br>')]
        parts = [x for x in parts if x]
        if len(parts) == 2 and ',' in parts[0]:
            nm, pl = parts[0].rsplit(',', 1)
            d['video_head'] = {'name': nm.strip(), 'place': pl.strip(), 'treatment': parts[1]}
            blocks = blocks[1:]
    # drop trailing boiler lines ("Back to...", "Click here")
    while blocks and re.match(r'(?i)^(back to|« back|click here|to get (a )?free)', text_of(blocks[-1].get('html', ''))):
        blocks.pop()

    total_words = sum(len(words(b['html'])) for b in blocks)
    # Partition directory / city / service sections out of story blocks
    story_blocks, sections, used_srcs = partition_sections(blocks, imgs)

    # Extra story / content images not already used in media or About City
    media_src = photo['src'] if photo else ''
    story_images = []
    for im in imgs:
        if im['src'] == media_src or im['src'] in used_srcs:
            continue
        if not os.path.exists(os.path.join(SITE, im['src'])):
            d['flags'].append('extra image missing: ' + im['src'])
        story_images.append({k: im[k] for k in ('src', 'alt', 'w', 'h', 'ctx')})
    if story_images:
        d['extra_images'] = story_images

    # a closing alone in its own <p> ("Warm Regards,") followed by name lines: merge on story_blocks
    for i in range(len(story_blocks) - 1, max(-1, len(story_blocks) - 4), -1):
        if story_blocks[i]['tag'] == 'p' and CLOSINGS.match(text_of(story_blocks[i]['html'])) and i + 1 < len(story_blocks) and story_blocks[i + 1]['tag'] == 'p' and len(text_of(story_blocks[i + 1]['html'])) < 80:
            story_blocks[i] = {'tag': 'p', 'html': story_blocks[i]['html'] + '<br>' + story_blocks[i + 1]['html']}
            del story_blocks[i + 1]; break
    # sign-off
    sign, idx = find_sign(story_blocks)
    if sign:
        d['sign'] = sign
        story_blocks = story_blocks[:idx] + story_blocks[idx + 1:]
    elif story_blocks and story_blocks[-1]['tag'] == 'p' and CLOSINGS.match(text_of(story_blocks[-1]['html'])):
        d['sign'] = {'closing': text_of(story_blocks[-1]['html']).rstrip(','), 'name': '', 'place': ''}
        story_blocks = story_blocks[:-1]; d['flags'].append('sign-off has no name')
    else:
        d['sign'] = None; d['flags'].append('no sign-off found')

    d['blocks'] = story_blocks
    if sections:
        d['sections'] = sections
    d['words'] = total_words
    if d['words'] < 60:
        d['status'] = 'manual'; d['flags'].append('very little text')
    elif re.search(r'(?i)International-Patient-Video-India\d|experience-treatment-patients-india|surgery-india-testimonials|surgery-videos', f):
        d['status'] = 'skip'; d['flags'].append('hub page')
    elif not re.search(r'(?i)experience-treatment-patients|International-Patient-Video-India|testimonial', d['crumb_parent']['href']):
        d['status'] = 'skip'; d['flags'].append('not a patient story (parent %s)' % d['crumb_parent']['href'])
    else:
        d['status'] = 'ok'
    if f in PROTECTED:
        d['status'] = 'skip'; d['flags'].append('template')
    return d


def main(argv):
    files = argv or candidates()
    idx = load_json(os.path.join(DATA, '_index.json'), {})
    for f in files:
        try:
            d = extract(f)
        except Exception as e:
            d = {'file': f, 'status': 'manual', 'flags': ['extract error: %r' % e]}
        if d.get('slug'):
            save_json(os.path.join(DATA, d['slug'] + '.json'), d)
        idx[f] = {'status': d['status'], 'media': (d.get('media') or {}).get('type'),
                  'words': d.get('words', 0), 'sign': bool(d.get('sign')), 'flags': d.get('flags', [])}
    save_json(os.path.join(DATA, '_index.json'), dict(sorted(idx.items())))
    from collections import Counter
    print('pages:', len(files))
    print('status:', dict(Counter(v['status'] for k, v in idx.items() if k in files)))
    print('media :', dict(Counter(v['media'] for k, v in idx.items() if k in files)))


if __name__ == '__main__':
    main(sys.argv[1:])
