"""Write work/kea_raw.json: the KEA questions as they are in work/qb.html (input for prep_segments.py)."""
import json, os

W = os.environ.get('QB_WORK', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')) + os.sep
KEY = 'window.KEA_DATA='

for line in open(W + 'qb.html', encoding='utf-8'):
    if line.startswith(KEY):
        data = json.loads(line[len(KEY):].rstrip().rstrip(';'))
        json.dump(data, open(W + 'kea_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
        print('KEA questions:', len(data['questions']))
        break
else:
    raise SystemExit('window.KEA_DATA line not found in ' + W + 'qb.html')
