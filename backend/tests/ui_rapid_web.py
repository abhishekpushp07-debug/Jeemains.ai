"""TEST-ONLY browser walk (5 Dec 2026): the website's Rapid Fire opens the app's browser Rapid Fire on a desktop, laptop, iPhone and
iPad, and stays Google Play, exactly as before, on every Android phone and tablet.
Preview frontend with /api routed to tests/analysis_bridge196.py (a signed-in student with one result, in a disposable test DB).
The browser Rapid Fire and Google Play are stand-in pages: nothing reaches the app's live server or the Play Store.
Run via tests/runners/rapid_web_ui.sh
"""
import asyncio
import json
import os

from playwright.async_api import async_playwright

B = json.load(open(os.environ.get('BRIDGE_OUT', '/tmp/uibridge_rf') + '/bridge.json'))
BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
API = 'http://127.0.0.1:' + os.environ.get('BRIDGE_PORT', '8786')
SS = '/app/.screenshots/rapid_web'; os.makedirs(SS, exist_ok=True)
ARENA = 'https://jeelive-mobile.emergent.host/api/arena'
PLAY = 'https://play.google.com/store/apps/details?id=com.emergent.jeelivemobile.kt2g15'
UA = {'desk': None, 'laptop': None,
      'iphone': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1',
      'ipad': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15',
      'android': 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36',
      'tablet': 'Mozilla/5.0 (Linux; Android 13; SM-X710) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'}
SIZE = {'desk': (1920, 800), 'laptop': (1366, 768), 'iphone': (390, 844), 'ipad': (820, 1180), 'android': (390, 844), 'tablet': (800, 1280)}
DROID = ('android', 'tablet')
PHONES = ('iphone', 'android')
MARKS = ('header-rapid-fire', 'bottom-tab-rapid-fire', 'home-for-you-rapid-fire')
NOISE = ('/dream', '/mission/me', '/collect/', '/question-tags/')
RESULT = []


def say(name, ok, detail=''):
    RESULT.append((name, bool(ok))); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:500]), flush=True)


async def open_dev(pw, dev, signed):
    br = await pw.chromium.launch()
    w, h = SIZE[dev]
    ctx = await br.new_context(viewport={'width': w, 'height': h}, has_touch=dev not in ('desk', 'laptop'), **({'user_agent': UA[dev]} if UA[dev] else {}))
    if dev == 'ipad':  # iPadOS Safari calls itself a Mac; its five touch points give it away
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
    page.on('response', lambda r: bad.append((r.status, r.url.split('/api')[-1][:90])) if r.url.startswith(BASE + '/api/') and r.status >= 400 else None)
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    return br, ctx, page, bad, errs


async def attrs(loc):
    return {k: await loc.get_attribute(k) for k in ('href', 'target', 'rel', 'aria-label', 'title')}


def right_link(dev, a, tid):
    if dev in DROID:  # Android: every attribute exactly as before 5 Dec
        title = None if tid == 'home-for-you-rapid-fire' else 'Rapid Fire · app on Google Play'
        return a == {'href': PLAY, 'target': '_blank', 'rel': 'noopener noreferrer', 'aria-label': 'Rapid Fire: JEELIVE.AI app on Google Play', 'title': title}
    title = None if tid == 'home-for-you-rapid-fire' else 'Rapid Fire · play in your browser'
    return a == {'href': ARENA, 'target': None, 'rel': None, 'aria-label': 'Rapid Fire: play in your browser', 'title': title}


async def no_overflow(page, tag):
    vw = await page.evaluate('document.documentElement.clientWidth'); sw = await page.evaluate('document.documentElement.scrollWidth')
    say(f'{tag}: no sideways scroll', sw <= vw + 1, (vw, sw))


async def opens_arena(ctx, page, loc, tag):
    await loc.click(); await page.wait_for_url(ARENA + '**', timeout=10000)
    say(f'{tag} opens the browser Rapid Fire in the same tab', page.url.startswith(ARENA) and len(ctx.pages) == 1, page.url)


