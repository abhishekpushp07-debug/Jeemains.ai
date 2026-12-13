# T1 iteration 226: a JEE guest still sees JEE (tabs Physics/Chemistry/Mathematics, no Botany/Zoology), and a JEE round deals cards.
import asyncio
import os

from dotenv import load_dotenv
from playwright.async_api import async_playwright

load_dotenv("/app/frontend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        page = await b.new_page(viewport={"width": 340, "height": 720})
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)[:120]))
        try:
            await page.goto(BASE); await page.wait_for_timeout(5000)
            await page.click('[data-testid="wc-exam-jee"]', force=True); await page.wait_for_timeout(1200)
            for c in ("wc-class-12", "wc-class-11"):
                if await page.query_selector(f'[data-testid="{c}"]'):
                    await page.click(f'[data-testid="{c}"]', force=True); break
            await page.click('[data-testid="wc-choose-save"]', force=True); await page.wait_for_timeout(3000)
            await page.click('[data-testid="entry-quiz-card"]', force=True); await page.wait_for_timeout(5000)
            if await page.is_visible('[data-testid="rf-daily-popup-exit"]'):
                await page.click('[data-testid="rf-daily-popup-exit"]', force=True); await page.wait_for_timeout(600)
            await page.click('[data-testid="rf-start-button"]', force=True); await page.wait_for_timeout(2000)
            tabs = await page.evaluate("() => [...document.querySelectorAll('[data-testid^=\"rf-scope-tab-\"]')].map(e => e.dataset.testid)")
            print("TABS", tabs)
            print("JEE tabs OK" if any("math" in t for t in tabs) and not any(x in " ".join(tabs) for x in ("botany", "zoology")) else "JEE tabs WRONG")
            await page.click('[data-testid="rf-scope-tab-physics"]', force=True); await page.wait_for_timeout(800)
            await page.click('[data-testid="rf-scope-chapter-kinematics"]', force=True); await page.wait_for_timeout(300)
            await page.click('[data-testid="rf-scope-done"]', force=True)
            await page.wait_for_selector('[data-testid="rf-card"]', timeout=25000)
            await page.wait_for_timeout(1500)
            print("HEADER", (await page.inner_text('[data-testid="rf-card-counter"]')), "|", (await page.inner_text('[data-testid="rf-card-prompt"]'))[:80])
            hdr = await page.evaluate("() => document.body.innerText.slice(0, 120)")
            print("TOP", hdr.replace("\n", " | "))
            await page.click('[data-testid="rf-option-0"]', force=True); await page.wait_for_timeout(700)
            print("FEEDBACK", await page.is_visible('[data-testid="rf-feedback"]'))
            await page.screenshot(path="/tmp/pc/jee340.jpg", quality=40, full_page=False)
        except Exception as e:
            print("ERROR", str(e)[:200]); await page.screenshot(path="/tmp/pc/jee_err.jpg", quality=40, full_page=False)
        print("PAGE ERRORS", errs)
        await b.close()


asyncio.run(main())
