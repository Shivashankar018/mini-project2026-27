"""Record manual topic corrections: lines like '0914 GK:Organisations and Headquarters | Non-Aligned Movement'."""
import json, os
import sys

W = os.environ.get('QB_WORK', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')) + os.sep
tax = json.load(open(W + 'kpsc_taxonomy.json', encoding='utf-8'))
where = {}
for code, secs in tax.items():
    for sec, tops in secs.items():
        for t in tops:
            where[(code, t)] = sec
try:
    ov = json.load(open(W + 'topic_overrides.json', encoding='utf-8'))
except FileNotFoundError:
    ov = {}
bad = 0
for line in sys.stdin:
    line = line.strip()
    if not line or line.startswith('#'):
        continue
    ids, rest = line.split(' ', 1)
    sub = None
    if '|' in rest:
        rest, sub = [x.strip() for x in rest.split('|', 1)]
    code, topic = rest.split(':', 1)
    code, topic = code.strip(), topic.strip()
    if (code, topic) not in where:
        print('UNKNOWN TOPIC', line)
        bad += 1
        continue
    for i in ids.split(','):
        rec = {'code': code, 'section': where[(code, topic)], 'topic': topic}
        if sub:
            rec['subtopic'] = sub
        ov['KEA_' + i.zfill(4)] = rec
json.dump(ov, open(W + 'topic_overrides.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('overrides', len(ov), 'bad', bad)
