"""Merge KEA translations into the data and rebuild the single HTML file."""
import json, os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_mt import split_piece

W = os.environ.get('QB_WORK', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')) + os.sep
KN = re.compile(r'[ಀ-೿]')
LAT = re.compile(r'[A-Za-z]')
ACRO = re.compile(r'^[A-Z0-9][A-Z0-9 .,&/()\-–+%]{0,11}$')
KN_LETTER = {'A': 'ಎ', 'B': 'ಬಿ', 'C': 'ಸಿ', 'D': 'ಡಿ', 'E': 'ಇ', 'R': 'ಆರ್'}

# ---- stock options built from labels, rendered the way the KPSC bilingual papers print them ----
LBL = r'\(?(?:[A-Ea-e]|[ivx]{1,4}|[IVX]{1,4}|\d{1,2})\)?'
LIST = LBL + r'(?:\s*[,&]\s*' + LBL + r')*'


def _labels(s):
    return [x for x in re.split(r'\s*[,&]\s*', s.strip()) if x]


def _join_kn(items):
    return ', '.join(items[:-1]) + ' ಮತ್ತು ' + items[-1] if len(items) > 1 else items[0]


def _join_en(items):
    return ', '.join(items[:-1]) + ' and ' + items[-1] if len(items) > 1 else items[0]


def stock_option(text, src):
    """Translate options such as 'A and C only' or 'ಮೇಲಿನ ಯಾವುದೂ ಅಲ್ಲ' by rule. None when not a stock option."""
    t = re.sub(r'\s+', ' ', text.strip().rstrip('.'))
    if src == 'en':
        if re.fullmatch(r'(?i)none of the above|none of these', t):
            return 'ಮೇಲಿನ ಯಾವುದೂ ಅಲ್ಲ'
        if re.fullmatch(r'(?i)all of the above|all the above|all of these', t):
            return 'ಮೇಲಿನ ಎಲ್ಲವೂ'
        if re.fullmatch(r'(?:' + LBL + r'\s*[-–]\s*' + LBL + r'[,;]?\s*)+', t):
            return t  # match codes such as a-i, b-ii
        m = re.fullmatch(r'(?i:both )(' + LIST + r') and (' + LBL + r')', t)
        if m:
            return _join_kn(_labels(m.group(1)) + [m.group(2)]) + ' ಎರಡೂ'
        m = re.fullmatch(r'(?i:neither )(' + LBL + r') nor (' + LBL + r')', t)
        if m:
            return m.group(1) + ' ಆಗಲೀ ' + m.group(2) + ' ಆಗಲೀ ಅಲ್ಲ'
        m = re.fullmatch(r'((?i:only) )?(' + LIST + r')(?:,? and (' + LBL + r'))?( (?i:only))?( (?i:are|is) (?i:correct))?', t)
        if m and (m.group(1) or m.group(3) or m.group(4) or m.group(5) or ',' in m.group(2)):
            items = _labels(m.group(2)) + ([m.group(3)] if m.group(3) else [])
            out = _join_kn(items)
            if m.group(1) or m.group(4):
                out += ' ಮಾತ್ರ'
            if m.group(5):
                out += ' ಸರಿ'
            return out
        return None
    if re.fullmatch(r'ಮೇಲಿನ ಯಾವುದೂ ಅಲ್ಲ|ಮೇಲಿನ ಯಾವುದೂ ಇಲ್ಲ|ಮೇಲಿನ ಯಾವುದು ಅಲ್ಲ|ಈ ಮೇಲಿನ ಯಾವುದೂ ಅಲ್ಲ', t):
        return 'None of the above'
    if re.fullmatch(r'(?:ಈ )?ಮೇಲಿನ ಎಲ್ಲವೂ(?: ಸರಿ)?|ಮೇಲಿನ ಎಲ್ಲಾ', t):
        return 'All of the above'
    m = re.fullmatch(r'(' + LIST + r') ಮತ್ತು (' + LBL + r') ಎರಡೂ(?: ಸರಿ)?', t)
    if m:
        return 'Both ' + _join_en(_labels(m.group(1)) + [m.group(2)])
    m = re.fullmatch(r'(' + LIST + r')(?: ?ಮತ್ತು (' + LBL + r'))?( ಮಾತ್ರ)?( ಸರಿ(?:ಯಾಗಿವೆ|ಯಾಗಿದೆ)?)?', t)
    if m and (m.group(2) or m.group(3) or m.group(4) or ',' in m.group(1)):
        items = _labels(m.group(1)) + ([m.group(2)] if m.group(2) else [])
        out = _join_en(items) + (' only' if m.group(3) else '')
        if m.group(4):
            out += ' are correct' if len(items) > 1 else ' is correct'
        return out
    return None


def load_cache():
    c = {}
    for line in open(W + 'mt_cache.jsonl', encoding='utf-8'):
        r = json.loads(line)
        c[(r['d'], r['s'])] = r['t']
    return c


def source_labels(src):
    """Latin statement labels in the English source: A-E alone, or (a) / a) forms."""
    up, article_a = set(), False
    for m in re.finditer(r'(?<![A-Za-z\'’])([A-ER])(?![A-Za-z\'’])', src):
        x = m.group(1)
        before = src[:m.start()].rstrip()
        after = src[m.end():m.end() + 2]
        # "A" at the start of a sentence before a lowercase word may be the article
        if x == 'A' and (not before or before[-1] in '.?!:') and re.match(r' [a-z]', after):
            article_a = True
            continue
        up.add(x)
    if article_a and up & set('BCDE'):
        up.add('A')   # "A has done more work than B": A is a label after all
    low = set(m.group(1).upper() for m in re.finditer(r'(?:\(|(?<![A-Za-z]))([a-e])(?:\)|\.(?=\s))', src))
    return up, low


def fix_labels(src, out):
    up, low = source_labels(src)
    for x in up | low:
        k = KN_LETTER[x]
        rep = x if x in up else x.lower()
        out = re.sub(r'(?<![ಀ-೿])' + re.escape(k) + r'(?![ಀ-೿])', rep, out)
    return out


def tidy(src, out):
    out = (out or '').strip()
    # the model drops long dashes; it leaves a double space where each one was
    if '—' in src or '–' in src:
        out = re.sub(r'(?<=\S) {2,}(?=\S)', ' — ', out)
    out = re.sub(r' {2,}', ' ', out)
    # keep numbers in the digits the paper used (KPSC Kannada text prints 0-9)
    if not re.search(r'[೦-೯]', src):
        out = out.translate(str.maketrans('೦೧೨೩೪೫೬೭೮೯', '0123456789'))
    if not src.rstrip().endswith('.') and out.endswith('.') and not out.endswith('..'):
        out = out[:-1].rstrip()
    return out


def is_short_kn(text):
    return len(text.split()) <= 7 and len(text) <= 60 and '?' not in text


def strip_answer_prefix(out):
    out = re.sub(r'^\s*(?:The\s+)?(?:correct\s+)?answers?(?:\s+is|\s+are)?\s*[:：\-–]\s*', '', out.strip(), flags=re.I)
    return out.strip()


INVENTED = re.compile(r'\b(?:Bible|Jehovah|Matthew|Psalms?|scriptures?|Witnesses|Kingdom of God|God\'s voice|spiritual food)\b', re.I)


def guard_kn2en(text, out):
    """Drop sentences the model made up on its own."""
    if out is None:
        return None
    if INVENTED.search(out):
        return text          # junk input became a religious quote: keep the printed text instead
    if not re.search(r'[.?!।]', text) and re.search(r'\.\s+[A-Z]', out):
        out = out[:re.search(r'\.\s+[A-Z]', out).start()].rstrip(' ,')
    return out


def translate(text, d, cache, miss):
    if d == 'kn2en':
        # sequence options such as "ನೈಲ್ - ಅಮೇಜಾನ್ - ..." go item by item; whole they set off invented sentences
        parts = re.split(r'(\s*[-—–]\s*)', text)
        items, seps = parts[0::2], parts[1::2]
        if len(items) >= 3 and all(1 <= len(i.split()) <= 4 for i in items):
            outs = []
            for it in items:
                o = translate_one(it.strip(), d, cache, miss)
                if o is None:
                    return None
                outs.append(o)
            res = outs[0]
            for sep, o in zip(seps, outs[1:]):
                res += (' — ' if '—' in sep or '–' in sep else ' - ') + o
            return res
        return guard_kn2en(text, translate_one(text, d, cache, miss))
    return translate_one(text, d, cache, miss)


def translate_one(text, d, cache, miss):
    # short Kannada items (often one name) make the model invent sentences; they go with a tiny "Answer:" context
    if d == 'kn2en' and is_short_kn(text):
        t = cache.get(('kn2en_s2', text)) or cache.get(('kn2en_s', text))
        if t is None:
            miss.append(('kn2en_s', text))
            return None
        t = strip_answer_prefix(t)
        if t and len(t) <= max(60, 3 * len(text)):
            return tidy(text, t) or None
    pieces = split_piece(text)
    outs = []
    for p in pieces:
        t = cache.get((d, p))
        if t is None:
            miss.append((d, p))
            return None
        outs.append(t)
    out = ' '.join(o.strip() for o in outs if o.strip())
    if d == 'en2kn':
        out = fix_labels(text, out)
    return tidy(text, out) or None


FOOTER_WORDS = r'K?arnataka Exam\w* Auth\w*|CDPAM\w*|ಕಚ್ಚಾಕಾರ್ಯಕ್ಕಾಗಿ(?: ಸ್ಥಳ)?|S\w{0,3}CE\s*FOR\s*ROUGH\s*WORK|FOR\s*ROUGH\s*WORK|\b[A-Z]{3,6}G?\d{4,8}\b'
FOOTER = re.compile(FOOTER_WORDS + r'|[—–]{3,}', re.I)
# in question text a plain dash run is often a fill-in blank, so only a run glued to other marks counts
FOOTER_Q = re.compile(FOOTER_WORDS + r'|[^\s—–][—–]{3,}|[—–]{3,}[^\s—–]', re.I)
JUNK_TOKEN = re.compile(r'^(?:Al|A3|ee|EE|rr|\d{1,3}|\(?\d{5,}\)?|[|;:,.~=_\-—–<>©®$#@*\\/\]\[]+|[A-Z]{1,2})$')


def letters(s):
    return len(LAT.findall(s)) + len(KN.findall(s))


def lead_junk(w):
    """A leading token that is page debris: marks, numbers, or a stray letter or two."""
    kn, la = len(KN.findall(w)), len(LAT.findall(w))
    if kn == 0 and la == 0:
        return True
    if kn == 0:
        return la < 3
    return la == 0 and kn == 1 and w.strip('.,|:;') not in ('ಈ', 'ಆ')


def footer_clean(text, key):
    """Cut scan footers and rough-work stamps that OCR glued onto a question or option."""
    if key == 'q':
        ms = list(FOOTER_Q.finditer(text))
        if not ms:
            return text
        # the real question usually follows the last footer mark
        for m in reversed(ms):
            toks = text[m.end():].split()
            while toks and lead_junk(toks[0]):
                toks.pop(0)
            cand = ' '.join(toks)
            if letters(cand) >= 30:
                return cand
        head = text[:ms[0].start()].strip(' |;,')
        return head if letters(head) >= 20 else text
    m = FOOTER.search(text)
    if not m:
        return text
    toks = text[:m.start()].split()
    while toks and (JUNK_TOKEN.match(toks[-1]) or JUNK_TOKEN.match(toks[-1].strip(';,.|:')) or not toks[-1].strip(';,.|:')):
        toks.pop()
    out = ' '.join(toks).rstrip(' |;,')
    if len(LAT.findall(out)) > len(KN.findall(out)):
        out = re.sub(r'\s+[ಀ-೿]{1,3}$', '', out)
    return out if out else text


LABEL_TOK = re.compile(r'^\(?([a-hA-H]|i{1,3}|iv|vi{0,3}|[1-9]|[0-9]{2})[).:]?$')


def jumbled(text):
    """True when many tokens are OCR debris: stray marks and one-letter fragments."""
    toks = text.split()
    if len(toks) < 10:
        return False
    junk = 0
    for w in toks:
        if LABEL_TOK.match(w) or re.fullmatch(r'[\d,.%/:-]+', w):
            continue
        if len(re.sub(r'[^A-Za-zಀ-೿]', '', w)) < 2:
            junk += 1
    return junk / len(toks) > 0.22


def lang_of(s):
    k, l = len(KN.findall(s)), len(LAT.findall(s))
    if k == 0 and l == 0:
        return 'neutral'
    if k == 0 and ACRO.match(s.strip()):
        return 'neutral'
    return 'kn' if k >= l else 'en'


def main(out_html):
    kea = json.load(open(W + 'kea_data.json', encoding='utf-8'))
    seg = json.load(open(W + 'kea_segments.json', encoding='utf-8'))
    rows = {r['id']: r for r in seg['rows']}
    cache = load_cache()
    miss, fails, cleaned_n, stock_n = [], 0, [0], [0]
    for q in kea['questions']:
        r = rows[q['question_id']]
        src = r['src'] if r['src'] != 'neutral' else 'en'
        sides = {'en': {}, 'kn': {}}
        for key, part in r['parts'].items():
            text = footer_clean(part['text'], key)
            if text != part['text']:
                cleaned_n[0] += 1
            pl = lang_of(text) if text else 'neutral'
            for side in ('en', 'kn'):
                if pl in ('neutral', side):
                    sides[side][key] = text
                    continue
                t = stock_option(text, pl) if key != 'q' else None
                if t is not None:
                    stock_n[0] += 1
                else:
                    t = translate(text, pl + '2' + side, cache, miss)
                    if t is None:
                        fails += 1
                        t = text
                sides[side][key] = t
        q['question'] = sides['en']['q']
        q['question_kn'] = sides['kn']['q']
        q['options'] = {k: sides['en']['o' + k] for k in '1234'}
        q['options_kn'] = {k: sides['kn']['o' + k] for k in '1234'}
        q['printed_language'] = 'English' if src == 'en' else 'Kannada'
        q['language'] = 'Bilingual (' + ('Kannada' if src == 'en' else 'English') + ' by machine translation)'
        q['mt_side'] = 'kn' if src == 'en' else 'en'
        printed_q = sides[src]['q']
        merged_opts = len(set(re.findall(r'\(([1-4])\)', printed_q))) >= 3 or any(len(sides[src]['o' + k]) > 300 for k in '1234')
        q['ocr_garbled'] = bool(r['garbled'] or jumbled(printed_q) or merged_opts)
        if q['ocr_garbled'] and 'OCR text is jumbled (parts of more than one question)' not in q['flags']:
            q['flags'].append('OCR text is jumbled (parts of more than one question)')
    kea['meta']['translation'] = {'model': 'NLLB-200 distilled 1.3B', 'note': 'Offline machine translation. The printed language is the original OCR text.'}
    print('stock options by rule', stock_n[0], 'footer-cleaned parts', cleaned_n[0], 'missing pieces', len(set(miss)), 'fallbacks', fails)
    json.dump(sorted(set(miss)), open(W + 'mt_missing.json', 'w', encoding='utf-8'), ensure_ascii=False)

    lines = open(W + 'qb.html', encoding='utf-8').read().split('\n')
    head = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'app', 'app_head.html'), encoding='utf-8').read().rstrip('\n')
    tail = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'app', 'app_tail.html'), encoding='utf-8').read()
    assert lines[662].startswith('window.QB_DATA=') and lines[663].startswith('window.QB_OFFLINE=true;window.QB_SCANS=')
    kea_line = 'window.KEA_DATA=' + json.dumps(kea, ensure_ascii=False, separators=(', ', ': ')) + ';'
    with open(out_html, 'w', encoding='utf-8') as f:
        f.write(head + '\n' + lines[662] + '\n' + lines[663] + '\n' + kea_line + '\n' + tail)
    json.dump(kea, open(W + 'kea_data_bilingual.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('wrote', out_html)


if __name__ == '__main__':
    main(sys.argv[1])
