"""Click through the question bank in headless Chrome and report console errors."""
import sys, os
import time
from playwright.sync_api import sync_playwright

URL = 'file://' + sys.argv[1]
SHOTS = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.environ.get('QB_WORK', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')), 'shots')
errors, log = [], []


def step(msg):
    log.append(msg)
    print('·', msg, flush=True)


def check(cond, msg):
    if not cond:
        errors.append('CHECK FAILED: ' + msg)
        print('  !! ' + msg, flush=True)


with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx_timeout = 60000
    pg = b.new_page(viewport={'width': 1280, 'height': 900})
    pg.set_default_timeout(60000)
    pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    pg.on('console', lambda m: errors.append('console.' + m.type + ': ' + m.text) if m.type == 'error' and 'fonts.g' not in m.text and 'cdnjs' not in m.text and 'ERR_' not in m.text else None)
    t0 = time.time()
    pg.goto(URL, wait_until='load', timeout=120000)
    pg.wait_for_selector('#boardLanding .hp-card', timeout=240000)
    step(f'home loaded in {time.time() - t0:.1f}s')
    pg.screenshot(path=f'{SHOTS}/01_home.png')

    # About modal must be on top of the homepage
    pg.click('#boardLanding [data-hp=about]')
    pg.wait_for_timeout(300)
    top = pg.evaluate("(()=>{const r=document.querySelector('#modal .modal-box').getBoundingClientRect();const el=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return !!el.closest('#modal')})()")
    check(top, 'About dialog is visible above the homepage')
    pg.keyboard.press('Escape')

    for board in ('KPSC', 'KEA'):
        pg.evaluate("location.hash='#home'")
        pg.wait_for_selector('#boardLanding:not([hidden]) .hp-card')
        pg.click(f'[data-board-pick={board}]')
        pg.wait_for_selector('#v-dashboard:not([hidden]) .stats')
        h2 = pg.inner_text('#v-dashboard h2')
        step(f'{board} dashboard: {h2}')
        for v in ('subjects', 'quiz', 'test', 'search', 'analytics', 'reports', 'scanner', 'dashboard'):
            pg.click(f'#tabs a[data-v={v}]')
            pg.wait_for_timeout(250)
            vis = pg.evaluate(f"!document.querySelector('#v-{v}').hidden && document.querySelector('#v-{v}').innerHTML.length")
            check(vis and vis > 200, f'{board} {v} view renders')
        pg.screenshot(path=f'{SHOTS}/{board}_dashboard.png')
        # analytics and reports screenshots
        pg.click('#tabs a[data-v=reports]'); pg.wait_for_timeout(300)
        pg.screenshot(path=f'{SHOTS}/{board}_reports.png')
        # subject -> topic -> quiz
        pg.click('#tabs a[data-v=subjects]'); pg.wait_for_timeout(200)
        pg.click('#v-subjects [data-open]')
        pg.wait_for_selector('#v-subjects .topic')
        pg.click('#v-subjects .topic')
        pg.wait_for_selector('#v-subjects [data-ptopic]')
        chip = pg.inner_text('#v-subjects .res .chip')
        step(f'{board} topic list chip: {chip}')
        check(board in chip, f'{board} topic list shows the right board label')
        # mixed quiz in each language
        pg.click('#tabs a[data-v=dashboard]'); pg.wait_for_timeout(200)
        pg.click('#v-dashboard [data-act=mixed]')
        pg.wait_for_selector('#v-quiz .qcard')
        for lang in ('en', 'kn', 'both'):
            pg.select_option('#langSel', lang)
            pg.wait_for_timeout(300)
            hasKn = pg.evaluate("!!document.querySelector('#v-quiz .qcard .stem [lang=kn], #v-quiz .qcard .stem .kn')")
            stem = pg.inner_text('#v-quiz .qcard .stem')[:140].replace('\n', ' ')
            step(f'{board} quiz [{lang}] kn={hasKn}: {stem}')
            check(not pg.evaluate("document.querySelector('#v-quiz').hidden"), f'{board} quiz stays open after language change to {lang}')
            pg.screenshot(path=f'{SHOTS}/{board}_quiz_{lang}.png')
        pg.select_option('#langSel', 'both')
        pg.click('#v-quiz .qcard [data-opt="2"]')
        pg.wait_for_selector('#v-quiz .answer')
        step(f'{board} answer box: ' + pg.inner_text('#v-quiz .answer')[:120].replace('\n', ' '))
        pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(150)
        pg.keyboard.press('3'); pg.wait_for_timeout(150)
        # test run
        pg.click('#tabs a[data-v=test]'); pg.wait_for_selector('#testForm')
        pg.fill('#tCount', '5'); pg.fill('#tMin', '3')
        pg.click('#testForm button[type=submit]')
        pg.wait_for_selector('#timer')
        pg.click('#v-test [data-opt="1"]'); pg.click('#v-test [data-ta=next]'); pg.click('#v-test [data-opt="4"]')
        pg.click('#v-test [data-ta=submit]')
        pg.click('#modalActions button.red')
        pg.wait_for_selector('#v-test .score-big')
        step(f'{board} test result: ' + pg.inner_text('#v-test .row')[:120].replace('\n', ' '))
        # search for a Kannada word
        pg.click('#tabs a[data-v=search]'); pg.wait_for_selector('#sForm')
        pg.fill('#sText', 'ಕರ್ನಾಟಕ'); pg.click('#sForm button[type=submit]'); pg.wait_for_timeout(300)
        step(f'{board} search ಕರ್ನಾಟಕ: ' + pg.inner_text('#sOut p'))
        pg.fill('#sText', 'Karnataka'); pg.click('#sForm button[type=submit]'); pg.wait_for_timeout(300)
        step(f'{board} search Karnataka: ' + pg.inner_text('#sOut p'))

    # board switch while a quiz is open: start a KEA quiz, switch to KPSC, open quiz tab
    pg.click('#tabs a[data-v=dashboard]'); pg.click('#v-dashboard [data-act=mixed]'); pg.wait_for_selector('#v-quiz .qcard')
    kea_q = pg.get_attribute('#v-quiz .qcard', 'data-qid')
    pg.click('#topNav [data-nav=KPSC]'); pg.wait_for_selector('#v-dashboard:not([hidden]) .stats')
    pg.click('#tabs a[data-v=quiz]'); pg.wait_for_timeout(300)
    check(not pg.query_selector('#v-quiz .qcard') or pg.get_attribute('#v-quiz .qcard', 'data-qid').startswith('KPSC'), 'KPSC quiz tab does not show KEA questions')
    pg.click('#topNav [data-nav=KEA]'); pg.wait_for_selector('#v-dashboard:not([hidden]) .stats')
    pg.click('#tabs a[data-v=quiz]'); pg.wait_for_timeout(300)
    back = pg.get_attribute('#v-quiz .qcard', 'data-qid') if pg.query_selector('#v-quiz .qcard') else None
    check(back == kea_q, f'KEA quiz comes back after switching boards ({back} vs {kea_q})')
    step('board switch kept each quiz separate')

    # scanner: add an image, press Rotate, make sure the page stays on the scanner
    pg.click('#tabs a[data-v=scanner]'); pg.wait_for_selector('#scImg', state='attached')
    pg.set_input_files('#scImg', os.path.join(os.environ.get('QB_WORK', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')), 'test_page.png'))
    pg.wait_for_selector('#scStage', timeout=30000)
    pg.set_input_files('#scImg', os.path.join(os.environ.get('QB_WORK', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')), 'test_page.png'))
    pg.wait_for_timeout(1500)
    w0 = pg.evaluate("document.getElementById('scStage').height")
    pg.click('[data-sca=rotR]'); pg.wait_for_timeout(1200)
    w1 = pg.evaluate("document.getElementById('scStage').height")
    check(pg.evaluate("location.hash") == '#scanner' and not pg.evaluate("document.querySelector('#v-scanner').hidden"), 'scanner Rotate keeps the scanner open')
    check(w0 != w1, f'rotate turns the page once ({w0} -> {w1})')
    pg.click('[data-sca=rotR]'); pg.wait_for_timeout(1200)
    w2 = pg.evaluate("document.getElementById('scStage').height")
    check(w2 == w0, f'second rotate turns it back ({w2} vs {w0})')
    n_thumbs = pg.evaluate("document.querySelectorAll('.sc-thumb').length")
    check(n_thumbs == 2, f'two pages added ({n_thumbs})')
    pg.screenshot(path=f'{SHOTS}/scanner.png')
    step('scanner ok')

    # theme toggle
    pg.click('#themeBtn'); t1 = pg.evaluate("document.documentElement.dataset.theme")
    pg.click('#themeBtn'); t2 = pg.evaluate("document.documentElement.dataset.theme")
    check({t1, t2} == {'light', 'dark'}, f'theme toggles light/dark ({t1},{t2})')

    # reload keeps progress
    pg.reload(wait_until='load'); pg.wait_for_selector('#boardLanding .hp-card', timeout=240000)
    n = pg.evaluate("Object.keys(window.QB.st.attempts).length")
    check(n >= 4, f'progress saved across reload ({n} attempts)')
    # Back from home to a section closes the homepage
    pg.evaluate("location.hash='#search'"); pg.wait_for_timeout(500)
    check(pg.evaluate("document.querySelector('#boardLanding').hidden"), 'opening a section link closes the homepage')

    # mobile layout
    pg.set_viewport_size({'width': 390, 'height': 844})
    pg.evaluate("location.hash='#home'"); pg.wait_for_timeout(300)
    pg.click('[data-board-pick=KEA]'); pg.wait_for_selector('#v-dashboard:not([hidden]) .stats')
    pg.click('#tabs a[data-v=dashboard]'); pg.click('#v-dashboard [data-act=mixed]'); pg.wait_for_selector('#v-quiz .qcard')
    pg.select_option('#langSel', 'both'); pg.wait_for_timeout(300)
    pg.screenshot(path=f'{SHOTS}/mobile_kea_quiz.png', full_page=False)
    over = pg.evaluate("document.documentElement.scrollWidth > innerWidth + 2")
    check(not over, 'no sideways scroll on a phone')
    pg.click('#tabs a[data-v=dashboard]'); pg.wait_for_timeout(400)
    lab = pg.evaluate("[...document.querySelectorAll('#v-dashboard table.stack tbody td')].slice(0,4).map(td=>td.getAttribute('data-l'))")
    check(all(lab), f'phone table cells carry labels {lab}')
    pg.screenshot(path=f'{SHOTS}/mobile_kea_dashboard.png', full_page=True)
    b.close()

print('\n=== ERRORS ===' if errors else '\n=== NO ERRORS ===')
for e in errors:
    print(e)
