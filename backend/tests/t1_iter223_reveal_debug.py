# Debug: reveal (after-answer) picture zoom: close by single click, reopen, double-click. Usage: python3 t1_iter223_reveal_debug.py WxH
import asyncio, sys, json
sys.argv = [sys.argv[0], "solo", sys.argv[1] if len(sys.argv) > 1 else "340x720", "morphology-of-flowering-plants"]
import importlib.util
src = open("/app/backend/tests/t1_iter223_zoom_ui.py").read().split("async def main():")[0]
g = {}; exec(src, g)
from playwright.async_api import async_playwright
W, H = g["W"], g["H"]; T = "rf-feedback-reveal-big"; P = "rf-feedback-reveal"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); page = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        await g["start"](page, "neet")
        await page.click('[data-testid="rf-start-button"]', force=True); await page.wait_for_timeout(2000)
        await page.click('[data-testid="rf-scope-tab-botany"]', force=True); await page.wait_for_timeout(800)
        await page.click('[data-testid="rf-scope-chapter-morphology-of-flowering-plants"]', force=True); await page.wait_for_timeout(300)
        await page.click('[data-testid="rf-scope-done"]', force=True); await page.wait_for_selector('[data-testid="rf-card"]', timeout=25000)
        for n in range(25):
            await page.wait_for_timeout(1200)
            if not await page.is_visible('[data-testid="rf-feedback"]'):
                await page.click(f'[data-testid="rf-option-{n % 4}"]', force=True); await page.wait_for_timeout(900)
            if await page.query_selector(f'[data-testid="{P}-open"]'): break
            await page.click('[data-testid="rf-next-button"]', force=True)
        await page.locator(f'[data-testid="{P}-open"]').scroll_into_view_if_needed()
        for step in range(3):
            await page.click(f'[data-testid="{P}-open"]', force=True); await page.wait_for_timeout(1500)
            vis = await page.is_visible(f'[data-testid="{T}"]'); gg = await page.evaluate(g["GEOM"], T)
            print("open", step, vis, gg["paper"])
            await page.screenshot(path=f"/tmp/z223_rev_open{step}.jpg", quality=40, type="jpeg")
            if not vis: continue
            pb = gg["paper"]; cx, cy = pb[0] + pb[2] / 2, pb[1] + pb[3] / 2
            if step == 0:
                await page.mouse.click(cx, cy); await page.wait_for_timeout(1200); print("single click closes", not await page.is_visible(f'[data-testid="{T}"]'))
            else:
                await page.mouse.dblclick(cx, cy); await page.wait_for_timeout(1000)
                g2 = await page.evaluate(g["GEOM"], T); print("after dbl", await page.is_visible(f'[data-testid="{T}"]'), g2["scale"], g2["tx"], g2["ty"])
                await page.screenshot(path=f"/tmp/z223_rev_dbl{step}.jpg", quality=40, type="jpeg")
                if await page.is_visible(f'[data-testid="{T}"]'):
                    await page.mouse.move(cx, cy); await page.mouse.down()
                    for k in range(1, 21): await page.mouse.move(cx + k * 30, cy + k * 30)
                    await page.mouse.up(); await page.wait_for_timeout(700)
                    g4 = await page.evaluate(g["GEOM"], T); print("drag", g4["tx"], g4["ty"])
                    await page.click(f'[data-testid="{T}-close"]', force=True); await page.wait_for_timeout(800)
                print("card still feedback", await page.is_visible('[data-testid="rf-feedback"]'))
        await b.close()
asyncio.run(main())
