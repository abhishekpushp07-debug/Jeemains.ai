"""TEST-ONLY (T1, 5 Dec): DARK theme pictures of the new pockets (JEE Main hub, AITS series, Misfire chapter sheet) at 390 px on
tests/analysis_bridge196.py. Run: LOOK_SCRIPT=tests/ui_dark_t1.py bash /root/p2/solo.sh bash tests/runners/look_d0.sh
"""
import asyncio
import os
import sys
from pathlib import Path

os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge260'); os.environ.setdefault('BRIDGE_PORT', '8783')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, BASE  # noqa: E402

SS = '/app/.screenshots/t1_dark'; os.makedirs(SS, exist_ok=True)


async def main():
    async with async_playwright() as pw:
        br, page, bad, logs = await open_as(pw, 'hero', 'mob')
        await page.context.add_init_script("try{localStorage.setItem('jeelive-theme','dark')}catch(e){}")
        try:
            for name, url in (('hub', '/exams/jee-main'), ('aits', '/series/all-india-jee'), ('misfire', '/misfire')):
                await page.goto(BASE + url); await page.wait_for_timeout(4500)
                print(name, 'html class', await page.evaluate('document.documentElement.className'), flush=True)
                await page.screenshot(path=f'{SS}/{name}.jpg', quality=40, type='jpeg', full_page=True)
            t = page.locator('[data-testid="misfire-chapter-filter"]')
            if await t.count():
                await t.click(); await page.wait_for_timeout(1000)
                await page.screenshot(path=f'{SS}/misfire_sheet.jpg', quality=40, type='jpeg')
            await page.goto(BASE + '/high-chance'); await page.wait_for_timeout(4000)
            await page.screenshot(path=f'{SS}/hc.jpg', quality=40, type='jpeg', full_page=True)
            print('page errors', [l for l in logs if 'PAGEERROR' in l], flush=True)
        finally:
            await br.close()

asyncio.run(main())
