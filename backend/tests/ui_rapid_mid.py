"""TEST-ONLY browser walk (6 Dec 2026): the header's Rapid Fire at 768-1023 px. iPad, small laptop and Android tablet now get the header
button (icon only at 768-819 px, with its label from 820 px); an Android phone, upright or sideways, keeps its header exactly as before;
767 px and 1024 px+ are unchanged. Chromium for laptops / Android, Safari's engine (WebKit) for iPads.
Preview frontend with /api routed to tests/analysis_bridge196.py (a signed-in student, disposable test DB). The browser Rapid Fire and
Google Play are stand-in pages. Run via tests/runners/rapid_mid_ui.sh
"""
import asyncio
import json
import os

from playwright.async_api import async_playwright

B = json.load(open(os.environ.get('BRIDGE_OUT', '/tmp/uibridge_rf_mid') + '/bridge.json'))
BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
API = 'http://127.0.0.1:' + os.environ.get('BRIDGE_PORT', '8789')
SS = '/app/.screenshots/rapid_mid'; os.makedirs(SS, exist_ok=True)
ARENA = 'https://jeelive-mobile.emergent.host/api/arena'
PLAY = 'https://play.google.com/store/apps/details?id=com.emergent.jeelivemobile.kt2g15'
MAC = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15'
IPAD = 'Mozilla/5.0 (iPad; CPU OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'
TAB = 'Mozilla/5.0 (Linux; Android 13; SM-X710) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
PHONE = 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36'
# name: (engine, width, height, user agent, touch, expect) - expect: None = no header button, 'icon' / 'label' = shown that way,
# 'orb' = desktop / laptop's QUIZ orb (owner, 6 Dec 2026: orb + QUIZ label; walked in detail by ui_header_orb.py)
DEVICES = {
    'laptop767': ('chromium', 767, 900, None, False, None), 'laptop768': ('chromium', 768, 900, None, False, 'orb'),
    'laptop800': ('chromium', 800, 900, None, False, 'orb'), 'laptop819': ('chromium', 819, 900, None, False, 'orb'),
    'laptop820': ('chromium', 820, 900, None, False, 'orb'), 'laptop900': ('chromium', 900, 900, None, False, 'orb'),
    'laptop1023': ('chromium', 1023, 900, None, False, 'orb'), 'laptop1024': ('chromium', 1024, 900, None, False, 'orb'),
    'ipad_mini768': ('webkit', 768, 1024, IPAD, True, 'icon'), 'ipad_old810': ('webkit', 810, 1080, IPAD, True, 'icon'),
    'ipad_new834': ('webkit', 834, 1194, MAC, True, 'label'),
    'android_tab800': ('chromium', 800, 1280, TAB, True, 'icon'), 'android_tab1000': ('chromium', 1000, 700, TAB, True, 'label'),
    'android_phone851': ('chromium', 851, 393, PHONE, True, None), 'android_phone915': ('chromium', 915, 412, PHONE, True, None),
}
ANDROID = ('android_tab800', 'android_tab1000', 'android_phone851', 'android_phone915')
NOISE = ('/dream', '/mission/me', '/collect/', '/question-tags/')
HEAD = """() => { const q = s => document.querySelector(s), r = e => e && e.getBoundingClientRect();
  const nav = q('[data-testid=header-nav]'), act = q('.header-actions'), inner = q('.header-inner'), m = q('[data-testid=header-rapid-fire]');
  const links = ['header-nav-home', 'header-nav-rank', 'header-my-tests', 'header-nav-mission'].map(t => { const b = r(q('[data-testid=' + t + ']')); return !!(b && b.width && b.height); });
  const mb = r(m), im = m && m.querySelector('img');
  return {navShown: !!(nav && r(nav).width), navH: nav ? Math.round(r(nav).height) : 0, innerH: Math.round(r(inner).height), links,
    gap: nav && act ? Math.round(r(act).left - r(nav).right) : null, mark: !!(mb && mb.width && getComputedStyle(m).display !== 'none'),
    label: !!m && [...m.querySelectorAll('span')].some(e => r(e).width > 0 && e.textContent.trim() !== ''), iconW: im ? Math.round(r(im).width) : 0, sw: document.documentElement.scrollWidth,
    vw: document.documentElement.clientWidth}; }"""
HIDE = '.header-nav .header-rapid{display:none!important}'
RESULT = []


def say(name, ok, detail=''):
    RESULT.append((name, bool(ok))); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:500]), flush=True)


