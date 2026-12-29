import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mt import MT

m = MT(os.environ.get('QB_MODEL', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models', 'nllb13')))
words = ['ಐರ್ಲೆಂಡ್‌', 'ಕೆಲ್ವಿನ್‌', 'ವೆನೆಜುವೆಲಾ', 'ಜ್ರಿಟೀಷ್‌', 'ಯೆನಿಸ್ಫೆ', 'ಅಸ್ಸಾಮ್‌', 'ಹಾವೇರಿ']
plain = [w.replace('‌', '') for w in words]
print('as is   ', m(words, 'kn', 'en', beams=2))
print('no zwnj ', m(plain, 'kn', 'en', beams=2))
print('beam4   ', m(plain, 'kn', 'en', beams=4))
ctx = ['ಉತ್ತರ: ' + w for w in plain]
print('context ', m(ctx, 'kn', 'en', beams=4))
