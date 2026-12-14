"""TEST-ONLY browser walk (6 Dec 2026): Rapid Fire warm-up. A signed-in student on a laptop, iPhone or iPad gets the connection to the
app's server opened ahead (two <link> tags: dns-prefetch + preconnect; no request, no data). Android and signed-out visitors get nothing;
signing out removes it; a hover / touch on a Rapid Fire link re-warms after 8 s without piling up tags.
Preview frontend with /api routed to tests/analysis_bridge196.py (a signed-in student, disposable test DB). The browser Rapid Fire is a
stand-in page. Run via tests/runners/rapid_warm_ui.sh
"""
import asyncio
import json
import os

from playwright.async_api import async_playwright

B = json.load(open(os.environ.get('BRIDGE_OUT', '/tmp/uibridge_rf_warm') + '/bridge.json'))
BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
API = 'http://127.0.0.1:' + os.environ.get('BRIDGE_PORT', '8789')
ORIGIN = 'https://jeelive-mobile.emergent.host'
ARENA = ORIGIN + '/api/arena'
MAC = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15'
IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'
TAB = 'Mozilla/5.0 (Linux; Android 13; SM-X710) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
PHONE = 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36'
# name: (engine, width, height, user agent, touch, warmed?, a Rapid Fire link on /home)
DEVICES = {
    'laptop': ('chromium', 1280, 800, None, False, True, 'header-rapid-fire'),
    'iphone': ('webkit', 390, 844, IPHONE, True, True, 'bottom-tab-rapid-fire'),
    'ipad_new': ('webkit', 834, 1194, MAC, True, True, 'header-rapid-fire'),
    'android_phone': ('chromium', 390, 844, PHONE, True, False, 'bottom-tab-rapid-fire'),
    'android_tab': ('chromium', 800, 1280, TAB, True, False, 'header-rapid-fire'),
}
WARM = """() => [...document.querySelectorAll('link[data-rapid-warm]')].map(l => [l.rel, l.href, !!l.__seen])"""
MARK = """() => document.querySelectorAll('link[data-rapid-warm]').forEach(l => { l.__seen = true; })"""
POKE = """(t) => document.querySelector('[data-testid=' + t + ']').dispatchEvent(new Event('touchstart', {bubbles: true}))"""
RESULT = []


def say(name, ok, detail=''):
    RESULT.append((name, bool(ok))); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:500]), flush=True)


async def open_dev(br, name, signed):
    _, w, h, ua, touch, _, _ = DEVICES[name]
    ctx = await br.new_context(viewport={'width': w, 'height': h}, has_touch=touch, **({'user_agent': ua} if ua else {}))
    if ua == MAC:  # iPadOS Safari calls itself a Mac; its five touch points give it away
        await ctx.add_init_script("Object.defineProperty(Navigator.prototype, 'maxTouchPoints', {get: () => 5})")
    if signed:
        await ctx.add_cookies([{'name': k, 'value': v, 'url': BASE} for k, v in B['hero'].items()])
    page = await ctx.new_page(); errs, app_reqs = [], []

    async def to_bridge(route):
        req = route.request
        if not req.url.startswith(BASE):
            return await route.abort()
        hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer')}
        hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
        try:
            await route.fulfill(response=await route.fetch(url=req.url.replace(BASE, API), headers=hd))
        except Exception as e:  # noqa: BLE001
            print('route err', req.url[-80:], e); await route.abort()
    await page.route('**/api/**', to_bridge)
    await ctx.route(ORIGIN + '/**', lambda r: r.fulfill(status=200, body='<html><body>ARENA</body></html>', content_type='text/html'))
    await ctx.route('https://play.google.com/**', lambda r: r.fulfill(status=200, body='<html><body>PLAY</body></html>', content_type='text/html'))
    await ctx.route('https://us.i.posthog.com/**', lambda r: r.fulfill(status=200, body='{}', content_type='application/json'))
    page.on('request', lambda r: app_reqs.append(r.url) if r.url.startswith(ORIGIN) else None)
    page.on('pageerror', lambda e: errs.append(str(e)[:200]))
    return ctx, page, errs, app_reqs


async def home(page, link):
    await page.goto(BASE + '/home', wait_until='domcontentloaded')
    await page.get_by_test_id('home-greeting').wait_for(timeout=45000)
    await page.get_by_test_id(link).wait_for(timeout=15000)
    await page.wait_for_timeout(3500)  # the warm-up waits 1.5 s after the page's load event


