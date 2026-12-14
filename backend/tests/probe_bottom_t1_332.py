"""TEST-ONLY probe (T1 332): what is under the dark Score 200 pages at the very bottom on a phone (light theme), bridge 8783."""
import asyncio, os, sys
from pathlib import Path
os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge260'); os.environ.setdefault('BRIDGE_PORT', '8783')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, BASE  # noqa: E402


async def main():
    async with async_playwright() as pw:
        for size in ('mob', 'desk'):
            br, page, bad, logs = await open_as(pw, 'hero', size)
            for p in ('/score-200', '/score-200/bloodline', '/exams/bitsat'):
                await page.goto(BASE + p); await page.wait_for_timeout(3500)
                await page.evaluate('scrollTo(0, document.documentElement.scrollHeight)'); await page.wait_for_timeout(800)
                info = await page.evaluate("""() => { const h = document.documentElement.scrollHeight, root = document.querySelector('.s2-hub, .s2-page, [class*=s2-series], .xb-bitsat, main');
                  const r = root && root.getBoundingClientRect(); return {scrollH: h, innerH: innerHeight, rootBottom: r && Math.round(r.bottom + scrollY), rootCls: root && root.className.toString().slice(0,50), body: getComputedStyle(document.body).backgroundColor,
                  under: [...document.elementsFromPoint(innerWidth/2, innerHeight - 100)].slice(0,4).map(e => e.tagName + '.' + e.className.toString().slice(0,30))}; }""")
                print(size, p, info)
                await page.screenshot(path=f"/app/.screenshots/t1_332/bottom_{size}_{p.strip('/').replace('/', '_')}.jpg", quality=40, type='jpeg')
            await br.close()


asyncio.run(main())
