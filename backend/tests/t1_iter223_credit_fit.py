# Long-credit fit in the large view: puts real long credits (from rf_cards) into the live <picture>-big-credit element and
# checks whether the licence (last " · " parts) is still visible with numberOfLines=4. Usage: python3 t1_iter223_credit_fit.py WxH
import asyncio, sys
sys.argv = [sys.argv[0], "solo", sys.argv[1] if len(sys.argv) > 1 else "340x720"]
src = open("/app/backend/tests/t1_iter223_zoom_ui.py").read().split("async def main():")[0]; g = {}; exec(src, g)
from playwright.async_api import async_playwright
W, H = g["W"], g["H"]; T = "rf-card-diagram-big"
CREDITS = {
 "len481": "This image is a work by Mercy . When reusing, please credit me as: Mercy from Wikimedia Commons . Iwould appreciate being notified if you use my work outside Wikimedia. Do not copy this image illegally by ignoring the terms of the license below, as it is not in the public domain. If you would like special permission to use, license, or purchase the image please contact me to negotiate terms. More of my work can be found in my personal gallery · CC BY-SA 3.0 · Wikimedia Commons",
 "len304": "García-Cárdenas, F.J., Drewery, J., López-González, P.J. 2019. Resurrection of the sea pen genus Ptilella Gray, 1870 and description of Ptilella grayi n. sp. from the NE Atlantic (Octocorallia: Pennatulacea). Scientia Marina . 83(3): 261-276. DOI: 10.3989/scimar.04845.26A · CC BY 4.0 · Wikimedia Commons",
 "len271": "Jeratthitikul E, Jiranuntskul P, Nakano T, Sutcharit C, Panha S (2020) Anew species of buffalo leech in the genus Hirudinaria Whitman, 1886 (Arhynchobdellida, Hirudinidae) from Thailand. ZooKeys 933: 1-14. doi.org/10.3897/zookeys.933.49314 · CC BY 4.0 · Wikimedia Commons",
 "len200": "A" * 0 + "Mariana Ruiz (LadyofHats), with later edits by several Wikimedia Commons contributors including Pancrat and others, from an original drawing in the public domain archive · Public domain · Wikimedia Commons",
}
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); page = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        await g["start"](page, "neet")
        await page.click('[data-testid="rf-start-button"]', force=True); await page.wait_for_timeout(2000)
        await page.click('[data-testid="rf-scope-tab-botany"]', force=True); await page.wait_for_timeout(800)
        await page.click('[data-testid="rf-scope-chapter-plant-kingdom"]', force=True); await page.wait_for_timeout(300)
        await page.click('[data-testid="rf-scope-done"]', force=True); await page.wait_for_selector('[data-testid="rf-card"]', timeout=25000)
        for n in range(10):
            await page.wait_for_timeout(1500)
            if await page.query_selector('[data-testid="rf-card-diagram-open"]'): break
            await page.click(f'[data-testid="rf-option-{n % 4}"]', force=True); await page.wait_for_timeout(700); await page.click('[data-testid="rf-next-button"]', force=True)
        await page.click('[data-testid="rf-card-diagram-open"]', force=True); await page.wait_for_selector(f'[data-testid="{T}-credit"]'); await page.wait_for_timeout(800)
        for k, txt in CREDITS.items():
            r = await page.evaluate("""([T, txt]) => { const c = document.querySelector(`[data-testid="${T}-credit"]`); c.innerText = txt; const b = c.getBoundingClientRect();
              const st = document.querySelector(`[data-testid="${T}"]`).getBoundingClientRect();
              return { h: Math.round(b.height), cut: c.scrollHeight > c.clientHeight + 1, bottom: Math.round(b.bottom), stageH: Math.round(st.height) }; }""", [T, txt])
            print(f"{W}x{H} {k}: credit h={r['h']} bottom={r['bottom']} licence cut={r['cut']} stageH={r['stageH']}")
            if k == "len304": await page.screenshot(path=f"/tmp/z223_credit_{W}.jpg", quality=40, type="jpeg")
        await b.close()
asyncio.run(main())
