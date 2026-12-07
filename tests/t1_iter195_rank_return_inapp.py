# T1 iter195: independent Rank-return checks, all in-app (real story rings + buttons, real tab taps, no reloads).
# TEST A, read-only (non-GET /api/jl outside /auth -> 418). Usage: python3 tests/t1_iter195_rank_return_inapp.py <width>
import asyncio, sys
from playwright.async_api import async_playwright
W, H = int(sys.argv[1]) if len(sys.argv) > 1 else 390, 844
BASE = [l.split("=", 1)[1].strip().rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, errs = [], [], [], []
EX = {"cutoff": "cut-exam-", "rank": "rp-exam-", "target": "tm-exam-"}
def check(n, c, info=""):
    (OK if c else BAD).append(n); print(("PASS " if c else "FAIL ") + n + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def state(page):
    return await page.evaluate("""() => {
      const sel = p => [...document.querySelectorAll(`[data-testid^='${p}'][aria-selected='true']`)].filter(e => e.offsetParent !== null).map(e => e.getAttribute('data-testid'));
      return { url: location.pathname + location.search, tool: sel('rank-tool-')[0] || '', cut: sel('cut-exam-')[0] || '', rp: sel('rp-exam-')[0] || '', tm: sel('tm-exam-')[0] || '', col: sel('rank-exam-')[0] || '' };
    }""")
async def tab(page, t): await page.click(tid(t)); await asyncio.sleep(2.2)
async def exams_of(page):
    out = {}
    for t, k in (("cutoff", "cut"), ("rank", "rp"), ("target", "tm")):
        await page.click(tid(f"rank-tool-{t}")); await asyncio.sleep(1.8); out[t] = (await state(page))[k]
    return out
async def story_visit(page, sid, btn):
    await page.locator(tid(f"story-ring-{sid}")).scroll_into_view_if_needed()
    await page.click(tid(f"story-ring-{sid}")); await page.wait_for_selector(f"{tid('story-page-' + sid)} {tid('story-slide')}", timeout=15000); await asyncio.sleep(1)
    await page.click(tid(btn)); await page.wait_for_selector(tid("rank-screen"), timeout=30000); await asyncio.sleep(2.5)
    return await state(page)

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
        await tab(page, "tab-rank")
        own = await exams_of(page)
        await page.click(tid("rank-tool-compare")); await asyncio.sleep(1.5)  # student's own tool before visits: Compare
        base = await state(page); print("OWN exams:", own, "base tool:", base["tool"])
        for sid, btn in () if "dream" in sys.argv else (("advanced", "story-action"), ("advanced", "story-action-2"), ("comedk", "story-action"), ("comedk", "story-action-2"), ("pyq", "story-action")):
            await tab(page, "tab-index")
            if sid == "pyq":  # live story: go to its Rank slide (last) first
                await page.click(tid("story-ring-pyq")); await page.wait_for_selector(f"{tid('story-page-pyq')} {tid('story-slide')}", timeout=15000)
                for _ in range(4):
                    if await page.locator(f"{tid('story-page-pyq')} {tid('story-gem')}").count(): break
                    await page.mouse.click(W * 0.85, H * 0.35); await asyncio.sleep(0.8)
                await page.click(tid("story-action")); await page.wait_for_selector(tid("rank-screen"), timeout=30000); await asyncio.sleep(2.5)
                v = await state(page)
            else:
                v = await story_visit(page, sid, btn)
            print(f"VISIT {sid}/{btn}:", v)
            check(f"{sid}/{btn}: visit URL has src=story", "src=story" in v["url"] and "tool=" in v["url"], v["url"])
            await tab(page, "tab-index"); await tab(page, "tab-rank")
            back = await state(page)
            check(f"{sid}/{btn}: Home -> Rank tab: own tool + URL exactly /rank", back["tool"] == base["tool"] and back["url"] == "/rank", back)
            now = await exams_of(page)
            check(f"{sid}/{btn}: Cut off / Rank predictor / Target show OWN exams", now == own, (own, now))
            await page.click(tid("rank-tool-compare")); await asyncio.sleep(1)
        # Visit, then Rank tab tapped while already on Rank
        await tab(page, "tab-index"); v = await story_visit(page, "advanced", "story-action")
        await tab(page, "tab-rank"); again = await state(page)
        check("visit then Rank tab while on Rank: own tool + /rank", again["tool"] == base["tool"] and again["url"] == "/rank", again)
        now = await exams_of(page); check("... and own exams", now == own, (own, now))
        await page.click(tid("rank-tool-compare")); await asyncio.sleep(1)
        # Dream card link right after a story visit (no tab tap in between): College predictor, and a later tab tap keeps it
        await tab(page, "tab-index"); v = await story_visit(page, "advanced", "story-action")
        await tab(page, "tab-index")
        dbtn = None
        for t in ("home-dream-add", "home-dream-add-more"):
            if not dbtn and await page.locator(tid(t)).count(): dbtn = t
        if dbtn:
            await page.locator(tid(dbtn)).scroll_into_view_if_needed(); await page.click(tid(dbtn)); await asyncio.sleep(2.5)
            d = await state(page); check("story visit -> Home -> Dream card: College predictor", d["tool"] == "rank-tool-college", d)
            await tab(page, "tab-index"); await tab(page, "tab-rank"); d2 = await state(page)
            check("... later Rank tab tap keeps College predictor (Dream link behaviour)", d2["tool"] == "rank-tool-college", d2)
            await tab(page, "tab-index"); await page.locator(tid(dbtn)).scroll_into_view_if_needed(); await page.click(tid(dbtn)); await asyncio.sleep(2.5)
            await tab(page, "tab-index"); await tab(page, "tab-rank"); d3 = await state(page)
            check("Dream card alone (no story before) -> tab tap keeps College predictor", d3["tool"] == "rank-tool-college", d3)
        else: print("SKIP Dream card: no home-dream-add button on Home")
        check("no page errors", not errs, errs[:3]); check("no non-GET /api/jl", not blocked, blocked[:4])
        print(f"RESULT {W}: {len(OK)} passed, {len(BAD)} failed: {BAD}")
        await b.close()
asyncio.run(main())
