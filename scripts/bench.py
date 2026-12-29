import json, os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mt import MT

d = json.load(open(os.path.join(os.environ.get('QB_WORK', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')), 'kea_segments.json'), encoding='utf-8'))
random.seed(1)
en = [s for s in random.sample(d['segs']['en2kn'], 40) if len(s) < 300]
kn = [s for s in random.sample(d['segs']['kn2en'], 40) if len(s) < 300]
m = MT(os.environ.get('QB_MODEL', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models', 'nllb13')))
for beams in (2, 4):
    for s, t, x in (('en', 'kn', en), ('kn', 'en', kn)):
        xs = sorted(x, key=len)
        t0 = time.time()
        r = m(xs, s, t, beams=beams, max_batch=24)
        dt = time.time() - t0
        print(f'beam {beams} {s}->{t}: {len(xs)} segs, {sum(map(len, xs))} chars, {dt:.1f}s, {sum(map(len, xs))/dt:.0f} chars/s')
        if beams == 2:
            for a, b in list(zip(xs, r))[-4:]:
                print('   ', a[:120], '=>', b[:160])
