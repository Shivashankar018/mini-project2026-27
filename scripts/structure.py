"""Turn KEA OCR text into KPSC-style structures: statement lists, match tables, pairs and answer codes.

Every parse is checked; when a check fails the question keeps its plain text.
"""
import re

KN = re.compile(r'[ಀ-೿]')
LAT = re.compile(r'[A-Za-z]')
KN_DIGITS = str.maketrans('೦೧೨೩೪೫೬೭೮೯', '0123456789')


def letters(s):
    return len(LAT.findall(s)) + len(KN.findall(s))


def tidy(s):
    s = re.sub(r'\s+', ' ', s or '').strip()
    s = re.sub(r'^[\s|;:,.\-–—~=_`\'"]+', '', s)
    s = re.sub(r'[\s|;,\-–—~=_`]+$', '', s)
    return s.strip()


# ---------------------------------------------------------------- neighbour questions glued on by OCR
def cut_by_number(text, qno):
    """Keep only this question: drop text before its own number and from the next question's number on."""
    if not qno or qno < 1:
        return text
    t = text
    own = list(re.finditer(r'(?:^|\s)[(\[]?%d\s*(?:\.{1,3}|,|\))\s' % qno, t))
    for m in reversed(own):
        rest = t[m.end():]
        if m.start() > 0 and letters(rest) >= 25:
            t = rest
            break
    nxt = re.search(r'\s[(\[]?%d\s*(?:\.{1,3}|,)\s+\S' % (qno + 1), t)
    if nxt and letters(t[:nxt.start()]) >= 25 and letters(t[nxt.start():]) >= 20:
        t = t[:nxt.start()]
    return tidy(t) if letters(tidy(t)) >= 15 else text


def cut_option(text, qno):
    """Option 4 often carries the start of the next question."""
    m = re.search(r'\s[(\[]?%d\s*(?:\.{1,3}|,)\s+\S' % (qno + 1), text) if qno else None
    if not m:
        m = re.search(r'\s\d{1,3}\s*\.{1,3}\s+(?=\S.{25,})', text) if len(text) > 70 else None
    if m and letters(text[:m.start()]) >= 1:
        return tidy(text[:m.start()])
    return text


# ---------------------------------------------------------------- tail sentence ("Which of the above ...")
TAIL_EN = re.compile(r'(?:Which (?:of the|one of the|among the|statement|is|are|pair)|Select |Choose |Identify the correct|How many|Of the above|From the above|Find the correct|Which is|Codes?\s*:|Mark the correct|Pick the|Now )', re.I)
TAIL_KN = re.compile(r'(?:ಮೇಲಿನ|ಮೇಲೆ ನೀಡಿರುವ|ಈ ಮೇಲಿನ|ಸರಿಯಾದ (?:ಉತ್ತರ|ಹೇಳಿಕೆ|ಆಯ್ಕೆ|ಸಂಕೇತ|ಜೋಡಿ)|ಕೆಳಗೆ ನೀಡಿರುವ|ಕೆಳಗಿನ ಸಂಕೇತ|ಸಂಕೇತಗಳು|ನೀಡಿರುವ ಸಂಕೇತ|ಕೆಳಕಂಡ ಆಯ್ಕೆ|ಆಯ್ಕೆಗಳಿಂದ|ಯಾವುದು ಸರಿ|ಯಾವುವು ಸರಿ|ಎಷ್ಟು ಹೇಳಿಕೆ)')


def split_tail(item, lang):
    pat = TAIL_EN if lang == 'en' else TAIL_KN
    best = None
    for m in pat.finditer(item):
        if m.start() >= 12:
            best = m
            break
    if not best:
        return item, ''
    body, tail = item[:best.start()], item[best.start():]
    return tidy(body), tidy(tail)


