"""Write work/kpsc_taxonomy.json (subject code -> section -> topics) from the KPSC data in work/qb.html.
ov.py uses it to check that every topic fix names a real subject, section and topic."""
import json, os

W = os.environ.get('QB_WORK', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')) + os.sep
KEY = 'window.QB_DATA='

for line in open(W + 'qb.html', encoding='utf-8'):
    if line.startswith(KEY):
        meta = json.loads(line[len(KEY):].rstrip().rstrip(';'))['meta']
        json.dump(meta['sections'], open(W + 'kpsc_taxonomy.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('subjects:', len(meta['sections']), 'topics:', sum(len(t) for s in meta['sections'].values() for t in s.values()))
        break
else:
    raise SystemExit('window.QB_DATA line not found in ' + W + 'qb.html')
