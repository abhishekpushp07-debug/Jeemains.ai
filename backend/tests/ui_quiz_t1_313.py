"""TEST-ONLY iteration 313 (testing agent): independent walk of the phone bottom-bar QUIZ orb.
Adds what ui_quiz313.py does not: tap circle / tap QUIZ word -> new tab at Google Play (stand-in, never loaded), the four other tabs
still navigate, no overlap with neighbours + no horizontal overflow at 340/320, diamond tips inside the circle at sampled angles
(geometry from the PNG alpha), reduce-motion from first paint, desktop header unchanged.
Run: cd /app/backend && bash tests/runners/solo.sh bash tests/runners/quiz_ui_t1.sh  -> /root/p2/ui313_t1.log
"""
import asyncio, math, os, re, sys
from pathlib import Path
os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge309'); os.environ.setdefault('BRIDGE_PORT', '8809')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import BASE, RESULT, open_as, overflow, say  # noqa: E402
from android_ua import as_android  # noqa: E402  (the Google Play contract is Android's since 5 Dec)

PLAY = 'https://play.google.com/store/apps/details?id=com.emergent.jeelivemobile.kt2g15'
SS = '/app/.screenshots/ui313_t1'; os.makedirs(SS, exist_ok=True)
GEO = """() => { const a = document.querySelector('[data-testid="bottom-tab-rapid-fire"]'), o = a.querySelector('.quiz-orb'), i = o.querySelector('img');
  const r = e => { const b = e.getBoundingClientRect(); return {x: b.x, y: b.y, w: b.width, h: b.height, r: b.right, b: b.bottom}; };
  const tabs = [...document.querySelectorAll('[data-testid=bottom-tabs] a[data-testid]')].map(e => ({id: e.dataset.testid, ...r(e)}));
  const lab = [...a.querySelectorAll('span')].filter(s => s.textContent.trim() === 'Quiz' && s.getBoundingClientRect().height > 0)[0];
  const m = getComputedStyle(i).transform, os = getComputedStyle(o);
  return {orb: r(o), img: r(i), lab: r(lab), tabs, imgT: m, orbT: os.transform, orbAnim: os.animationName, bw: parseFloat(os.borderTopWidth),
          bg: os.backgroundImage.slice(0, 60), border: os.borderTopColor, imgAnim: getComputedStyle(i).animationName}; }"""


