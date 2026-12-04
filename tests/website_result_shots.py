# Dec 2026 — screenshots for the website team (result page; High Chance is closed on live, so a submitted chapter test,
# the result page is the same for every paper) (their question 1: "High Chance के submitted test की screenshot").
# TEST account 9000004282 ONLY. Reads an already submitted attempt; opening a solution records
# 'solution seen' on that TEST attempt only.
import asyncio, os
from playwright.async_api import async_playwright

BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
import sys
ATTEMPT = sys.argv[1] if len(sys.argv) > 1 else "1768dbea-8d8d-429e-958e-784b2c57b8e8"
PRE = sys.argv[2] if len(sys.argv) > 2 else ""
OUT = "/app/plan/shots"
tid = lambda t: f'[data-testid="{t}"]'
writes, errors = [], []

async def shot(page, name):
    await page.screenshot(path=f"{OUT}/{PRE}{name}.jpeg", quality=60, type="jpeg")
    print("shot", name, flush=True)

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        ctx.on("request", lambda r: writes.append(f"{r.method} {r.url.split('/api/')[1][:80]}") if r.method != "GET" and "/api/" in r.url else None)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        try:
            await page.goto(BASE)
            await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
            await page.fill(tid("entry-phone-input"), "9000004282")
            await page.fill(tid("entry-pin-input"), "4282")
            await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
            await page.click(tid("entry-continue-button"))
            await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
            await page.goto(BASE + "/result/" + ATTEMPT)
            await page.wait_for_selector(f'{tid("result-tab-solutions")}, {tid("share-gate-later")}', timeout=90000)
            if await page.locator(tid("share-gate-later")).count():
                await page.click(tid("share-gate-later"))
                await page.wait_for_selector(tid("result-tab-solutions"), timeout=60000)
            await asyncio.sleep(3)
            await page.click(tid("result-tab-solutions"))
            await page.wait_for_selector(tid("solution-card"), timeout=60000)
            await asyncio.sleep(5)
            card = page.locator(tid("solution-card"))
            await card.scroll_into_view_if_needed()
            await shot(page, "5_solution_top")
            await page.mouse.move(195, 600)
            for k in range(1, 6):
                await page.mouse.wheel(0, 700); await asyncio.sleep(2.5)
                await shot(page, f"6_solution_more_{k}")
        except Exception as e:
            print("STOPPED:", str(e)[:300])
            await shot(page, "err")
        finally:
            print("writes:", writes)
            print("page errors:", errors[:3])
            await b.close()

asyncio.run(main())
