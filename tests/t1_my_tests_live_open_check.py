# T1 regression spot check: My Tests with the TEST account's REAL list (GETs only; every non-GET to /api/jl outside /auth is
# stopped and listed): live kind_counts chips render, a Completed card opens its result.
#   python3 tests/t1_my_tests_live_open_check.py
import asyncio
from playwright.async_api import async_playwright

BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
tid = lambda t: f'[data-testid="{t}"]'
blocked, errors = [], []


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})

        async def jl(route):
            r = route.request
            if r.method not in ("GET", "HEAD", "OPTIONS") and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url}"); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004282")
        await page.fill(tid("entry-pin-input"), "4282")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
        await page.click(tid("tab-tests"))
        await page.wait_for_selector(tid("my-tests-kinds"), timeout=60000)
        await asyncio.sleep(4)
        chips = await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="my-tests-kind-"]')]
          .filter(e => !e.dataset.testid.endsWith('-count')).map(e => e.innerText.replace(/\\s+/g, ' ').trim())""")
        print("live chips:", chips)
        await page.click(tid("my-tests-kind-chapter"))
        await asyncio.sleep(4)
        n = await page.locator('[data-testid^="attempt-container-"]').count()
        print("Chapter-wise cards on screen:", n)
        await page.click(tid("my-tests-kind-all"))
        await asyncio.sleep(3)
        await page.screenshot(path="/tmp/t1_live_tests.jpeg", type="jpeg", quality=40)
        card = page.locator('[data-testid^="attempt-card-"]').first
        if await card.count():
            await card.click()
            await asyncio.sleep(6)
            print("after tapping first card URL:", page.url)
            await page.screenshot(path="/tmp/t1_live_card_open.jpeg", type="jpeg", quality=40)
        else:
            print("no attempt-card-* found; ids:", await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="attempt-"]')].slice(0,6).map(e=>e.dataset.testid)"""))
        await b.close()
    print("page errors:", errors[:3]); print("blocked writes:", blocked)

asyncio.run(main())
