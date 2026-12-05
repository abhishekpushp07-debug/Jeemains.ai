# Pocket 6, read only: the real result of the live Solution run (TEST A, attempt 9a9fae60…): "Abhi nahi" on the share
# sheet that opens after a submit, then Solutions: the "Solution dekha" line and the seen filter. Every non-GET to the
# website outside sign-in is stopped (418) and listed. Run: python3 tests/live_pocket6_result.py
import asyncio, os
from playwright.async_api import async_playwright

BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
RESULT = "9a9fae60-016a-43be-9f33-d9a76332c5a4"
OUT = "/tmp/live_pocket6_solution"
OK, BAD, blocked, errors = [], [], [], []
tid = lambda t: f'[data-testid="{t}"]'


def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info != "" else ""), flush=True)


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)

        async def guard(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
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
        await page.goto(f"{BASE}/result/{RESULT}")
        await asyncio.sleep(6)
        if await page.locator(tid("share-gate-later")).count():
            await page.click(tid("share-gate-later"))
            await asyncio.sleep(2)
        await page.wait_for_selector(tid("result-tab-solutions"), timeout=60000)
        await page.click(tid("result-tab-solutions"))
        await page.wait_for_selector(tid("solution-seen-summary"), timeout=30000)
        line = (await page.locator(tid("solution-seen-summary")).inner_text()).strip()
        check("result: the 'Solution dekha' line", "2" in line, " ".join(line.split()))
        await page.screenshot(path=f"{OUT}/6_result_seen.jpeg", type="jpeg", quality=45)
        await page.click(tid("solution-filter-seen"))
        await asyncio.sleep(2)
        marks = await page.locator('[data-testid^="solution-seen-mark"]').count()
        cards = await page.locator(tid("solution-card")).count()
        check("result: the seen filter has the 2 questions, each marked", marks >= 2 and cards == 2, (marks, cards))
        await page.screenshot(path=f"{OUT}/7_result_seen_filter.jpeg", type="jpeg", quality=45)
        await b.close()
    check("no page errors", not errors, errors[:3])
    check("nothing written", not blocked, blocked[:5])
    print(f"\n{len(OK)} passed, {len(BAD)} failed", flush=True)

asyncio.run(main())
