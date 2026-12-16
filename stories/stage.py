"""Stage for git: all fields files, needs-human.txt, and every built page whose last check passed."""
import os, subprocess
from lib import *

res = load_json(os.path.join(DATA, '_checks.json'), {})
ok = ['site/' + f for f, errs in res.items() if not errs and f not in PROTECTED]
repo = os.path.dirname(ROOT)
paths = ['stories/fields'] + (['stories/needs-human.txt'] if os.path.exists(os.path.join(ROOT, 'needs-human.txt')) else []) + ok
for i in range(0, len(paths), 100):
    subprocess.run(['git', 'add', '--'] + paths[i:i + 100], cwd=repo, check=True)
print('staged %d passed pages + fields' % len(ok))
