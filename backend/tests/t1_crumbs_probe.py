"""TEST-ONLY (T1): measure breadcrumb vs sticky header on iPhone 390 for PYQ pages and the existing hub (fresh load, scrollY=0)."""
import asyncio, sys
from playwright.async_api import async_playwright

BASE = sys.argv[1]
IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'


async def main():
    async with async_playwright() as pw:
        for kind in ('webkit', 'chromium'):
            br = await getattr(pw, kind).launch()
            ctx = await br.new_context(viewport={'width': 390, 'height': 844}, user_agent=IPHONE, is_mobile=True, has_touch=True)
            page = await ctx.new_page()
            for path, tid in (('/jee-main/pyq/2025-jan-22-shift-1/q3', 'pyq-question-page'), ('/jee-main/pyq/2025-jan-22-shift-1', 'pyq-paper-page'),
                              ('/jee-main/pyq', 'seo-page'), ('/jee-main/free-mock-tests', 'seo-page')):
                await page.goto(BASE + path, wait_until='networkidle')
                await page.get_by_test_id(tid).wait_for(timeout=30000)
                await page.wait_for_timeout(600)
                m = await page.evaluate("""() => { const h = document.querySelector('header.site-header, header'); const c = document.querySelector('[data-testid] .seo-crumbs, .seo-crumbs');
                  const hr = h && h.getBoundingClientRect(), cr = c && c.getBoundingClientRect();
                  return {scrollY: scrollY, header: hr && [Math.round(hr.top), Math.round(hr.bottom), getComputedStyle(h).position], crumbs: cr && [Math.round(cr.top), Math.round(cr.bottom)],
                          crumbsWrap: c && getComputedStyle(c.querySelector('ol')).flexWrap, crumbsScrollW: c && c.scrollWidth, crumbsW: c && c.clientWidth}; }""")
                print(kind, path, m)
                if kind == 'webkit' and path.endswith('q3'):
                    await page.screenshot(path='/root/p2/t1_iphone_q3_top.png', quality=40, type='jpeg')
            await br.close()

asyncio.run(main())
