# Touch (CDP) check of PictureZoom: double-tap, pan clamp, pinch 1x..4x, single tap close. Usage: python3 t1_iter222_zoom_touch.py WxH
import asyncio, sys, os
from dotenv import load_dotenv
from playwright.async_api import async_playwright
load_dotenv("/app/frontend/.env"); BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
W, H = (int(x) for x in sys.argv[1].split("x"))
src = open("/app/backend/tests/t1_iter222_zoom_ui.py").read(); GEOM = src.split('GEOM = """')[1].split('"""')[0]
T = "rf-card-diagram-big"

async def touch(cdp, kind, pts):
    await cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [{"x": x, "y": y, "id": i} for i, (x, y) in enumerate(pts)]})

async def tap(cdp, x, y):
    await touch(cdp, "touchStart", [(x, y)]); await asyncio.sleep(0.05); await touch(cdp, "touchEnd", [])

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); ctx = await b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2, has_touch=True, is_mobile=True)
        page = await ctx.new_page(); cdp = await ctx.new_cdp_session(page)
        await page.goto(BASE); await page.wait_for_timeout(5000)
        await page.click('[data-testid="wc-exam-neet"]', force=True); await page.wait_for_timeout(1200)
        if await page.is_visible('[data-testid="wc-class-11"]'): await page.click('[data-testid="wc-class-11"]', force=True)
        await page.click('[data-testid="wc-choose-save"]', force=True); await page.wait_for_timeout(3000)
        await page.click('[data-testid="entry-quiz-card"]', force=True); await page.wait_for_timeout(5000)
        if await page.is_visible('[data-testid="rf-daily-popup-exit"]'): await page.click('[data-testid="rf-daily-popup-exit"]', force=True); await page.wait_for_timeout(600)
        await page.click('[data-testid="rf-start-button"]', force=True); await page.wait_for_timeout(2000)
        await page.click('[data-testid="rf-scope-tab-botany"]', force=True); await page.wait_for_timeout(800)
        await page.click('[data-testid="rf-scope-chapter-plant-kingdom"]', force=True); await page.wait_for_timeout(300)
        await page.click('[data-testid="rf-scope-done"]', force=True); await page.wait_for_selector('[data-testid="rf-card"]', timeout=25000)
        for n in range(10):
            await page.wait_for_timeout(1500)
            if await page.query_selector('[data-testid="rf-card-diagram-open"]'): break
            await page.click(f'[data-testid="rf-option-{n % 4}"]', force=True); await page.wait_for_timeout(700); await page.click('[data-testid="rf-next-button"]', force=True)
        ob = await page.locator('[data-testid="rf-card-diagram-open"]').bounding_box()
        await tap(cdp, ob["x"] + ob["width"] / 2, ob["y"] + ob["height"] / 2); await page.wait_for_timeout(1500)
        print("opened by touch tap:", await page.is_visible(f'[data-testid="{T}"]'))
        g = await page.evaluate(GEOM, T); pb = g["paper"]; cx, cy = pb[0] + pb[2] / 2, pb[1] + pb[3] / 2; print("paper", pb, "stage", g["stage"])
        # single tap at 1x
        await tap(cdp, cx, cy); await page.wait_for_timeout(1200); print("single touch tap at 1x closes:", not await page.is_visible(f'[data-testid="{T}"]'))
        if not await page.is_visible(f'[data-testid="{T}"]'):
            await tap(cdp, ob["x"] + ob["width"] / 2, ob["y"] + ob["height"] / 2); await page.wait_for_timeout(1500)
        # double tap centre
        await tap(cdp, cx, cy); await asyncio.sleep(0.12); await tap(cdp, cx, cy); await page.wait_for_timeout(900)
        g1 = await page.evaluate(GEOM, T); print("double-tap centre ->", g1["scale"], g1["tx"], g1["ty"], "open", g1["stage"] is not None)
        # pan by touch
        await touch(cdp, "touchStart", [(cx, cy)])
        for k in range(1, 21): await touch(cdp, "touchMove", [(cx + k * 5, cy + k * 3)]); await asyncio.sleep(0.016)
        await touch(cdp, "touchEnd", []); await page.wait_for_timeout(600)
        g2 = await page.evaluate(GEOM, T); print("touch pan +100,+60 ->", g2["tx"], g2["ty"])
        await touch(cdp, "touchStart", [(cx, cy)])
        for k in range(1, 41): await touch(cdp, "touchMove", [(cx + k * 25, cy + k * 25)]); await asyncio.sleep(0.016)
        await touch(cdp, "touchEnd", []); await page.wait_for_timeout(600)
        g3 = await page.evaluate(GEOM, T); print("touch pan +1000 ->", g3["tx"], g3["ty"], "room", round((pb[2] - 8) * .75), round((pb[3] - 8) * .75))
        # double tap back to 1
        await tap(cdp, cx, cy); await asyncio.sleep(0.12); await tap(cdp, cx, cy); await page.wait_for_timeout(900)
        g4 = await page.evaluate(GEOM, T); print("double-tap again ->", g4["scale"], g4["tx"], g4["ty"])
        # pinch out wide
        await touch(cdp, "touchStart", [(cx - 20, cy), (cx + 20, cy)])
        for k in range(1, 31): await touch(cdp, "touchMove", [(cx - 20 - k * 8, cy), (cx + 20 + k * 8, cy)]); await asyncio.sleep(0.016)
        g5m = await page.evaluate(GEOM, T)
        await touch(cdp, "touchEnd", []); await page.wait_for_timeout(700)
        g5 = await page.evaluate(GEOM, T); print("pinch out x13 -> during", g5m["scale"], "after", g5["scale"], g5["tx"], g5["ty"])
        # pinch in hard
        await touch(cdp, "touchStart", [(cx - 150, cy), (cx + 150, cy)])
        for k in range(1, 31): await touch(cdp, "touchMove", [(cx - 150 + k * 4.8, cy), (cx + 150 - k * 4.8, cy)]); await asyncio.sleep(0.016)
        g6m = await page.evaluate(GEOM, T)
        await touch(cdp, "touchEnd", []); await page.wait_for_timeout(700)
        g6 = await page.evaluate(GEOM, T); print("pinch in -> during", g6m["scale"], "after", g6["scale"], g6["tx"], g6["ty"])
        await page.screenshot(path=f"/tmp/z222_touch_{W}.jpg", quality=40, type="jpeg")
        await b.close()
asyncio.run(main())
