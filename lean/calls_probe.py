# Every /api call (path, start, ms, app server ms) of one screen opened cold, signed in as TEST A. Read only.
#   python3 /app/lean/calls_probe.py /result/<id> '[data-testid="result-tab-solutions"]'
import asyncio, sys, time
sys.path.insert(0, "/app/lean")
from speed_probe import BASE, sign_in, server_part  # noqa: E402
from playwright.async_api import async_playwright
PATH, READY = sys.argv[1], sys.argv[2]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})
        async def guard(route):
            r = route.request
            await (route.fulfill(status=418, body="{}") if r.method != "GET" and "/api/jl/auth" not in r.url else route.continue_())
        await ctx.route("**/api/jl/**", guard)
        sp = await ctx.new_page(); await sign_in(sp); await sp.close()
        page = await ctx.new_page(); calls = {}; t0 = time.time()
        page.on("request", lambda r: calls.__setitem__(r, [time.time() - t0, None, r.method, r.url.split("/api/")[1][:90]]) if "/api/" in r.url else None)
        async def resp(r):
            if r.request in calls: calls[r.request][1] = time.time() - t0; calls[r.request].append(server_part(await r.all_headers()).get("app"))
        page.on("response", lambda r: asyncio.ensure_future(resp(r)))
        await page.goto(BASE + PATH); await page.wait_for_selector(READY, state="attached", timeout=60000); tr = time.time() - t0
        await asyncio.sleep(2)
        for s, e, m, u, *a in sorted(calls.values()):
            print(f"{s*1000:6.0f} {((e or s) - s)*1000:5.0f}ms app={a[0] if a else '-'} {m} {u}")
        print(f"ready {tr*1000:.0f} ms, calls {len(calls)}")
        await b.close()
asyncio.run(main())
