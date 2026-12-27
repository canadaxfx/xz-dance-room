"""Right-click on our videos must be blocked, and they must still play: python -X utf8 tests/nosave_check.py [base url]"""
import sys
from playwright.sync_api import sync_playwright
B = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8889/'
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', args=['--autoplay-policy=no-user-gesture-required'])
    for q, v, play in (('?tab=workout', 'wv', '#wBig'), ('?mv=yixiangtiankai', 'v', None)):
        p = b.new_context(viewport={'width': 1200, 'height': 900}, service_workers='block').new_page(); er = []
        p.on('pageerror', lambda e: er.append(str(e))); p.route('**/*google*/**', lambda r: r.abort())
        p.goto(B + q); p.wait_for_function(f"document.getElementById('{v}').duration>0", timeout=30000)
        p.evaluate("window.C=[];addEventListener('contextmenu',e=>C.push([e.target.id,e.defaultPrevented]))")
        if play: p.click(play)
        else: p.evaluate("document.getElementById('v').play()")
        p.wait_for_function(f"document.getElementById('{v}').currentTime>.5", timeout=20000)
        x = p.locator('#' + v).bounding_box(); p.mouse.click(x['x'] + x['width'] * .5, x['y'] + x['height'] * .3, button='right')
        print(q, 'right-click', p.evaluate('C'), 'plays', p.evaluate(f"document.getElementById('{v}').currentTime>.5"), 'nodownload', p.evaluate(f"document.getElementById('{v}').controlsList.contains('nodownload')"), 'links', p.locator('#wLinks a').all_inner_texts(), 'errors', er)
    b.close()