# ---------------------------------------------------------------- statement lists
A_LIKE = {'a', 'A', '8', '೩', 'ಅ', '@'}
LETTER_ALT = r'[a-fA-F]|[068€¢©೦೧೩೬೮@]|ಲ|ಐ|ಅ|ಆ|ಇ|ಈ|ಉ|ಗ'
LETTER_TOK = re.compile(r'(?:(?<=\s)|^)\(?(' + LETTER_ALT + r')\s?[).](?=\s)')
ROMAN_ALT = r'iv|v|i{1,3}|IV|V|I{1,3}|1v|lv|111|11|l{1,3}|1|0'
ROMAN_TOK = re.compile(r'(?:(?<=\s)|^)\((' + ROMAN_ALT + r')\)(?=\s)')
NUM_TOK = re.compile(r'(?:(?<=\s)|^)([1-6])\s?[.)](?=\s)')
ROMANS = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii']
ROMAN_OK = {'i': 0, 'ii': 1, 'iii': 2, 'iv': 3, 'v': 4, 'I': 0, 'II': 1, 'III': 2, 'IV': 3, 'V': 4,
            '1': 0, 'l': 0, '11': 1, 'll': 1, '111': 2, 'lll': 2, '1v': 3, 'lv': 3}


def _items(text, matches):
    out = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        out.append(tidy(text[m.end():end]))
    return out


def _stmt_ok(lead, items):
    return (2 <= len(items) <= 7 and all(letters(x) >= 6 and len(x) <= 420 for x in items)
            and letters(lead) >= 6)


def parse_stmt(text, lang):
    """Statement questions: lead, labelled statements, closing question."""
    t = text
    # Assertion / Reason
    m_a = re.search(r'(Assertion|ಪ್ರತಿಪಾದನೆ|ಹೇಳಿಕೆ)\s*\(?A\)?\s*[:：\-]', t)
    m_r = re.search(r'(Reason|ಕಾರಣ)\s*\(?R\)?\s*[:：\-]', t)
    if m_a and m_r and m_a.start() < m_r.start():
        lead = tidy(t[:m_a.start()])
        a = tidy(t[m_a.end():m_r.start()])
        r, tail = split_tail(t[m_r.end():], lang)
        if letters(a) >= 6 and letters(r) >= 6:
            la, lr = ('Assertion (A)', 'Reason (R)') if lang == 'en' else ('ಪ್ರತಿಪಾದನೆ (A)', 'ಕಾರಣ (R)')
            return {'k': 'stmt', 'lead': lead, 'items': [[la, a], [lr, r]], 'tail': tail, 'scheme': 'ar'}
    # Statement I / II (also Statement-1 / ಹೇಳಿಕೆ-11 from OCR)
    st = list(re.finditer(r'(?:Statement|ಹೇಳಿಕೆ)\s*[-–]?\s*(I{1,3}|1{1,3}|[1-3]|ll?|॥|!|\]|\|)\s*[:：.\-]', t))
    if 2 <= len(st) <= 3:
        lead = tidy(t[:st[0].start()])
        items = _items(t, st)
        items[-1], tail = split_tail(items[-1], lang)
        word = 'Statement' if lang == 'en' else 'ಹೇಳಿಕೆ'
        if _stmt_ok(lead or 'x' * 6, items):
            return {'k': 'stmt', 'lead': lead, 'items': [[f'{word} {"I" * (i + 1)}', x] for i, x in enumerate(items)],
                    'tail': tail, 'scheme': 'statement'}
    # letters a, b, c, d (OCR may misread the letters; position decides)
    ms = list(LETTER_TOK.finditer(t))
    if ms:
        # start at the first a-like label
        k0 = next((i for i, m in enumerate(ms) if m.group(1) in A_LIKE), None)
        if k0 is not None:
            ms = ms[k0:]
            lead = tidy(t[:ms[0].start()])
            items = _items(t, ms)
            items[-1], tail = split_tail(items[-1], lang)
            if _stmt_ok(lead, items):
                upper = ms[0].group(1) == 'A'
                labs = [chr((65 if upper else 97) + i) for i in range(len(items))]
                return {'k': 'stmt', 'lead': lead, 'items': [[l, x] for l, x in zip(labs, items)], 'tail': tail, 'scheme': 'letter'}
    # roman (i), (ii) ...
    ms = list(ROMAN_TOK.finditer(t))
    if len(ms) >= 2 and ROMAN_OK.get(ms[0].group(1)) == 0:
        lead = tidy(t[:ms[0].start()])
        items = _items(t, ms)
        items[-1], tail = split_tail(items[-1], lang)
        if _stmt_ok(lead, items):
            return {'k': 'stmt', 'lead': lead, 'items': [[ROMANS[i], x] for i, x in enumerate(items)], 'tail': tail, 'scheme': 'roman'}
    # numbers 1. 2. 3.
    ms = list(NUM_TOK.finditer(t))
    if len(ms) >= 2 and ms[0].group(1) == '1' and [m.group(1) for m in ms] == [str(i + 1) for i in range(len(ms))]:
        lead = tidy(t[:ms[0].start()])
        items = _items(t, ms)
        items[-1], tail = split_tail(items[-1], lang)
        if _stmt_ok(lead, items):
            return {'k': 'stmt', 'lead': lead, 'items': [[str(i + 1), x] for i, x in enumerate(items)], 'tail': tail, 'scheme': 'number'}
    return None


