"""TEST-ONLY D0 (5 Dec): PICTURES ONLY, nothing pressed but links. The website's Home, My Tests, a result, Score 200 and BITSAT at
390 px, to lay beside the owner's app screenshots of 5 Dec (/root/p2/appui). /api is routed to tests/analysis_bridge196.py
(a signed-in student in a disposable DB). Run: tests/runners/look_d0.sh  ->  /app/.screenshots/d0/*.jpg
"""
import asyncio
import os
import sys
from pathlib import Path

os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge260'); os.environ.setdefault('BRIDGE_PORT', '8783')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, BASE, B  # noqa: E402

SS = os.environ.get('D0_OUT', '/app/.screenshots/d0'); os.makedirs(SS, exist_ok=True)
TOP = "sel => { const e = document.querySelector(sel); if (e) scrollTo(0, e.getBoundingClientRect().top + scrollY - 76); return !!e; }"


async def main():
    async with async_playwright() as pw:
        br, page, bad, logs = await open_as(pw, 'hero', 'mob')

        async def shot(name, full=False):
            await page.wait_for_timeout(700)
            await page.screenshot(path=f'{SS}/{name}.jpg', quality=50, type='jpeg', full_page=full); print('shot', name, flush=True)
        try:
            await page.goto(BASE + '/home'); await page.wait_for_selector('[data-testid=home-for-you-rapid-fire]', timeout=45000)
            await page.wait_for_timeout(1500); await shot('home_full', True)
            if await page.evaluate(TOP, '[data-testid=home-misfire-card]'): await shot('home_misfire')
            await page.goto(BASE + '/profile'); await page.wait_for_timeout(3500); await shot('my_tests', True)
            await page.goto(BASE + '/profile?tab=completed'); await page.wait_for_timeout(3500); await shot('my_tests_done')
            await page.goto(f"{BASE}/results/{B['hero_attempt']}"); await page.wait_for_timeout(6000); await shot('result')
            if await page.evaluate(TOP, '[data-testid=a2-download-report]'): await shot('result_report')
            await shot('result_full', True)
            await page.goto(BASE + '/score-200'); await page.wait_for_timeout(3000); await shot('score200_hub', True)
            for s in ('bloodline', 'wingfire'):
                await page.goto(f'{BASE}/score-200/{s}'); await page.wait_for_timeout(3500); await shot('s2_' + s, True)
                print('ART', s, await page.evaluate("""() => [...document.querySelectorAll('[data-testid=s2-hero] svg.s2-art path')].map(p => Math.round(p.getBoundingClientRect().width))"""), flush=True)
                await page.evaluate('scrollTo(0,0)'); await page.locator('[data-testid=s2-hero]').screenshot(path=f'{SS}/hero_{s}.png')
            await page.goto(BASE + '/exams/bitsat'); await page.wait_for_timeout(3500); await shot('bitsat', True)
            await page.goto(BASE + '/exams/bitsat/results'); await page.wait_for_timeout(3500); await shot('bitsat_results', True)
            await page.goto(BASE + '/exams/jee-main'); await page.wait_for_timeout(3500); await shot('jee_main', True)
            await page.goto(BASE + '/misfire'); await page.wait_for_timeout(3500); await shot('misfire', True)
            await page.evaluate("document.documentElement.classList.remove('light'); document.documentElement.classList.add('dark')")
            await page.goto(BASE + '/profile?tab=completed'); await page.wait_for_timeout(300)
            await page.evaluate("document.documentElement.classList.remove('light'); document.documentElement.classList.add('dark')"); await page.wait_for_timeout(3000); await shot('my_tests_dark')
        except Exception as e:  # noqa: BLE001
            print('ERROR', str(e)[:300], flush=True)
        finally:
            print('bad', bad[:5], 'logs', logs[:3], flush=True)
            await br.close()


if __name__ == '__main__':
    asyncio.run(main())
