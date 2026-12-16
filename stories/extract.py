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
        if t.name in ('img', 'iframe', 'object', 'embed', 'script', 'style', 'param', 'video', 'form', 'input', 'button'):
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
    # media
    yt = None
    for t in content.find_all(['iframe', 'embed', 'object', 'param', 'a', 'video', 'source']):
        for attr in ('src', 'data', 'value', 'href'):
            m = YT_RX.search(t.get(attr) or '')
            if m: yt = m.group(1); break
        if yt: break
    if not yt:
        m = YT_RX.search(str(content))
        if m: yt = m.group(1)
    photo = None
    for img in content.find_all('img'):
        src = (img.get('src') or '').strip()
        if not src or re.search(r'(?i)(arrow|icon|logo|button|whatsapp|download|banner|star|quote|spacer|bullet)', src):
            continue
        src = fix_url(src)
        if src.startswith(LIVE + '/'): src = src[len(LIVE) + 1:]
        src = src.lstrip('/')
        photo = {'src': src, 'alt': (img.get('alt') or '').strip(), 'w': img.get('width'), 'h': img.get('height')}
        break
    if yt:
        d['media'] = {'type': 'video', 'yt': yt}
        if photo: d['media']['photo'] = photo
    elif photo:
        d['media'] = {'type': 'photo', **photo}
        if not os.path.exists(os.path.join(SITE, photo['src'])):
            d['flags'].append('photo file missing: ' + photo['src'])
    else:
        d['media'] = {'type': 'none'}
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
    for t in content.find_all(['script', 'style', 'form', 'iframe', 'object', 'embed', 'noscript', 'table']):
        if t.name == 'table': d['flags'].append('had table')
        t.decompose()
    for a in content.find_all('a', href=re.compile(r'experience-treatment-patients-india|International-Patient-Video-India\d|surgery-india-testimonials|contact-dheerajbojwani|quote\.html')):
        if len(a.get_text(strip=True)) < 60 and (a.parent.name in ('p', 'div') and len(a.parent.get_text(strip=True)) < 70):
            a.parent.decompose()
    blocks = []
    for el in content.find_all(['p', 'h2', 'h3', 'h4', 'ul', 'ol', 'div']):
        if el.find_parent(['p', 'ul', 'ol']) is not None:
            continue
        if el.name == 'div':
            # bare text directly in a div (no p children) counts as a paragraph
            if el.find(['p', 'h2', 'h3', 'h4', 'ul', 'ol', 'div']):
                continue
            if el.find_parent('div') is not None and el.find_parent('div') is not content and el.find_parent('div').find_parent(id='content') is None:
                pass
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
    # a closing alone in its own <p> ("Warm Regards,") followed by name lines: merge
    for i in range(len(blocks) - 1, max(-1, len(blocks) - 4), -1):
        if blocks[i]['tag'] == 'p' and CLOSINGS.match(text_of(blocks[i]['html'])) and i + 1 < len(blocks) and blocks[i + 1]['tag'] == 'p' and len(text_of(blocks[i + 1]['html'])) < 80:
            blocks[i] = {'tag': 'p', 'html': blocks[i]['html'] + '<br>' + blocks[i + 1]['html']}
            del blocks[i + 1]; break
    # sign-off
    sign, idx = find_sign(blocks)
    if sign:
        d['sign'] = sign
        blocks = blocks[:idx] + blocks[idx + 1:]
    elif blocks and blocks[-1]['tag'] == 'p' and CLOSINGS.match(text_of(blocks[-1]['html'])):
        d['sign'] = {'closing': text_of(blocks[-1]['html']).rstrip(','), 'name': '', 'place': ''}
        blocks = blocks[:-1]; d['flags'].append('sign-off has no name')
    else:
        d['sign'] = None; d['flags'].append('no sign-off found')
    # drop trailing boiler lines ("Back to...", "Click here")
    while blocks and re.match(r'(?i)^(back to|« back|click here|to get (a )?free)', text_of(blocks[-1].get('html', ''))):
        blocks.pop()
    d['blocks'] = blocks
    d['words'] = sum(len(words(b['html'])) for b in blocks)
    # hub/listing detection
    links_in = len(content.find_all('a'))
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
