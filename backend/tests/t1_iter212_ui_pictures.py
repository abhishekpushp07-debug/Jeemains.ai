# T1 iteration 212: UI walk of NEET Biology picture cards (Commons library) as a guest. Standalone Playwright script.
# Usage: python3 tests/t1_iter212_ui_pictures.py [390x844|340x720] [botany:plant-kingdom|zoology:body-fluids-and-circulation]
import asyncio
import os
import sys

from dotenv import load_dotenv
from playwright.async_api import async_playwright

load_dotenv("/app/frontend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
SIZE = (sys.argv[1] if len(sys.argv) > 1 else "390x844").split("x")
TAB, CHAPTER = (sys.argv[2] if len(sys.argv) > 2 else "botany:plant-kingdom").split(":")

PROBE = """() => {
  const q = s => document.querySelector(`[data-testid="${s}"]`), t = s => q(s)?.innerText || null;
  const ie = q('rf-card-diagram-image'); const im = ie && (ie.tagName === 'IMG' ? ie : ie.querySelector('img'));
  const cr = q('rf-card-diagram-credit'), nb = q('rf-next-button')?.getBoundingClientRect();
  const opts = [...document.querySelectorAll('[data-testid^="rf-option-"]')].filter(e => /^rf-option-\\d+$/.test(e.dataset.testid))
    .map(e => { const b = e.getBoundingClientRect(); return { t: e.innerText.trim().slice(2, 40), h: b.height, bot: b.bottom }; });
  return { c: t('rf-card-counter'), p: (t('rf-card-prompt') || '').slice(0, 80), diag: !!q('rf-card-diagram'), title: t('rf-card-diagram-title'),
    target: t('rf-card-diagram-target'), ok: im ? im.complete && im.naturalWidth > 0 : null, credit: cr ? cr.innerText : null,
    clip: cr ? cr.scrollHeight > cr.clientHeight + 1 : null, opts, below: opts.filter(o => nb && o.bot > nb.top).length };
}"""


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        page = await b.new_page(viewport={"width": int(SIZE[0]), "height": int(SIZE[1])})
        await page.goto(BASE)
        await page.wait_for_timeout(5000)
        await page.click('[data-testid="wc-exam-neet"]', force=True); await page.wait_for_timeout(1200)
        await page.click('[data-testid="wc-class-11"]', force=True)
        await page.click('[data-testid="wc-choose-save"]', force=True); await page.wait_for_timeout(3000)
        await page.click('[data-testid="entry-quiz-card"]', force=True); await page.wait_for_timeout(5000)  # guest
        if await page.is_visible('[data-testid="rf-daily-popup-exit"]'):
            await page.click('[data-testid="rf-daily-popup-exit"]', force=True)
        await page.click('[data-testid="rf-start-button"]', force=True); await page.wait_for_timeout(2000)  # Solo Sprint
        await page.click(f'[data-testid="rf-scope-tab-{TAB}"]', force=True); await page.wait_for_timeout(800)
        await page.click(f'[data-testid="rf-scope-chapter-{CHAPTER}"]', force=True)
        await page.click('[data-testid="rf-scope-done"]', force=True)
        await page.wait_for_selector('[data-testid="rf-card"]', timeout=25000)
        for _ in range(30):
            await page.wait_for_timeout(1500)
            i = await page.evaluate(PROBE)
            print(i["c"], "PIC" if i["diag"] else "txt", i["p"], "|", i["title"], i["target"], i["ok"], i["credit"], "clip" if i["clip"] else "", f"below={i['below']}")
            await page.click('[data-testid="rf-option-0"]', force=True); await page.wait_for_timeout(500)
            label = await page.inner_text('[data-testid="rf-next-button"]')
            await page.click('[data-testid="rf-next-button"]', force=True)
            if "Finish" in label:
                break
        await page.wait_for_selector('[data-testid="rf-summary"]', timeout=20000)
        print("SUMMARY", await page.inner_text('[data-testid="rf-summary-score"]'))
        await b.close()


asyncio.run(main())
