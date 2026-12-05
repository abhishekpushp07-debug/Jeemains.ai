"""TEST-ONLY probe (T1 332): the two ui_analysis2_t1 failures. Waterfall x ticks at 390 px, and two fast "Pichhla" clicks at 1920 px,
each with and without the new Report card (hidden by CSS) to see if the card is the cause. Bridge 8783 (disposable DB)."""
import asyncio, os, sys
from pathlib import Path
os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge260'); os.environ.setdefault('BRIDGE_PORT', '8783')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, BASE, B  # noqa: E402
TICKS = "() => [...document.querySelectorAll('[data-testid=a2-potential-waterfall] .recharts-xAxis text, [data-testid=a2-potential-waterfall] .xAxis text')].map(t => t.textContent)"


async def main():
    async with async_playwright() as pw:
        for hide in (False, True):
            br, page, bad, logs = await open_as(pw, 'hero', 'mob')
            if hide: await page.add_init_script("addEventListener('DOMContentLoaded', () => { const s = document.createElement('style'); s.textContent = '.a2-report{display:none !important}'; document.head.appendChild(s); })")
            await page.goto(f"{BASE}/results/{B['hero_attempt']}?a=potential"); await page.wait_for_timeout(5000)
            w = page.locator('[data-testid=a2-potential-waterfall]'); await w.scroll_into_view_if_needed(); await page.wait_for_timeout(1500)
            t1 = await page.evaluate(TICKS)
            await page.wait_for_timeout(3000); t2 = await page.evaluate(TICKS)
            svg = await page.evaluate("() => { const s = document.querySelector('[data-testid=a2-potential-waterfall] svg'); return s ? [s.getAttribute('width'), s.querySelectorAll('text').length, [...s.querySelectorAll('g')].map(g=>g.getAttribute('class')).filter(Boolean).slice(0,12)] : null; }")
            print('hide report' if hide else 'with report', 'mob waterfall ticks', t1, t2, svg)
            await page.screenshot(path=f'/app/.screenshots/t1_332/probe_wf_{hide}.jpg', quality=40, type='jpeg')
            await br.close()
            br, page, bad, logs = await open_as(pw, 'hero', 'desk')
            if hide: await page.add_init_script("addEventListener('DOMContentLoaded', () => { const s = document.createElement('style'); s.textContent = '.a2-report{display:none !important}'; document.head.appendChild(s); })")
            await page.goto(f"{BASE}/results/{B['hero_attempt']}"); await page.wait_for_selector('[data-testid=a2-nav-time]', timeout=45000); await page.wait_for_timeout(2000)
            res = []
            for _ in range(3):
                await page.click('[data-testid=a2-nav-time]'); await page.wait_for_timeout(700)
                await page.click('[data-testid=a2-next-section]'); await page.wait_for_timeout(500)
                b1 = await page.locator('[data-testid=a2-prev-section]').bounding_box(); y1 = await page.evaluate('scrollY')
                await page.click('[data-testid=a2-prev-section]')
                b2 = await page.locator('[data-testid=a2-prev-section]').bounding_box(); y2 = await page.evaluate('scrollY')
                await page.click('[data-testid=a2-prev-section]'); await page.wait_for_timeout(600)
                res.append((page.url.split('?')[-1], int(b1['y']), int(y1), int(b2['y']), int(y2)))
            print('hide report' if hide else 'with report', 'desk prev x2', res)
            await br.close()


asyncio.run(main())
