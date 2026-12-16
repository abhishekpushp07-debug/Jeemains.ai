"""Phase 43c debug: walk a college's stories with taps (no throttling), log frame gaps + console errors per tap. Numbers only."""
import asyncio, json, sys
from playwright.async_api import async_playwright
sys.path.insert(0, "/app/backend")
from features.colleges.qa import serve  # noqa: E402

BASE = serve(sys.argv[1]); CID = sys.argv[2]; EXAM = sys.argv[3]; CPU = int(sys.argv[4]) if len(sys.argv) > 4 else 1


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 360, "height": 740}, is_mobile=True, has_touch=True)
        p = await ctx.new_page()
        errs = []
        p.on("console", lambda m: errs.append(m.text[:160]) if m.type in ("error", "warning") else None)
        p.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)[:200]))
        await p.add_init_script(f"localStorage.setItem('witcards.exam', JSON.stringify('{EXAM}'))")
        await p.goto(BASE + f"/colleges/story/{CID}", wait_until="load")
        await p.get_by_test_id("college-story-place").wait_for(timeout=60000)
        cdp = await ctx.new_cdp_session(p)
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": CPU})
        await p.evaluate("() => { const h = window.__g = { n: 0, t0: performance.now() }; const l = () => { h.n++; requestAnimationFrame(l); }; requestAnimationFrame(l); }")
        for k in range(30):
            place = await p.evaluate("() => document.querySelector(\"[data-testid='college-story-place']\")?.textContent ?? 'none'")
            fps = await p.evaluate("() => { const h = window.__g; const r = h.n / ((performance.now() - h.t0) / 1000); h.n = 0; h.t0 = performance.now(); return Math.round(r); }")
            end = await p.get_by_test_id("college-story-end").count()
            print(k, place, "fps", fps, "end", end, flush=True)
            await p.touchscreen.tap(300, 400)
            await p.wait_for_timeout(700)
        print("errors", json.dumps(errs[:12]))
        await b.close()

asyncio.run(main())
