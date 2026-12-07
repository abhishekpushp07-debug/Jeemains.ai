# T1 iter195: does the student's OWN computed Rank predictor answer survive a story visit + Rank tab tap?
# (rank.tsx remounts RankPredictor/Cutoff/TargetMarks with key own-N on the tab tap after a visit.)
# TEST A, read-only for the website (non-GET /api/jl outside /auth -> 418). Usage: python3 tests/t1_iter195_rank_answer_kept.py <w>
import asyncio, sys
from playwright.async_api import async_playwright
W, H = int(sys.argv[1]) if len(sys.argv) > 1 else 390, 844
BASE = [l.split("=", 1)[1].strip().rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, errs = [], [], [], []
def check(n, c, info=""):
    (OK if c else BAD).append(n); print(("PASS " if c else "FAIL ") + n + (f"  [{str(info)[:300]}]" if info else ""), flush=True)
async def tab(page, t): await page.click(tid(t)); await asyncio.sleep(2.2)
async def card(page):
    return await page.evaluate("() => [...document.querySelectorAll('[data-testid=rp-card]')].filter(e => e.offsetParent !== null).map(e => e.innerText.slice(0, 80))")

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H})
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
            else: await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page(); page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281"); await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-stories"), timeout=90000); await asyncio.sleep(3)
        await tab(page, "tab-rank"); await page.click(tid("rank-tool-rank")); await asyncio.sleep(1.5)
        if await page.locator(tid("rp-input-collapsed")).count() and not await page.locator(tid("rp-marks-input")).count():
            await page.click(tid("rp-input-collapsed")); await asyncio.sleep(0.8)
        await page.fill(tid("rp-marks-input"), "180"); await page.click(tid("rp-show")); await asyncio.sleep(4)
        c0 = await card(page); check("own Rank predictor answer shown", bool(c0), c0)
        # Baseline: Home -> Rank tab without a story visit keeps it
        await tab(page, "tab-index"); await tab(page, "tab-rank"); c1 = await card(page)
        check("no visit: Home -> Rank tab keeps the answer", c1 == c0, c1)
        # Story visit to another tool (pyq Rank slide), then Home -> Rank tab
        await tab(page, "tab-index")
        await page.click(tid("story-ring-pyq")); await page.wait_for_selector(f"{tid('story-page-pyq')} {tid('story-slide')}", timeout=15000)
        for _ in range(4):
            if await page.locator(f"{tid('story-page-pyq')} {tid('story-gem')}").count(): break
            await page.mouse.click(W * 0.85, H * 0.35); await asyncio.sleep(0.8)
        await page.click(tid("story-action")); await page.wait_for_selector(tid("rank-screen"), timeout=30000); await asyncio.sleep(2.5)
        print("visit url:", page.url)
        await tab(page, "tab-index"); await tab(page, "tab-rank")
        tool = await page.evaluate("() => [...document.querySelectorAll(\"[data-testid^='rank-tool-'][aria-selected='true']\")].map(e => e.getAttribute('data-testid'))")
        c2 = await card(page)
        check("after a story visit + Rank tab: own tool back (Rank predictor)", tool == ["rank-tool-rank"], tool)
        check("after a story visit + Rank tab: own computed answer still shown", c2 == c0, c2)
        await page.screenshot(path=f"/tmp/t1_195_rp_after_visit_{W}.jpg", quality=40, type="jpeg")
        check("no page errors", not errs, errs[:3]); check("no non-GET /api/jl", not blocked, blocked[:4])
        print(f"RESULT {W}: {len(OK)} passed, {len(BAD)} failed: {BAD}")
        await b.close()
asyncio.run(main())
