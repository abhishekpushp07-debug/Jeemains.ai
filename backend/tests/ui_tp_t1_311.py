"""TEST-ONLY T1 iteration 311 UI walk (TEST copy back links): player exit and result page of the private TEST copy lead to /test-pass
with 'Back to Aage ke AITS'. Preview frontend, /api routed to tests/tp_bridge309.py (isolated DB).
Run: cd /app/backend && bash tests/runners/solo.sh bash tests/runners/tp_ui.sh  (after swapping the walk) or via tests/runners/tp_ui_t1_311.sh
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

SS = '/app/.screenshots/ui311t1'; os.makedirs(SS, exist_ok=True)


async def has(page, tid, secs=20):
    try:
        await page.get_by_test_id(tid).first.wait_for(timeout=secs * 1000)
        return True
    except Exception:  # noqa: BLE001
        return False


async def begin(page):
    if await has(page, 'get-ready-begin', 20):
        btn = page.get_by_test_id('get-ready-begin')
        for _ in range(30):
            if await btn.is_enabled() and 'Begin now' in await btn.inner_text():
                break
            await page.wait_for_timeout(1000)
        await btn.click()


async def open_copy(page):
    await page.goto(BASE + '/test-pass')
    await has(page, 'tp-days', 30)
    rows = await page.evaluate("() => [...document.querySelectorAll('[data-testid^=\"tp-day-\"]')].map(e => e.getAttribute('data-testid'))")
    for r in rows:
        k = r.split('-')[-1]
        for t in ('tp-make-', 'tp-start-'):
            if await page.get_by_test_id(t + k).count():
                await page.get_by_test_id(t + k).first.click()
                await page.wait_for_url('**/sets/testpass-*', timeout=30000)
                return k
    return None


async def walk(pw, size):
    tag = 'tester ' + size
    br, page, bad, logs = await open_as(pw, 'student', size)
    try:
        n = await open_copy(page)
        say(f'{tag}: TEST copy set page opened', n is not None, page.url)
        await page.get_by_test_id('set-preflight-start-button').click()
        await page.wait_for_url('**/attempts/**', timeout=30000)
        await begin(page)
        ok = await has(page, 'player-home', 30)
        say(f'{tag}: player opens for the TEST copy', ok, page.url)
        await page.screenshot(path=f'{SS}/{size}_player.png', quality=40, type='jpeg')
        await page.get_by_test_id('player-home').first.click()
        await has(page, 'confirm-accept', 10)
        await page.get_by_test_id('confirm-accept').click()
        await page.wait_for_timeout(2500)
        say(f'{tag}: player exit "Leave test" goes to /test-pass', page.url.rstrip('/').endswith('/test-pass'), page.url)
        # back in: resume and submit
        await page.goto(BASE + '/test-pass'); await has(page, 'tp-days', 30)
        res = page.locator('[data-testid^="tp-resume-"]')
        n2 = await res.count()
        say(f'{tag}: after leaving, /test-pass offers Resume for the copy', n2 == 1, n2)
        await res.first.click()
        await page.wait_for_url('**/attempts/**', timeout=30000)
        if await page.get_by_test_id('get-ready-begin').count():
            await begin(page)
        await has(page, 'player-submit-button', 30)
        await page.get_by_test_id('player-submit-button').first.click()
        await has(page, 'confirm-accept', 10)
        await page.get_by_test_id('confirm-accept').click()
        await page.wait_for_url('**/results/**', timeout=45000)
        ok = await has(page, 'results-home', 30)
        back = page.get_by_test_id('results-home')
        txt = await back.inner_text() if ok else ''
        href = await back.get_attribute('href') if ok else ''
        say(f'{tag}: result page says "Back to Aage ke AITS" -> /test-pass', 'Back to Aage ke AITS' in txt and href == '/test-pass', (txt, href, n2))
        await page.wait_for_timeout(1500)
        await page.screenshot(path=f'{SS}/{size}_result.png', quality=40, type='jpeg'); await overflow(page, tag + ' result')
        await back.click(); await page.wait_for_timeout(2000)
        say(f'{tag}: clicking it lands on /test-pass', page.url.rstrip('/').endswith('/test-pass'), page.url)
        await has(page, 'tp-days', 30)
        rl = page.locator('[data-testid^="tp-result-"]')
        say(f'{tag}: /test-pass day now shows Result link to the copy result', await rl.count() == 1 and '/results/' in (await rl.first.get_attribute('href') or ''))
        b, lg = quiet(bad, logs)
        b = [x for x in b if not x[1].startswith('/collect') and not x[1].startswith('/sdk')]
        lg = [x for x in lg if '403' not in x]
        print('BAD CALLS', b, 'LOGS', lg[:5], flush=True)
    finally:
        await br.close()


async def main():
    args = sys.argv[1:] or ['desk']
    async with async_playwright() as pw:
        for size in args:
            try:
                await walk(pw, size)
            except Exception as e:  # noqa: BLE001
                say(f'walk {size}: completed', False, repr(e)[:300])
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(main())