# ---------------------------------------------------------------- match tables
MATCH_HINT = re.compile(r'Match|List\s*[-–—]?\s*(?:I|1)\b|Column|ಹೊಂದಿಸಿ|ಹೊಂದಾಣಿಕೆ|ಪಟ್ಟಿ\s*[-–—]?\s*(?:I|1)|ಪಟ್ಟಿ-', re.I)
PAIR_HINT = re.compile(r'pairs?|matched|ಜೋಡಿ|ಹೊಂದಾಣಿಕೆ', re.I)
L_TOK = re.compile(r'(?:(?<=\s)|^)\(?(' + LETTER_ALT + r')\s?[).](?=\s)')
R_TOK = re.compile(r'(?:(?<=\s)|^)\(?(' + ROMAN_ALT + r')\s?[).](?=\s)')
SEP = re.compile(r'\s+(?:-{1,2}\.{0,3}|—|–|~|=|:)\s+|\s*-\.{2,}\s*|\s+-(?=\S)|(?<=\S)-\s+')
HEAD = re.compile(r'(?:List|ಪಟ್ಟಿ|Column)\s*[-–—]?\s*(?:I|1|A)\b\s*(\([^)]{2,40}\))?\s*(?:List|ಪಟ್ಟಿ|Column)\s*[-–—]?\s*(?:II|11|B|2)\b\s*(\([^)]{2,40}\))?', re.I)


def _is_letter(tok):
    return bool(re.fullmatch(LETTER_ALT, tok)) and tok not in ('1',)


def _is_roman(tok):
    return tok in ROMAN_OK or tok in ('0',)


