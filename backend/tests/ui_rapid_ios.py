"""TEST-ONLY Safari-engine walk (6 Dec 2026): the website's Rapid Fire on iPhone, iPad and Mac Safari, in Playwright's WebKit.
WebKit is the closest thing to a real iPhone here, not the same: no notch, real keyboard, iOS fonts or Safari's moving toolbar.
Preview frontend with /api routed to tests/analysis_bridge196.py (a signed-in student with one result, in a disposable test DB).
The browser Rapid Fire and Google Play are stand-in pages: nothing reaches the app's live server or the Play Store.
Run via tests/runners/rapid_ios_ui.sh
"""
import asyncio
import json
import os

from playwright.async_api import async_playwright

B = json.load(open(os.environ.get('BRIDGE_OUT', '/tmp/uibridge_rf_ios') + '/bridge.json'))
BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
API = 'http://127.0.0.1:' + os.environ.get('BRIDGE_PORT', '8788')
SS = '/app/.screenshots/rapid_ios'; os.makedirs(SS, exist_ok=True)
ARENA = 'https://jeelive-mobile.emergent.host/api/arena'
PLAY = 'https://play.google.com/store/apps/details?id=com.emergent.jeelivemobile.kt2g15'
IOS17 = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'
MAC = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15'
APPLE_TITLE = 'JEELIVE.AI app abhi sirf Android par hai.'
MARKS = ('header-rapid-fire', 'bottom-tab-rapid-fire', 'home-for-you-rapid-fire')
NOISE = ('/dream', '/mission/me', '/collect/', '/question-tags/')
TOUCH = ('iphone15', 'iphone_se', 'ipad_old', 'ipad_new')
PHONES = ('iphone15', 'iphone_se')
IOS = TOUCH  # the devices the website treats as Apple (Mac Safari is a laptop)
RESULT = []


def devices(pw):
    d = {k: {x: y for x, y in v.items() if x != 'default_browser_type'} for k, v in pw.devices.items()}
    return {'iphone15': d['iPhone 15'],
            'iphone_se': {**d['iPhone SE'], 'user_agent': IOS17},  # 320 px with today's Safari
            'ipad_old': d['iPad (gen 7)'],  # an iPad that still says "iPad"
            'ipad_new': {'viewport': {'width': 834, 'height': 1194}, 'device_scale_factor': 2, 'has_touch': True, 'user_agent': MAC},
            'mac_safari': {'viewport': {'width': 1440, 'height': 900}, 'user_agent': MAC}}


def say(name, ok, detail=''):
    RESULT.append((name, bool(ok))); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:500]), flush=True)


async def open_dev(pw, br, dev, signed, app_first=None):
    ctx = await br.new_context(**DEV[dev])
    if dev == 'ipad_new':  # iPadOS Safari calls itself a Mac; its five touch points give it away (this engine reports 0)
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
    if app_first is not None:  # the owner's App-first switch, answered here instead of the bridge
        await page.route(BASE + '/api/app-first**', lambda r: r.fulfill(status=200, body=json.dumps({'on': app_first}), content_type='application/json'))
    await page.route(ARENA + '**', lambda r: r.fulfill(status=200, body='<html><body>ARENA</body></html>', content_type='text/html'))
    await ctx.route('https://play.google.com/**', lambda r: r.fulfill(status=200, body='<html><body>PLAY</body></html>', content_type='text/html'))
    page.on('response', lambda r: bad.append((r.status, r.url.split('/api')[-1][:90])) if r.url.startswith(BASE + '/api/') and r.status >= 400 else None)
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    return ctx, page, bad, errs


# This CPU-only Safari engine paints the result page at ~1-10 frames/s (CSS blurs; Chromium: 61), so Playwright's "stable" wait can
# run out: scroll in the page itself, picture the element's area, and give taps more time (probes: /root/p2/probe_ipad_result*.py).
async def into_view(page, loc):
    await loc.evaluate("e => e.scrollIntoView({block: 'center'})"); await page.wait_for_timeout(400)


