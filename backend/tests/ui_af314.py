"""TEST-ONLY iteration 314 browser walk: App-first on Android (owner's plan, 2 Dec), preview frontend with /api routed to tests/af_bridge314.py.
A  signed-out Android phone, switch On: / opens Home's glimpse (no name), only a profile icon up top, bottom bar with Play Store for My Tests /
   Mission; the four practice cards and the series card open their pages; every click inside them goes to Google Play; any other page shows
   "Yeh JEELIVE app mein khulta hai"; Privacy / Delete account / login / signup work.
T  Android tablet: the header's My Tests goes to Play Store.  S  signed-in Android: the full website; sign out brings the glimpse back.
I  iPhone / iPad: website as today; Rapid Fire opens the browser Rapid Fire in the same tab (5 Dec), a Google Play badge says
   "JEELIVE.AI app abhi sirf Android par hai."  D  laptop: unchanged.
O  owner's switch in Super Admin turns it Off: Android and iPhone are as before at once.
Run via tests/runners/af_ui.sh
"""
import asyncio
import json
import os
import re
import sys

import httpx
from playwright.async_api import async_playwright

B = json.load(open('/tmp/uibridge314/bridge.json'))
BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
API = 'http://127.0.0.1:8814'
SS = '/app/.screenshots/ui314'; os.makedirs(SS, exist_ok=True)
UA = {'android': 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36',
      'tablet': 'Mozilla/5.0 (Linux; Android 13; SM-X710) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
      'iphone': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1',
      'ipad': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15',
      'desk': None}
SIZE = {'android': (390, 844), 'tablet': (800, 1280), 'iphone': (390, 844), 'ipad': (820, 1180), 'desk': (1920, 800)}
PLAY = 'play.google.com/store/apps/details'
ARENA = 'https://jeelive-mobile.emergent.host/api/arena'
APPLE_TITLE = 'JEELIVE.AI app abhi sirf Android par hai.'
RESULT = []
NOISE = ('/collect/v1/batch', '/master/exams', '/dream')


def say(name, ok, detail=''):
    RESULT.append((name, bool(ok))); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:500]), flush=True)


async def open_dev(pw, dev, role=None):
    br = await pw.chromium.launch()
    w, h = SIZE[dev]
    ctx = await br.new_context(viewport={'width': w, 'height': h}, has_touch=dev != 'desk', **({'user_agent': UA[dev]} if UA[dev] else {}))
    if dev == 'ipad':  # iPadOS Safari calls itself a Mac; what gives it away is its five touch points
        await ctx.add_init_script("Object.defineProperty(Navigator.prototype, 'maxTouchPoints', {get: () => 5})")
    if role:
        await ctx.add_cookies([{'name': k, 'value': v, 'url': BASE} for k, v in B[role].items()])
    page = await ctx.new_page(); bad, logs, calls = [], [], []

    async def handler(route):
        req = route.request
        hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer')}
        hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
        calls.append(req.url.split('/api')[-1][:90])
        try:
            r = await route.fetch(url=req.url.replace(BASE, API), headers=hd)
            await route.fulfill(response=r)
        except Exception as e:  # noqa: BLE001
            print('route err', req.url[-80:], e); await route.abort()
    await page.route('**/api/**', handler)
    await ctx.route(re.compile(r'https://play\.google\.com/.*'), lambda r: r.fulfill(status=200, body='<html><body>PLAY</body></html>', content_type='text/html'))
    page.on('response', lambda r: bad.append((r.status, r.url.split('/api')[-1][:90])) if '/api/' in r.url and r.status >= 400 else None)
    page.on('pageerror', lambda e: logs.append('PAGEERROR ' + str(e)[:300]))
    return br, ctx, page, bad, logs, calls


def real(bad):
    return [b for b in bad if not any(n in b[1] for n in NOISE)]


async def to_play(ctx, page, locator, tag):
    """Clicking `locator` opens Google Play in a new tab and leaves this page where it was."""
    before = page.url
    try:
        async with ctx.expect_page(timeout=6000) as p:
            await locator.click()
        tab = await p.value
        await tab.wait_for_load_state()
        ok = PLAY in tab.url and page.url == before
        await tab.close()
        say(tag, ok, (tab.url, page.url, before))
    except Exception as e:  # noqa: BLE001
        say(tag, False, (repr(e)[:200], page.url))


