# T1 iter194: coming-soon slide layout at small viewports (nothing under the buttons, nothing off-screen), Reduce Motion
# still inside the soon slide, Rank slide has the diamond, page world not black. TEST A, read-only.
import asyncio, sys
from playwright.async_api import async_playwright
W, H, RM = int(sys.argv[1]), int(sys.argv[2]), (len(sys.argv) > 3 and sys.argv[3] == "rm")
BASE = [l.split("=", 1)[1].strip().rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, errs = [], [], []
def check(n, c, info=""):
    (OK if c else BAD).append(n); print(("PASS " if c else "FAIL ") + n + (f"  [{str(info)[:260]}]" if info else ""), flush=True)

async def front_box(page, sel):
    loc = page.locator(sel)
    for i in range(await loc.count()):
        bb = await loc.nth(i).bounding_box()
        if bb and bb["width"] > 0 and 0 <= bb["x"] < W: return bb
    return None

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H}, reduced_motion="reduce" if RM else "no-preference")
        async def jl(route):
            if route.request.method != "GET" and "/api/jl/auth" not in route.request.url: await route.fulfill(status=418, body="{}")
            else: await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page(); page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281"); await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-stories"), timeout=90000); await asyncio.sleep(3)
        for sid in ("comedk", "wb", "advanced"):
            await page.locator(tid(f"story-ring-{sid}")).scroll_into_view_if_needed()
            await page.click(tid(f"story-ring-{sid}")); await page.wait_for_selector(tid(f"story-page-{sid}")); await asyncio.sleep(1.2)
            pg = tid(f"story-page-{sid}")
            a1 = await front_box(page, tid("story-action"))
            low = None
            for t in ("story-soon-state-none", "story-soon-state-days", "story-soon-state-today", "story-soon-state-over"):
                bb = await front_box(page, f"{pg} {tid(t)}")
                if bb: low = bb
            ex = await front_box(page, f"{pg} {tid('story-soon-exam')}")
            check(f"{sid} {W}x{H}: date block above the buttons", a1 and low and low["y"] + low["height"] <= a1["y"] + 1, (low, a1))
            check(f"{sid}: exam name fits width", ex and ex["x"] >= 0 and ex["x"] + ex["width"] <= W + 1, ex)
            if RM:
                anims = await page.evaluate("() => document.getAnimations().filter(a => a.playState === 'running' && document.querySelector('[data-testid=story-viewer]')?.contains(a.effect?.target)).length")
                check(f"{sid} RM: nothing animating", anims == 0, anims)
            await page.screenshot(path=f"/tmp/t1_194_soon_{sid}_{W}x{H}.jpg", quality=40, type="jpeg")
            await page.click(tid("story-close")); await asyncio.sleep(0.6)
        # Rank slide on pyq: diamond + jewel tile; page background not black
        await page.click(tid("story-ring-pyq")); await page.wait_for_selector(tid("story-page-pyq")); await asyncio.sleep(2)
        for _ in range(4):
            if await page.locator(f"{tid('story-page-pyq')} [data-testid^='story-jewel-']").count(): break
            await page.mouse.click(W * 0.85, H * 0.35); await asyncio.sleep(0.8)
        check("pyq Rank slide: story-jewel-<tool> + story-gem", await page.locator(f"{tid('story-page-pyq')} [data-testid^='story-jewel-']").count() == 1 and await page.locator(f"{tid('story-page-pyq')} {tid('story-gem')}").count() == 1)
        await page.screenshot(path=f"/tmp/t1_194_pyq_rank_{W}x{H}.jpg", quality=40, type="jpeg")
        check("no page errors", not errs, errs[:3])
        print(f"RESULT {W}x{H} rm={RM}: {len(OK)} passed, {len(BAD)} failed: {BAD}")
        await b.close()
asyncio.run(main())
