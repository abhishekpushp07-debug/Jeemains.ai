# Read-only screenshots for the website team (5 Dec 2026), preview at 390 x 844, signed in as TEST A (9000004281, which
# has Wing Fire results). Every non-GET to the real website (outside sign-in) is stopped (418) and listed. Nothing is
# written. Run alone: python3 tests/screens_for_website_5dec.py
import asyncio, os, time
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
OUT = "/app/plan/screens_for_website_5dec"
RESULT = "647bc043-56ad-448f-9b2d-cc4295ae2467"  # Wing Fire · Mock 01 (s200-wf-01-r1), TEST A
tid = lambda t: f'[data-testid="{t}"]'
blocked, errors = [], []

async def shot(page, name):
    await asyncio.sleep(1.2)
    await page.screenshot(path=f"{OUT}/{name}.jpeg", type="jpeg", quality=70)
    print("saved", name, flush=True)

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        async def guard(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url}"); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", guard)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281")
        await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)

        # Score 200 result: the tags under a question in Solutions, and the Dream College meter in Analysis.
        await page.goto(BASE + "/result/" + RESULT)
        await page.wait_for_selector(tid("result-tab-solutions"), timeout=60000)
        await asyncio.sleep(3)
        if await page.locator(tid("result-dream")).count():
            await page.locator(tid("result-dream")).first.scroll_into_view_if_needed()
            await shot(page, "dream_meter_wingfire_result")
        await page.click(tid("result-tab-solutions"))
        try:
            await page.wait_for_selector(tid("solution-tags"), timeout=30000)
            await page.locator(tid("solution-tags")).first.scroll_into_view_if_needed()
            await page.mouse.wheel(0, -260)
            await shot(page, "score200_tags_solutions")
            await page.mouse.wheel(0, 700)
            await shot(page, "score200_tags_solutions_more")
        except Exception as e:
            print("no tags seen:", type(e).__name__)
            await shot(page, "score200_solutions_no_tags")

        # Bloodline, Wing Fire and the Score 200 hub; BITSAT inside.
        for path, name in (("/score200", "score200_hub"), ("/score200/wingfire", "wingfire_track"), ("/score200/bloodline", "bloodline_track"), ("/exam/bitsat", "bitsat_page")):
            await page.goto(BASE + path)
            await asyncio.sleep(6)
            await shot(page, name + "_1")
            await page.mouse.move(195, 500)
            await page.mouse.wheel(0, 700)
            await shot(page, name + "_2")
            await page.mouse.wheel(0, 900)
            await shot(page, name + "_3")
        print("page errors:", errors[:3])
        print("blocked writes:", blocked[:5])
        await b.close()

asyncio.run(main())
