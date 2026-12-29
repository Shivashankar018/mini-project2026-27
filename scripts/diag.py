import sys
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page()
    msgs = []
    pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
    pg.on('console', lambda m: msgs.append('console.' + m.type + ': ' + m.text[:300]))
    pg.on('requestfailed', lambda r: msgs.append('reqfail: ' + r.url[:100]))
    pg.goto('file://' + sys.argv[1], wait_until='load', timeout=180000)
    pg.wait_for_timeout(8000)
    print(pg.evaluate("JSON.stringify({hash:location.hash, land:!!document.querySelector('#boardLanding'), loading:document.querySelector('#loading').hidden, qb:!!window.QB, kea:!!window.KEA_DATA, qbd:!!window.QB_DATA, start:!!(window.QB&&window.QB.startBoards)})"))
    for m in msgs[:30]:
        print(m)
    b.close()
