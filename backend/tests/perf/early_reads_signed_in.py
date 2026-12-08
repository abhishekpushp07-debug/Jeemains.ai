"""TEST-ONLY (speed plan Phase 2, 8 Dec 2026, testing agent): SIGNED-IN flows on a production build with the HTML early reads.
Needs: tests/signin_bridge.py (BRIDGE_OUT, disposable DB) and tests/perf/serve_build.py 8791 <after build> with PERF_API=<bridge>
PERF_ORIGIN=<preview origin>. Run: BRIDGE_OUT=/tmp/sp2b python tests/perf/early_reads_signed_in.py http://127.0.0.1:8791
"""
import asyncio
import json
import os
import sys
from playwright.async_api import async_playwright

BASE = sys.argv[1].rstrip('/')
B = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json'))
PHONE_UA = 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36'
R = []


def say(name, ok, detail=''):
    ok = bool(ok); R.append(ok); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:400]), flush=True)


def watch(page):
    page.calls, page.errs = [], []
    page.on('request', lambda r: page.calls.append(r.url.split('/api', 1)[1].split('?')[0]) if '/api/' in r.url and '/api/events' not in r.url else None)
    page.on('pageerror', lambda e: page.errs.append(str(e)[:200]))


async def newctx(br, ua=None, w=390, h=844):
    ctx = await br.new_context(viewport={'width': w, 'height': h}, **({'user_agent': ua, 'has_touch': True} if ua else {}))
    # the preview's real app-first answer is Off; the fresh bridge DB would answer its own default
    await ctx.route('**/api/app-first', lambda r: r.fulfill(status=200, content_type='application/json',
                    body=json.dumps({'data': {'on': False}, 'error': None, 'meta': {'api_version': '1', 'request_id': 'walk'}})))
    await ctx.route('https://us.i.posthog.com/**', lambda r: r.fulfill(status=200, body='{}', content_type='application/json'))
    return ctx


async def load(page, path, mark, timeout=40000):
    page.calls.clear()
    await page.goto(BASE + path, wait_until='load', timeout=90000)
    await page.get_by_test_id(mark).first.wait_for(timeout=timeout)
    await page.wait_for_timeout(1500)
    return page.calls.count('/auth/session'), await page.evaluate('() => window.__jlEarly ? Object.keys(window.__jlEarly) : null')


async def sign_in(page, phone):
    await page.goto(BASE + '/login', wait_until='load')
    await page.get_by_test_id('student-login-phone-input').fill(phone)
    await page.get_by_test_id('student-pin-input').fill(B['pin'])
    await page.get_by_test_id('student-login-continue-button').click()
    await page.get_by_test_id('home-greeting').wait_for(timeout=45000)


async def sign_out(page):
    await page.get_by_test_id('app-header-profile-menu').click()
    await page.get_by_test_id('logout').click()