async def owner_switch(on):
    c = httpx.AsyncClient(base_url=API, headers={'Origin': BASE, 'cookie': '; '.join(f'{k}={v}' for k, v in B['owner'].items())})
    r = await c.put('/api/admin/app-first', json={'on': on}); await c.aclose()
    return r.status_code


async def android(pw):
    br, ctx, page, bad, logs, calls = await open_dev(pw, 'android')
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/')
        await T('home-greeting').wait_for(timeout=30000)
        g = (await T('home-greeting').inner_text()).strip()
        say('A: / opens Home\'s glimpse, greeting without any name', page.url.endswith('/home') and re.fullmatch(r'good [a-z]+\.', g), (page.url, g))
        say('A: only a profile icon up top (no Log in / Start free / 100% free)', await T('glimpse-header-profile').is_visible()
            and await T('public-header-login-link').count() == 0 and await T('public-header-start-free-button').count() == 0
            and await T('header-free-label').count() == 0 and await T('glimpse-header-profile').get_attribute('href') == '/login')
        hrefs = {k: await T('bottom-tab-' + k).get_attribute('href') for k in ('home', 'rank', 'rapid-fire', 'my-tests', 'mission')}
        say('A: bottom bar: Home, Rank inside; QUIZ, My Tests, Mission to Play Store', hrefs['home'] == '/home' and hrefs['rank'] == '/rank'
            and all(PLAY in (hrefs[k] or '') for k in ('rapid-fire', 'my-tests', 'mission')), hrefs)
        await T('exam-home-exam-card-grid').wait_for(timeout=15000)
        await page.wait_for_timeout(1200)
        await page.screenshot(path=f'{SS}/android_home.png')
        txt = await page.locator('main').inner_text()
        say('A: Home shows no personal count or score words', not re.search(r'\d+\s*(attempted|done|correct|score)', txt, re.I), txt[:300])
        await to_play(ctx, page, T('home-for-you-' + 'tests').first if await T('home-for-you-tests').count() else T('home-for-you').locator('a,button').first,
                      'A: a Home card outside the grid -> Play Store')
        await to_play(ctx, page, T('bottom-tab-my-tests'), 'A: My Tests -> Play Store')
        if await T('series-feature-title').count():
            await T('series-feature-title').click(); await page.wait_for_url('**/series/all-india-jee', timeout=10000)
            say('A: the AITS card (anywhere on it) opens the series page', True)
            await page.go_back(); await T('exam-home-exam-card-grid').wait_for(timeout=10000)
        n0 = len(ctx.pages)
        await T('home-greeting').click(); await page.wait_for_timeout(700)
        say('A: the greeting is not a card: a tap there does nothing', len(ctx.pages) == n0 and page.url.endswith('/home'))
        mf = page.locator('.misfire-card').first
        if await mf.count():
            await to_play(ctx, page, mf.locator('.mf-title, .mf-sub').first, 'A: Misfire card body -> Play Store')
        # PYQ
        await T('exam-home-exam-card-jee-main').click()
        await page.wait_for_url('**/exams/jee-main/pyq', timeout=10000)
        await page.get_by_text(re.compile(r'27 Jan(uary)? 2024')).first.wait_for(timeout=15000)
        main = await page.locator('main').inner_text()
        say('A: PYQ page opens with the public paper only (restricted one hidden)', not re.search(r'29 Jan(uary)? 2024', main), main[:300])
        await page.screenshot(path=f'{SS}/android_pyq.png')
        await to_play(ctx, page, T('pyq-start-g1'), 'A: PYQ paper Start -> Play Store, page stays')
        await to_play(ctx, page, T('pyq-paper-title-g1'), 'A: PYQ paper card body (not a button) -> Play Store')
        await to_play(ctx, page, T('pyq-title'), 'A: anywhere on the PYQ page -> Play Store')
        yb = T('pyq-year-tabs').locator('button').first
        pressed = await yb.get_attribute('aria-pressed')
        await to_play(ctx, page, yb, 'A: PYQ year button -> Play Store')
        say('A: the year button did not change underneath', await yb.get_attribute('aria-pressed') == pressed)
        await page.go_back(); await T('exam-home-exam-card-grid').wait_for(timeout=10000)
        # SCORE 200
        await T('exam-home-exam-card-score-200').click()
        await page.wait_for_url('**/score-200', timeout=10000)
        await page.get_by_text('Bloodline').first.wait_for(timeout=15000)
        await page.screenshot(path=f'{SS}/android_s200.png')
        await to_play(ctx, page, page.get_by_text('Bloodline').first, 'A: SCORE 200 card inside -> Play Store')
        await T('s2-hub-back').click()
        await page.wait_for_url('**/home', timeout=10000)
        say('A: SCORE 200 back button returns Home', page.url.endswith('/home'))
        # CHOICE
        await T('exam-home-exam-card-student-choice').click()
        await page.wait_for_url('**/choice', timeout=10000)
        await page.locator('[data-testid="choice-title"], [data-testid="choice-closed"]').first.wait_for(timeout=15000)
        await page.screenshot(path=f'{SS}/android_choice.png')
        mt = await page.locator('main').inner_text()
        say('A: CHOICE page opens, no question text', 'what is' not in mt and 'TEST_SECRET' not in mt, mt[:200])
        inner = T('choice-open-chapters') if await T('choice-open-chapters').count() else T('choice-closed-chapters')
        await to_play(ctx, page, inner, 'A: CHOICE inner button -> Play Store')
        say('A: CHOICE stayed on its first step', '?step=' not in page.url, page.url)
        await T('choice-back').click(); await page.wait_for_url('**/home', timeout=10000)
        # 2027 (its Home card shows once the owner's paper is live; opened directly here otherwise)
        if await T('exam-home-exam-card-jee-main-jan-2027').count():
            await T('exam-home-exam-card-jee-main-jan-2027').click()
        else:
            await page.goto(BASE + '/exams/jee-main/jan-2027')
        await page.wait_for_url('**/exams/jee-main/jan-2027', timeout=10000)
        await page.get_by_text(re.compile(r'22 Jan(uary)? 2027')).first.wait_for(timeout=15000)
        await page.screenshot(path=f'{SS}/android_2027.png')
        await to_play(ctx, page, page.locator('main a[href*="/sets/"], main a[href*="/attempts/"]').first, 'A: 2027 paper Start -> Play Store')
        await page.goto(BASE + '/home'); await T('exam-home-exam-card-grid').wait_for(timeout=10000)
        # series
        await T('home-series-view-all').click()
        await page.wait_for_url('**/series/all-india-jee', timeout=10000)
        await page.wait_for_timeout(1500)
        await page.screenshot(path=f'{SS}/android_series.png')
        await to_play(ctx, page, page.get_by_text('Track my journey').first, 'A: a button inside the series page -> Play Store')
        await to_play(ctx, page, page.locator('main button[aria-label]:not([data-testid="series-back-home"])').first, 'A: the series info button -> Play Store')
        await T('series-back-home').click(); await page.wait_for_url('**/home', timeout=10000)
        say('A: series back returns Home', page.url.endswith('/home'))
        await page.goto(BASE + '/series/all-india-jee?tab=archive'); await page.wait_for_timeout(2500)
        tabs = page.locator('[role="tab"]')
        if await tabs.count() >= 3:
            sel = [await tabs.nth(i).get_attribute('aria-selected') for i in range(await tabs.count())]
            await to_play(ctx, page, tabs.nth(2), 'A: a series tab (click) -> Play Store')
            await page.wait_for_timeout(400)
            say('A: the tab did not switch underneath (click)', [await tabs.nth(i).get_attribute('aria-selected') for i in range(await tabs.count())] == sel and 'tab=archive' in page.url, page.url)
            n0 = len(ctx.pages)
            await tabs.nth(3).tap(); await page.wait_for_timeout(1200)
            for p in ctx.pages[n0:]:
                await p.close()
            say('A: a series tab (touch tap) -> Play Store, tab unchanged', len(ctx.pages) == 1 and 'tab=archive' in page.url
                and [await tabs.nth(i).get_attribute('aria-selected') for i in range(await tabs.count())] == sel, page.url)
            await tabs.nth(sel.index('true')).focus(); await page.keyboard.press('ArrowRight'); await page.wait_for_timeout(500)
            say('A: arrow keys do not switch the series tab', [await tabs.nth(i).get_attribute('aria-selected') for i in range(await tabs.count())] == sel and 'tab=archive' in page.url, page.url)
            n0 = len(ctx.pages)
            await page.keyboard.press('Enter'); await page.wait_for_timeout(1200)
            opened = [p.url for p in ctx.pages[n0:]]
            for p in ctx.pages[n0:]:
                await p.close()
            say('A: Enter on a series tab -> Play Store', any(PLAY in u for u in opened), opened)
        else:
            say('A: series tabs present on ?tab=archive', False, await tabs.count())
        # Rank
        await T('bottom-tab-rank').click(); await page.wait_for_url('**/rank', timeout=10000); await page.wait_for_timeout(1500)
        await page.screenshot(path=f'{SS}/android_rank.png')
        await to_play(ctx, page, page.locator('main a, main button').first, 'A: a Rank tool -> Play Store')
        # direct links: straight to Google Play, no message in between
        await page.goto(BASE + '/home/'); await T('exam-home-exam-card-grid').wait_for(timeout=15000); await page.wait_for_timeout(600)
        await T('exam-home-exam-card-score-200').click(); await page.wait_for_url('**/score-200', timeout=10000)
        say('A: /home/ (trailing slash) acts as /home: a grid card opens its page', page.url.endswith('/score-200'), page.url)
        await page.goto(BASE + '/rank?tool=dream'); await page.wait_for_timeout(2500)
        say('A: no "Sign in" button inside a glimpse page (Rank dream tool)', await T('dream-signin-link').count() == 0 or not await T('dream-signin-link').is_visible())
        for p in ('/sets/abc', '/results/abc', '/profile', '/mission', '/attempts/abc', '/exams'):
            await page.goto(BASE + p)
            try:
                await page.wait_for_url(re.compile(r'play\.google\.com'), timeout=15000); ok = True
            except Exception:  # noqa: BLE001
                ok = False
            say(f'A: direct {p} -> straight to Play Store (no card, no message)', ok and PLAY in page.url, page.url)
        await page.goto(BASE + '/exams/abc'); await T('unknown-exam-home').wait_for(timeout=15000)
        await T('unknown-exam-home').click(); await page.wait_for_url('**/home', timeout=10000)
        say('A: an unknown exam page: its Back to Home goes Home', page.url.endswith('/home'))
        for p, tid in (('/privacy', None), ('/delete-account', None), ('/login', None), ('/signup', None)):
            await page.goto(BASE + p); await page.wait_for_timeout(1500)
            say(f'A: {p} still opens (no Play Store, no card)', 'play.google' not in page.url and p in page.url and len((await page.locator('main').inner_text()).strip()) > 20)
        await page.goto(BASE + '/super-admin'); await page.wait_for_url('**/owner-login**', timeout=15000)
        say('A: /super-admin signed out still leads to the owner sign-in', 'owner-login' in page.url, page.url)
        await page.goto(BASE + '/login'); await page.wait_for_timeout(800)
        await page.locator('main input').first.click()
        say('A: the login form is usable (no Play Store on its fields)', len(ctx.pages) == 1)
        say('A: no glimpse page used a signed-in read', not [c for c in calls if re.match(r'^/(pyq|choice/home|attempt-papers/jan-2027$|catalog/exams)', c)], [c for c in calls if 'glimpse' not in c][:12])
        b = [x for x in real(bad) if x != (404, '/glimpse/catalog/exams/abc')]  # the unknown exam opened on purpose above
        say('A: no failed calls other than the refused-by-design ones, no page errors', not [x for x in b if x[0] != 401] and not logs, (b[:6], logs[:3]))
    finally:
        await br.close()


