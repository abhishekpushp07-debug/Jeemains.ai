# Solo: does the after-answer (reveal) large picture stay open, or does the 5 s auto-advance close it? Usage: python3 t1_iter223_reveal_timer.py WxH
import asyncio, sys, re, time
sys.argv = [sys.argv[0], "solo", sys.argv[1] if len(sys.argv) > 1 else "390x844"]
src = open("/app/backend/tests/t1_iter223_zoom_ui.py").read().split("async def main():")[0]; g = {}; exec(src, g)
from playwright.async_api import async_playwright
W, H = g["W"], g["H"]; P = "rf-feedback-reveal"; T = P + "-big"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); page = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        await g["start"](page, "neet")
        await page.click('[data-testid="rf-start-button"]', force=True); await page.wait_for_timeout(2000)
        await page.click('[data-testid="rf-scope-tab-botany"]', force=True); await page.wait_for_timeout(800)
        await page.click('[data-testid="rf-scope-chapter-morphology-of-flowering-plants"]', force=True); await page.wait_for_timeout(300)
        await page.click('[data-testid="rf-scope-done"]', force=True); await page.wait_for_selector('[data-testid="rf-card"]', timeout=25000)
        for n in range(30):
            await page.wait_for_timeout(1000)
            await page.click(f'[data-testid="rf-option-{n % 4}"]', force=True); t0 = time.time()
            try: await page.wait_for_selector(f'[data-testid="{P}-open"]', timeout=900)
            except Exception: await page.click('[data-testid="rf-next-button"]', force=True); continue
            num0 = re.findall(r"\d+ / 30", await page.inner_text('[data-testid="rf-session-screen"]'))
            await page.click(f'[data-testid="{P}-open"]', force=True); await page.wait_for_selector(f'[data-testid="{T}"]')
            print(f"opened reveal big {time.time()-t0:.1f}s after answering, card {num0}")
            while await page.is_visible(f'[data-testid="{T}"]') and time.time() - t0 < 15: await page.wait_for_timeout(200)
            num1 = re.findall(r"\d+ / 30", await page.inner_text('[data-testid="rf-session-screen"]'))
            still = await page.is_visible('[data-testid="' + T + '"]')
            print(f"reveal big still open after 15s: {still}; closed at {time.time()-t0:.1f}s; card {num0} -> {num1}")
            await page.screenshot(path=f"/tmp/z223_revtimer_{W}.jpg", quality=40, type="jpeg"); break
        await b.close()
asyncio.run(main())
