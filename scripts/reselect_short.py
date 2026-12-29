"""Pick the final English for short Kannada items from the saved candidates."""
import json, os
import re

W = os.environ.get('QB_WORK', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')) + os.sep
rows = json.load(open(W + 'short_rerank_log.json', encoding='utf-8'))


def clean(t):
    t = re.sub(r'^\s*A\s*:\s*', '', t).strip()
    if len(t.split()) >= 2:
        t = re.sub(r'^The\s+', '', t)
        t = t[:1].upper() + t[1:]
    return t


def pick(src, cands):
    want = 0.95 * len(src.replace('‌', ''))
    limit = max(1.8 * want, want + 12)
    for c in cands:                      # beam order: the model's own preference first
        if len(c) <= limit:
            return clean(c)
    best = min(cands, key=len)
    m = re.search(r'\s(?:is|was|are|were|has|have)\s', best)
    if m and m.start() > 2:              # a noun phrase with an invented predicate: keep the noun phrase
        best = best[:m.start()]
    return clean(best)


out = []
for r in rows:
    if r['alts']:
        out.append({'d': 'kn2en_s2', 's': r['s'], 't': pick(r['s'], r['alts'])})
with open(W + 'mt_cache.jsonl', 'a', encoding='utf-8') as f:
    for r in out:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
by = {r['s']: r['t'] for r in out}
for s in ['ಪೊಟ್ಯಾಶಿಯಂ ಡೈಕ್ರೊಮೇಟ್‌', 'ಬೈಪೋಲಾರ್‌ ವೈರಸ್‌ ಡಿಸೀಸ್‌', 'ವಾಣಿವಿಲಾಸ ಸಾಗರ ಯೋಜನೆ', 'ಅಪ್ರಸ್ತುತ',
          'ಹಾವೇರಿ', '154 ರನ್ನುಗಳು', 'ಪುಸ್ತಕ ಕೇಂದ್ರ', 'ಕೃಷಿ ಉಡಾನ್‌', 'ಇಂಡಿಯನ್‌ ಸೇಲ್ಸ್‌ ಡಿಸ್ಟಿಬ್ಯೂಟರ್‌', 'ಐದು']:
    print(s, '=>', by.get(s))
print('written', len(out))
