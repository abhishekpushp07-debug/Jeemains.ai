"""TEST-ONLY browser walk (10 Dec 2026 IST): Super Admin › Dashboard access (JLive Command feed) at 340 px and a laptop. Preview frontend,
/api routed to tests/signin_bridge.py (disposable DB, TEST owner, no paid AI). The bridge gets a TEST CEO_DASHBOARD_KEY from the runner.
The dashboard's server calls go straight to the bridge: one allowed, one with a wrong key (refused). The owner sees the key as Set (never
its value), the calls in the log (no phone, no search), switches the feed off (asked first; "Keep on" changes nothing) → the feed answers
503 → switches it back on → 200. No sideways scroll at 340 px.
Run: cd /app/backend && CEO_DASHBOARD_KEY=TEST-walk-key-0123456789abcdef bash tests/runners/signin_ui.sh ui_dash_access1210"""
import asyncio
import os

import httpx
from playwright.async_api import async_playwright

import signin_walk_kit as K
from signin_walk_kit import API, B, BASE, no_errors, open_dev, say, total

KEY = os.environ['CEO_DASHBOARD_KEY']
assert KEY.startswith('TEST-'), 'only a TEST key in this walk'
K.DEVICES['chrome_340'] = ('chromium', 340, 740, K.DEVICES['android_phone'][3], True)


async def feed(key=KEY):
    async with httpx.AsyncClient(base_url=API, timeout=60, headers={'X-CEO-Key': key}) as c:
        return (await c.get('/api/ceo/v1/feed/health')).status_code


async def text(page, tid):
    return (await page.get_by_test_id(tid).inner_text()).strip()


async def owner_in(page):
    await page.goto(BASE + '/owner-login', wait_until='domcontentloaded')
    await page.get_by_test_id('login-email-input').fill(B['owner']['email'])
    await page.get_by_test_id('login-password-input').fill(B['owner']['password'])
    await page.get_by_test_id('login-submit-button').click()
    await page.wait_for_url('**/super-admin**', timeout=45000)


async def state_is(page, want):
    await page.wait_for_function(f"() => document.querySelector('[data-testid=dash-feed-state]')?.textContent.trim() === '{want}'", timeout=30000)


async def walk(pw, name):
    say(f'{name}: the dashboard server reads the feed (200)', await feed() == 200)
    say(f'{name}: a wrong key is refused (401)', await feed('x' * 30) == 401)
    br, ctx, page = await open_dev(pw, name)
    try:
        await owner_in(page)
        await page.goto(BASE + '/super-admin/dashboard-access', wait_until='domcontentloaded')
        await page.get_by_test_id('dash-feed-card').wait_for(timeout=45000)
        link = page.locator('a[href="/super-admin/dashboard-access"]')
        say(f'{name}: "Dashboard access" is in the Super Admin menu', await link.count() >= 1 and 'Dashboard access' in await link.first.inner_text())
        await state_is(page, 'On')
        say(f'{name}: the feed starts On', True)
        ks = await text(page, 'dash-key-state')
        say(f'{name}: the key shows as Set, never its value', ks.startswith('Set') and KEY not in await page.content(), ks)
        say(f'{name}: the contract version is shown', await text(page, 'dash-contract') == 'jeelive.ceo.execution.v1')
        say(f'{name}: last used is a real time', await text(page, 'dash-last-used') != 'Never')
        calls, refused = int(await text(page, 'dash-calls')), int(await text(page, 'dash-refused'))
        say(f'{name}: calls and refused in 24 h counted', calls >= 1 and refused >= 1, (calls, refused))
        log = await text(page, 'dash-log')
        say(f'{name}: the log lists allowed and refused calls', 'Allowed · 200' in log and 'Refused · 401' in log and '/api/ceo/v1/feed/health' in log, log[:300])
        say(f'{name}: the log never shows a phone or the key', B['phones'][0][-10:] not in log and KEY not in log)
        if name == 'chrome_340':
            await page.get_by_test_id('dash-feed-off').click()
            await page.get_by_test_id('dash-feed-confirm').wait_for(timeout=10000)
            await page.get_by_test_id('dash-feed-off-cancel').click()
            await state_is(page, 'On')
            say(f'{name}: "Keep on" leaves the feed on', await feed() == 200)
            await page.get_by_test_id('dash-feed-off').click()
            await page.screenshot(path='/root/p2/dash_access_confirm_340.png')
            await page.get_by_test_id('dash-feed-off-confirm').click()
            await state_is(page, 'Off')
            say(f'{name}: switched off, the feed answers 503 at once', await feed() == 503)
            await page.reload(wait_until='domcontentloaded')
            await state_is(page, 'Off')
            say(f'{name}: Off is kept after a reload', True)
            await page.screenshot(path='/root/p2/dash_access_off_340.png')
            await page.get_by_test_id('dash-feed-on').click()
            await state_is(page, 'On')
            say(f'{name}: switched back on, the feed answers 200', await feed() == 200)
        await page.get_by_test_id('dash-refresh').click()
        await page.wait_for_timeout(1500)
        ow = await page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
        say(f'{name}: no sideways scroll', ow <= 1, ow)
        await page.screenshot(path=f'/root/p2/dash_access_{name}.png', full_page=True)
        no_errors(page, name)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for name in ('chrome_340', 'laptop'):
            await walk(pw, name)
    total()


asyncio.run(main())
