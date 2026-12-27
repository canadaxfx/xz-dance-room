"""健身跟练 tab: python -X utf8 tests/workout_check.py desk|phone [base url]   (plays the start, a jump, and every song change)"""
import sys, os
from playwright.sync_api import sync_playwright
MODE = sys.argv[1]; BASE = sys.argv[2] if len(sys.argv) > 2 else 'http://localhost:8889/'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output'); os.makedirs(OUT, exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', args=['--autoplay-policy=no-user-gesture-required'])
    kw = dict(viewport={'width': 1280, 'height': 900}) if MODE == 'desk' else dict(viewport={'width': 375, 'height': 812}, device_scale_factor=2, is_mobile=True, has_touch=True)
    p = b.new_context(service_workers='block', **kw).new_page(); errors = []
    p.route('**/*google*/**', lambda r: r.abort())          # don't count test visits
    p.on('pageerror', lambda e: errors.append(str(e)[:160]))
    p.on('response', lambda r: r.status >= 400 and errors.append(f'{r.status} {r.url}'))
    p.goto(BASE, wait_until='domcontentloaded'); p.wait_for_selector('#tabWorkout:visible')
    p.click('#tabWorkout'); p.wait_for_selector('#wList button'); p.wait_for_timeout(1200)
    print('url', p.url, '| songs', p.locator('#wList button').count(), '| sideways', p.evaluate('document.documentElement.scrollWidth-innerWidth'),
          '| owner', p.inner_text('.owner'), '| link', p.get_attribute('#wLinks a', 'href'))
    p.screenshot(path=f'{OUT}/workout-{MODE}.png', full_page=True)
    p.click('#wBig'); p.wait_for_function("document.getElementById('wv').currentTime>1", timeout=20000)
    p.evaluate("window.L=[];const v=document.getElementById('wv');for(const e of['ended','playing'])v.addEventListener(e,()=>L.push([e,performance.now()|0]))")
    for k in range(2, 7):
        p.evaluate("(()=>{const v=document.getElementById('wv');v.currentTime=v.duration-6})()")
        p.wait_for_function(f"document.getElementById('wv').src.includes('/song{k}.')&&document.getElementById('wv').currentTime>.4", timeout=30000)
    L = p.evaluate('L'); print('song changes ms', [L[i + 1][1] - L[i][1] for i in range(len(L) - 1) if L[i][0] == 'ended'])
    p.click('#wList li:nth-child(4) button'); p.wait_for_function("document.getElementById('wv').src.includes('/song4.')&&document.getElementById('wv').currentTime>.4", timeout=20000)
    print('jump:', p.inner_text('#wNow'))
    p.click('#homeTabs [data-tab=concert]'); p.wait_for_timeout(800)
    print('other tab: workout hidden', p.evaluate("document.getElementById('workout').hidden"), 'paused', p.evaluate("document.getElementById('wv').paused"))
    print('errors', errors); b.close()
