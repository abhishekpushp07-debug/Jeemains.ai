# T1 iter194: after a story opened Rank on another tool/exam, does a NORMAL Rank tab tap (no reload, tab stays mounted)
# show the student's own saved choice again? TEST A, read-only. Usage: python3 tests/t1_iter194_rank_return.py <width>
import asyncio, re, sys, time
from urllib.parse import parse_qs, urlparse
from playwright.async_api import async_playwright
sys.argv += [] if len(sys.argv) > 1 else ["390"]
W, H = int(sys.argv[1]), 844
BASE = [l.split("=", 1)[1].strip().rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
tid = lambda t: f'[data-testid="{t}"]'
blocked, errs, res = [], [], []

async def state(page):
    return await page.evaluate("""() => {
      const sel = p => [...document.querySelectorAll(`[data-testid^='${p}'][aria-selected='true']`)].filter(e => e.offsetParent !== null).map(e => e.getAttribute('data-testid'));
      return { url: location.pathname + location.search, tool: sel('rank-tool-'), cut: sel('cut-exam-'), col: sel('rank-exam-'), tm: sel('tm-exam-'), rp: sel('rp-exam-') };
    }""")

async def tab(page, name):
    await page.click(tid({"Rank": "tab-rank", "Home": "tab-index"}[name])); await asyncio.sleep(2.5)

async def story_to_rank(page, sid, which):
    await page.wait_for_selector(tid("home-stories"), timeout=30000)
    await page.locator(tid(f"story-ring-{sid}")).scroll_into_view_if_needed()
    await page.click(tid(f"story-ring-{sid}")); await asyncio.sleep(2.5)
    await page.click(tid(which)); await page.wait_for_selector(tid("rank-screen"), timeout=30000); await asyncio.sleep(2.5)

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
        await tab(page, "Rank"); base = await state(page); print("BASELINE normal Rank:", base)
        for sid, which in (("advanced", "story-action"), ("comedk", "story-action"), ("bitsat", "story-action-2")):
            await tab(page, "Home")
            await story_to_rank(page, sid, which); via = await state(page); print(f"VIA {sid}:", via)
            await tab(page, "Home"); await tab(page, "Rank"); back = await state(page); print(f"NORMAL after {sid}:", back)
            same = back["tool"] == base["tool"] and "exam=" not in back["url"]
            res.append((sid, same, base, back))
            print(("PASS" if same else "FAIL") + f" normal Rank tap after {sid} story shows own saved tool, no story params")
        # Inside the tool the story opened: is the exam the saved one again?
        print("pageerrors:", errs[:3], "blocked:", blocked[:5])
        await b.close()

asyncio.run(main())
