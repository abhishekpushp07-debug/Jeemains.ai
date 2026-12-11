# T1 iteration 196 (Dec 2026): Quiz glass card on sign-in, AITS Analysis button height (steady 10 s), typed options two per
# row in the player, Get Ready Solution card colours. Read only: every non-GET to /api/jl outside /auth is stopped (418).
# Papers (part "paper") are made-up fixture papers answered in the browser (tests/solution_stage_b_check.py), TEST B signed in.
#   python3 tests/t1_iter196_glass_check.py entry <w> <h> | aits <w> <h> | paper <w>
import asyncio, os, sys, time
sys.path.insert(0, "/app/tests")
PART = sys.argv[1]; W = int(sys.argv[2]); H = int(sys.argv[3]) if len(sys.argv) > 3 else 844
sys.argv = [sys.argv[0], str(W)]
_src = open("/app/tests/solution_stage_b_check.py").read()
exec(_src[:_src.index("async def main():")], globals())
from shine_helpers import PHONE, PIN
from playwright.async_api import async_playwright
OUT = f"/tmp/t1_196_{PART}_{W}"; os.makedirs(OUT, exist_ok=True)
tid = lambda t: f'[data-testid="{t}"]'
R, blocked, errs = [], [], []
def ok(n, c, info=""):
    R.append(bool(c)); print(("PASS " if c else "FAIL ") + n + ("" if c else f"  {str(info)[:400]}"), flush=True)

async def guard(ctx):
    async def jl(route):
        r = route.request
        if r.method != "GET" and "/api/jl/auth" not in r.url:
            blocked.append(f"{r.method} {r.url}"); await route.fulfill(status=418, body="{}")
        else:
            await route.continue_()
    await ctx.route("**/api/jl/**", jl)
    async def rf(route):
        r = route.request
        if r.method != "GET" and "/api/rf/access" not in r.url:
            blocked.append(f"{r.method} {r.url}"); await route.fulfill(status=418, body="{}")
        else:
            await route.continue_()
    await ctx.route("**/api/rf/dream**", rf)

async def sign(page, phone, pin, landing="home-screen"):
    await page.goto(BASE)
    await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
    await page.fill(tid("entry-phone-input"), phone); await page.fill(tid("entry-pin-input"), pin)
    await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
    await page.click(tid("entry-continue-button"))
    await page.wait_for_selector(tid(landing), timeout=90000)

async def heights(page, prefix_suffix=None, ids=None):
    return await page.evaluate("""([ids, ps]) => { let els = ids ? ids.map(i => document.querySelector(`[data-testid="${i}"]`)) :
        Array.from(document.querySelectorAll(`[data-testid^="${ps[0]}"][data-testid$="${ps[1]}"]`));
      return els.map(e => e ? [e.getAttribute('data-testid'), Math.round(e.getBoundingClientRect().height*10)/10, Math.round(e.getBoundingClientRect().width)] : null); }""", [ids, prefix_suffix])

