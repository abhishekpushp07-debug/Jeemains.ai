# T1 iteration 219: solo one-per-row reveal: option text box width/height and line count before vs after reveal; tick slot 20 px; screenshots.
import asyncio, os, sys, json
from dotenv import load_dotenv
from playwright.async_api import async_playwright
load_dotenv("/app/frontend/.env"); BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
W, H = (int(x) for x in sys.argv[1].split("x")); TAB, CH = sys.argv[2].split(":"); N = int(sys.argv[3])
M = """() => [0,1,2,3].map(k => { const t = document.querySelector(`[data-testid="rf-option-text-${k}"]`); if (!t) return null; const b = t.getBoundingClientRect();
  const o = document.querySelector(`[data-testid="rf-option-${k}"]`); const slot = o.lastElementChild.getBoundingClientRect(); const lh = parseFloat(getComputedStyle(t.querySelector('div,span') || t).lineHeight) || 20;
  return { w: Math.round(b.width), h: Math.round(b.height), lines: Math.round(b.height / lh), slotW: Math.round(slot.width), optH: Math.round(o.getBoundingClientRect().height), len: t.innerText.length }; })"""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); page = await b.new_page(viewport={"width": W, "height": H})
        errs = []; page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(BASE); await page.wait_for_timeout(5000)
        await page.click('[data-testid="wc-exam-neet"]', force=True); await page.wait_for_timeout(1200)
        await page.click('[data-testid="wc-class-11"]', force=True); await page.click('[data-testid="wc-choose-save"]', force=True); await page.wait_for_timeout(3000)
        await page.click('[data-testid="entry-quiz-card"]', force=True); await page.wait_for_timeout(5000)
        if await page.is_visible('[data-testid="rf-daily-popup-exit"]'): await page.click('[data-testid="rf-daily-popup-exit"]', force=True); await page.wait_for_timeout(600)
        await page.click('[data-testid="rf-start-button"]', force=True); await page.wait_for_timeout(2000)
        await page.click(f'[data-testid="rf-scope-tab-{TAB}"]', force=True); await page.wait_for_timeout(800)
        await page.click(f'[data-testid="rf-scope-chapter-{CH}"]', force=True); await page.wait_for_timeout(300)
        await page.click('[data-testid="rf-scope-done"]', force=True); await page.wait_for_selector('[data-testid="rf-card"]', timeout=25000)
        rows = reflow = shots = 0
        for n in range(N):
            await page.wait_for_timeout(1800); pre = await page.evaluate(M)
            grid = len({(x or {}).get("w") for x in pre}) == 1 and pre[0] and pre[0]["w"] < (W - 64) / 2
            await page.click('[data-testid="rf-option-1"]', force=True); await page.wait_for_timeout(700); post = await page.evaluate(M)
            if not grid and pre[0]:
                rows += 1
                d = [(k, pre[k], post[k]) for k in range(4) if pre[k] and (pre[k]["w"] != post[k]["w"] or pre[k]["h"] != post[k]["h"])]
                if d: reflow += 1; print("REFLOW", n, d)
                if shots < 2 and max(x["len"] for x in pre if x) > 40:
                    await page.screenshot(path=f"/tmp/row219_{W}_{shots}.jpg", quality=40); shots += 1
                    print("SHOT", shots - 1, json.dumps(post))
            lab = await page.inner_text('[data-testid="rf-next-button"]'); await page.click('[data-testid="rf-next-button"]', force=True)
            if "Finish" in lab: break
        print("one-per-row cards", rows, "reflowed", reflow, "slot widths", sorted({x["slotW"] for x in post if x}), "PAGE ERRORS", errs)
        await b.close()
asyncio.run(main())
