# T1 iteration 190: Home warm-up does not re-read keys it already holds (tab round trip), and after a reload (memory
# gone, dream already fetched) Home reads My Tests completed page 1 once. TEST 9000004282, writes stopped (418).
import asyncio, time
from playwright.async_api import async_playwright

BASE = [l.split("=", 1)[1].strip().rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
tid = lambda t: f'[data-testid="{t}"]'
reqs, blocked = [], []
WARM = ("my/tests?tab=completed&page=1&q=&status=all&exam=", "catalog/exams/jee-main", "catalogue?kind=chapters&subject=Physics")

def warm(since):
    return [u for u in reqs[since:] if any(w in u and not u.endswith("per_page=100") or (w in u and "catalogue" in w) for w in WARM)]

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(r.url); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page()
        page.on("request", lambda r: reqs.append(r.url.split("/api/", 1)[-1]) if "/api/jl/" in r.url else None)
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004282"); await page.fill(tid("entry-pin-input"), "4282")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-jee-main"), timeout=60000)
        await asyncio.sleep(8)
        print("first Home warm reads:", warm(0))
        await page.click(tid("tab-rank")); await asyncio.sleep(2)
        n = len(reqs)
        await page.click(tid("tab-index")); await asyncio.sleep(6)
        again = warm(n)
        print(("PASS" if not again else "FAIL"), "Home again (held in memory): no new warm reads", again)
        n = len(reqs)
        await page.reload()
        await page.wait_for_selector(tid("home-tile-jee-main"), timeout=60000)
        await asyncio.sleep(9)
        after = [u for u in reqs[n:]]
        mt = [u for u in after if u.endswith("tab=completed&page=1&q=&status=all&exam=")]
        print(("PASS" if len(mt) == 1 else "FAIL"), "after reload My Tests completed page 1 read once:", len(mt))
        print("after reload jl reads:", len(after), [u[:90] for u in after])
        print("blocked:", blocked)
        await b.close()

asyncio.run(main())