async def tablet(pw):
    br, ctx, page, bad, logs, calls = await open_dev(pw, 'tablet')
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/'); await T('home-greeting').wait_for(timeout=30000)
        await page.wait_for_timeout(800)
        await page.screenshot(path=f'{SS}/tablet_home.png')
        nav = T('header-nav')
        if await nav.is_visible():
            await to_play(ctx, page, T('header-my-tests'), 'T: tablet header My Tests -> Play Store')
            await T('header-nav-rank').click(); await page.wait_for_url('**/rank', timeout=10000)
            say('T: tablet header Rank opens Rank', page.url.endswith('/rank'))
        else:
            hr = await T('bottom-tab-my-tests').get_attribute('href')
            say('T: tablet bottom My Tests -> Play Store', PLAY in (hr or ''), hr)
        say('T: tablet glimpse: profile icon only', await T('glimpse-header-profile').is_visible() and await T('public-header-login-link').count() == 0)
    finally:
        await br.close()


async def signed_android(pw):
    br, ctx, page, bad, logs, calls = await open_dev(pw, 'android', 'student')
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/home'); await T('home-greeting').wait_for(timeout=30000)
        g = (await T('home-greeting').inner_text()).strip()
        say('S: signed-in Android: full website (greeting with name, account menu, My Tests inside)', ',' in g and await T('app-header-profile-menu').is_visible()
            and await T('glimpse-header-profile').count() == 0 and await T('bottom-tab-my-tests').get_attribute('href') == '/profile', g)
        await T('exam-home-exam-card-jee-main').click(); await page.wait_for_url('**/exams/jee-main/pyq', timeout=10000)
        await page.get_by_text(re.compile(r'27 Jan(uary)? 2024')).first.wait_for(timeout=15000)
        say('S: signed-in PYQ uses the real read, not the glimpse', any(c.startswith('/pyq/jee-main') for c in calls) and not any('glimpse' in c for c in calls))
        await page.goto(BASE + '/profile'); await page.wait_for_timeout(2000)
        say('S: /profile opens as today', 'play.google' not in page.url and page.url.endswith('/profile'))
        await T('app-header-profile-menu').click(); await T('logout').click()
        await T('glimpse-header-profile').wait_for(timeout=15000)
        say('S: sign out on /profile -> the glimpse Home (not Play Store)', page.url.endswith('/home') and await T('glimpse-header-profile').is_visible(), page.url)
        await page.wait_for_timeout(1500)
        await page.screenshot(path=f'{SS}/android_after_signout.png')
    finally:
        await br.close()


