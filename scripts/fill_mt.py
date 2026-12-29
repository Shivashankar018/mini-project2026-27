"""Translate pieces the build reported as missing and add them to the cache."""
import json, os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mt import MT

W = os.environ.get('QB_WORK', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')) + os.sep
miss = json.load(open(W + 'mt_missing.json', encoding='utf-8'))
print('missing', len(miss))
if miss:
    m = MT(os.environ.get('QB_MODEL', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models', 'nllb13')))
    for d in ('en2kn', 'kn2en', 'kn2en_s'):
        pieces = sorted({p for dd, p in miss if dd == d}, key=len)
        if not pieces:
            continue
        src, tgt = d[:5].split('2')
        for i in range(0, len(pieces), 24):
            batch = pieces[i:i + 24]
            if d == 'kn2en_s':
                # short items: drop the zero-width joiner and give a one-word context, stripped again in build.py
                inp = ['ಉತ್ತರ: ' + p.replace('‌', '') for p in batch]
                out = m(inp, 'kn', 'en', beams=4, max_batch=24)
            else:
                out = m(batch, src, tgt, beams=2, max_batch=24)
            with open(W + 'mt_cache.jsonl', 'a', encoding='utf-8') as f:
                for s, t in zip(batch, out):
                    f.write(json.dumps({'d': d, 's': s, 't': t}, ensure_ascii=False) + '\n')
        print(d, len(pieces), 'done')
