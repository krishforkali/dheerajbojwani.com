"""Shared helpers for the patient-story converter (see README.md)."""
import json, os, re, html

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.normpath(os.path.join(ROOT, '..', 'site'))
DATA = os.path.join(ROOT, 'data')        # extracted from the old pages (script, no AI)
FIELDS = os.path.join(ROOT, 'fields')    # written by the AI step, one file per page
ORIG = os.path.join(ROOT, 'originals')   # untouched copies of the old pages
SHOTS = os.path.join(ROOT, 'shots')
LIVE = 'https://www.dheerajbojwani.com'
MOBILE = 'https://m.dheerajbojwani.com'

# The two finished pages that act as templates. Never overwritten by build.py.
TEMPLATE_VIDEO = 'cost-effective-spinal-treatment-India-surgeons.html'
TEMPLATE_PHOTO = 'iraq-patient-success-story-arthroscopic-knee-surgery-india.html'
PROTECTED = {TEMPLATE_VIDEO, TEMPLATE_PHOTO}

WA_TEXT = 'Hello%2C%0A%0AI%20Want%20Expert%20Medical%20Opinion%20for%20Medical%20Treatment%20and%20Surgery%20in%20India.%0A%0AThank%20you'
WA_LINK = 'https://api.whatsapp.com/send?phone=919860755000&amp;text=' + WA_TEXT

CATEGORIES = ['spine', 'neuro', 'joint', 'heart', 'cancer', 'cosmetic', 'dental', 'eye',
              'obesity', 'urology', 'gynae', 'kidney', 'liver', 'transplant', 'fertility',
              'general', 'other']

for d in (DATA, FIELDS, ORIG, SHOTS):
    os.makedirs(d, exist_ok=True)


def read_text(path):
    b = open(path, 'rb').read()
    for enc in ('utf-8', 'cp1252'):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            pass
    return b.decode('latin1')


def slug(file):
    return re.sub(r'\.html?$', '', file)


def load_json(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def save_json(path, obj):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write('\n')


def text_of(fragment):
    t = re.sub(r'<[^>]+>', ' ', fragment)
    return re.sub(r'\s+', ' ', html.unescape(t)).strip()


def words(fragment):
    return re.findall(r"[a-z0-9]+", text_of(fragment).lower())


def esc(s):
    return html.escape(s, quote=True)
