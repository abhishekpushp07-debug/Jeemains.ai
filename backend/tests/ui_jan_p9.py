"""TEST-ONLY plan12 phase 9 (4 Dec) browser walk on the isolated bridge (tests/abh_bridge1c5.py, 127.0.0.1:8807): Matched > January din
shows the three before-session checks from the existing Yaad door (2025 / 2026 PYQs in the database), the four shift-day steps, each "Kholo" opens its tab, and
nothing on the card starts AI or flips a switch. Desk, 390 px and 340 px. Run via tests/runners/jan_ui_p9.sh
"""
import asyncio
import os
import sys
import uuid
from pathlib import Path

os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge1c5'); os.environ.setdefault('BRIDGE_PORT', '8807')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import ui_cut210 as U  # noqa: E402
from ui_cut210 import BASE, RESULT, overflow, say  # noqa: E402
from ui_hc_t1_311 import open_as  # noqa: E402

U.SIZES.update({'m390': (390, 844), 'm340': (340, 740)})
SS = '/app/.screenshots/jan_p9'; os.makedirs(SS, exist_ok=True)


async def walk(pw, size):
    br, page, bad, logs = await open_as(pw, 'owner', size)
    sent = []
    page.on('request', lambda r: sent.append((r.method, r.url)) if '/api/' in r.url and r.method != 'GET' else None)
    try:
        await page.goto(BASE + '/super-admin/matched?tab=january')
        await page.get_by_test_id('matched-january').wait_for(timeout=30000)
        y = await page.get_by_test_id('jan-yaad-read-detail').inner_text()
        say(f'{size}: Yaad read count shown as read / cards ({y[:50]})', ' / ' in y and 'cards' in y)
        st = await page.get_by_test_id('jan-yaad-on-state').inner_text()
        say(f'{size}: Yaad switch state shown ({st})', st in ('Ho gaya', 'Abhi baaki'))
        py = await page.get_by_test_id('jan-pyq-state').inner_text()
        say(f'{size}: the 2025 / 2026 PYQs are in the database ({py})', py == 'Ho gaya'
            and 'PYQ cards' in await page.get_by_test_id('jan-pyq-detail').inner_text())
        say(f'{size}: four shift-day steps', await page.locator('[data-testid="jan-steps"] li').count() == 4)
        reals = await page.get_by_test_id('jan-reals').inner_text()
        say(f'{size}: real-paper line ({reals[:60]})', 'ho gaye' in reals and 'line mein' in reals and 'ruke' in reals)
        await page.screenshot(path=f'{SS}/{size}.jpeg', quality=40, type='jpeg', full_page=True)
        await overflow(page, f'{size} january')
        for tab, test in (('papers', 'matched-tab-papers'), ('bank', 'matched-tab-bank'), ('review', 'matched-tab-review'), ('students', 'matched-tab-students')):
            await page.goto(BASE + '/super-admin/matched?tab=january')
            await page.get_by_test_id('jan-go-' + tab).wait_for(timeout=20000)
            await page.get_by_test_id('jan-go-' + tab).click()
            await page.wait_for_timeout(500)
            say(f'{size}: "Kholo" opens {tab}', ('tab=' + tab) in page.url and 'is-on' in (await page.get_by_test_id(test).get_attribute('class') or ''))
        say(f'{size}: the card sent no change (no POST / PUT / DELETE)', not sent, sent[:3])
        say(f'{size}: no failed calls or page errors', not [b for b in bad if b[0] >= 500] and not [x for x in logs if 'PAGEERROR' in x], (bad[:5], logs[:3]))
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for size in ('desk', 'm390', 'm340'):
            await walk(pw, size)
    f = [n for n, ok in RESULT if not ok]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}', uuid.uuid4().hex[:4])


if __name__ == '__main__':
    asyncio.run(main())