def parse_match(text, lang):
    if not MATCH_HINT.search(text) and not PAIR_HINT.search(text):
        return None
    t = text
    heads = ['List I', 'List II'] if lang == 'en' else ['ಪಟ್ಟಿ I', 'ಪಟ್ಟಿ II']
    hm = HEAD.search(t)
    if hm:
        if hm.group(1):
            heads[0] += ' ' + hm.group(1)
        if hm.group(2):
            heads[1] += ' ' + hm.group(2)
    # tokens of both kinds in order
    toks = []
    for m in re.finditer(r'(?:(?<=\s)|^)\(?(' + LETTER_ALT + '|' + ROMAN_ALT + r')\s?[).](?=\s)', t):
        if hm and hm.start() <= m.start() < hm.end():
            continue
        toks.append(m)
    # find the longest run that alternates letter / roman starting at an a-like label
    for start in range(len(toks)):
        if toks[start].group(1) not in A_LIKE:
            continue
        run = toks[start:]
        for n in (6, 5, 4, 3):
            if len(run) < 2 * n:
                continue
            seq = run[:2 * n]
            # interleaved rows: a i b ii c iii d iv
            if all(_is_letter(seq[2 * i].group(1)) for i in range(n)) and all(_is_roman(seq[2 * i + 1].group(1)) for i in range(n)):
                texts = _items(t, seq)
                texts[-1], tail = split_tail(texts[-1], lang)
                L = texts[0::2]
                R = texts[1::2]
                if all(letters(x) >= 2 and len(x) <= 120 for x in L + R):
                    lead = tidy(HEAD.sub(' ', t[:seq[0].start()]))
                    return {'k': 'match', 'lead': lead, 'tail': tail, 'h': heads,
                            'L': [[chr(97 + i), x] for i, x in enumerate(L)],
                            'R': [[ROMANS[i], x] for i, x in enumerate(R)]}
            # two blocks: a b c d then i ii iii iv
            if all(_is_letter(seq[i].group(1)) for i in range(n)) and all(_is_roman(seq[n + i].group(1)) for i in range(n)):
                texts = _items(t, seq)
                texts[-1], tail = split_tail(texts[-1], lang)
                L, R = texts[:n], texts[n:]
                if all(letters(x) >= 2 and len(x) <= 120 for x in L + R):
                    lead = tidy(HEAD.sub(' ', t[:seq[0].start()]))
                    return {'k': 'match', 'lead': lead, 'tail': tail, 'h': heads,
                            'L': [[chr(97 + i), x] for i, x in enumerate(L)],
                            'R': [[ROMANS[i], x] for i, x in enumerate(R)]}
        break
    # pairs: a) X - Y  b) P - Q
    st = parse_stmt(t, lang)
    if st and st.get('scheme') in ('letter', 'roman', 'number') and PAIR_HINT.search(t):
        L, R = [], []
        for lab, body in st['items']:
            parts = SEP.split(body, maxsplit=1)
            if len(parts) != 2 or letters(parts[0]) < 2 or letters(parts[1]) < 2:
                return None
            L.append([lab, tidy(parts[0])])
            R.append(['', tidy(parts[1])])
        ph = ['Pair I', 'Pair II'] if lang == 'en' else ['ಜೋಡಿ I', 'ಜೋಡಿ II']
        return {'k': 'pairs', 'lead': st['lead'], 'tail': st['tail'], 'h': ph, 'L': L, 'R': R}
    return None


# ---------------------------------------------------------------- answer codes in options
CODE_PAIR = re.compile(r'(' + LETTER_ALT + r')\s*[-–—=~:]\s*(' + ROMAN_ALT + r'|[1-6])(?![A-Za-z0-9])')


def parse_codes(options, n_rows, right_style='roman'):
    """Options like 'a-iv, b-iii, c-ii, d-i' -> code table; each row must be a permutation."""
    head = [chr(97 + i) for i in range(n_rows)]
    rows, good = [], 0
    for k in '1234':
        o = options.get(k, '')
        pairs = CODE_PAIR.findall(o)
        row = []
        if len(pairs) == n_rows:
            for _, r in pairs:
                if right_style == 'roman':
                    idx = ROMAN_OK.get(r)
                    row.append(ROMANS[idx] if idx is not None else None)
                else:
                    row.append(r if r.isdigit() else None)
            if None in row or len(set(row)) != n_rows:
                row = []
        if row:
            good += 1
        rows.append(row)
    if good >= 3:
        return {'head': head, 'rows': rows}
    return None


def kn_digits(s):
    return s.translate(KN_DIGITS) if isinstance(s, str) else s


