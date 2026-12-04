# Dec 2026 — screenshots for the website team (their question 1: "High Chance के submitted test की screenshot").
# TEST account 9000004282 ONLY. WRITES ONE REAL High Chance mock + attempt on that TEST account (make, start, 2 answers,
# submit). Then the result's Solutions tab is photographed. Run once.
import asyncio, os
from playwright.async_api import async_playwright

BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
OUT = "/app/plan/shots"
tid = lambda t: f'[data-testid="{t}"]'
writes, errors = [], []

async def shot(page, name):
    await page.screenshot(path=f"{OUT}/{name}.jpeg", quality=60, type="jpeg")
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
            await page.goto(BASE + "/exam/jee-main")
            await page.wait_for_selector(tid("jee-high-chance"), timeout=60000)
            await asyncio.sleep(3)
            await page.locator(tid("jee-high-chance")).scroll_into_view_if_needed()
            await shot(page, "1_jee_main_high_chance")
            await page.goto(BASE + "/high-chance/physics")
            await page.wait_for_selector(f'{tid("hc-random")}, {tid("hc-soon")}, {tid("hc-error")}, {tid("hc-bank-error")}', timeout=60000)
            await asyncio.sleep(3)
            await shot(page, "2_high_chance_physics")
            if not await page.locator(tid("hc-random")).count():
                print("High Chance Physics is not open on live for this account; stopping here.")
                return
            await page.get_by_text("Mock banao", exact=True).click()
            await page.wait_for_selector(tid("hc-make"), timeout=15000)
            await shot(page, "3_review_sheet")
            await page.click(tid("hc-make"))
            await page.wait_for_selector(f'{tid("get-ready-screen")}, {tid("set-start-button")}', timeout=60000)
            if await page.locator(tid("set-start-button")).count():
                await page.click(tid("set-start-button"))
                await page.wait_for_selector(tid("get-ready-screen"), timeout=40000)
            await page.wait_for_selector(tid("get-ready-begin") + ':not([aria-disabled="true"])', timeout=70000)
            await page.click(tid("get-ready-begin"))
            await page.wait_for_selector('[data-testid^="player-option-"], [data-testid="player-integer-input"]', timeout=30000)
            await asyncio.sleep(2)
            await shot(page, "4_player")
            for _ in range(2):
                if await page.locator(tid("player-option-A")).count():
                    await page.click(tid("player-option-A"))
                else:
                    await page.fill(tid("player-integer-input"), "1")
                await asyncio.sleep(2)
                if await page.locator(tid("player-next-button")).count():
                    await page.click(tid("player-next-button")); await asyncio.sleep(1.5)
            await page.click(tid("player-submit-top"))
            await page.wait_for_selector(tid("player-confirm-submit"), timeout=10000)
            await page.click(tid("player-confirm-submit"))
            for _ in range(80):
                if "/result/" in page.url: break
                await asyncio.sleep(0.5)
            print("result url", page.url)
            await page.wait_for_selector(tid("result-tab-solutions"), timeout=90000)
            await asyncio.sleep(3)
            await page.click(tid("result-tab-solutions"))
            await page.wait_for_selector(tid("solution-card"), timeout=60000)
            await asyncio.sleep(5)
            card = page.locator(tid("solution-card"))
            await card.scroll_into_view_if_needed()
            await shot(page, "5_solution_top")
            for k in range(1, 5):
                await page.mouse.wheel(0, 650); await asyncio.sleep(2.5)
                await shot(page, f"6_solution_more_{k}")
            await card.screenshot(path=f"{OUT}/7_solution_card_full.jpeg", quality=60, type="jpeg")
            print("shot 7_solution_card_full")
        except Exception as e:
            print("STOPPED:", str(e)[:300])
            await shot(page, "err")
        finally:
            print("writes:", writes)
            print("page errors:", errors[:3])
            await b.close()

asyncio.run(main())
