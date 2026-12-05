"""TEST-ONLY E0 (5 Dec): PICTURES ONLY. JEE Main hub, High chance (+ its count sheet), All India Series and Misfire (+ chapter
filter) at 390 px, to lay beside the owner's app shots of 5 Dec (/root/p2/appui3). /api goes to tests/analysis_bridge196.py
(a signed-in student in a disposable DB). Run: tests/runners/look_d0.sh with LOOK_SCRIPT=tests/ui_look_e0.py
"""
import asyncio
import os
import sys
from pathlib import Path

os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge260'); os.environ.setdefault('BRIDGE_PORT', '8783')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, BASE  # noqa: E402

SS = os.environ.get('E0_OUT', '/app/.screenshots/e0'); os.makedirs(SS, exist_ok=True)
VIEW = os.environ.get('E0_VIEW', 'mob')


async def main():
    async with async_playwright() as pw:
        br, page, bad, logs = await open_as(pw, 'hero', VIEW)

        async def shot(name, full=False):
            await page.wait_for_timeout(700)
            await page.screenshot(path=f'{SS}/{VIEW}_{name}.jpg', quality=50, type='jpeg', full_page=full); print('shot', name, flush=True)

        async def tap(testid):
            el = page.locator(f'[data-testid="{testid}"]').first
            if await el.count():
                await el.click(); await page.wait_for_timeout(1200); return True
            print('missing', testid, flush=True); return False
        try:
            await page.goto(BASE + '/exams/jee-main'); await page.wait_for_timeout(3500); await shot('jee_hub', True)
            await page.goto(BASE + '/high-chance'); await page.wait_for_timeout(4000); await shot('hc', True)
            if await tap('hc-all-go'): await shot('hc_sheet')
            await page.goto(BASE + '/series/all-india-jee'); await page.wait_for_timeout(5000); await shot('aits', True)
            await page.goto(BASE + '/misfire'); await page.wait_for_timeout(4000); await shot('misfire', True)
            if await tap('misfire-chapter-filter'): await shot('misfire_chapters')
        except Exception as e:  # noqa: BLE001
            print('ERROR', repr(e)[:400], flush=True)
        print('bad', bad[:8], 'logs', logs[:4], flush=True)
        await br.close()


if __name__ == '__main__':
    asyncio.run(main())
