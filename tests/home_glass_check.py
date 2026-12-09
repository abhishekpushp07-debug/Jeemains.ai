# Home 2x2 cards as frosted glass (owner, 9 Dec 2026): each Home tile has its glass layer (a faint baby-pink haze in the
# top-left corner + gloss), keeps its size (168 tall at >= 360 wide, 150 below), its text and its tap; the JEE Main
# page's own boxes (same grid, another prefix) stay as they were. Read only: QA learner; every non-GET is stopped.
#   python3 tests/home_glass_check.py <width> <height>
import asyncio, sys
sys.path.insert(0, "/app/tests")
from shine_helpers import PHONE, PIN
from playwright.async_api import async_playwright

BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
tid = lambda t: f'[data-testid="{t}"]'
W, H = int(sys.argv[1]), int(sys.argv[2])
res = []
def ok(name, cond, info=""):
    res.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  {str(info)[:300]}"))

src = open("/app/frontend/app/(tabs)/index.tsx").read()
ok("code: only Home asks for glass", "<ExamGrid items={exams} glass />" in src)
ok("code: the JEE Main page's grid has no glass", '<ExamGrid items={boxes} prefix="exam-destination" testID="exam-sections" />' in open("/app/frontend/src/highchance/JeeMainPage.tsx").read())

TILES = """() => [...document.querySelectorAll('[data-testid^="home-tile-"]')].filter(e => !/-(glass|title|badge|badge-label|chip|description|ribbon)$/.test(e.dataset.testid))
  .map(e => { const r = e.getBoundingClientRect(); return { id: e.dataset.testid, w: Math.round(r.width), h: Math.round(r.height), x: Math.round(r.x),
    glass: !!document.querySelector(`[data-testid="${e.dataset.testid}-glass"]`), title: (document.querySelector(`[data-testid="${e.dataset.testid}-title"]`) || {}).innerText || "",
    over: (() => { const t = document.querySelector(`[data-testid="${e.dataset.testid}-title"]`); return t ? t.getBoundingClientRect().right > r.right + 0.5 : false; })() }; })"""

async def main():
    errs = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H})
        async def jl(route):
            if route.request.method != "GET" and "/api/jl/auth" not in route.request.url:
                await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page()
        page.on("pageerror", lambda x: errs.append(str(x)[:200]))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), PHONE)
        await page.fill(tid("entry-pin-input"), PIN)
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-exam-grid"), timeout=90000)
        await asyncio.sleep(2)
        tiles = await page.evaluate(TILES)
        want_h = 150 if W < 360 else 168
        ok("Home has its 2x2 tiles", len(tiles) >= 4, tiles)
        ok("every Home tile is glass", tiles and all(t["glass"] for t in tiles), tiles)
        ok(f"every Home tile keeps its height ({want_h})", tiles and all(t["h"] == want_h for t in tiles), [(t["id"], t["h"]) for t in tiles])
        ok("tiles stay inside the screen", tiles and all(t["x"] >= 0 and t["x"] + t["w"] <= W for t in tiles), tiles)
        ok("no title spills out of its tile", tiles and not any(t["over"] for t in tiles), [(t["id"], t["title"]) for t in tiles if t["over"]])
        first = tiles[0]["id"] if tiles else None
        if first:
            await page.click(tid(first))
            await page.wait_for_function("() => location.pathname !== '/' && location.pathname !== ''", timeout=30000)
            ok("a tile still opens its page", True)
        await b.close()
    ok("no page errors", not errs, errs)

asyncio.run(main())
print(f"\n{sum(res)} passed, {len(res) - sum(res)} failed at {W}x{H}")
sys.exit(0 if all(res) else 1)
