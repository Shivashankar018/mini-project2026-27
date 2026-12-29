"""Offline NLLB-200 translation through CTranslate2 (weights only, no downloaded code)."""
import time
import ctranslate2
from transformers import AutoTokenizer

CODES = {'en': 'eng_Latn', 'kn': 'kan_Knda'}


class MT:
    def __init__(self, path, threads=2):
        self.tr = ctranslate2.Translator(path, device='cpu', compute_type='int8', inter_threads=1, intra_threads=threads)
        self.tok = AutoTokenizer.from_pretrained(path)

    def __call__(self, sents, src, tgt, beams=4, max_batch=16):
        self.tok.src_lang = CODES[src]
        toks = [self.tok.convert_ids_to_tokens(self.tok.encode(s)) for s in sents]
        res = self.tr.translate_batch(toks, target_prefix=[[CODES[tgt]]] * len(toks), beam_size=beams,
                                      max_batch_size=max_batch, repetition_penalty=1.1, no_repeat_ngram_size=4,
                                      max_decoding_length=360)
        out = []
        for r in res:
            ids = self.tok.convert_tokens_to_ids(r.hypotheses[0][1:])
            out.append(self.tok.decode(ids, skip_special_tokens=True))
        return out


if __name__ == '__main__':
    import sys
    m = MT(sys.argv[1])
    en = ["Name the Electromagnetic radiation used in MRI (Magnetic Resonance Imaging) scanning", "Ultraviolet rays",
          "Radio waves", "Both A and B", "In 1672, Shivaji’s army defeated the Mughals in which battle ?",
          "India’s first Cooperative Society was established in which year and in which state ?",
          "1904, Maharashtra", "None of the above",
          "Consider the following statements: (a) Qutub-ud-din Aibak founded Mamluk Dynasty (b) He completed the construction of Qutub Minar. Choose the correct statements."]
    kn = ["ಸಂವಿಧಾನದ ಯಾವ ತಿದ್ದುಪಡಿಗೆ ಅನುಗುಣವಾಗಿ \"ಕರ್ನಾಟಕ ಪಂಚಾಯತ್‌ರಾಜ್‌ ಕಾಯಿದೆ' 1993 ಜಾರಿಗೆ ಬಂದಿದೆ?",
          "63 ನೇ ತಿದ್ದುಪಡಿ",
          "ಈ ಕೆಳಕಂಡ ಯಾವ ರಾಜ್ಯ/ ರಾಜ್ಯಗಳಲ್ಲಿ ಪರಿಶಿಷ್ಟ ಜಾತಿಯವರಿಗೆ ಪಂಚಾಯತಿ ಸೀಟ್‌ನಲ್ಲಿ ಮೀಸಲಾತಿ ಅನ್ವಯಿಸುವುದಿಲ್ಲ",
          "ಅರುಣಾಚಲ ಪ್ರದೇಶ ಮತ್ತು ಅಸ್ಸಾಮ್‌",
          "ಮಾಲಿನ್ಯವನ್ನು ಕಡಿಮೆಮಾಡಲು ಶಾಖೋತ್ಪನ್ನ ವಿದ್ಯುತ್‌ ಸ್ವಾವರದ ನಿಷ್ಠಾಸದಿಂದ ಕಣರೂಪಿ ವಸ್ತುಗಳನ್ನು ತೆಗೆದುಹಾಕಲು ಈ ಕೆಳಗಿನವುಗಳಲ್ಲಿ ಯಾವುದನ್ನು ಉಪಯೋಗಿಸಬಹುದಾಗಿದೆ?",
          "ಮೇಲಿನ ಯಾವುದೂ ಅಲ್ಲ", "A ಮಾತ್ರ"]
    for s, t, x in (('en', 'kn', en), ('kn', 'en', kn)):
        t0 = time.time()
        r = m(x, s, t)
        print(s, '->', t, 'secs', round(time.time() - t0, 1))
        for a, b in zip(x, r):
            print('  ', a, '=>', b)
