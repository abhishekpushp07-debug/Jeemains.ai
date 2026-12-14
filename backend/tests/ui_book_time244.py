"""TEST-ONLY iteration 244 UI walk: owner's Chapter Book page shows the per-chapter time range for a JEE Main book.
Run: BRIDGE_OUT=/tmp/uibridge244b BRIDGE_PORT=8786 python tests/ui_book_time244.py desk mob
"""
import asyncio, json, os, sys
os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge244b'); os.environ.setdefault('BRIDGE_PORT', '8786')
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, BASE, say, RESULT, OVERFLOW  # noqa: E402

SS = '/app/.screenshots/ui244'; os.makedirs(SS, exist_ok=True)
BOOK = json.load(open('/tmp/uibridge244b/bridge.json'))['book']


async def walk(pw, view):
    br, page, bad, logs = await open_as(pw, 'owner', view)
    await page.route('https://tribeapp.pro/**', lambda route: route.fulfill(status=204, body=''))  # never the real collector
    try:
        await page.goto(BASE + '/studio/chapter-books/' + BOOK)
        el = page.get_by_test_id('chapter-book-marking'); await el.wait_for(timeout=30000)
        t = (await el.inner_text()).strip()
        say(f'{view}: book line shows 39\u2013180 min (each chapter its own time)', '39\u2013180 min' in t, t)
        rows = [(await page.get_by_test_id(f'chapter-facts-{n}').inner_text()).strip() for n in (1, 2, 3)]
        say(f'{view}: chapters 120 / 39 / 180 minutes', [r.split(' \u00b7 ')[1] for r in rows] == ['120 minutes', '39 minutes', '180 minutes'], rows)
        say(f'{view}: no overflow', not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
        await page.screenshot(path=f'{SS}/{view}_book.jpeg', quality=30, full_page=False)
        say(f'{view}: no console errors', not logs, (logs[:3], bad[:4]))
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
