"""Print KEA questions grouped by predicted subject and topic, for a manual topic review."""
import json, os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
W = os.environ.get('QB_WORK', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')) + os.sep
k = json.load(open(W + 'kea_data_final.json', encoding='utf-8'))
subjects = sys.argv[1].split(',')
ov = json.load(open(W + 'topic_overrides.json', encoding='utf-8'))
rows = [q for q in k['questions'] if q['subject_code'] in subjects and not q['ocr_garbled'] and q['question_id'] not in ov]
rows.sort(key=lambda q: (q['subject_code'], q['section'], q['topic']))
cur = None
for q in rows:
    key = (q['subject_code'], q['topic'])
    if key != cur:
        print(f"## {q['subject_code']}:{q['topic']}")
        cur = key
    t = re.sub(r'\s+', ' ', q['question'])
    t = re.sub(r'^(?:Consider the following statements?|Which of the following(?: statements?)?(?: is| are)?)\W*', '', t)
    o = ' / '.join(v[:22] for v in q['options'].values())
    print(f"{q['question_id'][4:]} {t[:92]} || {o[:70]}")
