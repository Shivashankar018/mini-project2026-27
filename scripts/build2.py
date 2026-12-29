"""KEA second pass: cut glued questions, KPSC-style structures, topics, 0-9 digits; then rebuild the HTML."""
import json, os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import load_cache, translate, stock_option, jumbled, lang_of, footer_clean
from structure import (cut_by_number, cut_option, ocr_fix, parse_match, parse_stmt, parse_codes, scrub_struct,
                       tail_cut_options, kn_digits, letters, tidy, polish_struct, struct_bad)
from classify import classify, SUBJECTS, COMPILED
import ml_topic

W = os.environ.get('QB_WORK', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')) + os.sep
OVERRIDES = W + 'topic_overrides.json'


def tr(text, src, cache, miss):
    """Translate one string from src ('en'/'kn') to the other language, by rule first."""
    if not text or not text.strip():
        return text
    if lang_of(text) == 'neutral':
        return text
    t = stock_option(text, src)
    if t is not None:
        return t
    out = translate(text, src + '2' + ('kn' if src == 'en' else 'en'), cache, miss)
    return out if out is not None else text


HEAD_MAP_EN_KN = {'List I': 'ಪಟ್ಟಿ I', 'List II': 'ಪಟ್ಟಿ II', 'Pair I': 'ಜೋಡಿ I', 'Pair II': 'ಜೋಡಿ II'}
HEAD_MAP_KN_EN = {v: k for k, v in HEAD_MAP_EN_KN.items()}
LAB_EN_KN = {'Assertion (A)': 'ಪ್ರತಿಪಾದನೆ (A)', 'Reason (R)': 'ಕಾರಣ (R)', 'Statement I': 'ಹೇಳಿಕೆ I', 'Statement II': 'ಹೇಳಿಕೆ II', 'Statement III': 'ಹೇಳಿಕೆ III'}
LAB_KN_EN = {v: k for k, v in LAB_EN_KN.items()}


def tr_head(h, src, cache, miss):
    m = re.match(r'^(List I{1,2}|Pair I{1,2}|ಪಟ್ಟಿ I{1,2}|ಜೋಡಿ I{1,2})\s*(\(.*\))?$', h)
    if not m:
        return tr(h, src, cache, miss)
    base = (HEAD_MAP_EN_KN if src == 'en' else HEAD_MAP_KN_EN).get(m.group(1), m.group(1))
    if m.group(2):
        inner = tr(m.group(2).strip('()'), src, cache, miss)
        return f'{base} ({inner})'
    return base


STOCK_KN_EN = [
    (re.compile(r'^(?:ಈ\s*)?(?:ಕೆಳಗಿನವುಗಳನ್ನು\s*)?ಹೊಂದಿಸಿ\s*ಬರೆಯಿರಿ[.:]?$'), 'Match the following.'),
    (re.compile(r'^ಸಂಕೇತಗಳು\s*:?$'), 'Codes:'),
    (re.compile(r'^(?:ಈ\s*)?ಕೆಳಗಿನ ಹೇಳಿಕೆಗಳನ್ನು (?:ಪರಿಗಣಿಸಿ|ಪರಿಗಣಿಸಿರಿ|ಗಮನಿಸಿ|ಪರಿಶೀಲಿಸಿ)[.:]?$'), 'Consider the following statements.'),
    (re.compile(r'^(?:ಈ\s*)?ಕೆಳಗಿನ ಹೇಳಿಕೆಗಳನ್ನು ಓದಿ(?:ರಿ)?[.:]?$'), 'Read the following statements.'),
]
STOCK_EN_KN = [
    (re.compile(r'^Match the following\s*[.:]?$', re.I), 'ಈ ಕೆಳಗಿನವುಗಳನ್ನು ಹೊಂದಿಸಿ.'),
    (re.compile(r'^Consider the following statements\s*[.:]?$', re.I), 'ಕೆಳಗಿನ ಹೇಳಿಕೆಗಳನ್ನು ಪರಿಗಣಿಸಿ.'),
    (re.compile(r'^Codes\s*:?$', re.I), 'ಸಂಕೇತಗಳು:'),
]


def tr_line(t, src, cache, miss):
    """Translate a lead or closing line; fixed instructions use a fixed wording (the model invents text for them)."""
    for rx, out in (STOCK_KN_EN if src == 'kn' else STOCK_EN_KN):
        if rx.match(t.strip()):
            return out
    return tr(t, src, cache, miss)


def tr_struct(f, src, cache, miss):
    g = {'k': f['k'], 'lead': tr_line(f['lead'], src, cache, miss), 'tail': tr_line(f['tail'], src, cache, miss)}
    lab = LAB_EN_KN if src == 'en' else LAB_KN_EN
    if f['k'] == 'stmt':
        g['items'] = [[lab.get(l, l), tr(x, src, cache, miss)] for l, x in f['items']]
    else:
        g['h'] = [tr_head(h, src, cache, miss) for h in f['h']]
        g['L'] = [[l, tr(x, src, cache, miss)] for l, x in f['L']]
        g['R'] = [[l, tr(x, src, cache, miss)] for l, x in f['R']]
    return g


def digits_deep(o):
    if isinstance(o, str):
        return kn_digits(o)
    if isinstance(o, list):
        return [digits_deep(x) for x in o]
    if isinstance(o, dict):
        return {k: digits_deep(v) for k, v in o.items()}
    return o


KAN_LANG = re.compile(r'ಸಂಧಿ|ಸಮಾಸ|ವ್ಯಾಕರಣ|ಸಮಾನಾರ್ಥಕ|ವಿರುದ್ಧಾರ್ಥಕ|ತತ್ಸಮ|ತದ್ಭವ|ಅಲಂಕಾರ|ಛಂದಸ್ಸು|ಗಾದೆ|ನಾಮಪದ|ಕ್ರಿಯಾಪದ|ವಿಭಕ್ತಿ|ಪ್ರತ್ಯಯ')


def topic_for(q, en_text, kn_text, probs, classes, kpsc_by_subject):
    """Subject from the trained model (rules included); topic and subtopic from the rules inside that subject."""
    if KAN_LANG.search(kn_text or ''):
        m = KAN_LANG.search(kn_text)
        return 'KAN', SUBJECTS['KAN'], 'Kannada Language', 'Grammar', m.group(0), 1.0
    order = np.argsort(-probs)
    code = classes[order[0]]
    conf = float(probs[order[0]])
    rc, rs, rsec, rtop, rsub, rsc = classify(en_text, kn_text)
    # trust a strong rule hit when the model is unsure
    if rc != code and rsc >= 8 and conf < 0.55:
        code = rc
    if rc == 'CA' and code in ('GK', 'CA', 'SCI', 'IE', 'POL', 'WG', 'ENV', 'KG', 'KE', 'COMP'):
        return 'CA', SUBJECTS['CA'], rsec, rtop, rsub, conf
    best = None
    for c, sec, top, w, pats in COMPILED:
        if c != code:
            continue
        sc, lab = 0, None
        for l, rx in pats:
            m = rx.search(en_text)
            if m:
                sc += w
                if lab is None:
                    lab = l or m.group(0)
        if sc and (best is None or sc > best[0]):
            best = (sc, sec, top, lab)
    if best:
        sub = best[3]
        from classify import nice
        return code, SUBJECTS[code], best[1], best[2], (sub if sub and sub[0].isupper() and ' ' in sub else nice(sub)) or best[2], conf
    # no rule inside the subject: copy the topic of the closest KPSC question of that subject
    nb = kpsc_by_subject.get(code)
    if nb:
        vec, M, rows = nb
        sims = (M @ vec.transform([en_text]).T).toarray().ravel()
        j = int(sims.argmax())
        r = rows[j]
        return code, SUBJECTS[code], r['section'], r['topic'], r['topic'], conf
    return code, SUBJECTS[code], 'Miscellaneous', 'Miscellaneous', 'General', conf


from translit import translit
BAD_EN = re.compile(r'^(?:(?:The )?answer is (?:no|yes|not)\b.*|Answer|Give|Ask y.*)\.?$', re.I)
KEEP_KN = {'ಹೌದು', 'ಇಲ್ಲ', 'ಕೊಡಿ'}


def fix_answers(q):
    """NLLB answers a lone Kannada name with 'Answer is no': write the name in Latin letters instead."""
    if q.get('printed_language') != 'Kannada':
        return 0
    n = 0
    for k, en in list((q.get('options') or {}).items()):
        kn = (q.get('options_kn') or {}).get(k, '')
        m = re.match(r'(?i)^(?:the )?answer is (.+?)\.?$', (en or '').strip())
        if m and m.group(1).lower() not in ('no', 'yes', 'not', 'simple', 'ee') and len(m.group(1)) > 3:
            q['options'][k] = m.group(1)[:1].upper() + m.group(1)[1:]       # 'Answer is 50 parts per 1000'
            n += 1
        elif en and (BAD_EN.match(en.strip()) or m) and kn.strip() not in KEEP_KN:
            q['options'][k] = translit(kn)
            n += 1
    f, fk = q.get('fmt'), q.get('fmt_kn')
    if f and fk and f['k'] != 'stmt' and fk['k'] == f['k']:
        for side in ('L', 'R'):
            for i, (lab, t) in enumerate(f[side]):
                if BAD_EN.match(t.strip()) and i < len(fk[side]):
                    f[side][i] = [lab, translit(fk[side][i][1]) or fk[side][i][1]]
                    n += 1
    return n


OCR_LAB = {'8': 'a', '@': 'a', '€': 'c', '¢': 'c', '6': 'd', 'ಈ': 'b'}
COMBO = re.compile(r'^\(?\s*([a-dA-D8@€¢6ಈ])\s*\)?((?:\s*(?:,|and|&|ಮತ್ತು)\s*\(?\s*[a-dA-D8@€¢6ಈ]\s*\)?)*)\s*(only|ಮಾತ್ರ)?\s*["\'.]?$')


def fix_combo(q):
    """Options such as '8 and € only' are OCR for 'a and c only': repair the labels and write both languages by rule."""
    n = 0
    src = 'options' if q.get('printed_language') == 'English' else 'options_kn'
    for k, t in list((q.get(src) or {}).items()):
        m = COMBO.match((t or '').strip())
        if not m:
            continue
        labs = [m.group(1)] + re.findall(r'[a-dA-D8@€¢6ಈ]', m.group(2))
        if not m.group(3) and len(labs) < 2:
            continue
        if not any(x in OCR_LAB for x in labs) and '&' not in t and not t.strip().endswith(('"', "'")):
            continue
        fixed = [OCR_LAB.get(x, x) for x in labs]
        if len(set(fixed)) != len(fixed):
            continue
        join = lambda word: (', '.join(fixed[:-1]) + f' {word} ' + fixed[-1]) if len(fixed) > 1 else fixed[0]
        q['options'][k] = join('and') + (' only' if m.group(3) else '')
        q['options_kn'][k] = join('ಮತ್ತು') + (' ಮಾತ್ರ' if m.group(3) else '')
        n += 1
    return n


def main(out_html):
    kea = json.load(open(W + 'kea_data_bilingual.json', encoding='utf-8'))
    qb = json.load(open(W + 'qb_data.json', encoding='utf-8'))
    overrides = {}
    try:
        overrides = json.load(open(OVERRIDES, encoding='utf-8'))
    except FileNotFoundError:
        pass
    cache = load_cache()
    miss = []
    # model for subjects
    vec, clf = ml_topic.fit(qb['questions'])
    from sklearn.feature_extraction.text import TfidfVectorizer
    kpsc_by_subject = {}
    for code in SUBJECTS:
        rows = [q for q in qb['questions'] if q['subject_code'] == code]
        if rows:
            v = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, stop_words='english').fit([ml_topic.text_of(r) for r in rows])
            kpsc_by_subject[code] = (v, v.transform([ml_topic.text_of(r) for r in rows]), rows)
    stats = {'cut': 0, 'stmt': 0, 'match': 0, 'pairs': 0, 'codes': 0, 'jumbled': 0, 'struct_dropped': 0}
    texts_for_topic = []
    for q in kea['questions']:
        src = 'en' if q['printed_language'] == 'English' else 'kn'
        other = 'kn' if src == 'en' else 'en'
        qk = {'en': 'question', 'kn': 'question_kn'}
        ok = {'en': 'options', 'kn': 'options_kn'}
        P = q[qk[src]]
        P1 = ocr_fix(cut_by_number(P, q['original_question_number']))
        if P1 != P:
            stats['cut'] += 1
            q[qk[src]] = P1
            q[qk[other]] = tr(P1, src, cache, miss)
        for k in '1234':
            o = q[ok[src]][k]
            o1 = ocr_fix(cut_option(footer_clean(o, 'o' + k), q['original_question_number']) if k == '4' else o)
            if o1 != o:
                q[ok[src]][k] = o1
                q[ok[other]][k] = tr(o1, src, cache, miss)
        g = jumbled(P1) or len(set(re.findall(r'\(([1-4])\)', P1))) >= 3 or any(len(q[ok[src]][k]) > 300 for k in '1234')
        q['ocr_garbled'] = bool(g)
        q['flags'] = [f for f in q['flags'] if not f.startswith('OCR text is jumbled')]
        if g:
            stats['jumbled'] += 1
            q['flags'].append('OCR text is jumbled (parts of more than one question)')
        q.pop('fmt', None)
        q.pop('fmt_kn', None)
        if not g:
            f = parse_match(P1, src) or parse_stmt(P1, src)
            if f:
                f.pop('scheme', None)
                f = scrub_struct(f, src)
                f['tail'] = tail_cut_options(f['tail'])
                f = polish_struct(f, src)
                if struct_bad(f, src):
                    stats['struct_dropped'] += 1
                    f = None
            if f:
                fo = tr_struct(f, src, cache, miss)
                en_f, kn_f = (f, fo) if src == 'en' else (fo, f)
                if f['k'] == 'match':
                    codes = parse_codes(q[ok[src]], len(f['L']))
                    if codes:
                        en_f['codes'] = codes
                        stats['codes'] += 1
                q['fmt'], q['fmt_kn'] = en_f, kn_f
                stats[f['k']] += 1
                q['question_type'] = 'Statement-based' if f['k'] == 'stmt' else 'Match the following'
        stats['answer_fix'] = stats.get('answer_fix', 0) + fix_answers(q)
        stats['combo_fix'] = stats.get('combo_fix', 0) + fix_combo(q)
        texts_for_topic.append(q['question'] + ' Options: ' + ' | '.join(q['options'].values()))
    # topics
    probs = ml_topic.predict_proba(vec, clf, texts_for_topic)
    low = []
    for i, q in enumerate(kea['questions']):
        code, subj, sec, top, sub, conf = topic_for(q, texts_for_topic[i], q.get('question_kn', ''), probs[i], clf.classes_, kpsc_by_subject)
        if q['question_id'] in overrides:
            o = overrides[q['question_id']]
            code, sec, top = o['code'], o['section'], o['topic']
            subj = SUBJECTS[code]
            sub = o.get('subtopic') or sub
        q.update({'subject_code': code, 'subject': subj, 'section': sec, 'topic': top, 'subtopic': sub or top, 'topic_conf': round(conf, 2)})
        if conf < 0.45 and q['question_id'] not in overrides:
            low.append({'id': q['question_id'], 'pred': f'{code}|{sec}|{top}', 'q': texts_for_topic[i][:170]})
    json.dump(low, open(W + 'topic_low.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    # digits 0-9 everywhere
    for q in kea['questions']:
        for key in ('question', 'question_kn', 'options', 'options_kn', 'fmt', 'fmt_kn'):
            if key in q:
                q[key] = digits_deep(q[key])
    for q in qb['questions']:
        for key in ('question_kn', 'options_kn', 'fmt_kn'):
            if q.get(key):
                q[key] = digits_deep(q[key])
        if q.get('directions') and q['directions'].get('kn'):
            q['directions']['kn'] = kn_digits(q['directions']['kn'])
    print(stats, 'low-confidence topics', len(low), 'missing pieces', len(set(miss)))
    json.dump(sorted(set(miss)), open(W + 'mt_missing.json', 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(kea, open(W + 'kea_data_final.json', 'w', encoding='utf-8'), ensure_ascii=False)
    lines = open(W + 'qb.html', encoding='utf-8').read().split('\n')
    head = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'app', 'app_head.html'), encoding='utf-8').read().rstrip('\n')
    tail = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'app', 'app_tail.html'), encoding='utf-8').read()
    qb_line = 'window.QB_DATA=' + json.dumps(qb, ensure_ascii=False, separators=(', ', ': ')) + ';'
    kea_line = 'window.KEA_DATA=' + json.dumps(kea, ensure_ascii=False, separators=(', ', ': ')) + ';'
    with open(out_html, 'w', encoding='utf-8') as f:
        f.write(head + '\n' + qb_line + '\n' + lines[663] + '\n' + kea_line + '\n' + tail)
    print('wrote', out_html)


if __name__ == '__main__':
    main(sys.argv[1])
