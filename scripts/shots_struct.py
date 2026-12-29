"""Screenshot KEA match, pairs and statement questions in English, Kannada and both languages."""
import sys
from playwright.sync_api import sync_playwright

URL = 'file://' + sys.argv[1]
OUT = sys.argv[2]
IDS = sys.argv[3].split(',')
errors = []

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for vw, tag in ((1280, 'desk'), (390, 'mob')):
        pg = b.new_page(viewport={'width': vw, 'height': 1000})
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.goto(URL, wait_until='load', timeout=180000)
        pg.wait_for_selector('#boardLanding .hp-card', timeout=240000)
        pg.evaluate("QB.applyBoard('KEA')")
        pg.wait_for_timeout(500)
        for lang in ('en', 'kn', 'both'):
            if tag == 'mob' and lang != 'both':
                continue
            pg.evaluate(f"QB.st.settings.lang='{lang}'")
            for qid in IDS:
                pg.evaluate(f"QB.startPractice(['{qid}'], 'shot')")
                pg.wait_for_timeout(250)
                card = pg.query_selector('#v-quiz .qcard') or pg.query_selector('#v-quiz')
                card.screenshot(path=f'{OUT}/{tag}_{qid}_{lang}.png')
                kn_digits = pg.evaluate("(()=>/[\\u0CE6-\\u0CEF]/.test(document.querySelector('#v-quiz').innerText))()")
                if kn_digits:
                    errors.append(f'Kannada digits shown in {qid} {lang}')
        pg.close()
    b.close()
print('errors:', errors or 'none')