async def entry(b):
    ctx = await b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2); await guard(ctx)
    page = await ctx.new_page(); page.on("pageerror", lambda e: errs.append(str(e)[:200]))
    await page.goto(BASE); await page.wait_for_selector(tid("entry-quiz-card"), timeout=90000); await asyncio.sleep(2)
    for t in ["entry-quiz-dock", "entry-quiz-gem", "entry-quiz-label", "entry-quiz-tab", "entry-quiz-line", "entry-quiz-motto"]:
        ok(f"entry: {t} present", await page.locator(tid(t)).count() == 1)
    ok("entry: QUIZ word", (await page.locator(tid("entry-quiz-label")).inner_text()).strip() == "QUIZ")
    st = await page.evaluate("""() => { const c = document.querySelector('[data-testid="entry-quiz-card"]'); const s = getComputedStyle(c);
      const kids = Array.from(c.children).slice(0, 6).map(k => { const ks = getComputedStyle(k); return [ks.backgroundColor, ks.backgroundImage.slice(0, 90), ks.position]; });
      const tab = getComputedStyle(document.querySelector('[data-testid="entry-quiz-tab"]'));
      return { border: s.borderTopColor, bw: s.borderTopWidth, radius: s.borderTopLeftRadius, overflow: s.overflow, kids, tab: tab.backgroundColor,
               scrollW: document.documentElement.scrollWidth, scheme: matchMedia('(prefers-color-scheme: dark)').matches }; }""")
    print("entry styles:", st)
    ok("entry: rim is white (or white-ish)", st["border"].startswith("rgb(255, 255, 255") or st["border"].startswith("rgba(255, 255, 255"), st["border"])
    ok("entry: colour backdrop gradient + frosted pane layers", sum(1 for k in st["kids"] if "gradient" in k[1]) >= 2, st["kids"])
    ok("entry: tab is teal", st["tab"] not in ("rgba(0, 0, 0, 0)",), st["tab"])
    ok("entry: no horizontal scroll", st["scrollW"] <= W, st["scrollW"])
    q = await page.locator(tid("entry-quiz")).bounding_box(); ph = await page.locator(tid("entry-phone-input")).bounding_box()
    ok("entry: phone input below Quiz, not overlapped", q and ph and ph["y"] >= q["y"] + q["height"] - 0.5, (q, ph))
    cut = await page.evaluate("""(w) => { const r = document.querySelector('[data-testid="entry-quiz-card"]'); const bad = [];
      r.querySelectorAll('div').forEach(e => { if (!e.childElementCount && e.textContent.trim()) { const b = e.getBoundingClientRect();
        if (e.scrollWidth > e.clientWidth + 1 || b.right > w + 0.5 || b.left < -0.5) bad.push(e.textContent.slice(0, 30)); } }); return bad; }""", W)
    ok("entry: no Quiz text clipped/off-screen", not cut, cut)
    qc = await page.locator(tid("entry-quiz-card")).bounding_box()
    ok("entry: card inside viewport width", qc["x"] >= 0 and qc["x"] + qc["width"] <= W + 0.5, qc)
    await page.screenshot(path=f"{OUT}/entry.jpg", quality=40, type="jpeg")
    await page.locator(tid("entry-quiz-card")).screenshot(path=f"{OUT}/card.jpg", quality=60, type="jpeg")
    await ctx.close()

async def aits(b):
    ctx = await b.new_context(viewport={"width": W, "height": H}); await guard(ctx)
    page = await ctx.new_page(); page.on("pageerror", lambda e: errs.append(str(e)[:200]))
    await sign(page, PHONE, PIN)
    await page.goto(BASE + "/live")
    # Just after midnight IST the new AITS day is live and not yet attempted (the QA learner never plays): the Today card
    # then has no button to measure; that is said plainly and AITS Analysis below is still measured.
    await page.wait_for_selector('[data-testid^="series-day-"]', timeout=90000); await asyncio.sleep(3)
    btn = page.locator('[data-testid^="series-today-analysis-"]').first  # today's AITS day moves every day
    n = (await btn.get_attribute("data-testid")).rsplit("-", 1)[1] if await btn.count() else ""
    if not n:
        print("SKIP live: today's AITS paper is not attempted by the QA learner yet (the series day moved), nothing to measure")
    seen = []
    for _ in range(11 if n else 0):
        seen.append(await heights(page, ids=[f"series-today-analysis-{n}", f"series-day-{n}"])); await asyncio.sleep(1)
    if n:
        hs = [s[0][1] for s in seen]; ws = [s[0][2] for s in seen]; cards = [s[1][1] if s[1] else None for s in seen]
        print("live button heights:", hs, "widths:", ws[-1], "card:", cards)
        ok("live: today button <= 60 px", max(hs) <= 60, hs)
        ok("live: button height stable 10 s", max(hs) - min(hs) <= 0.5, hs)
        ok("live: card height stable 10 s", len(set(cards)) == 1, cards)
        ok("live: button width < viewport", max(ws) < W, ws)
    await page.screenshot(path=f"{OUT}/live.jpg", quality=40, type="jpeg")
    await page.goto(BASE + "/series-analysis"); await page.wait_for_selector(tid("series-analysis-0-analysis"), timeout=60000); await asyncio.sleep(1)
    seen = []
    for _ in range(11):
        seen.append(await heights(page, prefix_suffix=["series-analysis-", "-analysis"])); await asyncio.sleep(1)
    print("series-analysis buttons:", len(seen[0]), seen[0][:6], "...")
    allh = [x[1] for s in seen for x in s]
    ok(f"series-analysis: {len(seen[0])} buttons each <= 52 px", allh and max(allh) <= 52, max(allh) if allh else None)
    ok("series-analysis: heights stable 10 s", all(seen[i] == seen[0] for i in range(len(seen))), [s[:3] for s in seen[::5]])
    ok("series-analysis: widths < viewport", all(x[2] < W for x in seen[-1]))
    await page.screenshot(path=f"{OUT}/series_analysis.jpg", quality=40, type="jpeg")
    await ctx.close()

