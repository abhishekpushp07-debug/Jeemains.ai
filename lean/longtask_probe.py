# Main-thread busy time while Home loads (long tasks > 50 ms), signed in as TEST A. Read only.
import asyncio, sys, time
sys.path.insert(0, "/app/lean")
from speed_probe import BASE, sign_in  # noqa: E402
from playwright.async_api import async_playwright
JS = """window.__lt=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>window.__lt.push([Math.round(e.startTime),Math.round(e.duration)]))).observe({type:'longtask',buffered:true});"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})
        async def guard(route):
            r = route.request
            await (route.fulfill(status=418, body="{}") if r.method != "GET" and "/api/jl/auth" not in r.url else route.continue_())
        await ctx.route("**/api/jl/**", guard)
        sp = await ctx.new_page(); await sign_in(sp); await sp.close()
        await ctx.add_init_script(JS)
        page = await ctx.new_page()
        await page.goto(BASE + "/"); await page.wait_for_selector('[data-testid="home-tile-score200"]', timeout=60000); await asyncio.sleep(3)
        lt = await page.evaluate("window.__lt")
        print("long tasks [start ms, duration ms]:", lt[:30], "| total busy", sum(d for _, d in lt), "ms")
        await b.close()
asyncio.run(main())
