"""Clean KEA text and list every unique segment that needs translation."""
import json
import re
import sys

KN = re.compile(r'[ಀ-೿]')
LAT = re.compile(r'[A-Za-z]')


def lang_of(s):
    k, l = len(KN.findall(s)), len(LAT.findall(s))
    if k == 0 and l == 0:
        return 'neutral'
    return 'kn' if k >= l else 'en'


def clean(s, lang):
    s = (s or '').replace('‌', '‌').strip()
    s = re.sub(r'\s+', ' ', s)
    # trailing OCR junk: copyright marks, bars, tildes
    s = re.sub(r'[\s©®|~`_\\]+$', '', s) if not s.endswith('___') else s
    if lang == 'en':
        # a stray Kannada glyph cluster at the end of an English line
        s = re.sub(r'\s+[ಀ-೿]{1,3}$', '', s)
        # a stray single lowercase letter after a question mark
        s = re.sub(r'\?\s+[a-z]$', '?', s)
    elif lang == 'kn':
        # a stray Latin letter or two at the end of a Kannada line
        s = re.sub(r'(?<=[ಀ-೿?.,)])\s+[A-Za-z]{1,2}$', '', s)
        s = re.sub(r'\?\s+[A-Za-z]{1,2}$', '?', s)
    s = re.sub(r'\s+([?,;:])', r'\1', s) if lang == 'kn' else re.sub(r'\s+\?', '?', s)
    # close an unclosed bracket at the end
    if s.count('(') == s.count(')') + 1 and not s.endswith(')') and s.rfind('(') > s.rfind(')'):
        s += ')'
    return s.strip()


def garbled(q, lang):
    t = q['question']
    letters = len(KN.findall(t)) + len(LAT.findall(t))
    other = len(LAT.findall(t)) if lang == 'kn' else len(KN.findall(t))
    opt_runs = len(re.findall(r'\((?:1|2|3|4)\)', t))
    junk = len(re.findall(r'[=|@©®<>{}\[\]~]', t))
    if len(t) > 700 and opt_runs >= 3:
        return True
    if letters and other / letters > (0.35 if lang == 'kn' else 0.15) and len(t) > 120:
        return True
    if len(t) > 200 and junk / len(t) > 0.025:
        return True
    return False


def main(src, out):
    data = json.load(open(src, encoding='utf-8'))
    segs = {'en2kn': set(), 'kn2en': set()}
    rows = []
    stats = {'en': 0, 'kn': 0, 'garbled': 0}
    for q in data['questions']:
        ql = lang_of(q['question'])
        stats[ql if ql != 'neutral' else 'en'] += 1
        g = garbled(q, ql)
        stats['garbled'] += g
        parts = {'q': q['question']}
        parts.update({'o' + k: v for k, v in q['options'].items()})
        rec = {'id': q['question_id'], 'src': ql, 'garbled': g, 'parts': {}}
        for key, text in parts.items():
            sl = lang_of(text)
            if sl == 'neutral':
                rec['parts'][key] = {'lang': 'neutral', 'text': clean(text, ql)}
                continue
            c = clean(text, sl)
            rec['parts'][key] = {'lang': sl, 'text': c}
            if c:
                segs['en2kn' if sl == 'en' else 'kn2en'].add(c)
        rows.append(rec)
    json.dump({'rows': rows, 'segs': {k: sorted(v) for k, v in segs.items()}}, open(out, 'w', encoding='utf-8'),
              ensure_ascii=False)
    print(stats, {k: len(v) for k, v in segs.items()})


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
