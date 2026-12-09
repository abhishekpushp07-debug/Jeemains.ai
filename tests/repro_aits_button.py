# Repro: the AITS "Analysis" button's height over time (Today card on /live and AITS Analysis), the QA learner, read only.
import asyncio, sys
sys.path.insert(0, "/app/tests")
from shine_helpers import PHONE, PIN  # the QA learner who took Mock 1 (9 Dec)
from playwright.async_api import async_playwright

BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
tid = lambda t: f'[data-testid="{t}"]'

async def heights(page, ids, rounds=6):
    out = []
    for _ in range(rounds):
        out.append(await page.evaluate("ids => ids.map(i => { const e = document.querySelector(`[data-testid=\"${i}\"]`); return e ? Math.round(e.getBoundingClientRect().height) : null; })", ids))
        await asyncio.sleep(1)
    return out

async def main(w, h):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": w, "height": h})
        async def jl(route):
            if route.request.method != "GET" and "/api/jl/auth" not in route.request.url:
                await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page()
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), PHONE)
        await page.fill(tid("entry-pin-input"), PIN)
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-screen"), timeout=90000)
        await page.goto(BASE + "/live")
        await page.wait_for_selector(tid("series-today-analysis-1"), timeout=60000)
        print(w, "live: [card, button]", await heights(page, ["series-day-1", "series-today-analysis-1"]))
        await page.screenshot(path=f"/tmp/repro_live_{w}.jpeg", quality=40, type="jpeg")
        await page.goto(BASE + "/series-analysis")
        await page.wait_for_selector(tid("series-analysis-0-analysis"), timeout=60000)
        print(w, "analysis: [card, button]", await heights(page, ["series-analysis-0", "series-analysis-0-analysis"]))
        await page.screenshot(path=f"/tmp/repro_analysis_{w}.jpeg", quality=40, type="jpeg")
        await b.close()

for w, h in ((884, 1104), (390, 844)):
    asyncio.run(main(w, h))
