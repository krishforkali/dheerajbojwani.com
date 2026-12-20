"""Step 4 (no AI): check fields files and built pages. Run after build.py.

Usage:  python -X utf8 stories/check.py FILE.html [...]
        python -X utf8 stories/check.py --all        # every page that has a fields file
Prints PASS/FAIL per page with reasons, writes stories/data/_checks.json. Exit code 1 if any FAIL.
"""
import os, re, sys
from collections import Counter
from html.parser import HTMLParser
from lib import *

FREE_OFFER = re.compile(r'(?i)\bfree\s+(no[- ]obligation|quote|opinion|consultation|medical|estimate|of cost|treatment plan|second)|\bfor free\b|\bfree\s*!')
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr', 'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse'}


def norm(s):
    s = text_of(s).lower().replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', s).strip()


class Balance(HTMLParser):
    def __init__(self):
        super().__init__(); self.stack = []; self.errors = []

    def handle_starttag(self, tag, a):
        if tag not in VOID: self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in VOID: return
        if self.stack and self.stack[-1] == tag: self.stack.pop()
        elif tag in self.stack:
            while self.stack and self.stack[-1] != tag: self.errors.append('unclosed <%s>' % self.stack.pop())
            self.stack.pop()
        else: self.errors.append('stray </%s>' % tag)


def check_fields(d, fl, story):
    e = []
    need = ['patient', 'country', 'pronoun', 'treatment', 'category', 'hero_lead', 'pull_quote', 'own_words', 'journey_hl', 'steps', 'cta_treatment']
    if d['media']['type'] == 'photo': need.append('photo_quote')
    for k in need:
        if not fl.get(k): e.append('field missing: ' + k)
    if fl.get('pronoun') not in ('his', 'her', 'their'): e.append('pronoun must be his/her/their')
    if fl.get('category') not in CATEGORIES: e.append('category not in list')
    for k in ('photo_quote', 'pull_quote', 'own_words'):
        if fl.get(k) and norm(fl[k]).rstrip('.!') not in story:
            e.append('%s is not word-for-word from the story' % k)
    if len(fl.get('own_words', '')) > 60: e.append('own_words longer than 60 characters')
    for k, sub in (('own_words_hl', 'own_words'), ('h1_em', None)):
        v = fl.get(k, '')
        whole = fl.get(sub, '') if sub else d['h1']
        if v and not whole.lower().endswith(v.lower()): e.append('%s must be the last words of %s' % (k, sub or 'the h1'))
    if not (60 <= len(fl.get('hero_lead', '')) <= 260): e.append('hero_lead should be 60-260 characters')
    steps = fl.get('steps') or []
    if len(steps) != 5: e.append('need exactly 5 steps')
    for s in steps:
        if not s.get('t') or not s.get('d'): e.append('step missing t or d')
        elif len(s['t']) > 32 or len(s['d']) > 115: e.append('step too long: ' + s['t'])
    if FREE_OFFER.search(' '.join(str(fl.get(k, '')) for k in ('hero_lead', 'cta_treatment', 'journey_hl')) + ' '.join(s.get('d', '') + s.get('t', '') for s in steps)):
        e.append('do not offer anything "free"')
    return e


