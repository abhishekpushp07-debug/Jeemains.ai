"""Phase 1 speed probe on the production web export (Q-1 Home ready, Q-3 long tasks). Same local server as phase1_shots.
Usage: /tmp/tools2/bin/python scripts/phase1_perf.py [dist_dir]"""
import asyncio
import statistics
import sys

from playwright.async_api import async_playwright

sys.argv = sys.argv[:2]
import phase1_shots as shots  # noqa: E402  (reuses the SPA server)

LT = "window.__lt=[];new PerformanceObserver(l=>{for(const e of l.getEntries()) if(e.duration>50) window.__lt.push([Math.round(e.startTime),Math.round(e.duration)])}).observe({type:'longtask',buffered:true});"


async def main():
    httpd = shots.serve()
    ready, longtasks = [], []
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=shots.CHROME, args=["--no-sandbox"])
        for i in range(5):
            ctx = await browser.new_context(viewport={"width": 390, "height": 844})
            await ctx.add_init_script("localStorage.setItem('witcards.exam', JSON.stringify('JEE'));" + LT)
            page = await ctx.new_page()
            await page.goto("about:blank")
            start = await page.evaluate("Date.now()")
            await page.goto(shots.BASE + "/", wait_until="commit")
            await page.get_by_test_id("home-tile-colleges-line").wait_for(timeout=30000)
            done = await page.evaluate("Date.now()")
            ready.append(done - start)
            await page.mouse.wheel(0, 400); await page.wait_for_timeout(400); await page.mouse.wheel(0, -400); await page.wait_for_timeout(800)
            if i < 3:
                longtasks.append(await page.evaluate("window.__lt"))
            await ctx.close()
        await browser.close()
    httpd.shutdown()
    print(f"Q-1 HomeReady ms: trials={ready} median={statistics.median(ready):.0f}")
    print(f"Q-3 long tasks (>50ms) per trial: {longtasks}")


asyncio.run(main())