async def open_dev(br, name, signed):
    _, w, h, ua, touch, _ = DEVICES[name]
    ctx = await br.new_context(viewport={'width': w, 'height': h}, has_touch=touch, **({'user_agent': ua} if ua else {}))
    if ua == MAC:  # iPadOS Safari calls itself a Mac; its five touch points give it away (WebKit here reports 0)
        await ctx.add_init_script("Object.defineProperty(Navigator.prototype, 'maxTouchPoints', {get: () => 5})")
    if signed:
        await ctx.add_cookies([{'name': k, 'value': v, 'url': BASE} for k, v in B['hero'].items()])
    page = await ctx.new_page(); bad, errs = [], []

    async def to_bridge(route):
        req = route.request
        if not req.url.startswith(BASE):
            return await route.abort()  # an outside /api/ address (analytics) never leaves the test
        hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer')}
        hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
        try:
            await route.fulfill(response=await route.fetch(url=req.url.replace(BASE, API), headers=hd))
        except Exception as e:  # noqa: BLE001
            print('route err', req.url[-80:], e); await route.abort()
    await page.route('**/api/**', to_bridge)
    await page.route(ARENA + '**', lambda r: r.fulfill(status=200, body='<html><body>ARENA</body></html>', content_type='text/html'))
    await ctx.route('https://play.google.com/**', lambda r: r.fulfill(status=200, body='<html><body>PLAY</body></html>', content_type='text/html'))
    await ctx.route('https://us.i.posthog.com/**', lambda r: r.fulfill(status=200, body='{}', content_type='application/json'))
    page.on('response', lambda r: bad.append((r.status, r.url.split('/api')[-1][:90])) if r.url.startswith(BASE + '/api/') and r.status >= 400 else None)
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    return ctx, page, bad, errs


async def walk(br, name):
    expect = DEVICES[name][5]
    ctx, page, bad, errs = await open_dev(br, name, True)
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/home'); await T('home-greeting').wait_for(timeout=45000); await page.wait_for_timeout(1200)
        s = await page.evaluate(HEAD)
        if expect is None:
            say(f'{name}: no header Rapid Fire, header as before', not s['mark'], s)
        else:
            say(f'{name}: header Rapid Fire shows ({expect})', s['mark'] and s['label'] == (expect != 'icon') and s['iconW'] >= 16
                and (expect == 'orb') == (await T('header-quiz-orb').count() == 1), s)
            a = {k: await T('header-rapid-fire').get_attribute(k) for k in ('href', 'target', 'aria-label', 'title')}
            want = ({'href': PLAY, 'target': '_blank', 'aria-label': 'Rapid Fire: JEELIVE.AI app on Google Play', 'title': 'Rapid Fire · app on Google Play'}
                    if name in ANDROID else {'href': ARENA, 'target': None, 'aria-label': 'Rapid Fire: play in your browser', 'title': 'Rapid Fire · play in your browser'})
            say(f'{name}: its link and its name (screen reader + hover)', a == want, a)
            h = await page.add_style_tag(content=HIDE); await page.wait_for_timeout(250)
            off = await page.evaluate(HEAD); await h.evaluate('e => e.remove()'); await page.wait_for_timeout(250)
            say(f'{name}: header stays one line, same height as without it, nothing overlaps',
                s['navH'] == off['navH'] and s['innerH'] == off['innerH'] and (s['gap'] is None or s['gap'] >= 8), (s, off))
        if s['navShown']:
            say(f'{name}: Home, Rank, My Tests and Mission all still in the header', all(s['links']), s['links'])
        say(f'{name}: no sideways scroll', s['sw'] <= s['vw'] + 1, (s['sw'], s['vw']))
        await page.locator('.site-header').screenshot(path=f'{SS}/{name}.png', timeout=60000)
        if expect is not None:
            mark = T('header-rapid-fire')
            if name in ANDROID:
                async with ctx.expect_page(timeout=10000) as p:
                    await mark.click(timeout=60000)
                tab = await p.value; await tab.wait_for_load_state()
                say(f'{name}: header button opens Google Play in a new tab, the page stays', tab.url.startswith(PLAY) and '/home' in page.url, (tab.url, page.url))
            else:
                await mark.click(timeout=60000); await page.wait_for_url(ARENA + '**', timeout=15000)
                say(f'{name}: header button opens the browser Rapid Fire in the same tab', page.url.startswith(ARENA) and len(ctx.pages) == 1, page.url)
        real = [b for b in bad if not any(n in b[1] for n in NOISE)]
        say(f'{name}: no page errors, no failing website calls', not errs and not real, (errs, real))
    finally:
        await ctx.close()


async def signed_out(br):
    ctx, page, bad, errs = await open_dev(br, 'laptop900', False)
    try:
        await page.goto(BASE + '/'); await page.get_by_test_id('landing-play').wait_for(timeout=45000)
        say('laptop900 signed out: header has no Rapid Fire (as before)', await page.get_by_test_id('header-rapid-fire').count() == 0)
    finally:
        await ctx.close()


async def main():
    async with async_playwright() as pw:
        brs = {'chromium': await pw.chromium.launch(), 'webkit': await pw.webkit.launch()}
        try:
            for name, d in DEVICES.items():
                try:
                    await walk(brs[d[0]], name)
                except Exception as e:  # noqa: BLE001  one broken device is a FAIL, the walk goes on
                    say(f'{name} ran to the end', False, e)
            await signed_out(brs['chromium'])
        finally:
            for b in brs.values():
                await b.close()
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')


asyncio.run(main())