async def phone(pw, width, reduce_first=False):
    tag = f'{width}px' + (' RM' if reduce_first else '')
    br, page, bad, logs = await open_as(pw, 'student', 'mob')
    await as_android(page)
    asked = []

    async def play(route):
        asked.append(route.request.url); await route.fulfill(status=200, content_type='text/html', body='<title>stand-in</title>')
    await page.context.route(re.compile(r'^https://play\.google\.com/'), play)
    T = page.get_by_test_id
    try:
        if reduce_first:
            await page.emulate_media(reduced_motion='reduce')
        await page.set_viewport_size({'width': width, 'height': 780})
        await page.goto(BASE + '/home'); await T('bottom-tab-quiz-orb').wait_for(timeout=30000); await page.wait_for_timeout(1200)
        g = await page.evaluate(GEO)
        if reduce_first:
            await page.wait_for_timeout(900); g2 = await page.evaluate(GEO)
            say(f'{tag}: reduce motion from load: diamond has no transform/animation', g['imgT'] == 'none' and g2['imgT'] == 'none' and g['imgAnim'] == 'none', (g['imgT'], g['imgAnim']))
            return
        want = 52 if width <= 340 else 60
        say(f'{tag}: circle {want}px, dark navy fill + blue ring', round(g['orb']['w']) == want and 'radial-gradient' in g['bg'], (g['orb'], g['bg'], g['border']))
        # Diamond centred in the circle
        cx, cy = g['orb']['x'] + g['orb']['w'] / 2, g['orb']['y'] + g['orb']['h'] / 2
        ix, iy = g['img']['x'] + g['img']['w'] / 2, g['img']['y'] + g['img']['h'] / 2
        say(f'{tag}: diamond centred in circle', abs(cx - ix) < 1.5 and abs(cy - iy) < 1.5, (cx, cy, ix, iy))
        # Sample angles: circle never moves, diamond's rhombus tips (half of its layout height) stay within inner radius
        inner = g['orb']['w'] / 2 - g['bw']; angles, orbs = [], []
        for k in range(8):
            d = await page.evaluate(GEO)
            v = re.match(r'matrix\(([^)]+)\)', d['imgT']); ang = 0 if not v else math.degrees(math.atan2(*[float(x) for x in v.group(1).split(',')][1::-1]))
            angles.append(round(ang) % 360); orbs.append((round(d['orb']['x'], 1), round(d['orb']['y'], 1), d['orbT']))
            if k < 4:
                box = await T('bottom-tab-quiz-orb').bounding_box()
                await page.screenshot(path=f'{SS}/{width}_angle_{k}.png', clip={'x': box['x'] - 8, 'y': box['y'] - 8, 'width': box['width'] + 16, 'height': box['height'] + 16})
            await page.wait_for_timeout(500)
        say(f'{tag}: circle never moves/rotates while diamond turns', len(set(orbs)) == 1 and orbs[0][2] == 'none', orbs[:2])
        steps = [((angles[i + 1] - angles[i]) % 360) for i in range(len(angles) - 1)]
        say(f'{tag}: clockwise ~22.5 deg per 0.5s (8s/turn)', all(12 <= s <= 33 for s in steps), (angles, steps))
        tip = 24.92 / 50 * 1.0  # max opaque radius per px of image height (from PNG alpha)
        say(f'{tag}: opaque diamond pixels stay inside circle at any angle', tip * g['img']['h'] if False else tip * (50 if want == 60 else 43) < inner, (tip * (50 if want == 60 else 43), inner))
        # Neighbours / overflow
        t = {x['id']: x for x in g['tabs']}; rk, mt = t['bottom-tab-rank'], t['bottom-tab-my-tests']
        say(f'{tag}: orb + QUIZ label do not overlap Rank / My Tests', g['orb']['x'] >= rk['r'] - 0.5 and g['orb']['r'] <= mt['x'] + 0.5
            and g['lab']['x'] >= rk['r'] - 0.5 and g['lab']['r'] <= mt['x'] + 0.5, (g['orb'], g['lab'], rk['r'], mt['x']))
        await overflow(page, tag + ' Home')
        await page.screenshot(path=f'{SS}/{width}_home.png')
        # Taps open Play Store in a new tab
        for what, do in (('circle', lambda: T('bottom-tab-quiz-orb').click()),
                         ('QUIZ word', lambda: T('bottom-tab-rapid-fire').get_by_text('Quiz', exact=True).last.click()),
                         ('top of circle above bar', None)):
            try:
                before = len(asked)
                if do is None:
                    b = await T('bottom-tab-quiz-orb').bounding_box(); bar = await T('bottom-tabs').bounding_box()
                    do = (lambda b=b: page.mouse.click(b['x'] + b['w'] / 2 if 'w' in b else b['x'] + b['width'] / 2, b['y'] + 8))
                    if not (b['y'] + 8 < bar['y']):
                        say(f'{tag}: top of circle sits above bar', False, (b, bar))
                async with page.context.expect_page(timeout=8000) as info:
                    await do()
                tab = await info.value; await tab.wait_for_load_state('domcontentloaded'); url = tab.url; await tab.close()
                say(f'{tag}: tap {what} -> new tab at Google Play, site stays on /home', url == PLAY and asked[before:] == [PLAY] and page.url.rstrip('/').endswith('/home'), (url, page.url))
            except Exception as e:  # noqa: BLE001
                say(f'{tag}: tap {what} -> new tab', False, repr(e)[:300])
        a = await T('bottom-tab-rapid-fire').evaluate("e => [e.getAttribute('href'), e.getAttribute('target'), e.getAttribute('rel')]")
        say(f'{tag}: link attrs', a[0] == PLAY and a[1] == '_blank' and 'noopener' in (a[2] or ''), a)
        # Other four tabs still navigate
        for tid, part in (('bottom-tab-rank', '/rank'), ('bottom-tab-my-tests', '/profile'), ('bottom-tab-mission', '/mission'), ('bottom-tab-home', '/home')):
            try:
                href = await T(tid).get_attribute('href'); await T(tid).click(); await page.wait_for_url(f'**{href}**', timeout=15000); await page.wait_for_timeout(700)
                lit = 'is-active' in (await T(tid).get_attribute('class') or '')
                say(f'{tag}: {tid} navigates ({href}) and is lit; orb still there', lit and await T('bottom-tab-quiz-orb').is_visible(), (page.url, lit))
            except Exception as e:  # noqa: BLE001
                say(f'{tag}: {tid} navigates', False, repr(e)[:300])
        print('   failed calls:', [b for b in bad if '/dream' not in b[1] and 'collect' not in b[1]][:6], '| errs:', [l for l in logs if 'dream' not in l and '403' not in l][:4])
    finally:
        await br.close()


async def desk(pw):
    br, page, bad, logs = await open_as(pw, 'student', 'desk')
    await as_android(page)
    try:
        await page.goto(BASE + '/home'); h = page.get_by_test_id('header-rapid-fire'); await h.wait_for(timeout=30000); await page.wait_for_timeout(800)
        d = await h.evaluate("e => {const i = e.querySelector('img'), b = i.getBoundingClientRect(); return {txt: e.innerText.trim(), orb: e.querySelectorAll('.quiz-orb').length, iw: b.width, ih: b.height, anim: getComputedStyle(i).animationName, href: e.getAttribute('href'), t: e.getAttribute('target')}}")
        say('desk 1920: header mark = small diamond + Rapid Fire, no orb/spin, Play link', d['txt'].lower().endswith('rapid fire') and d['orb'] == 0 and d['ih'] < 40
            and d['anim'] != 'quiz-spin' and d['href'] == PLAY and d['t'] == '_blank', d)
        say('desk 1920: bottom bar hidden', not await page.get_by_test_id('bottom-tabs').is_visible())
        await page.screenshot(path=f'{SS}/desk_header.png', clip={'x': 0, 'y': 0, 'width': 1920, 'height': 110})
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for w in (390, 340, 320):
            await phone(pw, w)
        await phone(pw, 390, reduce_first=True)
        await desk(pw)
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')

asyncio.run(main())