# ---------------------------------------------------------------- final clean-up of a parsed table or statement list
END_TAIL_EN = re.compile(r'\s*[;:,]?\s*\b(?:Codes?\s*(?::.*)?$|[Cc]hoose the\b.*|[Ss]elect the\b.*|Mark the\b.*)$')
END_TAIL_KN = re.compile(r'\s*(?:\d\s*)?(?:ಈ ಕೆಳಗಿನವುಗಳಲ್ಲಿ|ಕೆಳಗಿನವುಗಳಲ್ಲಿ|ಕೋಡ್‌ಗಳು|ಕೋಡ್\u200cಗಳು|ಕೆಳಗೆ ಕೊಟ್ಟಿರುವ|ಕೆಳಗಿನವುಗಳಿಂದ|ಕೆಳಕಂಡ ಆಯ್ಕೆ|ಕೆಳಗೆ ನೀಡಿರುವ|ಕೆಳಗೆ ನೀಡಲಾದ|ಕೆಳಗಿನ ಸಂಕೇತ|ಸಂಕೇತಗಳು|ಸರಿಯಾದ ಉತ್ತರ|ಮೇಲಿನ\s).*$')
EN_JUNK_END = re.compile(r'^(?:[a-z]|[A-Z][a-z]|[a-z][A-Z]|qv\)?|LL|RL|QO|NS|SE|PS|NZ|HF|Ad|Re|ಕ|ಟಾ|\d|[^\w\s()]+|\S*[=|~]\S*)$')


def _trim_end(t, lang):
    t = re.sub(r'\s+[:;|]\s*\S{0,2}$', '', t)
    toks = t.split()
    while len(toks) > 1:
        w = toks[-1]
        if lang == 'en' and EN_JUNK_END.match(w) and toks[-2].lower() != 'vitamin':
            toks.pop(); continue
        if lang == 'kn':
            kn = len(KN.findall(w))
            if (not kn and len(w) <= 3 and not re.fullmatch(r'[A-Z]{1,3}|[0-9]{2,}', w)) or (kn and len(w) <= 2) or re.fullmatch(r'[^\w\s()]+', w):
                toks.pop(); continue
        break
    t = ' '.join(toks)
    return re.sub(r'[\s:;,|~=\'"`-]+$', '', re.sub(r'(?<=\w)\s*\.$', '', t)).strip()


LETTERS = 'abcdefgh'
ROMAN = ['i', 'ii', 'iii', 'iv', 'v', 'vi']
INLINE_ROMAN = re.compile(r'^(.*?\S)\s*\(?(iv|v|vi|i{1,3}|11|111|1)\)\s*(\S.*)$')


def _split_merged(items, lang):
    """'b X (c) Y' read as one item: split it at the next expected label."""
    labs = [l for l, _ in items]
    if not labs or not all(len(l) == 1 and l.lower() in LETTERS for l in labs):
        return items
    out = []
    for lab, t in items:
        out.append([lab, t])
        while True:
            nxt = LETTERS[LETTERS.index(out[-1][0].lower()) + 1] if out[-1][0].lower() != 'h' else None
            if not nxt or nxt in [l.lower() for l in labs]:
                break
            if out[-1][0].isupper():
                nxt = nxt.upper()
            rx = rf'\s\(?{nxt}\)?\.?\s+(?=\S)' if lang == 'kn' else rf'\s\({nxt}\)\s+(?=\S)'
            m = re.search(rx, out[-1][1])
            if not m or m.start() < 3:
                break
            head, rest = out[-1][1][:m.start()], out[-1][1][m.end():]
            out[-1][1] = head
            out.append([nxt, rest])
            labs.append(nxt)
    return out


def _stmt_to_match(f, lang):
    """Rows like 'a Madhubani (i) Odisha' are a match list written one row per line."""
    if f['k'] != 'stmt' or len(f['items']) < 3:
        return f
    L, R = [], []
    for k, (lab, t) in enumerate(f['items']):
        m = INLINE_ROMAN.match(t)
        if not m:
            return f
        rom = {'1': 'i', '11': 'ii', '111': 'iii'}.get(m.group(2), m.group(2))
        L.append([lab, m.group(1)])
        R.append([rom, m.group(3)])
    if [r for r, _ in R] != ROMAN[:len(R)]:
        return f
    h = ['ಪಟ್ಟಿ I', 'ಪಟ್ಟಿ II'] if lang == 'kn' else ['List I', 'List II']
    return {'k': 'match', 'lead': f.get('lead', ''), 'tail': f.get('tail', ''), 'h': h, 'L': L, 'R': R}