async def owner_android(pw):
    br, ctx, page, bad, logs, calls = await open_dev(pw, 'android', 'owner')
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/super-admin'); await T('app-first-switch').wait_for(timeout=30000)
        await page.wait_for_timeout(800)
        say('O: owner on Android gets Super Admin with the switch showing On', (await T('app-first-state').inner_text()).strip() == 'On')
        await T('app-first-switch').screenshot(path=f'{SS}/owner_switch_on.png')
    finally:
        await br.close()


async def apple(pw, dev, want_card):
    br, ctx, page, bad, logs, calls = await open_dev(pw, dev)
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/'); await page.wait_for_timeout(2500)
        say(f'I: {dev} signed out: the website as today (landing, Log in)', not page.url.endswith('/home') and await T('public-header-login-link').count() == 1
            and await T('glimpse-header-profile').count() == 0, page.url)
        badge = T('landing-play-badge')
        await badge.scroll_into_view_if_needed()
        if want_card:
            await badge.click()
            await T('apple-rapid-card').wait_for(timeout=5000)
            say(f'I: {dev}: a Google Play badge -> "{APPLE_TITLE}"', (await T('apple-rapid-title').inner_text()).strip() == APPLE_TITLE and len(ctx.pages) == 1)
            await page.screenshot(path=f'{SS}/{dev}_rapid_card.png')
            await T('apple-rapid-close').click(); await page.wait_for_timeout(400)
            say(f'I: {dev}: the card closes, page as it was', await T('apple-rapid-card').count() == 0 and not page.url.endswith('/home'))
        else:
            await to_play(ctx, page, badge, f'O: switch Off: {dev} Play badge opens Play Store as before')
        await br.close()
        br, ctx, page, bad, logs, calls = await open_dev(pw, dev, 'student')
        await page.route(ARENA + '**', lambda r: r.fulfill(status=200, body='<html><body>ARENA</body></html>', content_type='text/html'))
        T = page.get_by_test_id
        await page.goto(BASE + '/home'); await T('home-greeting').wait_for(timeout=30000); await page.wait_for_timeout(800)
        mark = None
        for tid in ('bottom-tab-rapid-fire', 'header-rapid-fire', 'home-for-you-rapid-fire'):
            if await T(tid).count() and await T(tid).first.is_visible():
                mark = T(tid).first; break
        say(f'I: {dev}: a Rapid Fire mark is on screen', mark is not None)
        attrs = (await mark.get_attribute('href'), await mark.get_attribute('target'))
        say(f'I: {dev}: Rapid Fire is a same-tab link to the browser Rapid Fire', attrs == (ARENA, None), attrs)
        await mark.click(); await page.wait_for_url(ARENA + '**', timeout=10000)
        say(f'I: {dev}: Rapid Fire opens the browser Rapid Fire, no card, no new tab', page.url.startswith(ARENA) and len(ctx.pages) == 1)
        if want_card:
            await page.goto(BASE + '/home'); await T('home-greeting').wait_for(timeout=30000)
            await T('exam-home-exam-card-jee-main').click(); await page.wait_for_url('**/exams/jee-main/pyq', timeout=10000)
            say(f'I: {dev}: the rest of the website as today', page.url.endswith('/exams/jee-main/pyq'))
    finally:
        await br.close()


