"""Simple Kannada to Latin transliteration for proper names (places, people) that machine translation gets wrong."""
import re

V = {'ಅ': 'a', 'ಆ': 'a', 'ಇ': 'i', 'ಈ': 'i', 'ಉ': 'u', 'ಊ': 'u', 'ಋ': 'ru', 'ಎ': 'e', 'ಏ': 'e', 'ಐ': 'ai', 'ಒ': 'o', 'ಓ': 'o', 'ಔ': 'au'}
SIGN = {'ಾ': 'a', 'ಿ': 'i', 'ೀ': 'i', 'ು': 'u', 'ೂ': 'u', 'ೃ': 'ru', 'ೆ': 'e', 'ೇ': 'e', 'ೈ': 'ai', 'ೊ': 'o', 'ೋ': 'o', 'ೌ': 'au'}
C = {'ಕ': 'k', 'ಖ': 'kh', 'ಗ': 'g', 'ಘ': 'gh', 'ಙ': 'n', 'ಚ': 'ch', 'ಛ': 'chh', 'ಜ': 'j', 'ಝ': 'jh', 'ಞ': 'n',
     'ಟ': 't', 'ಠ': 'th', 'ಡ': 'd', 'ಢ': 'dh', 'ಣ': 'n', 'ತ': 't', 'ಥ': 'th', 'ದ': 'd', 'ಧ': 'dh', 'ನ': 'n',
     'ಪ': 'p', 'ಫ': 'ph', 'ಬ': 'b', 'ಭ': 'bh', 'ಮ': 'm', 'ಯ': 'y', 'ರ': 'r', 'ಱ': 'r', 'ಲ': 'l', 'ವ': 'v',
     'ಶ': 'sh', 'ಷ': 'sh', 'ಸ': 's', 'ಹ': 'h', 'ಳ': 'l', 'ೞ': 'l', 'ಫ಼': 'f', 'ಜ಼': 'z'}
VIRAMA, ANUSVARA, VISARGA = '್', 'ಂ', 'ಃ'
KN_ONLY = re.compile(r'^[ಀ-೿‌‍\s.\-]+$')


def word(w):
    out, i = [], 0
    w = w.replace('‌', '').replace('‍', '')
    while i < len(w):
        ch = w[i]
        if ch in V:
            out.append(V[ch])
        elif ch in C:
            out.append(C[ch])
            nxt = w[i + 1] if i + 1 < len(w) else ''
            if nxt == VIRAMA:
                i += 1
            elif nxt in SIGN:
                out.append(SIGN[nxt]); i += 1
            elif i + 1 < len(w) or True:
                # inherent vowel; drop it at the end of a word only after a virama-free final 'a' sound is unusual in names
                out.append('a')
        elif ch == ANUSVARA:
            nxt = w[i + 1] if i + 1 < len(w) else ''
            out.append('m' if nxt in ('ಪ', 'ಫ', 'ಬ', 'ಭ', 'ಮ') or not nxt else 'n')
        elif ch == VISARGA:
            out.append('h')
        elif ch in SIGN or ch == VIRAMA:
            pass
        else:
            out.append(ch)
        i += 1
    s = ''.join(out)
    return s[:1].upper() + s[1:]


def translit(text):
    """'ಹುಬ್ಬಳ್ಳಿ' -> 'Hubballi'. Returns '' when the text is not plain Kannada."""
    text = text.strip()
    if not text or not KN_ONLY.match(text):
        return ''
    return ' '.join(word(w) for w in text.split())


if __name__ == '__main__':
    for t in ['ಹುಬ್ಬಳ್ಳಿ', 'ಕೊಡಗು', 'ಚಿಕ್ಕಮಗಳೂರು', 'ಬೆಳಗಾವಿ', 'ಬೆಂಗಳೂರು', 'ಧಾರವಾಡ', 'ನಾಸಿಕ್‌', 'ಅಹಿಚ್ಛತ್ರ', 'ಕನ್ಹೇರಿ', 'ಕಾರ್ಲೆ', 'ಲಕ್ಕುಂಡಿ', 'ಕುಕನೂರು', 'ಚಳ್ಳಕೆರೆ', 'ಮುಂಡಗೋಡ', 'ಗರಗ', 'ಘಟಪ್ರಭಾ', 'ಮಂಜ್ರಾ']:
        print(t, '->', translit(t))
