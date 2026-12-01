# BITSAT's own page (/exam/bitsat) as it is now, for reference. READ-ONLY, TEST 9000004282.
import asyncio, os
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
OUT = "/tmp/bitsat_hub"
tid = lambda t: f'[data-testid="{t}"]'

async def main():
    os.makedirs(OUT, exist_ok=True)
    blocked = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = await ctx.new_page()
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url}"); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await page.route("**/api/jl/**", jl)
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004282")
        await page.fill(tid("entry-pin-input"), "4282")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
        await page.click(tid("home-tile-score200"))
        await page.wait_for_selector(tid("s200-bitsat"), timeout=45000)
        await page.click(tid("s200-bitsat"))
        await page.wait_for_selector(tid("exam-sections"), timeout=45000)
        await page.wait_for_timeout(1500)
        await page.screenshot(path=f"{OUT}/now_top.png")
        print(await page.locator(tid("exam-hub-bitsat")).inner_text())
        await page.mouse.wheel(0, 900)
        await page.wait_for_timeout(600)
        await page.screenshot(path=f"{OUT}/now_bottom.png")
        await b.close()
    print("blocked", blocked)

asyncio.run(main())
