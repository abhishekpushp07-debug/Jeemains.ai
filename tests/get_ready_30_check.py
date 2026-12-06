# Get Ready (owner, 5 Dec 2026): 30 seconds on the screen that last 45 real seconds, then the app begins the paper itself
# (the website's own 60-second window is never passed); "Begin now" always at the bottom of the screen without scrolling;
# the Solution state read again the moment the paper opens. Made-up papers (fx-gr-*) answered in the browser with the
# pack v7 fixture of tests/solution_stage_b_check.py. Signed in as TEST 9000004282; every non-GET to the real website
# outside /api/jl/auth is stopped (418) and listed. Run alone: python3 tests/get_ready_30_check.py [390|340]
import asyncio, os, sys, time
from playwright.async_api import async_playwright

_src = open("/app/tests/solution_stage_b_check.py").read()
exec(_src[:_src.index("async def main():")] + _src[_src.index("async def _not(page, t)"):_src.index("asyncio.run(main())")], globals())
OUT = f"/tmp/get_ready_30_{WIDTH}"
RUN = str(int(time.time()))[-6:]
H = 844

async def seconds(page): return int((await text_of(page, "get-ready-seconds")) or -1)

async def in_view(page, t):
    b = await page.locator(tid(t)).bounding_box()
    return bool(b) and b["y"] >= 0 and b["y"] + b["height"] <= H + 0.5, b

