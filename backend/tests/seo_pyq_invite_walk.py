"""TEST-ONLY walk (7 Dec 2026), SEO Phase 1 pocket 6c: after 3 tries in one browser a signed-out student gets one quiet sign-up card
under the answer (no wall, no pop-up); "Not now" hides it for the visit; signed-in people never see it. Same test server and build as
tests/seo_pyq_try_walk.py. Chrome 1440 + WebKit iPhone 390.
Run: PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python3 tests/seo_pyq_invite_walk.py http://127.0.0.1:8792"""
import asyncio
import json
import sys

from playwright.async_api import async_playwright

BASE = sys.argv[1].rstrip('/')
P = '/jee-main/pyq/2025-jan-22-shift-1'
IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'
NEXT = '?next=%2Fexams%2Fjee-main%2Fpyq'
R = []


def check(name, ok, detail=''):
    R.append(bool(ok))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:300]), flush=True)


async def open_q(page, n):
    await page.goto(f'{BASE}{P}/q{n}', wait_until='domcontentloaded')
    await page.get_by_test_id('pyq-question-page').wait_for(timeout=30000)
    await page.wait_for_timeout(400)   # the sign-in check settles


async def try_one(page, tap=False):
    b = page.locator('[data-testid=pyq-question-page] .pyq-opt').first
    await (b.tap() if tap else b.click())
    await page.locator('[data-testid=pyq-question-page] [data-testid=pyq-verdict]:not(:empty)').wait_for(timeout=5000)


async def card(page):
    return await page.locator('[data-testid=pyq-question-page] [data-testid=pyq-invite]').count()


async def walk(br, label, vw, vh, ua=None):
    kw = {'user_agent': ua, 'is_mobile': True, 'has_touch': True} if ua else {}
    tap = bool(ua)
    ctx = await br.new_context(viewport={'width': vw, 'height': vh}, **kw)
    page = await ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    seen = []
    for n in (1, 2):
        await open_q(page, n)
        await try_one(page, tap)
        seen.append(await card(page))
    check(f'{label}: no card after the 1st and 2nd try', seen == [0, 0], seen)
    await open_q(page, 3)
    await try_one(page, tap)
    inv = page.locator('[data-testid=pyq-question-page] [data-testid=pyq-invite]')
    check(f'{label}: the 3rd try brings one card under the answer', await inv.count() == 1 and await inv.is_visible()
          and (await inv.inner_text()).startswith('3 questions tried.'), await inv.count())
    hrefs = (await page.get_by_test_id('pyq-invite-signup').get_attribute('href'), await page.get_by_test_id('pyq-invite-login').get_attribute('href'))
    check(f'{label}: Sign up free / Sign in lead to the PYQ timed tests after signing in', hrefs == ('/signup' + NEXT, '/login' + NEXT), hrefs)
    order = await page.evaluate("""() => { const q = document.querySelector('[data-testid=pyq-question-page] .pyq-q');
      const kids = [...q.children].map(x => x.className); return kids.indexOf('pyq-invite') - kids.findIndex(c => c.startsWith('pyq-verdict')); }""")
    check(f'{label}: the card sits right after the verdict', order == 1, order)
    free = await page.evaluate("""() => ({overflow: getComputedStyle(document.body).overflow, dialogs: document.querySelectorAll('[role=dialog], dialog[open]').length,
      sol: !!document.querySelector('.pyq-reveal[open]')})""")
    check(f'{label}: nothing is blocked: no pop-up, page scrolls, solution open', free['overflow'] != 'hidden' and free['dialogs'] == 0 and free['sol'], free)
    if ua:
        sw = await page.evaluate('() => document.documentElement.scrollWidth - window.innerWidth')
        check(f'{label}: the card fits the screen', sw <= 1, sw)
        await page.screenshot(path=f'/root/p2/invite_{label}.png')
    else:
        await inv.scroll_into_view_if_needed()
        await page.screenshot(path=f'/root/p2/invite_{label}.png')

    await page.get_by_test_id('pyq-invite-dismiss').click()
    check(f'{label}: "Not now" takes the card away', await card(page) == 0)
    await open_q(page, 4)
    await try_one(page, tap)
    check(f'{label}: no card again in this visit (4th try)', await card(page) == 0)

    p2 = await ctx.new_page()
    p2.on('pageerror', lambda e: errs.append(str(e)))
    await open_q(p2, 5)
    await try_one(p2, tap)
    inv2 = p2.locator('[data-testid=pyq-question-page] [data-testid=pyq-invite]')
    check(f'{label}: a new visit (new tab) counts on: 5th try shows "5 questions tried."', await inv2.count() == 1
          and (await inv2.inner_text()).startswith('5 questions tried.'))
    await (p2.get_by_test_id('pyq-invite-signup').tap() if tap else p2.get_by_test_id('pyq-invite-signup').click())
    await p2.get_by_test_id('auth-title').wait_for(timeout=15000)
    check(f'{label}: Sign up free opens the sign-up page in the app with next', p2.url.endswith('/signup' + NEXT), p2.url)
    check(f'{label}: no page errors', not errs, errs)
    await ctx.close()

    own = await br.new_context(viewport={'width': vw, 'height': vh}, **kw)
    pg = await own.new_page()
    r = await pg.request.post(BASE + '/api/auth/login', data=json.load(open('/tmp/seo_bridge.json')))
    check(f'{label}: (setup) signed in as the TEST owner', r.ok, r.status)
    counts = []
    for n in (1, 2, 3, 4):
        await open_q(pg, n)
        await try_one(pg, tap)
        counts.append(await card(pg))
    check(f'{label}: signed in, 4 tries, never a sign-up card', counts == [0, 0, 0, 0], counts)
    await own.close()


async def main():
    async with async_playwright() as pw:
        ch = await pw.chromium.launch()
        await walk(ch, 'chrome1440', 1440, 900)
        await ch.close()
        wk = await pw.webkit.launch()
        await walk(wk, 'iphone390', 390, 844, IPHONE)
        await wk.close()
    print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}', flush=True)


asyncio.run(main())
