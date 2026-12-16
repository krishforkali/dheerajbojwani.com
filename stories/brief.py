"""Step 2 helper: print a compact brief for the AI that writes fields/<slug>.json.

Usage:  python -X utf8 stories/brief.py FILE.html [FILE.html ...]
        python -X utf8 stories/brief.py --todo 10      # next 10 'ok' pages with no fields file yet
Prints, per page: the facts the script already knows, the story as plain text, and an
empty fields skeleton to fill in. See README.md for the rules.
"""
import os, sys, json
from lib import *

SKELETON = {
    "patient": "", "first_name": "", "country": "", "pronoun": "his", "treatment": "",
    "category": "", "h1_em": "", "hero_lead": "", "photo_quote": "", "pull_quote": "",
    "own_words": "", "own_words_hl": "", "journey_hl": "",
    "steps": [{"t": "", "d": ""}, {"t": "", "d": ""}, {"t": "", "d": ""}, {"t": "", "d": ""}, {"t": "", "d": ""}],
    "glance": [{"label": "Hospital", "value": ""}],
    "cta_treatment": ""
}


def todo(n):
    idx = load_json(os.path.join(DATA, '_index.json'), {})
    nh = os.path.join(ROOT, 'needs-human.txt')
    held = open(nh, encoding='utf-8').read() if os.path.exists(nh) else ''
    out = []
    for f, v in idx.items():
        if v['status'] == 'ok' and f not in held and not os.path.exists(os.path.join(FIELDS, slug(f) + '.json')):
            out.append(f)
    return out[:n]


def brief(f):
    d = load_json(os.path.join(DATA, slug(f) + '.json'))
    print('=' * 70)
    print('FILE:', f, '-> write stories/fields/%s.json' % slug(f))
    print('MEDIA:', d['media']['type'], '| H1:', d['h1'])
    if d.get('sign'): print('SIGN-OFF:', d['sign'])
    if d.get('video_head'): print('VIDEO HEADER:', d['video_head'])
    if d.get('cta_hint'): print('OLD CTA TREATMENT:', d['cta_hint'])
    print('STORY:')
    for i, b in enumerate(d['blocks'], 1):
        t = text_of(b['html']) if b['tag'] != 'ul' else ' • '.join(text_of(x) for x in b.get('items', []))
        print('[%d%s] %s' % (i, ' H' if b['tag'] == 'h3' else '', t))
    sk = dict(SKELETON)
    if d['media']['type'] != 'photo': sk.pop('photo_quote')
    print('FIELDS SKELETON:', json.dumps(sk, ensure_ascii=False))


if __name__ == '__main__':
    a = sys.argv[1:]
    files = todo(int(a[1])) if a[:1] == ['--todo'] else a
    for f in files:
        brief(os.path.basename(f))
