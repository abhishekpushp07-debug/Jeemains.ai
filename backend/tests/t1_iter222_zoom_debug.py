# Debug: drag variants after double-click zoom + letters on picture cards (guest, NEET Plant Kingdom)
import asyncio, sys, json
sys.path.insert(0, "/app/backend/tests")
import importlib.util
spec = importlib.util.spec_from_file_location("z", "/app/backend/tests/t1_iter222_zoom_ui.py")
from playwright.async_api import async_playwright
import os
from dotenv import load_dotenv
load_dotenv("/app/frontend/.env"); BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
W, H = (int(x) for x in sys.argv[1].split("x"))
src = open("/app/backend/tests/t1_iter222_zoom_ui.py").read()
GEOM = src.split('GEOM = """')[1].split('"""')[0]

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); page = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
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
        T = "rf-card-diagram-big"; dragged = False; lettered = 0
        for n in range(20):
            await page.wait_for_timeout(1500)
            if await page.query_selector('[data-testid="rf-card-diagram-open"]'):
                tgt = await page.evaluate("() => document.querySelector('[data-testid=\"rf-card-diagram-target\"]')?.innerText || ''")
                await page.click('[data-testid="rf-card-diagram-open"]', force=True); await page.wait_for_selector(f'[data-testid="{T}"]'); await page.wait_for_timeout(1500)
                g = await page.evaluate(GEOM, T); print("card", n, "target", tgt, "stage", g["stage"], "paper", g["paper"], "letters", g["letters"], g["circles"], "bg", g["bg"])
                if g["letters"] and lettered < 1:
                    await page.screenshot(path=f"/tmp/z222_letters_{W}.jpg", quality=40, type="jpeg"); lettered += 1
                if not dragged:
                    pb = g["paper"]; cx, cy = pb[0] + pb[2] / 2, pb[1] + pb[3] / 2
                    await page.mouse.dblclick(cx, cy); await page.wait_for_timeout(900)
                    g1 = await page.evaluate(GEOM, T); print(" zoom", g1["scale"], g1["tx"], g1["ty"])
                    await page.mouse.move(cx, cy); await page.mouse.down(); await page.mouse.move(cx + 60, cy + 30, steps=25); await page.mouse.up(); await page.wait_for_timeout(600)
                    g2 = await page.evaluate(GEOM, T); print(" drag steps=25 +60,+30 ->", g2["tx"], g2["ty"])
                    await page.mouse.move(cx, cy); await page.mouse.down(); await page.mouse.move(cx - 400, cy - 400, steps=40); await page.mouse.up(); await page.wait_for_timeout(600)
                    g3 = await page.evaluate(GEOM, T); print(" drag steps=40 -400,-400 ->", g3["tx"], g3["ty"], "room", (pb[2]-8)*0.75, (pb[3]-8)*0.75)
                    await page.mouse.move(cx, cy); await page.mouse.down(); await page.mouse.move(cx + 800, cy + 800, steps=40); await page.mouse.up(); await page.wait_for_timeout(600)
                    g4 = await page.evaluate(GEOM, T); print(" drag steps=40 +800,+800 ->", g4["tx"], g4["ty"])
                    await page.screenshot(path=f"/tmp/z222_dragged_{W}.jpg", quality=40, type="jpeg")
                    # a single click after the drag: should NOT close (zoomed)
                    await page.mouse.click(cx, cy); await page.wait_for_timeout(1000); print(" open after click while zoomed:", await page.is_visible(f'[data-testid="{T}"]'))
                    dragged = True
                if await page.is_visible(f'[data-testid="{T}-close"]'): await page.click(f'[data-testid="{T}-close"]', force=True); await page.wait_for_timeout(500)
            if not await page.is_visible('[data-testid="rf-feedback"]'):
                await page.click(f'[data-testid="rf-option-{n % 4}"]', force=True); await page.wait_for_timeout(800)
            ro = await page.query_selector('[data-testid="rf-feedback-reveal-open"]')
            if ro: print(" reveal present on card", n)
            if lettered and dragged and n > 12: break
            await page.click('[data-testid="rf-next-button"]', force=True)
        await b.close()
asyncio.run(main())