async def main():
    os.makedirs(OUT, exist_ok=True)
    errors = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": WIDTH, "height": H}, device_scale_factor=2)
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url}"); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page()
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004282")
        await page.fill(tid("entry-pin-input"), "4282")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
        await page.close()

        # 1. A fresh wait: 30 on the screen, slower than real seconds; Begin in view; it stays in view after scrolling.
        P = Paper(f"fx-gr-look-{RUN}", get_ready=True)
        page = await open_paper(ctx, P, errors, wait="get-ready-seconds")
        check("look: the kicker says 30 seconds", await _is(page, "get-ready-kicker", "GET SET · 30 SECONDS"), await text_of(page, "get-ready-kicker"))
        s0, t0 = await seconds(page), time.time()
        want = max(0, -(-(45 - (t0 - P.started_at)) // 1.5))
        check("look: the screen shows the 45 real seconds as 30 (started at 30)", abs(s0 - want) <= 1 and s0 <= 30, (s0, want, round(t0 - P.started_at, 1)))
        await asyncio.sleep(6)
        s1, t1 = await seconds(page), time.time()
        real = t1 - t0
        check("look: 6 real seconds take about 4 off the screen (30 over 45)", abs((s0 - s1) - real / 1.5) <= 1.01, (s0, s1, round(real, 2)))
        ok_, bb = await in_view(page, "get-ready-begin")
        check("look: Begin now is on the screen without scrolling", ok_, bb)
        ok_, lb = await in_view(page, "get-ready-load")
        check("look: the loading bar is on the screen too", ok_, lb)
        ok_, nb = await in_view(page, "get-ready-note")
        check("look: the countdown note is on the screen", ok_, nb)
        await page.screenshot(path=f"{OUT}/1_top.png")
        await page.mouse.move(WIDTH / 2, 300)
        await page.mouse.wheel(0, 2500)
        await asyncio.sleep(0.8)
        ok_, bb2 = await in_view(page, "get-ready-begin")
        check("look: after scrolling to the bottom, Begin is in the same place", ok_ and abs(bb2["y"] - bb["y"]) < 1, (bb, bb2))
        rb = await page.locator(tid("get-ready-rules")).bounding_box()
        fb = await page.locator(tid("get-ready-footer")).bounding_box()
        check("look: the last rule can scroll fully above the footer", rb and fb and rb["y"] + rb["height"] <= fb["y"] + 1, (rb, fb))
        check("look: no begin sent while waiting", P.count("begin") == 0, P.kinds())
        await page.screenshot(path=f"{OUT}/1_scrolled.png")
        # Begin now still works from the footer, and the Solution state is read again as the paper opens.
        states = P.count("state")
        await page.click(tid("get-ready-begin"))
        check("look: Begin now opens the paper", await wait_for(lambda: visible(page, "player-option-A"), 15))
        check("look: one begin sent", P.count("begin") == 1, P.kinds())
        check("look: the Solution state read again as the paper opened", await wait_for(soon(lambda: P.count("state") > states), 6), P.kinds())
        await page.close()

        # 2. The app reopened late in the wait: the same moment shows the same number, then the app begins at 45 s.
        P = Paper(f"fx-gr-auto-{RUN}", get_ready=True)
        P.started_at = time.time() - 25; P.ready_until = P.started_at + 60
        page = await open_paper(ctx, P, errors, wait="get-ready-seconds")
        # If the paper does not open by itself, these tell why: did the page try /begin, did a request fail, what did it log.
        seen_req, failed_req, logs = [], [], []
        page.on("request", lambda r: seen_req.append(f"{round(time.time() - P.started_at, 1)} {r.method} {r.url.split('/api/')[-1][:90]}") if "/api/" in r.url else None)
        page.on("requestfailed", lambda r: failed_req.append(f"{round(time.time() - P.started_at, 1)} {r.method} {r.url.split('/api/')[-1][:90]} {r.failure}"))
        page.on("console", lambda m: logs.append(f"{m.type}: {m.text[:160]}") if m.type in ("error", "warning") else None)
        s, t = await seconds(page), time.time()
        want = max(0, -(-(45 - (t - P.started_at)) // 1.5))
        check("auto: reopened late shows the same moment's number", abs(s - want) <= 1, (s, want, round(t - P.started_at, 1)))
        opened_ok = await wait_for(lambda: visible(page, "player-option-A"), 20)
        if not opened_ok:  # what the page was doing: is it alive, seen as visible, what does the wait show
            diag = await page.evaluate("() => [document.visibilityState, document.hasFocus(), Math.round(performance.now()), (document.querySelector('[data-testid=\"get-ready-seconds\"]') || {}).innerText]")
            await page.screenshot(path=f"/tmp/get_ready_30_auto_fail_{WIDTH}.png")
            print("AUTO DIAG", diag, P.kinds(), round(time.time() - P.started_at, 1), flush=True)
            print("AUTO REQUESTS", seen_req[-25:], flush=True)
            print("AUTO FAILED", failed_req[-10:], flush=True)
            print("AUTO CONSOLE", logs[-10:], flush=True)
        check("auto: the paper opens by itself at 45 s", opened_ok)
        opened = time.time()
        check("auto: the app sent begin once, about 45 s in, before the website's 60", P.count("begin") == 1 and opened - P.started_at < 52, (P.kinds(), round(opened - P.started_at, 1)))
        check("auto: the paper's clock runs after it", await wait_for(lambda: visible(page, "player-timer"), 8))
        await page.close()

        # 3. Begin cannot reach the website at 45 s: "Paper khul raha hai…", tried again; the paper opens when it goes through.
        P = Paper(f"fx-gr-noline-{RUN}", get_ready=True)
        P.started_at = time.time() - 42; P.ready_until = P.started_at + 60
        fails = {"n": 0}
        async def flaky(route):
            if route.request.method == "POST" and route.request.url.split("?")[0].endswith("/begin") and fails["n"] < 2:
                fails["n"] += 1; P.log.append(("begin-lost",)); await route.abort(); return
            await handler(route, P)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.route("**/attempts/" + P.pid + "**", flaky)
        await page.goto(BASE + "/attempt/" + P.pid)
        await page.wait_for_selector(tid("get-ready-seconds"), timeout=60000)
        check("noline: at 0 the note says the paper is opening", await wait_for(lambda: _text(page, "get-ready-note", "Paper khul raha hai"), 10), await text_of(page, "get-ready-note"))
        check("noline: the screen never shows below 0", await seconds(page) >= 0, await seconds(page))
        check("noline: tried again until it went through", await wait_for(lambda: visible(page, "player-option-A"), 20) and fails["n"] == 2 and P.count("begin") == 1, (fails, P.kinds()))
        await page.close()

        # 3b. A reply without the Solution block (pack v7 §2.2, 5 Dec): the state is read once, and the button shows.
        P = Paper(f"fx-gr-noblock-{RUN}")
        body = P.body
        P.body = lambda: {k: v for k, v in body().items() if k != "solution"} if P.count("state") == 0 else body()
        page = await open_paper(ctx, P, errors, wait="player-option-A")
        check("noblock: the state read once", await wait_for(soon(lambda: P.count("state") >= 1), 8) and P.count("state") == 1, P.kinds())
        check("noblock: the button shows", await wait_for(lambda: visible(page, "player-solution-button"), 8))
        await page.close()

        # 4. An untimed paper and a paper with no Get Ready are unchanged (straight to the question, no begin sent).
        P = Paper(f"fx-gr-straight-{RUN}")
        page = await open_paper(ctx, P, errors)
        check("straight: no Get Ready, no begin", not await visible(page, "get-ready-screen") and P.count("begin") == 0, P.kinds())
        await page.close()

        check("no page errors", not errors, errors[:3])
        check("nothing written to the website", not blocked, blocked[:5])
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed  (width {WIDTH})")
    for x in BAD: print("  FAILED:", x)

asyncio.run(main())
