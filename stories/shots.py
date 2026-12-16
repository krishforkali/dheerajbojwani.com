"""Step 5: screenshots of built pages (needs the local server on http://127.0.0.1:8000 from site/).

Usage:  python -X utf8 stories/shots.py FILE.html [...]      -> stories/shots/<slug>-desk.png and -mob.png
Uses headless Microsoft Edge. The phone shot is a 390px iframe inside a wrapper page.
"""
import os, sys, subprocess
from lib import *

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
BASE = 'http://127.0.0.1:8000/'


def shot(url, out, w, h):
    subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--virtual-time-budget=6000',
                    '--window-size=%d,%d' % (w, h), '--screenshot=' + out, url],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)


def main(files):
    wrap = os.path.join(SITE, '_mobshot.html')
    for f in files:
        f = os.path.basename(f); s = slug(f)
        shot(BASE + f, os.path.join(SHOTS, s + '-desk.png'), 1400, 7000)
        with open(wrap, 'w', encoding='utf-8') as fh:
            fh.write('<!DOCTYPE html><body style="margin:0;background:#888"><iframe src="/%s" style="width:390px;height:9000px;border:0;background:#fff"></iframe></body>' % f)
        shot(BASE + '_mobshot.html', os.path.join(SHOTS, s + '-mob.png'), 400, 9000)
        print('shot', s)
    if os.path.exists(wrap):
        os.remove(wrap)


if __name__ == '__main__':
    main(sys.argv[1:])