async def desk(pw):
    br, ctx, page, bad, logs, calls = await open_dev(pw, 'desk')
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/'); await page.wait_for_timeout(2500)
        say('D: laptop signed out: the landing page as today', not page.url.endswith('/home') and await T('public-header-login-link').count() == 1
            and await T('glimpse-header-profile').count() == 0 and not [c for c in calls if c.startswith('/app-first')], (page.url, calls[:5]))
        await page.goto(BASE + '/sets/abc'); await page.wait_for_timeout(2000)
        say('D: laptop direct paper link: stays on the website', 'play.google' not in page.url and '/sets/abc' in page.url, page.url)
    finally:
        await br.close()
    br, ctx, page, bad, logs, calls = await open_dev(pw, 'desk', 'owner')
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/super-admin'); await T('app-first-toggle').wait_for(timeout=30000); await page.wait_for_timeout(600)
        await T('app-first-toggle').click()
        await page.wait_for_function("() => document.querySelector('[data-testid=\"app-first-state\"]').innerText.trim() === 'Off'", timeout=10000)
        say('O: owner turns it Off with one tap in Super Admin', True)
        await T('app-first-switch').screenshot(path=f'{SS}/owner_switch_off.png')
    finally:
        await br.close()


async def off_android(pw):
    br, ctx, page, bad, logs, calls = await open_dev(pw, 'android')
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/'); await page.wait_for_timeout(3000)
        say('O: switch Off: Android signed out sees the landing as before', not page.url.endswith('/home') and await T('public-header-login-link').count() == 1
            and await T('glimpse-header-profile').count() == 0, page.url)
        await page.goto(BASE + '/sets/abc'); await page.wait_for_timeout(2000)
        say('O: switch Off: a direct link stays on the website', 'play.google' not in page.url and '/sets/abc' in page.url, page.url)
    finally:
        await br.close()


async def main():
    which = sys.argv[1:] or ['android', 'tablet', 'signed', 'owner', 'apple', 'desk', 'off']
    async with async_playwright() as pw:
        if 'android' in which: await android(pw)  # noqa: E701
        if 'tablet' in which: await tablet(pw)  # noqa: E701
        if 'owner' in which: await owner_android(pw)  # noqa: E701
        if 'apple' in which:
            await apple(pw, 'iphone', True); await apple(pw, 'ipad', True)
        if 'desk' in which: await desk(pw)  # noqa: E701
        if 'off' in which:
            await off_android(pw); await apple(pw, 'iphone', False)
            say('O: switch back On for the next run', await owner_switch(True) == 200)
        if 'signed' in which: await signed_android(pw)  # noqa: E701  (last: it signs the student out)
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')


asyncio.run(main())
