# TEST-ONLY: element screenshots of suspected low-contrast items (iteration 369)
import asyncio, sys
sys.path.insert(0, '/app/tests')
from playwright.async_api import async_playwright
from p19_walk import ctx, go, AID
ITEMS = [('/home', '[data-testid=exam-home-ribbon-jee-main-jan-2027]'), ('/mission', '[data-testid=mission-card]'), (f'/results/{AID}', '[data-testid=a2-view-solutions]'),
         ('/series/all-india-jee', '[data-testid=today-marks-button]'), ('/rank', '.rk-tile')]


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for th in ('light', 'dark'):
            c, pg = await ctx(b, th, 390, False)
            for u, sel in ITEMS:
                await go(pg, u, 4000)
                el = pg.locator(sel).first
                try:
                    await el.scroll_into_view_if_needed(); await pg.wait_for_timeout(300)
                    info = await el.evaluate("e=>{const c=getComputedStyle(e);const inner=e.querySelector('.sh-red-body')||e;const ci=getComputedStyle(inner);return {bg:c.backgroundColor,img:c.backgroundImage.slice(0,140),ibg:ci.backgroundColor,iimg:ci.backgroundImage.slice(0,140),color:ci.color,text:e.innerText.slice(0,80)}}")
                    print(th, u, sel, info)
                    await el.screenshot(path=f"/tmp/p19s_{th}_{sel.strip('[].').split('=')[-1]}.jpg", quality=50, type='jpeg')
                except Exception as ex:
                    print(th, u, sel, 'ERR', str(ex)[:120])
            await c.close()
        await b.close()
asyncio.run(main())