async def student(br, tag, ua, w, h):
    ctx = await newctx(br, ua, w, h); page = await ctx.new_page(); watch(page)
    await sign_in(page, B['phones'][0])
    g = await page.get_by_test_id('home-greeting').inner_text()
    say(f'{tag}: student signs in on /login -> home greeting', 'TEST Walk 1' in g or g, g)
    names = sorted(c['name'] for c in await ctx.cookies(BASE)); print('cookies', names)
    for path in ('/home', '/profile'):
        n, left = await load(page, path, 'app-header-profile-menu')
        say(f'{tag}: reload {path} still signed in, /auth/session asked once, early read taken', n == 1 and left == [], (n, left, page.calls))
    g2 = (await load(page, '/home', 'home-greeting'))
    g2t = await page.get_by_test_id('home-greeting').inner_text()
    say(f'{tag}: reload /home shows same greeting', g2t == g, (g, g2t))
    n, left = await load(page, '/exams/jee-main', 'app-header-profile-menu')
    say(f'{tag}: protected /exams/jee-main opened directly while signed in -> no login redirect', '/login' not in page.url and n == 1, (page.url, n))
    for path in ('/guides', '/series/all-india-jee'):
        page.calls.clear()
        await page.goto(BASE + path, wait_until='load'); await page.wait_for_timeout(4000)
        left = await page.evaluate('() => window.__jlEarly ? Object.keys(window.__jlEarly) : null')
        main = path
        say(f'{tag}: {path} signed in: session once, main read once, early reads all taken', page.calls.count('/auth/session') == 1 and page.calls.count(main) == 1 and left == [],
            (page.calls, left))
        say(f'{tag}: {path} signed in: header shows signed-in user', await page.get_by_test_id('app-header-profile-menu').count() > 0
            or await page.get_by_test_id('public-header-login-link').count() == 0, page.url)
    # expired access token, refresh cookie kept
    cookies = await ctx.cookies(BASE)
    acc = [c for c in cookies if 'access' in c['name'].lower()]
    ref = [c for c in cookies if 'refresh' in c['name'].lower()]
    if acc and ref:
        await ctx.clear_cookies(name=acc[0]['name'])
        page.calls.clear()
        await page.goto(BASE + '/home', wait_until='load')
        ok = True
        try:
            await page.get_by_test_id('home-greeting').wait_for(timeout=30000)
        except Exception:  # noqa: BLE001
            ok = False
        await page.wait_for_timeout(1500)
        names2 = sorted(c['name'] for c in await ctx.cookies(BASE))
        say(f'{tag}: access cookie deleted, refresh kept -> reload /home still signed in', ok and '/login' not in page.url, (page.url, page.calls, names2))
        print('  refresh calls:', page.calls)
        say(f'{tag}: access cookie is set again after the refresh', acc[0]['name'] in names2, names2)
    else:
        say(f'{tag}: found access + refresh cookies', False, [c['name'] for c in cookies])
    # sign out
    await load(page, '/home', 'app-header-profile-menu')
    await sign_out(page)
    try:
        await page.get_by_test_id('free-landing-page').wait_for(timeout=20000); landed = page.url.rstrip('/') == BASE
    except Exception:  # noqa: BLE001
        landed = False
    say(f'{tag}: sign out -> lands on / (free landing, owner rule 6 Dec)', landed and await page.get_by_test_id('public-header-login-link').is_visible(), page.url)
    n, left = await load(page, '/login', 'student-login-phone-input')
    say(f'{tag}: reload /login after sign out -> signed out, session once', n == 1 and await page.get_by_test_id('app-header-profile-menu').count() == 0, (n, page.calls))
    page.calls.clear()
    await page.goto(BASE + '/exams/jee-main', wait_until='load')
    await page.get_by_test_id('student-login-phone-input').wait_for(timeout=30000)
    say(f'{tag}: after sign out, protected page shows the sign-in box', True)
    say(f'{tag}: no page errors', not page.errs, page.errs)
    await ctx.close()


async def two_tabs(br):
    ctx = await newctx(br, None, 1366, 900); a = await ctx.new_page(); watch(a)
    await sign_in(a, B['phones'][1])
    b = await ctx.new_page(); watch(b)
    n, left = await load(b, '/profile', 'app-header-profile-menu')
    say('2 tabs: second tab signed in', n == 1, (n, b.calls))
    await sign_out(a)
    await a.get_by_test_id('free-landing-page').wait_for(timeout=20000)
    b.calls.clear()
    await b.goto(BASE + '/home', wait_until='load'); await b.wait_for_timeout(5000)
    signed = await b.get_by_test_id('app-header-profile-menu').count()
    say('2 tabs: sign out in one, reload the other -> signed out', signed == 0 and b.calls.count('/auth/session') == 1, (b.url, signed, b.calls))
    say('2 tabs: no page errors', not a.errs and not b.errs, a.errs + b.errs)
    await ctx.close()


async def owner(br):
    ctx = await newctx(br, None, 1920, 1080); page = await ctx.new_page(); watch(page)
    await page.goto(BASE + '/owner-login', wait_until='load')
    await page.get_by_test_id('login-email-input').fill(B['owner']['email'])
    await page.get_by_test_id('login-password-input').fill(B['owner']['password'])
    await page.get_by_test_id('login-submit-button').click()
    try:
        await page.wait_for_url('**/super-admin**', timeout=45000); ok = True
    except Exception:  # noqa: BLE001
        ok = False
    say('owner: signs in on /owner-login -> /super-admin', ok, page.url)
    page.calls.clear()
    await page.goto(BASE + '/super-admin', wait_until='load'); await page.wait_for_timeout(5000)
    say('owner: reload /super-admin stays (session once)', '/super-admin' in page.url and page.calls.count('/auth/session') == 1, (page.url, page.calls))
    await page.screenshot(path='/app/.screenshots/sp2_owner_superadmin.jpg', quality=40, type='jpeg')
    say('owner: no page errors', not page.errs, page.errs)
    await ctx.close()


async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        for tag, ua, w, h in (('desktop', None, 1920, 1080), ('android', PHONE_UA, 390, 844)):
            try:
                await student(br, tag, ua, w, h)
            except Exception as e:  # noqa: BLE001
                say(f'{tag}: walk finished', False, e)
        for f in (two_tabs, owner):
            try:
                await f(br)
            except Exception as e:  # noqa: BLE001
                say(f'{f.__name__}: walk finished', False, e)
        await br.close()
    print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}')

asyncio.run(main())