def polish_struct(f, lang):
    """Move a closing instruction glued to the last item into the tail, and drop stray marks at item ends."""
    f['lead'] = cut_glued_lead(f.get('lead', ''))
    if f['k'] == 'stmt':
        f['items'] = _split_merged(f['items'], lang)
        f = _stmt_to_match(f, lang)
    rx = END_TAIL_KN if lang == 'kn' else END_TAIL_EN
    key = 'items' if f['k'] == 'stmt' else 'R'
    rows = f.get(key) or []
    if rows:
        lab, t = rows[-1]
        m = rx.search(t)
        if m and m.start() > 0:
            moved = tidy(m.group(0).strip(' ;:,'))
            rows[-1] = [lab, t[:m.start()]]
            if re.search(r'(?:ಕೋಡ್\S*|ಸಂಕೇತಗಳು|Codes?)\s*:', moved):
                moved = ''                   # the codes are shown with the options
            if len(moved) > 12:
                f['tail'] = tidy(moved + ' ' + f['tail']) if f.get('tail') else moved
    lists = [f['items']] if f['k'] == 'stmt' else [f['L'], f['R']]
    for lst in lists:
        for i, (lab, t) in enumerate(lst):
            lst[i] = [lab, _trim_end(t, lang)]
    if f.get('tail'):
        f['tail'] = re.sub(r'([?.:])[^?.:]{0,8}$', r'\1', f['tail'])
        if not f['tail'].endswith('?'):
            f['tail'] = _trim_end(f['tail'], lang)
        if re.fullmatch(r'(?i)(?:codes?|ಸಂಕೇತಗಳು|ಕೋಡ್\S*)\s*:?\s*\W*\w{0,3}', f['tail']):
            f['tail'] = ''
    return f


def struct_bad(f, lang):
    """True when too many cells are empty or OCR debris: show plain text instead of a broken table."""
    cells = [t for _, t in (f['items'] if f['k'] == 'stmt' else f['L'] + f['R'])]
    if not cells:
        return True
    def bad(t):
        kn, la = len(KN.findall(t)), len(LAT.findall(t))
        if kn + la < 2:
            return True
        if lang == 'kn' and not kn and re.fullmatch(r'[a-z][a-z .,]*', t):
            return True                     # lower-case Latin debris in a Kannada table
        return len([w for w in t.split() if len(w) <= 2]) > max(1, len(t.split()) // 2)
    return sum(bad(t) for t in cells) > len(cells) / 4


QSTART = r'(?:Match|Given|Consider|Which|Arrange|Identify|Read|Choose|Select|Find|Assertion|With reference|Correctly match|ಈ ಕೆಳಗಿನ|ಕೆಳಗಿನ|ಪಟ್ಟಿ|ಹೊಂದಿಸಿ)'
LEAD_NUM = re.compile(r'(?:^|[\s"“\'])\d{1,3}\s*\.?\s+(?=' + QSTART + ')')


def cut_glued_lead(lead):
    """'Speaker of Lok Sabha "12. Given below ...': drop the end of the previous question before the number."""
    ms = list(LEAD_NUM.finditer(lead))
    if ms and ms[-1].start() > 0 and ms[-1].start() < 160:
        lead = lead[ms[-1].end():]
    else:
        m = re.search(r'(?:^|\s)\d{1,3}\s*\.\s+(?=\S)', lead[:70])
        if m and m.start() > 0 and len(lead) - m.end() > 25:
            lead = lead[m.end():]
    lead = re.sub(r'ಪಟ್ಟೆ|ಪಟ್ಟ(?=[-\s]|$)', 'ಪಟ್ಟಿ', lead).replace('ಬರೆಯಿಠಿ', 'ಬರೆಯಿರಿ')
    lead = re.sub(r'[,.?]?\s*(?:ಪಟ್ಟಿ\S*\s*[-–]?\s*(?:I{1,2}|1{1,2}|॥|[?!])?\s*){1,2}$', '', lead)   # list headers left at the end
    lead = re.sub(r'([.:?])[^.:?]{0,6}$', r'\1', lead.strip())      # stray marks after the last full stop
    return re.sub(r'\s+\d{1,3}$', '', lead)