async def signed_out(pw, dev):
    br, ctx, page, bad, errs = await open_dev(pw, dev, False)
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/'); await page.wait_for_timeout(3500)
        card = T('landing-rapid-fire-card')
        if dev in DROID:
            say(f'{dev} signed out: no Rapid Fire card anywhere (as before)', await card.count() == 0 and await T('home-rapid-fire-card').count() == 0)
        else:
            await T('landing-play').wait_for(timeout=30000)
            say(f'{dev} signed out: the header is as before (no Rapid Fire mark)', await T('header-rapid-fire').count() == 0)
            await card.scroll_into_view_if_needed()
            a = await card.get_attribute('href'), await card.get_attribute('target')
            say(f'{dev} signed out: landing Rapid Fire card, open without signing in', await card.is_visible() and a == (ARENA, None)
                and (await T('landing-rapid-fire-card-play').inner_text()).strip() == 'Play now', a)
            await card.screenshot(path=f'{SS}/{dev}_landing_card.png')
            if dev in PHONES:
                await no_overflow(page, f'{dev} landing')
            await opens_arena(ctx, page, card, f'{dev} landing card')
        say(f'{dev} signed out: no page errors', not errs, errs)
    finally:
        await br.close()


async def signed_in(pw, dev):
    br, ctx, page, bad, errs = await open_dev(pw, dev, True)
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/home'); await T('home-greeting').wait_for(timeout=45000); await page.wait_for_timeout(1200)
        seen = []
        for tid in MARKS:
            if await T(tid).count():
                a = await attrs(T(tid).first); seen.append(tid)
                say(f'{dev}: {tid} {"Google Play as before" if dev in DROID else "-> browser Rapid Fire"}', right_link(dev, a, tid), a)
        say(f'{dev}: the For you item and a header or bottom mark are on Home', 'home-for-you-rapid-fire' in seen and len(seen) >= 2, seen)
        card = T('home-rapid-fire-card')
        if dev in DROID:
            say(f'{dev}: no Rapid Fire card on Home (as before)', await card.count() == 0)
            vis = [t for t in MARKS if await T(t).count() and await T(t).first.is_visible()]  # 800 px tablet: only For you (layout as before)
            before = page.url
            async with ctx.expect_page(timeout=8000) as p:
                await T(vis[0]).first.click()
            tab = await p.value; await tab.wait_for_load_state()
            say(f'{dev}: tapping {vis[0]} opens Google Play in a new tab, the page stays', tab.url.startswith(PLAY) and page.url == before, (tab.url, page.url))
            await tab.close()
        else:
            await card.scroll_into_view_if_needed()
            a = await card.get_attribute('href'), await card.get_attribute('target')
            say(f'{dev}: Home Rapid Fire card -> browser Rapid Fire', await card.is_visible() and a == (ARENA, None)
                and (await T('home-rapid-fire-card-sub').inner_text()).strip() == 'Rapid Fire khelo — apne JEELIVE.AI mobile number aur PIN se sign in karo.', a)
            await card.screenshot(path=f'{SS}/{dev}_home_card.png')
            await opens_arena(ctx, page, card, f'{dev} Home card')
            await page.goto(BASE + '/home'); await T('home-greeting').wait_for(timeout=45000)
            vis = [t for t in MARKS if await T(t).count() and await T(t).first.is_visible()]  # iPad portrait: only For you (layout as before)
            await opens_arena(ctx, page, T(vis[0]).first, f'{dev} {vis[0]}')
            await page.goto(BASE + '/home'); await T('home-greeting').wait_for(timeout=45000)
        if dev in PHONES:
            await no_overflow(page, f'{dev} Home')
        await page.goto(f"{BASE}/results/{B['hero_attempt']}"); await T('results-review-shortcuts').wait_for(timeout=45000); await page.wait_for_timeout(800)
        link = T('results-rapid-fire')
        if dev in DROID:
            say(f'{dev}: no Rapid Fire link on the result (as before)', await link.count() == 0)
        else:
            a = await link.get_attribute('href'), await link.get_attribute('target')
            say(f'{dev}: result "Revise in Rapid Fire" -> browser Rapid Fire', await link.is_visible() and a == (ARENA, None)
                and (await link.inner_text()).strip() == 'Revise in Rapid Fire', a)
            await T('results-review-shortcuts').screenshot(path=f'{SS}/{dev}_result_link.png')
        if dev in PHONES:
            await no_overflow(page, f'{dev} result')
        if dev not in DROID:
            await opens_arena(ctx, page, link, f'{dev} result link')
        real = [b for b in bad if not any(n in b[1] for n in NOISE)]
        say(f'{dev}: no page errors, no failing website calls', not errs and not real, (errs, real))
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for dev in SIZE:
            await signed_out(pw, dev)
            await signed_in(pw, dev)
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')


asyncio.run(main())