async def shot(page, loc, path):
    await into_view(page, loc)
    await page.screenshot(path=path, clip=await loc.bounding_box(), timeout=60000)


async def press(dev, loc):
    await into_view(loc.page, loc)
    await (loc.tap(timeout=60000) if dev in TOUCH else loc.click(timeout=60000))


async def calm_pop(page):
    """The homepage sign-in pop-up (6 Dec) comes 5 s after a signed-out homepage opens; a student closes it, then goes on as before."""
    pop = page.get_by_test_id('signin-pop')
    await pop.wait_for(timeout=15000)
    await pop.get_by_test_id('signin-pop-close').click(timeout=10000)
    await page.wait_for_timeout(300)


async def opens_arena(ctx, page, dev, loc, tag):
    await press(dev, loc); await page.wait_for_url(ARENA + '**', timeout=10000)
    say(f'{tag} opens the browser Rapid Fire in the same tab', page.url.startswith(ARENA) and len(ctx.pages) == 1, page.url)


async def no_overflow(page, tag):
    vw = await page.evaluate('document.documentElement.clientWidth'); sw = await page.evaluate('document.documentElement.scrollWidth')
    say(f'{tag}: no sideways scroll', sw <= vw + 1, (vw, sw))


async def card_ok(page, dev, card, tid, name):
    await into_view(page, card)
    a = await card.get_attribute('href'), await card.get_attribute('target')
    sub = (await page.get_by_test_id(tid + '-sub').inner_text()).strip(); play = (await page.get_by_test_id(tid + '-play').inner_text()).strip()
    say(f'{dev}: {tid} -> browser Rapid Fire, book 5.3 text', await card.is_visible() and a == (ARENA, None)
        and sub == 'Rapid Fire khelo — apne JEELIVE.AI mobile number aur PIN se sign in karo.' and play == 'Play now', (a, sub, play))
    spin = await card.locator('.rf-gem img').evaluate('e => getComputedStyle(e).animationName')
    say(f'{dev}: {tid} diamond spins in Safari', spin == 'quiz-spin', spin)
    await shot(page, card, f'{SS}/{dev}_{name}.png')


async def signed_out(pw, br, dev):
    ctx, page, bad, errs = await open_dev(pw, br, dev, False)
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/'); await T('landing-play').wait_for(timeout=30000); await calm_pop(page)
        say(f'{dev} signed out: the header is as before (no Rapid Fire mark)', await T('header-rapid-fire').count() == 0)
        await card_ok(page, dev, T('landing-rapid-fire-card'), 'landing-rapid-fire-card', 'landing_card')
        if dev in PHONES:
            await no_overflow(page, f'{dev} landing')
        await opens_arena(ctx, page, dev, T('landing-rapid-fire-card'), f'{dev} landing card')
        say(f'{dev} signed out: no page errors', not errs, errs)
    finally:
        await ctx.close()


async def switch_on(pw, br, dev):
    """Owner's App-first switch On: an iPhone / iPad tapping a Google Play badge gets the new card; Mac Safari opens Google Play."""
    ctx, page, bad, errs = await open_dev(pw, br, dev, False, app_first=True)
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/'); await T('landing-play').wait_for(timeout=30000); await calm_pop(page)
        badge = T('landing-play-badge')
        if dev in IOS:
            await press(dev, badge); await T('apple-rapid-card').wait_for(timeout=8000)
            say(f'{dev} switch On: Google Play badge -> "{APPLE_TITLE}"', (await T('apple-rapid-title').inner_text()).strip() == APPLE_TITLE and len(ctx.pages) == 1)
            await shot(page, T('apple-rapid-card'), f'{SS}/{dev}_apple_card.png')
            await press(dev, T('apple-rapid-close')); await page.wait_for_timeout(500)
            say(f'{dev} switch On: the card closes, page as it was', await T('apple-rapid-card').count() == 0 and page.url.rstrip('/') == BASE)
            await opens_arena(ctx, page, dev, T('landing-rapid-fire-card'), f'{dev} switch On: landing card (no Apple card)')
        else:
            async with ctx.expect_page(timeout=8000) as p:
                await press(dev, badge)
            tab = await p.value; await tab.wait_for_load_state()
            say(f'{dev} switch On: Google Play badge opens Google Play in a new tab (a laptop never asks the switch)', tab.url.startswith(PLAY), tab.url)
        say(f'{dev} switch On: no page errors', not errs, errs)
    finally:
        await ctx.close()


