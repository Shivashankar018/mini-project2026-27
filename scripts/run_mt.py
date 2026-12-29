"""Translate every KEA segment with NLLB, resumable through a JSONL cache."""
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mt import MT

SEG = os.path.join(os.environ.get('QB_WORK', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')), 'kea_segments.json')
CACHE = os.path.join(os.environ.get('QB_WORK', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')), 'mt_cache.jsonl')
LOG = os.path.join(os.environ.get('QB_WORK', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')), 'mt_progress.log')
MAXC = 260


def split_piece(s):
    """Split long text into sentence-sized pieces that the model handles well."""
    if len(s) <= MAXC:
        return [s]
    parts = re.split(r'(?<=[.?!।:;])\s+|\s+(?=\((?:[a-fA-F]|i{1,3}|iv|v|[1-4])\)\s)', s)
    out, cur = [], ''
    for p in parts:
        if not p:
            continue
        if len(cur) + len(p) + 1 <= MAXC:
            cur = (cur + ' ' + p).strip()
        else:
            if cur:
                out.append(cur)
            while len(p) > MAXC * 1.6:
                cut = p.rfind(' ', 0, MAXC)
                cut = cut if cut > 60 else MAXC
                out.append(p[:cut].strip())
                p = p[cut:].strip()
            cur = p
    if cur:
        out.append(cur)
    return out


def log(msg):
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(time.strftime('%H:%M:%S ') + msg + '\n')


def main():
    segs = json.load(open(SEG, encoding='utf-8'))['segs']
    done = {}
    if os.path.exists(CACHE):
        for line in open(CACHE, encoding='utf-8'):
            r = json.loads(line)
            done[(r['d'], r['s'])] = r['t']
    m = MT(os.environ.get('QB_MODEL', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models', 'nllb13')))
    for d in ('en2kn', 'kn2en'):
        src, tgt = d.split('2')
        pieces = sorted({p for s in segs[d] for p in split_piece(s)} - {k[1] for k in done if k[0] == d}, key=len)
        log(f'{d}: {len(pieces)} pieces to go')
        t0, n = time.time(), 0
        B = 24
        for i in range(0, len(pieces), B):
            batch = pieces[i:i + B]
            out = m(batch, src, tgt, beams=2, max_batch=B)
            with open(CACHE, 'a', encoding='utf-8') as f:
                for s, t in zip(batch, out):
                    f.write(json.dumps({'d': d, 's': s, 't': t}, ensure_ascii=False) + '\n')
            n += len(batch)
            if (i // B) % 10 == 0:
                log(f'{d}: {n}/{len(pieces)} done, {time.time() - t0:.0f}s')
        log(f'{d}: finished in {time.time() - t0:.0f}s')
    log('ALL DONE')


if __name__ == '__main__':
    main()
