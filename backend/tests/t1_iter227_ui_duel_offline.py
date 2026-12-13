# T1 iteration 227: duel (vs AI rival) layout with picture cards at a given viewport: is any option below the viewport / clipped?
# Usage: python3 tests/t1_iter227_ui_duel_offline.py 340x720 botany:biological-classification shotprefix
import asyncio
import json
import os
import sys
import uuid
from urllib.parse import quote

from dotenv import load_dotenv
from playwright.async_api import async_playwright

load_dotenv("/app/frontend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
W, H = (int(x) for x in sys.argv[1].split("x"))
PICKS = sys.argv[2]
SHOT = sys.argv[3]

PROBE = """() => {
  const q = s => document.querySelector(`[data-testid="${s}"]`);
  const opts = [...document.querySelectorAll('[data-testid^="duel-option-"]')].filter(e => /^duel-option-\\d+$/.test(e.dataset.testid))
    .map(e => { const b = e.getBoundingClientRect(); return { t: e.innerText.trim().slice(0, 30), top: Math.round(b.top), bot: Math.round(b.bottom) }; });
  const dg = q('duel-card-diagram'), pr = q('duel-card-prompt');
  return { c: q('duel-card-counter')?.innerText, pic: !!dg, p: (pr?.innerText || '').slice(0, 60), opts, vh: window.innerHeight,
           below: opts.filter(o => o.bot > window.innerHeight).length, docW: document.documentElement.scrollWidth,
           title: q('duel-card-diagram-title')?.innerText || null };
}"""


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        page = await b.new_page(viewport={"width": W, "height": H})
        await page.goto(BASE); await page.wait_for_timeout(5000)
        await page.click('[data-testid="wc-exam-neet"]', force=True); await page.wait_for_timeout(1200)
        await page.click('[data-testid="wc-class-12"]', force=True)
        await page.click('[data-testid="wc-choose-save"]', force=True); await page.wait_for_timeout(3000)
        await page.click('[data-testid="entry-quiz-card"]', force=True); await page.wait_for_timeout(5000)
        if await page.is_visible('[data-testid="rf-daily-popup-exit"]'):
            await page.click('[data-testid="rf-daily-popup-exit"]', force=True); await page.wait_for_timeout(600)
        await page.click('[data-testid="rf-duel-ai"]', force=True); await page.wait_for_timeout(2000)
        tab, ch = PICKS.split(":")
        await page.click(f'[data-testid="rf-scope-tab-{tab}"]', force=True); await page.wait_for_timeout(800)
        sel = f'[data-testid="rf-scope-chapter-{ch}"]'
        for _ in range(12):
            if await page.query_selector(sel): break
            await page.mouse.move(W // 2, H // 2); await page.mouse.wheel(0, 500); await page.wait_for_timeout(400)
        await page.locator(sel).scroll_into_view_if_needed(); await page.click(sel, force=True); await page.wait_for_timeout(300)
        await page.click('[data-testid="rf-scope-done"]', force=True); await page.wait_for_timeout(3000)
        try:
            await page.wait_for_selector('[data-testid="duel-card"]', timeout=40000)
        except Exception as e:
            ids = await page.evaluate("() => [...document.querySelectorAll('[data-testid]')].map(e => e.dataset.testid).slice(0, 40)")
            print("NO DUEL CARD", str(e)[:80], ids); await page.screenshot(path=f"/tmp/{SHOT}_nocard.jpg", quality=40); await b.close(); return
        last, seen = None, 0
        for n in range(60):
            i = await page.evaluate(PROBE)
            if i["c"] and i["c"] != last and i["opts"]:
                last = i["c"]; seen += 1
                print(json.dumps(i, ensure_ascii=False)[:400])
                if i["pic"]:
                    await page.screenshot(path=f"/tmp/{SHOT}_{seen}.jpg", quality=40, full_page=False)
                await page.click('[data-testid="duel-option-0"]', force=True)
            if seen >= 10:
                break
            await page.wait_for_timeout(1500)
        print("DUEL CARDS SEEN", seen)
        await b.close()


asyncio.run(main())
