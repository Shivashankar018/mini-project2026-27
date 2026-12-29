"""Rerank only short items that have no saved candidates yet."""
import json, os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mt import MT, CODES
from build import strip_answer_prefix

W = os.environ.get('QB_WORK', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')) + os.sep
log = json.load(open(W + 'short_rerank_log.json', encoding='utf-8'))
done = {r['s'] for r in log}
short = sorted({json.loads(l)['s'] for l in open(W + 'mt_cache.jsonl', encoding='utf-8') if '"d": "kn2en_s"' in l} - done, key=len)
print('new short', len(short))
if short:
    m = MT(os.environ.get('QB_MODEL', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models', 'nllb13')))
    tok = m.tok
    tok.src_lang = CODES['kn']
    for i in range(0, len(short), 24):
        b = short[i:i + 24]
        inp = ['ಉತ್ತರ: ' + p.replace('‌', '') for p in b]
        toks = [tok.convert_ids_to_tokens(tok.encode(s)) for s in inp]
        res = m.tr.translate_batch(toks, target_prefix=[[CODES['en']]] * len(toks), beam_size=5, num_hypotheses=5,
                                   max_batch_size=24, repetition_penalty=1.1, max_decoding_length=48)
        for s, r in zip(b, res):
            c = [re.sub(r'\.$', '', strip_answer_prefix(tok.decode(tok.convert_tokens_to_ids(h[1:]), skip_special_tokens=True))).strip() for h in r.hypotheses]
            log.append({'d': 'kn2en_s2', 's': s, 't': '', 'alts': [x for x in c if x]})
    json.dump(log, open(W + 'short_rerank_log.json', 'w', encoding='utf-8'), ensure_ascii=False)
