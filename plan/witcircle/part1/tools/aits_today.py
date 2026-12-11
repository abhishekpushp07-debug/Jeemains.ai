# Read only: is the AITS "Analysis dekho" button missing because the series day moved (a date), not because of a change?
# Signs in as the QA learner (never plays; every non-GET is stopped), opens /live and reports the Today card's day and
# date, whether it has an analysis button, and which day cards have one.
import asyncio, sys
sys.path.insert(0, "/app/tests")
from shine_helpers import PHONE, PIN
from playwright.async_api import async_playwright

BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
tid = lambda t: f'[data-testid="{t}"]'


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})

        async def guard(route):
            if route.request.method != "GET" and "/api/jl/auth" not in route.request.url and "/api/rf/access" not in route.request.url:
                await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/**", guard)
        page = await ctx.new_page()
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), PHONE)
        await page.fill(tid("entry-pin-input"), PIN)
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-screen"), timeout=90000)
        await page.goto(BASE + "/live")
        await page.wait_for_selector('[data-testid^="series-day-"]', timeout=90000)
        await asyncio.sleep(3)
        cards = await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="series-day-"]')].map(e => ({id: e.dataset.testid,
            text: e.innerText.split('\\n').slice(0, 2).join(' | '), analysis: !!e.querySelector('[data-testid^="series-today-analysis-"]')}))""")
        for c in cards[:4]:
            print(c)
        print("analysis buttons anywhere:", await page.locator('[data-testid^="series-today-analysis-"]').count())
        await page.screenshot(path="/app/plan/witcircle/part1/aits_today_390.jpg", type="jpeg", quality=50)
        await b.close()

asyncio.run(main())
