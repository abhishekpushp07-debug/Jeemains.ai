# T1 iter 199: late data. After sign-in, every GET under /api/jl and /api/rf (not auth) is held 5 s; the page is
# reloaded and a story opened at once. Records the viewer's label + bar count every 250 ms.
import asyncio, sys
sys.argv = ["x", "probe", sys.argv[1] if len(sys.argv) > 1 else "390", sys.argv[2] if len(sys.argv) > 2 else "844"]
exec(open("/app/tests/t1_stories_iter199.py").read().split("async def main():")[0])

async def run():
    async with async_playwright() as p:
        b, page = await setup(p)
        ctx = page.context
        async def slow(route):
            r = route.request
            if r.method == "GET" and "/auth" not in r.url:
                await asyncio.sleep(5)
            if r.method != "GET" and "/api/jl/auth" not in r.url and "/api/jl/" in r.url:
                blocked.append(r.url); await route.fulfill(status=418, body="{}"); return
            await route.continue_()
        await ctx.route("**/api/jl/**", slow); await ctx.route("**/api/rf/**", slow)
        for sid in ("wingfire", "chapters"):
            await page.goto(BASE)
            await page.wait_for_selector(tid(f"story-ring-{sid}"), timeout=60000)
            await page.click(tid(f"story-ring-{sid}"))
            seq = []
            for _ in range(48):
                lab = (await label(page))[:45]
                bars = await page.locator(tid(f"story-page-{sid}") + " [data-testid^='story-bar-']").count()
                wait = await page.locator(tid(f"story-page-{sid}") + " " + tid("story-waiting")).count()
                filled = await page.evaluate(f"""() => [...document.querySelectorAll('[data-testid="story-page-{sid}"] [data-testid^="story-bar-"]')].map(b => {{ const m = getComputedStyle(b.firstChild).transform; return m === 'none' ? 1 : (+m.split('(')[1].split(',')[0]).toFixed(2) }}).join(',')""")
                st = f"{'WAIT ' if wait else ''}{lab} bars={bars} [{filled}]"
                if not seq or seq[-1][1] != st: seq.append((len(seq) and _ * 0.25, st))
                await asyncio.sleep(0.25)
            for t, s_ in seq: print(f"  {sid} t={t:.2f}s {s_}", flush=True)
            await page.screenshot(path=f"{OUT}/late_{sid}_{W}.jpeg", quality=40)
        await b.close()
    print("blocked:", blocked, "errs:", errs[:3])
asyncio.run(run())
