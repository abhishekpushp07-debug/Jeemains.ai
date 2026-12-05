# In-app navigation timing (what a student feels after the app is open), signed in as TEST A. Read only.
#   python3 /app/lean/nav_probe.py [label]     -> /app/lean/nav_<label>.json + a short table
# From Home (after 4 s idle), tap: Chapter-wise tile, back; My Tests tab, back to Home tab; Score 200 tile, back; Rank tab.
# ms = tap -> the screen's own element visible; calls = /api calls made after the tap until then.
import asyncio, json, sys, time
sys.path.insert(0, "/app/lean")
from speed_probe import BASE, sign_in  # noqa: E402
from playwright.async_api import async_playwright

LABEL = sys.argv[1] if len(sys.argv) > 1 else "now"
STEPS = [("jee_main", '[data-testid="home-tile-jee-main"]', '[data-testid="exam-destination-chapters"]', None),
         ("chapters", '[data-testid="exam-destination-chapters"]', '[data-testid^="set-row-"]', "back2"),
         ("my_tests", '[data-testid="tab-tests"]', '[data-testid^="attempt-container-"]', '[data-testid="tab-index"]'),
         ("score200", '[data-testid="home-tile-score200"]', '[data-testid="s200-scroll"]', "back"),
         ("choice", '[data-testid="home-tile-choice"]', '[data-testid="choice-header"]', "back"),
         ("rank", '[data-testid="tab-rank"]', '[data-testid="rank-screen"]', '[data-testid="tab-index"]')]


async def main():
    rows = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})

        async def guard(route):
            r = route.request
            await (route.fulfill(status=418, body="{}") if r.method != "GET" and "/api/jl/auth" not in r.url else route.continue_())
        await ctx.route("**/api/jl/**", guard)
        page = await ctx.new_page()
        calls = []
        page.on("request", lambda r: calls.append((time.time(), r.url.split("/api/")[1].split("?")[0][:60])) if "/api/" in r.url else None)
        await sign_in(page)
        await asyncio.sleep(4)
        for name, tap, ready, back in STEPS:
            await page.locator(tap).first.wait_for(state="visible", timeout=30000)
            n0, t0 = len(calls), time.time()
            await page.locator(tap).first.click()
            ok = True
            try:
                await page.locator(ready).first.wait_for(state="visible", timeout=30000)
            except Exception:  # noqa: BLE001
                ok = False
            ms = round((time.time() - t0) * 1000)
            made = [c[1] for c in calls[n0:] if c[0] <= time.time()]
            rows.append({"step": name, "ok": ok, "ms": ms, "calls": len(made), "paths": made[:6]})
            await asyncio.sleep(2)
            if back is None:
                continue
            if back in ("back", "back2"):
                for _ in range(2 if back == "back2" else 1):
                    await page.go_back()
                    await asyncio.sleep(0.8)
            else:
                await page.click(back)
            await page.wait_for_selector('[data-testid="home-tile-score200"]', timeout=30000)
            await asyncio.sleep(2)
        await b.close()
    json.dump(rows, open(f"/app/lean/nav_{LABEL}.json", "w"), indent=1)
    for r in rows:
        print(f"{r['step']:<9} {r['ms']:>5} ms  calls={r['calls']}  {'' if r['ok'] else 'NOT READY'}  {r['paths'][:4]}")

asyncio.run(main())
