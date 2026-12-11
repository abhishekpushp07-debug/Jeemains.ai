# AITS "Analysis dekho" button (9 Dec 2026, the owner's phone: the button and the Today card kept growing after an
# AITS). The cause was in Shine: its turning square and glint were sized from the measured box and, on Android, fed that
# measurement back. They now sit in an absoluteFill layer whose size only its edges decide.
# The growth itself only happened on a phone, so this checks (1) the code keeps that layer, and (2) on the web the
# button and its card stay one steady height on the Today card (/live) and in AITS Analysis. Read only: the QA learner
# who took Mock 1; every non-GET is stopped.
#   python3 tests/aits_button_check.py <width> <height>
import asyncio, re, sys
sys.path.insert(0, "/app/tests")
from shine_helpers import PHONE, PIN
from playwright.async_api import async_playwright

BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
tid = lambda t: f'[data-testid="{t}"]'
W, H = int(sys.argv[1]), int(sys.argv[2])
res = []
def ok(name, cond, info=""):
    res.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  {str(info)[:300]}"))

src = open("/app/frontend/src/analysis/Shine.tsx").read()
ok("code: the turning square sits in an edge-sized layer", re.search(r'<View pointerEvents="none" style=\{StyleSheet\.absoluteFill\}>\s*<Animated\.View style=\{\[\{ position: "absolute", width: d, height: d', src) is not None)
ok("code: the glint sits in an edge-sized layer", re.search(r'<View pointerEvents="none" style=\{StyleSheet\.absoluteFill\}>\s*<Animated\.View style=\{\[corner \? styles\.cornerGlint', src) is not None)

async def steady(page, ids, rounds=6):
    seen = []
    for _ in range(rounds):
        seen.append(await page.evaluate("ids => ids.map(i => { const e = document.querySelector(`[data-testid=\"${i}\"]`); return e ? Math.round(e.getBoundingClientRect().height) : null; })", ids))
        await asyncio.sleep(1)
    return seen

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
        await page.wait_for_selector(tid("home-screen"), timeout=90000)
        await page.goto(BASE + "/live")
        # Today's AITS day moves every day: read its number from the card (the QA learner has attempted it)
        # Just after midnight IST the new day is live and not yet attempted (the QA learner never plays): then the Today
        # card has no button to measure, which is said plainly, and AITS Analysis below is still measured.
        await page.wait_for_selector('[data-testid^="series-day-"]', timeout=90000)
        await asyncio.sleep(3)
        btn = page.locator('[data-testid^="series-today-analysis-"]').first
        n = (await btn.get_attribute("data-testid")).rsplit("-", 1)[1] if await btn.count() else ""
        if not n:
            print("SKIP Today card: today's AITS paper is not attempted by the QA learner yet (the series day moved), nothing to measure")
        if n:
            live = await steady(page, [f"series-day-{n}", f"series-today-analysis-{n}"])
            ok("Today card: button and card keep one height for 6 s", len({tuple(x) for x in live}) == 1, live)
            ok("Today card: the button stays a button (at most 64 px tall)", live[-1][1] and live[-1][1] <= 64, live[-1])
        await page.goto(BASE + "/series-analysis")
        await page.wait_for_selector(tid("series-analysis-0-analysis"), timeout=60000)
        ana = await steady(page, ["series-analysis-0", "series-analysis-0-analysis"])
        ok("AITS Analysis: button and card keep one height for 6 s", len({tuple(x) for x in ana}) == 1, ana)
        ok("AITS Analysis: the button stays a button (at most 64 px tall)", ana[-1][1] and ana[-1][1] <= 64, ana[-1])
        await b.close()
    ok("no page errors", not errs, errs)

asyncio.run(main())
print(f"\n{sum(res)} passed, {len(res) - sum(res)} failed at {W}x{H}")
sys.exit(0 if all(res) else 1)
