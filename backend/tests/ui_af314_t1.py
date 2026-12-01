"""TEST-ONLY T1 probe for iteration 315 App-first glimpse (owner correction: second pages -> any tap straight to Play Store,
direct links straight to Play Store with no card). Runs against tests/af_bridge314.py (isolated DB).
Use: tests/runners/af_ui_t1.sh -> /root/p2/ui314_t1.log
"""
import asyncio
import json
import os
import re

from playwright.async_api import async_playwright

B = json.load(open('/tmp/uibridge314/bridge.json'))
BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
API = 'http://127.0.0.1:8814'
SS = '/app/.screenshots/ui314_t1'
UA = 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36'
PLAY = 'play.google.com/store/apps/details'
PAGES = re.compile(r'^/(home|rank|series/all-india-jee|exams/jee-main/pyq|exams/jee-main/jan-2027|score-200|choice|exams/[a-z0-9-]+)/?$')
RES = []


def say(n, ok, d=''):
    RES.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else ' :: ' + str(d)[:400]), flush=True)


async def open_android(pw, role=None):
    os.makedirs(SS, exist_ok=True)
    br = await pw.chromium.launch()
    ctx = await br.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, user_agent=UA)
    if role:
        await ctx.add_cookies([{'name': k, 'value': v, 'url': BASE} for k, v in B[role].items()])
    page = await ctx.new_page(); calls = []

    async def handler(route):
        req = route.request
        hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer')}
        hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
        calls.append((req.method, req.url.split('/api')[-1][:90]))
        try:
            r = await route.fetch(url=req.url.replace(BASE, API), headers=hd); await route.fulfill(response=r)
        except Exception:  # noqa: BLE001
            await route.abort()
    await page.route('**/api/**', handler)
    await ctx.route(re.compile(r'https://play\.google\.com/.*'), lambda r: r.fulfill(status=200, body='PLAY', content_type='text/html'))
    return br, ctx, page, calls


async def tap_play(ctx, page, loc, tag, how='tap'):
    """tap/click opens Play in a new tab, page URL unchanged."""
    before = page.url
    try:
        async with ctx.expect_page(timeout=6000) as pp:
            await (loc.tap() if how == 'tap' else loc.click())
        t = await pp.value; ok = PLAY in t.url; await t.close()
    except Exception as e:  # noqa: BLE001
        ok = False; before = before + ' ERR ' + repr(e)[:120]
    await page.wait_for_timeout(400)
    say(tag, ok and page.url == before, (page.url, before))