def check(f):
    s = slug(f); e = []
    d = load_json(os.path.join(DATA, s + '.json')); fl = load_json(os.path.join(FIELDS, s + '.json'))
    path = os.path.join(SITE, f)
    if not d or not fl: return ['missing data or fields']
    story = norm(' '.join(b['html'] for b in d['blocks']) + ' ' + ' '.join(str(v) for v in (d.get('sign') or {}).values()))
    e += check_fields(d, fl, story)
    if not os.path.exists(path): return e + ['page not built']
    page = read_text(path)
    if 'ps-page' not in page: return e + ['page not built (old layout still there)']
    if '<!--#include' in page: e.append('SSI include left in page')
    outside = re.sub(r'<div class="ps-body">.*?</div>(?:<aside class="ps-vital".*?</aside>)?(?:<div class="ps-ownCard">)?<div class="ps-endHead">', '', page, flags=re.S)
    outside = re.sub(r'<section class="sf-sec ps-dirSec">.*?</section>', '', outside, flags=re.S)
    if FREE_OFFER.search(text_of(re.sub(r'<script.*?</script>', '', outside, flags=re.S))): e.append('"free" offer wording outside the story text')
    for tag, want in (('<title>', esc(d['title'])), ('name="description" content="', esc(d['description'])), ('rel="canonical" href="', esc(d['canonical']))):
        if tag + want not in page: e.append('head changed: ' + tag.split('"')[0].strip('<'))
    # every word of the old story text must still be there
    new_body = re.search(r'<div class="ps-body">(.*?)</div>(?:<aside class="ps-vital"|<div class="ps-ownCard">|<div class="ps-endHead">)', page, re.S)
    new_words = Counter(words(new_body.group(1))) if new_body else Counter()
    old = Counter(w for b in d['blocks'] for w in words(b['html']))
    miss = sum((old - new_words).values())
    if old and miss / sum(old.values()) > 0.02: e.append('story text lost: %d of %d words missing' % (miss, sum(old.values())))
    # vital video + directory/country preservation
    vital_yt = (d.get('vital') or {}).get('yt')
    if vital_yt and ('data-yt="' + vital_yt + '"') not in page:
        e.append('missing vital youtube video ' + vital_yt)
    keep_secs = [sc for sc in (d.get('sections') or []) if sc.get('kind') not in ('surgeons', 'hospitals')]
    if keep_secs or d.get('countries') or d.get('tables'):
        dir_m = re.search(r'<section class="sf-sec ps-dirSec">(.*?)</section>', page, re.S)
        if not dir_m:
            e.append('section missing: ps-dirSec')
        else:
            dw = Counter(words(dir_m.group(1)))
            old_d = Counter()
            for sc in keep_secs:
                old_d.update(words(sc['heading']))
                for b in sc['blocks']: old_d.update(words(b['html']))
            if d.get('countries'):
                old_d.update(words(d['countries'].get('heading', '')))
                for it in d['countries'].get('items', []): old_d.update(words(it))
            dmiss = sum((old_d - dw).values())
            if old_d and dmiss / sum(old_d.values()) > 0.02:
                e.append('directory text lost: %d of %d words missing' % (dmiss, sum(old_d.values())))
    for im in (d.get('extra_images') or []):
        if ('src="' + esc(im['src']) + '"') not in page:
            e.append('missing extra image in HTML ' + im['src'])
    for sc in (d.get('sections') or []):
        if sc.get('image') and ('src="' + esc(sc['image']['src']) + '"') not in page:
            e.append('missing city image in HTML ' + sc['image']['src'])
    for src in re.findall(r'<img src="([^"]+)"', page):
        if not src.startswith('http') and not os.path.exists(os.path.join(SITE, src.split('?')[0])):
            e.append('missing image ' + src)
    b = Balance(); b.feed(re.sub(r'<script.*?</script>', '', page, flags=re.S))
    if b.errors or [t for t in b.stack if t not in ('html', 'body')]: e.append('HTML not balanced: ' + ', '.join((b.errors + b.stack)[:4]))
    for k in ('ps-story', 'ps-jour', 'sf-cta', 'ps-moreS', 'ps-signQ', 'ps-glance'):
        if page.count(k) < 1: e.append('section missing: ' + k)
    if not re.search(r'\bps-art-[a-z]+\b', page):
        e.append('missing ps-art-* hero artwork class')
    return e


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['--all']:
        a = [n[:-5] + '.html' for n in sorted(os.listdir(FIELDS)) if n.endswith('.json')]
    res = load_json(os.path.join(DATA, '_checks.json'), {})
    bad = 0
    for f in a:
        f = os.path.basename(f); errs = check(f); res[f] = errs
        print(('PASS ' if not errs else 'FAIL ') + f + ''.join('\n     - ' + x for x in errs))
        bad += bool(errs)
    save_json(os.path.join(DATA, '_checks.json'), dict(sorted(res.items())))
    print('\n%d checked, %d passed, %d failed' % (len(a), len(a) - bad, bad))
    sys.exit(1 if bad else 0)