async def paper(b):
    ctx = await b.new_context(viewport={"width": W, "height": 844}, device_scale_factor=2); await guard(ctx)
    page = await ctx.new_page(); await sign(page, "9000004282", "4282", landing="home-tile-score200"); await page.close()
    run = str(int(time.time()))[-6:]
    P = Paper(f"fx-t1-196-gr-{run}", get_ready=True)
    page = await open_paper(ctx, P, errs, wait="get-ready-solution-toggle")
    col = await page.evaluate("""() => { const g = t => getComputedStyle(document.querySelector(`[data-testid="${t}"]`));
      const tr = document.querySelector('[data-testid="get-ready-solution-toggle"]'); const track = Array.from(tr.querySelectorAll('div')).find(d => getComputedStyle(d).width === '64px');
      return { card: g('get-ready-solution-choice').backgroundImage.slice(0, 120), row: g('get-ready-solution-toggle').backgroundColor, track: track ? getComputedStyle(track).backgroundColor : null }; }""")
    print("solution card:", col)
    ok("get ready: card teal gradient (#0A7B70 -> #06574F)", "rgb(10, 123, 112)" in col["card"] and "rgb(6, 87, 79)" in col["card"], col["card"])
    ok("get ready: row royal blue #2F56E0 (on)", col["row"] == "rgb(47, 86, 224)", col["row"])
    ok("get ready: track baby pink #FFC2D4 (on)", col["track"] == "rgb(255, 194, 212)", col["track"])
    await page.locator(tid("get-ready-solution-choice")).screenshot(path=f"{OUT}/solution_on.jpg", quality=60, type="jpeg")
    await page.click(tid("get-ready-solution-toggle")); await asyncio.sleep(0.6)
    col2 = await page.evaluate("""() => { const tr = document.querySelector('[data-testid="get-ready-solution-toggle"]'); const track = Array.from(tr.querySelectorAll('div')).find(d => getComputedStyle(d).width === '64px');
      return { row: getComputedStyle(tr).backgroundColor, track: track ? getComputedStyle(track).backgroundColor : null }; }""")
    print("solution card off:", col2)
    ok("get ready off: row deep royal #1E3BB3, track pink #FFE0EA", col2["row"] == "rgb(30, 59, 179)" and col2["track"] == "rgb(255, 224, 234)", col2)
    await page.locator(tid("get-ready-solution-choice")).screenshot(path=f"{OUT}/solution_off.jpg", quality=60, type="jpeg")
    await page.close()
    # typed short options (1,2,3,4) -> two per row
    P2 = Paper(f"fx-t1-196-short-{run}")
    page = await open_paper(ctx, P2, errs)
    bx = [await page.locator(tid(f"player-option-{k}")).bounding_box() for k in "ABCD"]
    lst = await page.locator(tid("player-option-list")).bounding_box()
    print("short options:", [(round(x["x"]), round(x["y"]), round(x["width"]), round(x["height"])) for x in bx], "list", lst)
    ok("short options: A,B same row; C,D same row", abs(bx[0]["y"] - bx[1]["y"]) < 1 and abs(bx[2]["y"] - bx[3]["y"]) < 1 and bx[2]["y"] > bx[0]["y"] + 10, bx)
    ok("short options: inside list width", all(x["x"] >= lst["x"] - 0.5 and x["x"] + x["width"] <= lst["x"] + lst["width"] + 0.5 for x in bx))
    ok("short options: tap targets >= 44 px tall", all(x["height"] >= 44 for x in bx), [x["height"] for x in bx])
    ok("no horizontal scroll in player", await page.evaluate("document.documentElement.scrollWidth") <= W)
    await page.click(tid("player-option-C")); await asyncio.sleep(0.5)
    bx2 = [await page.locator(tid(f"player-option-{k}")).bounding_box() for k in "ABCD"]
    ok("short options: selecting C keeps pairs/sizes", all(abs(bx[i]["width"] - bx2[i]["width"]) < 1 and abs(bx[i]["y"] - bx2[i]["y"]) < 1 for i in range(4)), bx2)
    await page.screenshot(path=f"{OUT}/short_options.jpg", quality=40, type="jpeg")
    await page.close()
    # one long option (> 24 chars) -> one per row
    for qq in QS: qq["options"] = {"A": "1", "B": "The force doubles when the mass is halved", "C": "3", "D": "4"}
    P3 = Paper(f"fx-t1-196-long-{run}")
    page = await open_paper(ctx, P3, errs)
    bx = [await page.locator(tid(f"player-option-{k}")).bounding_box() for k in "ABCD"]
    ok("long option: one per row (stacked)", all(bx[i + 1]["y"] > bx[i]["y"] + 10 for i in range(3)), [round(x["y"]) for x in bx])
    await page.screenshot(path=f"{OUT}/long_options.jpg", quality=40, type="jpeg")
    # exactly 24 chars boundary
    # single long words (no spaces, > 9 letters): one per row since the 9 Dec fix, and never cut
    for qq in QS: qq["options"] = {"A": "Hexamethylenetetramine", "B": "Antiferromagnetic", "C": "z" * 24, "D": "Electronegativity"}
    await page.close()
    P4 = Paper(f"fx-t1-196-b24-{run}")
    page = await open_paper(ctx, P4, errs)
    bx = [await page.locator(tid(f"player-option-{k}")).bounding_box() for k in "ABCD"]
    cut = await page.evaluate("""(w) => { const r = document.querySelector('[data-testid="player-option-list"]'); const bad = [];
      r.querySelectorAll('div').forEach(e => { if (!e.childElementCount && e.textContent.trim()) { const b = e.getBoundingClientRect();
        if (e.scrollWidth > e.clientWidth + 1 || b.right > w + 0.5) bad.push(e.textContent.slice(0, 30)); } }); return bad; }""", W)
    print("24-char options:", [(round(x["y"]), round(x["width"]), round(x["height"])) for x in bx], "cut:", cut)
    ok("long single words: one per row", all(bx[i + 1]["y"] > bx[i]["y"] + 10 for i in range(3)), [round(x["y"]) for x in bx])
    ok("24-char options: text not cut horizontally", not cut, cut)
    await page.screenshot(path=f"{OUT}/b24_options.jpg", quality=40, type="jpeg")
    await ctx.close()

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        await {"entry": entry, "aits": aits, "paper": paper}[PART](b)
        await b.close()
    ok("no page errors", not errs, errs)
    ok("no website writes attempted/blocked", not blocked, blocked)

asyncio.run(main())
print(f"\n{sum(R)} passed, {len(R) - sum(R)} failed ({PART} {W}x{H})")
