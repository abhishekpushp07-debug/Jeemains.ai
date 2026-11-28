"""TEST-ONLY iteration 244 UI walk: JEE Main chapter-wise time by the ratio, preview frontend with /api routed to
tests/chapter_time_bridge244.py (127.0.0.1:8785). Run: BRIDGE_OUT=/tmp/uibridge244 BRIDGE_PORT=8785 python tests/ui_chapter_time244.py desk mob
"""
import asyncio, os, sys
os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge244'); os.environ.setdefault('BRIDGE_PORT', '8785')
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, BASE, say, RESULT, OVERFLOW  # noqa: E402

SS = '/app/.screenshots/ui244'; os.makedirs(SS, exist_ok=True)


async def facts(page, subject, sid):
    await page.goto(BASE + '/exams/jee-main/chapters?subject=' + subject)
    el = page.get_by_test_id('exam-facts-' + sid)
    await el.wait_for(timeout=30000)
    return (await el.inner_text()).strip()


async def walk(pw, view):
    br, page, bad, logs = await open_as(pw, 'riya', view)
    every = []
    await page.route('https://tribeapp.pro/**', lambda route: route.fulfill(status=204, body=''))  # never send test events to the real collector
    page.on('response', lambda r: every.append((r.status, r.url[:120])) if r.status >= 400 else None)
    try:
        t = await facts(page, 'Physics', 'TEST_P1')
        say(f'{view}: Physics chapter 1 (50 sawaal) shows 120 min', '120 min' in t, t)
        t = await facts(page, 'Mathematics', 'TEST_M1')
        say(f'{view}: Maths chapter 1 (32 sawaal) shows 103 min', '103 min' in t, t)
        say(f'{view}: Maths list no overflow', not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
        await page.screenshot(path=f'{SS}/{view}_maths.jpeg', quality=30, full_page=False)
        t = await facts(page, 'Chemistry', 'TEST_C2')
        say(f'{view}: Chemistry chapter 2 (13 sawaal) shows 21 min', '21 min' in t, t)
        await page.goto(BASE + '/sets/TEST_C1')
        d = page.get_by_test_id('set-duration'); await d.wait_for(timeout=30000)
        say(f'{view}: paper page Chemistry 25 sawaal = 40 Minutes', (await d.inner_text()).strip() == '40', await d.inner_text())
        await page.screenshot(path=f'{SS}/{view}_paper.jpeg', quality=30, full_page=False)
        say(f'{view}: no console errors', not logs, (logs[:3], every[:6]))
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for view in sys.argv[1:] or ['desk', 'mob']:
            try:
                await walk(pw, view)
            except Exception as e:  # noqa: BLE001
                say(f'{view}: walk finished without exception', False, repr(e)[:400])
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')

asyncio.run(main())