async def glimpse(pw):
    br, ctx, page, calls = await open_android(pw)
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/home'); await T('exam-home-exam-card-grid').wait_for(timeout=30000); await page.wait_for_timeout(1500)
        say('P: glimpse Home made no /high-chance/bank call', not [c for c in calls if 'high-chance/bank' in c[1]], [c for c in calls if 'high-chance' in c[1]])
        hrefs = await page.evaluate("()=>Array.from(document.querySelectorAll('[data-testid=exam-home-exam-card-grid] a[href]')).map(a=>a.getAttribute('href'))")
        print('grid hrefs:', hrefs)
        bad = [h for h in hrefs if not PAGES.match(h.split('?')[0])]
        say('P: every Home grid card points at a glimpse page (else it silently bounces Home)', not bad, bad)
        # each grid card opens its page (not Play) by tap
        for h in hrefs[:8]:
            await page.goto(BASE + '/home'); await T('exam-home-exam-card-grid').wait_for(timeout=15000); await page.wait_for_timeout(600)
            n0 = len(ctx.pages)
            await page.locator(f'[data-testid=exam-home-exam-card-grid] a[href="{h}"]').first.tap(); await page.wait_for_timeout(1500)
            say(f'P: Home grid tap {h} opens its page, no Play', len(ctx.pages) == n0 and page.url.split('?')[0].endswith(h.split('?')[0]), page.url)
            for p in ctx.pages[n0:]:
                await p.close()
        # Home: blank area in main does nothing
        await page.goto(BASE + '/home'); await T('home-greeting').wait_for(timeout=15000); await page.wait_for_timeout(800)
        n0 = len(ctx.pages)
        await T('home-greeting').tap(); await page.wait_for_timeout(800)
        say('P: greeting tap does nothing', len(ctx.pages) == n0 and page.url.endswith('/home'))
        # Home: AITS series card body tap -> series page
        if await T('series-feature-card').count():
            await T('series-feature-card').scroll_into_view_if_needed()
            await T('series-feature-card').tap(position={'x': 12, 'y': 12}); await page.wait_for_timeout(1500)
            say('P: AITS card corner tap -> series page (no Play)', page.url.endswith('/series/all-india-jee') and len(ctx.pages) == n0, page.url)
            await page.go_back(); await page.wait_for_timeout(1200)
            if await T('home-series-view-all').count():
                await T('home-series-view-all').tap(); await page.wait_for_timeout(1500)
                say('P: AITS view all -> series page', page.url.endswith('/series/all-india-jee') and len(ctx.pages) == n0, page.url)
        # Home trailing-slash edge
        await page.goto(BASE + '/home/'); await T('exam-home-exam-card-grid').wait_for(timeout=15000); await page.wait_for_timeout(800)
        n0 = len(ctx.pages)
        await page.locator('[data-testid=exam-home-exam-card-grid] a').first.tap(); await page.wait_for_timeout(1500)
        opened = len(ctx.pages) > n0
        for p in ctx.pages[n0:]:
            await p.close()
        say('P(edge): /home/ (trailing slash) grid card still opens its page', not opened and '/home' not in page.url, (opened, page.url))
        # Second pages: heading/body tap -> Play; back link free; no element-focus switch
        for p in ('/rank', '/score-200', '/choice', '/exams/jee-main/jan-2027', '/exams/jee-main/pyq', '/series/all-india-jee', '/exams/jee-main'):
            await page.goto(BASE + p); await page.wait_for_timeout(2800)
            body = page.locator('main h1, main h2, main h3, main p').first
            if await body.count():
                await tap_play(ctx, page, body, f'P: {p}: tap plain heading/text -> Play Store, page stays')
            card = page.locator('main [class*="card"]').first
            if await card.count():
                await tap_play(ctx, page, card, f'P: {p}: tap a card body -> Play Store, page stays')
            btn = page.locator('main button:visible, main a:visible').filter(has_not=page.locator('[data-testid*="back"]'))
            btn = page.locator('main button:visible, main a[href]:visible')
            hrefs2 = await page.evaluate("()=>Array.from(document.querySelectorAll('main a[href],main button')).filter(e=>e.offsetParent).map(e=>(e.dataset.testid||'')+'>'+(e.getAttribute('href')||'btn')).slice(0,14)")
            print(p, 'actionables:', hrefs2)
            backs = page.locator('main [data-testid*="back"]:visible, main a[href="/home"]:visible, main a[href="/"]:visible')
            if await backs.count():
                n0 = len(ctx.pages)
                await backs.first.tap(); await page.wait_for_timeout(1500)
                say(f'P: {p}: back/home link stays free (goes Home, no Play)', len(ctx.pages) == n0 and page.url.endswith('/home'), page.url)
                for x in ctx.pages[n0:]:
                    await x.close()
            else:
                say(f'P: {p}: has a visible back/home link in main', False, hrefs2)
        # Rank tabs (if any)
        await page.goto(BASE + '/rank'); await page.wait_for_timeout(2500)
        rt = page.locator('main [role="tab"]')
        if await rt.count() > 1:
            sel = [await rt.nth(i).get_attribute('aria-selected') for i in range(await rt.count())]
            await tap_play(ctx, page, rt.nth(1) if sel[1] != 'true' else rt.nth(0), 'P: Rank tab tap -> Play Store')
            say('P: Rank tab did not switch', [await rt.nth(i).get_attribute('aria-selected') for i in range(await rt.count())] == sel)
        # Series tabs: focus does not move to the tab on click
        await page.goto(BASE + '/series/all-india-jee?tab=archive'); await page.wait_for_timeout(2500)
        tabs = page.locator('[role="tab"]')
        if await tabs.count() > 2:
            sel = [await tabs.nth(i).get_attribute('aria-selected') for i in range(await tabs.count())]
            await tap_play(ctx, page, tabs.nth(2), 'P: series tab mouse click -> Play', how='click')
            foc = await page.evaluate("()=>document.activeElement&&document.activeElement.getAttribute('role')")
            say('P: series tab click did not focus/switch the tab', foc != 'tab' and [await tabs.nth(i).get_attribute('aria-selected') for i in range(await tabs.count())] == sel and 'tab=archive' in page.url, (foc, page.url))
            await tap_play(ctx, page, tabs.nth(3), 'P: series tab touch tap -> Play')
            say('P: series tab tap did not switch', [await tabs.nth(i).get_attribute('aria-selected') for i in range(await tabs.count())] == sel and 'tab=archive' in page.url, page.url)
            await tabs.nth(sel.index('true')).focus()
            for k in ('ArrowRight', 'ArrowLeft', 'End', 'Home'):
                await page.keyboard.press(k); await page.wait_for_timeout(250)
            say('P: series tabs arrows/Home/End do not switch', [await tabs.nth(i).get_attribute('aria-selected') for i in range(await tabs.count())] == sel and 'tab=archive' in page.url, page.url)
            n0 = len(ctx.pages)
            await page.keyboard.press(' '); await page.wait_for_timeout(1200)
            op = [x.url for x in ctx.pages[n0:]]
            for x in ctx.pages[n0:]:
                await x.close()
            say('P: Space on a series tab -> Play Store', any(PLAY in u for u in op), op)
        # In-visit SPA navigation to a non-glimpse page bounces Home (not Play)
        await page.goto(BASE + '/home'); await T('home-greeting').wait_for(timeout=15000)
        await page.evaluate("()=>{history.pushState({},'','/profile');dispatchEvent(new PopStateEvent('popstate'));}"); await page.wait_for_timeout(1500)
        say('P: in-visit route to /profile -> Home (not Play)', page.url.endswith('/home') and 'play.google' not in page.url, page.url)
        # Direct links: straight to Play, no card, no text
        for p in ('/sets/x', '/results/x', '/profile', '/mission', '/attempts/x', '/exams', '/exams/jee-main/mocks', '/score-200/bloodline',
                  '/series/all-india-jee/analysis', '/choice/x', '/series/other'):
            seen = []
            h = lambda fr: seen.append(fr.url) if fr == page.main_frame else None  # noqa: E731
            page.on('framenavigated', h)
            await page.goto(BASE + p)
            try:
                await page.wait_for_url(re.compile(r'play\.google\.com'), timeout=15000); ok = True
            except Exception:  # noqa: BLE001
                ok = False
            page.remove_listener('framenavigated', h)
            say(f'P: direct {p} -> straight to Play Store', ok and PLAY in page.url, (page.url, seen))
        # history: Back from Play should not return to the bounced link (replace)
        await page.goto(BASE + '/home'); await T('home-greeting').wait_for(timeout=15000)
        await page.goto(BASE + '/sets/x'); await page.wait_for_url(re.compile(r'play\.google\.com'), timeout=15000)
        await page.go_back(); await page.wait_for_timeout(2500)
        say('P: Back from Play Store returns to Home (not a loop to /sets/x)', page.url.endswith('/home'), page.url)
        w = [c for c in calls if c[0] not in ('GET', 'HEAD') and '/events' not in c[1]]
        say('P: glimpse made no write calls (besides telemetry)', not w, w[:5])
    finally:
        await br.close()


async def signed(pw):
    br, ctx, page, calls = await open_android(pw, 'student')
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/profile'); await T('app-header-profile-menu').wait_for(timeout=30000); await page.wait_for_timeout(1500)
        say('S: signed-in Android opens /profile directly', page.url.endswith('/profile'), page.url)
        n0 = len(ctx.pages)
        await T('app-header-profile-menu').click(); await T('logout').click()
        await T('glimpse-header-profile').wait_for(timeout=15000); await page.wait_for_timeout(2500)
        say('S: sign out from direct /profile -> glimpse Home, not Play Store', page.url.endswith('/home') and len(ctx.pages) == n0 and 'play.google' not in page.url, page.url)
        await page.screenshot(path=f'{SS}/signout_from_profile.png')
        # now signed out in the same visit: a later full load of /profile is a fresh visit -> Play
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for f in (glimpse, signed):
            try:
                await f(pw)
            except Exception as e:  # noqa: BLE001
                say(f'{f.__name__} crashed', False, repr(e))
    print(f'TOTAL {len(RES)} PASS {sum(RES)} FAIL {len(RES) - sum(RES)}')

asyncio.run(main())
