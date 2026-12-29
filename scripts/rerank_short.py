"""Re-translate short Kannada items: 5 candidates each, keep the one whose length fits the source."""
import json, os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mt import MT, CODES
from build import strip_answer_prefix

W = os.environ.get('QB_WORK', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')) + os.sep
short = sorted({json.loads(l)['s'] for l in open(W + 'mt_cache.jsonl', encoding='utf-8') if '"d": "kn2en_s"' in l}, key=len)
print('short items', len(short))
m = MT(os.environ.get('QB_MODEL', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models', 'nllb13')))
tok = m.tok
tok.src_lang = CODES['kn']
out_rows = []
for i in range(0, len(short), 24):
    batch = short[i:i + 24]
    inp = ['ಉತ್ತರ: ' + p.replace('‌', '') for p in batch]
    toks = [tok.convert_ids_to_tokens(tok.encode(s)) for s in inp]
    res = m.tr.translate_batch(toks, target_prefix=[[CODES['en']]] * len(toks), beam_size=5, num_hypotheses=5,
                               max_batch_size=24, repetition_penalty=1.1, max_decoding_length=48)
    for src, r in zip(batch, res):
        cands = []
        for h in r.hypotheses:
            t = strip_answer_prefix(tok.decode(tok.convert_tokens_to_ids(h[1:]), skip_special_tokens=True))
            t = re.sub(r'\.$', '', t).strip()
            if t:
                cands.append(t)
        want = 0.95 * len(src.replace('‌', ''))
        best = min(cands, key=lambda t: (abs(len(t) - want) / max(want, 1), cands.index(t) * 0.05)) if cands else ''
        out_rows.append({'d': 'kn2en_s2', 's': src, 't': best, 'alts': cands})
with open(W + 'mt_cache.jsonl', 'a', encoding='utf-8') as f:
    for r in out_rows:
        f.write(json.dumps({'d': r['d'], 's': r['s'], 't': r['t']}, ensure_ascii=False) + '\n')
json.dump(out_rows, open(W + 'short_rerank_log.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('done', len(out_rows))