async def signed_in(pw, br, dev):
    ctx, page, bad, errs = await open_dev(pw, br, dev, True)
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/home'); await T('home-greeting').wait_for(timeout=45000); await page.wait_for_timeout(1200)
        for tid in MARKS:
            if await T(tid).count():
                a = {k: await T(tid).first.get_attribute(k) for k in ('href', 'target', 'rel', 'aria-label', 'title')}
                title = None if tid == 'home-for-you-rapid-fire' else 'Rapid Fire · play in your browser'
                say(f'{dev}: {tid} -> browser Rapid Fire', a == {'href': ARENA, 'target': None, 'rel': None, 'aria-label': 'Rapid Fire: play in your browser', 'title': title}, a)
        vis = [t for t in MARKS if await T(t).count() and await T(t).first.is_visible()]
        say(f'{dev}: Rapid Fire marks on screen: {", ".join(vis)}', 'home-for-you-rapid-fire' in vis, vis)
        if dev in PHONES:
            box = await T('bottom-tabs').bounding_box(); vh = DEV[dev]['viewport']['height']
            orb = (await T('bottom-tab-rapid-fire').inner_text()).strip().upper()
            say(f'{dev}: bottom bar sits on the bottom edge, middle orb says QUIZ', box and abs(box['y'] + box['height'] - vh) <= 1 and orb == 'QUIZ', (box, vh, orb))
            await page.screenshot(path=f'{SS}/{dev}_home_bottom.png')
            await no_overflow(page, f'{dev} Home')
        await card_ok(page, dev, T('home-rapid-fire-card'), 'home-rapid-fire-card', 'home_card')
        await opens_arena(ctx, page, dev, T('home-rapid-fire-card'), f'{dev} Home card')
        for tid in vis:
            await page.goto(BASE + '/home'); await T('home-greeting').wait_for(timeout=45000); await page.wait_for_timeout(600)
            await opens_arena(ctx, page, dev, T(tid).first, f'{dev} {tid}')
        await page.goto(f"{BASE}/results/{B['hero_attempt']}"); await T('results-review-shortcuts').wait_for(timeout=45000); await page.wait_for_timeout(800)
        link = T('results-rapid-fire'); await into_view(page, link)
        a = await link.get_attribute('href'), await link.get_attribute('target')
        say(f'{dev}: result "Revise in Rapid Fire" -> browser Rapid Fire', await link.is_visible() and a == (ARENA, None)
            and (await link.inner_text()).strip() == 'Revise in Rapid Fire', a)
        await shot(page, T('results-review-shortcuts'), f'{SS}/{dev}_result_link.png')
        if dev in PHONES:
            await no_overflow(page, f'{dev} result')
        await opens_arena(ctx, page, dev, link, f'{dev} result link')
        real = [b for b in bad if not any(n in b[1] for n in NOISE)]
        say(f'{dev}: no page errors, no failing website calls', not errs and not real, (errs, real))
    finally:
        await ctx.close()


async def main():
    global DEV
    async with async_playwright() as pw:
        DEV = devices(pw)
        br = await pw.webkit.launch()
        print('engine: WebKit', br.version, flush=True)
        try:
            for dev in DEV:
                for step in (signed_out, switch_on, signed_in):
                    try:
                        await step(pw, br, dev)
                    except Exception as e:  # noqa: BLE001  one broken step is a FAIL, the walk goes on
                        say(f'{dev} {step.__name__} ran to the end', False, e)
        finally:
            await br.close()
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')


DEV = {}
asyncio.run(main())
