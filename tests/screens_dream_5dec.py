# Read-only: the Dream College meter with a dream college chosen (5 Dec 2026), for the website team. The dream list is a
# made-up one answered in the browser (GET /api/rf/dream); every write to our server's dream doors and to the website is
# stopped, so nothing is saved anywhere. TEST A (9000004281). Run alone: python3 tests/screens_dream_5dec.py
import asyncio, json, os, time
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
OUT = "/app/plan/screens_for_website_5dec"
RESULT = "647bc043-56ad-448f-9b2d-cc4295ae2467"
tid = lambda t: f'[data-testid="{t}"]'
blocked = []
NOW = int(time.time() * 1000)
DREAMS = {"dreams": [{"id": "fx-dream-nitt-cse", "exam": "jee", "college": "NIT Tiruchirappalli", "branch": "Computer Science and Engineering", "need": 236, "range": [221, 248], "note": "", "at": NOW},
                     {"id": "fx-dream-iiith-ece", "exam": "jee", "college": "IIIT Hyderabad", "branch": "Electronics and Communication", "need": 205, "range": [190, 219], "note": "", "at": NOW}],
          "mocks": [{"id": RESULT, "exam": "jee", "score": -8, "max": 300, "raw": -8, "rawMax": 300, "title": "Wing Fire · Mock 01", "at": NOW - 86400000}], "cheered": []}

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        async def guard(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('?')[0][-60:]}"); await route.fulfill(status=200 if "/api/rf/dream" in r.url else 418, content_type="application/json", body="{}")
            elif "/api/rf/dream" in r.url:
                await route.fulfill(status=200, content_type="application/json", body=json.dumps(DREAMS))
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", guard)
        await ctx.route("**/api/rf/dream**", guard)
        page = await ctx.new_page()
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281")
        await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
        await asyncio.sleep(4)
        await page.screenshot(path=f"{OUT}/dream_home_1.jpeg", type="jpeg", quality=70)
        await page.mouse.move(195, 500); await page.mouse.wheel(0, 700); await asyncio.sleep(1.2)
        await page.screenshot(path=f"{OUT}/dream_home_2.jpeg", type="jpeg", quality=70)
        if await page.locator(tid("home-dream")).count():
            await page.locator(tid("home-dream")).first.scroll_into_view_if_needed(); await page.mouse.wheel(0, 250); await asyncio.sleep(1.5)
            await page.screenshot(path=f"{OUT}/dream_meter_home.jpeg", type="jpeg", quality=70)
            print("saved dream_meter_home")
        await page.goto(BASE + "/result/" + RESULT)
        await page.wait_for_selector(tid("result-tab-solutions"), timeout=60000)
        try:
            await page.wait_for_selector(tid("result-dream"), timeout=30000)
            await page.locator(tid("result-dream")).first.scroll_into_view_if_needed(); await asyncio.sleep(1.5)
            await page.screenshot(path=f"{OUT}/dream_meter_result.jpeg", type="jpeg", quality=70)
            print("saved dream_meter_result")
        except Exception as e:
            print("no result-dream:", type(e).__name__)
        print("stopped writes:", blocked[:6])
        await b.close()

asyncio.run(main())
