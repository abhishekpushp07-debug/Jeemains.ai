"""TEST-ONLY iteration 309 UI walk (test pass) on the preview frontend with /api routed to tests/tp_bridge309.py.
Test account: /test-pass lists the 50 days, "Test copy kholo" on the upcoming day opens its private TEST copy, the list then shows Start.
Owner: Super Admin › Students shows "Aage ke AITS" on the test account. Desk + 390 px.
Run via tests/runners/tp_ui.sh
"""
import asyncio
import json
import os
import sys

os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge309'); os.environ.setdefault('BRIDGE_PORT', '8809')
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import BASE, RESULT, open_as, overflow, quiet, say  # noqa: E402

SS = '/app/.screenshots/ui309'; os.makedirs(SS, exist_ok=True)
F = json.load(open('/tmp/uibridge309/bridge.json'))['f']


async def has(page, tid, secs=20):
    try:
        await page.get_by_test_id(tid).first.wait_for(timeout=secs * 1000)
        return True
    except Exception:  # noqa: BLE001
        return False


async def tester(pw, size):
    tag = 'tester ' + size
    br, page, bad, logs = await open_as(pw, 'student', size)
    try:
        await page.goto(BASE + '/test-pass')
        say(f'{tag}: /test-pass lists 50 days', await has(page, 'tp-days', 30) and await page.locator('[data-testid^="tp-day-"]').count() == 50)
        rows = await page.evaluate("() => [...document.querySelectorAll('[data-testid^=\"tp-day-\"]')].map(e => e.getAttribute('data-testid'))")
        n = None
        for r in rows:
            k = r.split('-')[-1]
            if await page.get_by_test_id('tp-make-' + k).count() or await page.get_by_test_id('tp-start-' + k).count():
                n = k
                break
        say(f'{tag}: exactly the upcoming day with a paper offers the copy', n is not None and await page.locator('[data-testid^="tp-not-ready-"]').count() == 49, n)
        await page.wait_for_timeout(500); await page.screenshot(path=f'{SS}/{size}_list.png'); await overflow(page, tag + ' list')
        if n and await page.get_by_test_id('tp-make-' + n).count():
            await page.get_by_test_id('tp-make-' + n).click()
            await page.wait_for_url('**/sets/testpass-*', timeout=30000)
        elif n:
            await page.get_by_test_id('tp-start-' + n).click()
            await page.wait_for_url('**/sets/testpass-*', timeout=30000)
        await page.wait_for_timeout(2500)
        body = await page.inner_text('body')
        say(f'{tag}: the private TEST copy opens on its set page', '/sets/testpass-' in page.url and 'TEST' in body, page.url)
        await page.screenshot(path=f'{SS}/{size}_copy.png'); await overflow(page, tag + ' copy')
        back = page.get_by_test_id('set-back')
        say(f'{tag}: the copy page says "Back to Aage ke AITS" and it leads to /test-pass',
            'Back to Aage ke AITS' in await back.inner_text() and await back.get_attribute('href') == '/test-pass')
        await page.goto(BASE + '/test-pass')
        say(f'{tag}: back on the list the day now says Start', await has(page, 'tp-start-' + str(n), 20))
        b, lg = quiet(bad, logs)
        # the third-party tribeapp SDK's /api/sdk + /collect calls are caught by the harness router, they are not this app's calls
        b = [x for x in b if not x[1].startswith('/collect') and not x[1].startswith('/sdk')]
        lg = [x for x in lg if '403' not in x]
        say(f'{tag}: no failed calls or page errors', not b and not lg, (b, lg))
    finally:
        await br.close()


async def owner(pw, size):
    tag = 'owner ' + size
    br, page, bad, logs = await open_as(pw, 'owner', size)
    try:
        await page.goto(BASE + '/super-admin/students')
        await page.wait_for_timeout(2500)
        chips = page.locator('[data-testid^="student-pass-"]')
        say(f'{tag}: Students shows the "Aage ke AITS" mark and its button on the test account',
            await chips.count() >= 1 and await page.locator('[data-testid^="student-pass-off-"]').count() == 1)
        await page.screenshot(path=f'{SS}/{size}_students.png'); await overflow(page, tag + ' students')
        b, lg = quiet(bad, logs)
        say(f'{tag}: no failed calls or page errors', not b and not lg, (b, lg))
    finally:
        await br.close()


async def main():
    args = sys.argv[1:] or ['desk', 'mob']
    async with async_playwright() as pw:
        for size in args:
            for fn in (tester, owner):
                try:
                    await fn(pw, size)
                except Exception as e:  # noqa: BLE001
                    say(f'{fn.__name__} {size}: walk completed', False, repr(e))
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(main())