async def device(pw, name):
    eng, _, _, _, _, warmed, link = DEVICES[name]
    br = await getattr(pw, eng).launch()
    try:
        ctx, page, errs, reqs = await open_dev(br, name, True)
        await home(page, link)
        tags = await page.evaluate(WARM)
        if warmed:
            say(f'{name}: signed in, connection warmed after load (dns-prefetch + preconnect to the app server)',
                sorted(t[0] for t in tags) == ['dns-prefetch', 'preconnect'] and all(t[1].rstrip('/') == ORIGIN for t in tags), tags)
        else:
            say(f'{name}: Android, no warm-up at all', tags == [], tags)
        await page.evaluate(MARK); await page.wait_for_timeout(8600)
        if eng == 'chromium' and not DEVICES[name][4]:
            await page.get_by_test_id(link).hover()
        else:
            await page.evaluate(POKE, link)
        await page.wait_for_timeout(400); tags2 = await page.evaluate(WARM)
        if warmed:
            say(f'{name}: pointer / finger on Rapid Fire re-warms, fresh tags, no pile-up', len(tags2) == 2 and not any(t[2] for t in tags2), tags2)
            await page.evaluate(MARK)
            await page.evaluate(POKE, link); await page.wait_for_timeout(300)
            say(f'{name}: a second touch within 8 s changes nothing', all(t[2] for t in await page.evaluate(WARM)), await page.evaluate(WARM))
        else:
            say(f'{name}: Android, touching Rapid Fire adds nothing', tags2 == [], tags2)
        say(f'{name}: not one request reached the app server (connection only)', reqs == [], reqs[:4])
        say(f'{name}: no page errors', not errs, errs[:3])
        await ctx.close()
        if warmed:
            ctx, page, errs, reqs = await open_dev(br, name, False)
            await page.goto(BASE + '/', wait_until='domcontentloaded'); await page.wait_for_timeout(5000)
            touched = await page.evaluate("() => { const a = document.querySelector('a[data-testid=landing-rapid-fire-card][href^=\"https://jeelive-mobile\"]'); if (!a) return false; a.dispatchEvent(new Event('touchstart', {bubbles: true})); return true; }")
            await page.wait_for_timeout(300)
            say(f'{name}: signed out, the landing Rapid Fire card is there and was touched', touched)
            say(f'{name}: signed out, no warm-up (even touching the Rapid Fire card)', await page.evaluate(WARM) == [], await page.evaluate(WARM))
            say(f'{name}: signed out, not one request to the app server', reqs == [], reqs[:4])
            await ctx.close()
    finally:
        await br.close()


async def sign_out_check(pw):
    br = await pw.chromium.launch()
    try:
        ctx, page, errs, reqs = await open_dev(br, 'laptop', True)
        await home(page, 'header-rapid-fire')
        say('sign-out: warmed before signing out', len(await page.evaluate(WARM)) == 2, await page.evaluate(WARM))
        await page.evaluate('() => { window.__samePage = 1; }')
        await page.get_by_test_id('app-header-profile-menu').click()
        await page.get_by_test_id('logout').click()
        await page.wait_for_timeout(1500)
        if await page.get_by_test_id('signout-draft-discard-button').count():
            await page.get_by_test_id('signout-draft-discard-button').click(); await page.wait_for_timeout(1500)
        await page.get_by_test_id('public-header-login-link').wait_for(timeout=20000)
        say('sign-out: the warm-up tags are gone', await page.evaluate(WARM) == [], await page.evaluate(WARM))
        print('after sign-out the page is at', page.url.replace(BASE, ''))
        await page.get_by_test_id('public-header-logo').click()  # in-app move to the landing page: same page, same warm-up state
        play = page.locator('a[data-testid=landing-rapid-fire-card][href^="https://jeelive-mobile"]').first
        await play.wait_for(timeout=20000)
        say('sign-out: same page session kept (no reload) on the landing page', await page.evaluate('() => window.__samePage === 1'))
        await page.wait_for_timeout(8600)
        await play.hover(); await page.wait_for_timeout(400)
        say('sign-out: hovering the landing Rapid Fire card afterwards warms nothing', await page.evaluate(WARM) == [], await page.evaluate(WARM))
        say('sign-out: not one request to the app server', reqs == [], reqs[:4])
        say('sign-out: no page errors', not errs, errs[:3])
        await ctx.close()
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for name in DEVICES:
            try:
                await device(pw, name)
            except Exception as e:  # noqa: BLE001
                say(f'{name}: walk crashed', False, repr(e))
        try:
            await sign_out_check(pw)  # last: it ends the test student's session
        except Exception as e:  # noqa: BLE001
            say('sign-out: walk crashed', False, repr(e))
    f = [n for n, ok in RESULT if not ok]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')


asyncio.run(main())
