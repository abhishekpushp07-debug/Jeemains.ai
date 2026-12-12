# T1 iteration 218: measure the solo options box, the grid cell text width and real longest-word widths (canvas, option font) to check useOptionGrid's CHAR/CELL_CHROME estimate.
import asyncio, os, sys, json
from dotenv import load_dotenv
from playwright.async_api import async_playwright
load_dotenv("/app/frontend/.env"); BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
W, H = (int(x) for x in sys.argv[1].split("x")); TAB, CH = sys.argv[2].split(":"); N = int(sys.argv[3])
P = """() => { const q = s => document.querySelector(`[data-testid="${s}"]`); const o0 = q('rf-option-0'); if (!o0) return null;
 const box = o0.parentElement.getBoundingClientRect(); const t0 = q('rf-option-text-0'); const inner = t0.querySelector('div[dir], span') || t0; const cs = getComputedStyle(inner);
 const ctx = document.createElement('canvas').getContext('2d'); const opts = [0,1,2,3].map(k => q('rf-option-text-' + k)?.innerText.trim() || '');
 const words = opts.flatMap(o => o.split(/\\s+/)); const meas = sz => { ctx.font = `${cs.fontWeight} ${sz}px ${cs.fontFamily}`; return Math.max(...words.map(w => ctx.measureText(w).width)); };
 const longest = words.reduce((a, w) => w.length > a.length ? w : a, '');
 return { c: q('rf-card-counter')?.innerText, pic: !!q('rf-card-diagram'), opts, box: Math.round(box.width), optW: Math.round(o0.getBoundingClientRect().width), textW: Math.round(t0.getBoundingClientRect().width), fs: cs.fontSize, fam: cs.fontFamily.slice(0, 30), longest, lw12: Math.round(meas(12)), lw14: Math.round(meas(14)), lw16: Math.round(meas(16)), est: Math.round(longest.length * 0.56 * 12), estTextW: Math.round((box.width - 8) / 2 - 42) }; }"""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); page = await b.new_page(viewport={"width": W, "height": H})
        await page.goto(BASE); await page.wait_for_timeout(5000)
        await page.click('[data-testid="wc-exam-neet"]', force=True); await page.wait_for_timeout(1200)
        await page.click('[data-testid="wc-class-11"]', force=True); await page.click('[data-testid="wc-choose-save"]', force=True); await page.wait_for_timeout(3000)
        await page.click('[data-testid="entry-quiz-card"]', force=True); await page.wait_for_timeout(5000)
        if await page.is_visible('[data-testid="rf-daily-popup-exit"]'): await page.click('[data-testid="rf-daily-popup-exit"]', force=True); await page.wait_for_timeout(600)
        await page.click('[data-testid="rf-start-button"]', force=True); await page.wait_for_timeout(2000)
        await page.click(f'[data-testid="rf-scope-tab-{TAB}"]', force=True); await page.wait_for_timeout(800)
        await page.click(f'[data-testid="rf-scope-chapter-{CH}"]', force=True); await page.wait_for_timeout(300)
        await page.click('[data-testid="rf-scope-done"]', force=True); await page.wait_for_selector('[data-testid="rf-card"]', timeout=25000)
        for n in range(N):
            await page.wait_for_timeout(2000); d = await page.evaluate(P)
            if d and d["pic"]: print(json.dumps(d, ensure_ascii=False))
            await page.click('[data-testid="rf-option-0"]', force=True); await page.wait_for_timeout(600)
            if d and d["pic"] and d["longest"] and len(d["longest"]) > 8 and os.environ.get("SHOT"):
                await page.screenshot(path=f"/tmp/probe218_{W}_{n}.jpg", quality=50); print("SHOT", n)
            await page.click('[data-testid="rf-next-button"]', force=True)
        await b.close()
asyncio.run(main())
