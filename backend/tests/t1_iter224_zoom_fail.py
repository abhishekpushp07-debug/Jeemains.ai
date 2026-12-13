# Iter224 item 3: a picture that fails to load INSIDE the zoom shows "did not load. Close it and try again." and no dead retry.
# Forces failure: thumbnail loads normally, then picture requests are aborted (cache off) and, if the zoom image still loads
# from memory, its <img> src is swapped to a dead URL. Usage: python3 t1_iter224_zoom_fail.py WxH
import asyncio, sys
sys.argv = [sys.argv[0], "solo", sys.argv[1] if len(sys.argv) > 1 else "390x844"]
src = open("/app/backend/tests/t1_iter223_zoom_ui.py").read().split("async def main():")[0]; g = {}; exec(src, g)
from playwright.async_api import async_playwright
W, H = g["W"], g["H"]; T = "rf-card-diagram-big"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); page = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        errs = []; page.on("pageerror", lambda e: errs.append(str(e)))
        await g["start"](page, "neet")
        await page.click('[data-testid="rf-start-button"]', force=True); await page.wait_for_timeout(2000)
        await page.click('[data-testid="rf-scope-tab-botany"]', force=True); await page.wait_for_timeout(800)
        await page.click('[data-testid="rf-scope-chapter-plant-kingdom"]', force=True); await page.wait_for_timeout(300)
        await page.click('[data-testid="rf-scope-done"]', force=True); await page.wait_for_selector('[data-testid="rf-card"]', timeout=25000)
        for n in range(10):
            await page.wait_for_timeout(1500)
            if await page.query_selector('[data-testid="rf-card-diagram-open"]'): break
            await page.click(f'[data-testid="rf-option-{n % 4}"]', force=True); await page.wait_for_timeout(700); await page.click('[data-testid="rf-next-button"]', force=True)
        await page.wait_for_timeout(1500)
        cdp = await page.context.new_cdp_session(page); await cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
        await page.route("**/api/rf/pictures/**", lambda r: r.abort())
        await page.click('[data-testid="rf-card-diagram-open"]', force=True); await page.wait_for_selector(f'[data-testid="{T}"]')
        await page.wait_for_timeout(2500)
        txt = await page.inner_text(f'[data-testid="{T}"]')
        swapped = False
        if "did not load" not in txt:
            await page.evaluate("""(T) => { const im = document.querySelector(`[data-testid="${T}-image"] img`) || document.querySelector(`[data-testid="${T}-image"]`);
              if (im && im.tagName === 'IMG') im.src = location.origin + '/api/rf/pictures/__dead__?v=x'; }""", T)
            swapped = True; await page.wait_for_timeout(2500); txt = await page.inner_text(f'[data-testid="{T}"]')
        print("forced by", "src swap" if swapped else "route abort", "| message:", repr(txt.strip()))
        print("PASS message" if "did not load" in txt and "Close it and try again" in txt else "FAIL message")
        retry = await page.query_selector(f'[data-testid="{T}-retry"]'); print("PASS no dead retry button" if not retry else "FAIL retry present")
        await page.screenshot(path=f"/tmp/z224_fail_{W}.jpg", quality=40, type="jpeg")
        await page.click(f'[data-testid="{T}-close"]', force=True); await page.wait_for_timeout(500)
        print("PASS X closes after failure" if not await page.is_visible(f'[data-testid="{T}"]') else "FAIL X")
        print("page errors:", errs[:3]); await b.close()
asyncio.run(main())
