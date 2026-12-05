# T1 (iteration after 5 Dec 2026): independent Get Ready edge checks on made-up papers (fixture of
# tests/solution_stage_b_check.py): no started_at (60 s window assumed), begin failing then retried every ~3 s,
# app hidden/shown across the 45 s mark (page visibility), a short website window (20 s), Solution re-read after begin.
# Signed in as TEST 9000004282; every non-GET to the real website outside /api/jl/auth is stopped (418) and listed.
# Run alone: python3 tests/t1_get_ready_edge_check.py [390|340]
import asyncio, json, os, sys, time
from playwright.async_api import async_playwright

_src = open("/app/tests/solution_stage_b_check.py").read()
exec(_src[:_src.index("async def main():")] + _src[_src.index("async def _not(page, t)"):_src.index("asyncio.run(main())")], globals())
OUT = f"/tmp/t1_get_ready_edge_{WIDTH}"
RUN = str(int(time.time()))[-6:]

async def secs(page):
    t = await text_of(page, "get-ready-seconds")
    return int(t) if t.strip().isdigit() else -1

async def open2(ctx, P, errors, fail_begin=0, nostart=False, offset=None, window=60):
    page = await ctx.new_page()
    P.armed = offset is None
    page.on("pageerror", lambda e: errors.append(str(e)))
    P.begin_times, P.fails = [], fail_begin
    async def h(route):
        r = route.request
        u = r.url.split("?")[0]
        if not P.armed and r.method == "GET" and u.endswith(f"/attempts/{P.pid}"):
            P.armed = True; P.started_at = time.time() - offset; P.ready_until = P.started_at + window; P.ru = P.ready_until
        if r.method == "POST" and u.endswith(f"/attempts/{P.pid}/begin"):
            P.begin_times.append(time.time())
            if P.fails > 0:
                P.fails -= 1
                return await route.fulfill(status=503, content_type="application/json", body=json.dumps({"data": None, "error": {"code": "busy", "message": "busy"}, "meta": {"api_version": "1"}}))
        if nostart and r.method == "GET" and u.endswith(f"/attempts/{P.pid}"):
            body = P.body(); body.pop("started_at", None); P.log.append(("get",))
            return await route.fulfill(status=200, content_type="application/json", body=env_ok(body))
        return await handler(route, P)
    await page.route("**/attempts/" + P.pid + "**", h)
    await page.goto(BASE + "/attempt/" + P.pid)
    await page.wait_for_selector(tid("get-ready-seconds"), timeout=60000)
    return page

async def set_hidden(page, hidden):
    await page.evaluate("""(h) => {
        Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => h ? 'hidden' : 'visible' });
        Object.defineProperty(document, 'hidden', { configurable: true, get: () => h });
        document.dispatchEvent(new Event('visibilitychange'));
    }""", hidden)

async def main():
    os.makedirs(OUT, exist_ok=True)
    errors = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": WIDTH, "height": 844}, device_scale_factor=2)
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

        # 1. No started_at, begin fails twice: 60 s window assumed (begin ~45 s = ready_until-15), retried ~3 s apart.
        try:
            P = Paper(f"fx-t1gr-nostart-{RUN}", get_ready=True)
            page = await open2(ctx, P, errors, fail_begin=2, nostart=True, offset=25)
            ru = P.ru
            s, el = await secs(page), time.time() - (ru - 60)
            want = max(0, -(-(45 - el) // 1.5))
            check("1: no started_at: number as for a 60 s window", abs(s - want) <= 1, (s, want, round(el, 1)))
            check("1: kicker still GET SET · 30 SECONDS", await _is(page, "get-ready-kicker", "GET SET · 30 SECONDS"), await text_of(page, "get-ready-kicker"))
            check("1: first begin at ~45 s (ready_until-15)", await wait_for(soon(lambda: len(P.begin_times) >= 1), 25) and abs(P.begin_times[0] - (ru - 15)) < 2.5,
                  [round(t - ru, 1) for t in P.begin_times])
            await asyncio.sleep(1.2)
            body = await page.locator("body").inner_text()
            check("1: 'Paper khul raha hai' while begin is refused", "Paper khul raha hai" in body, body[:200])
            await page.screenshot(path=f"{OUT}/1_retry.png")
            check("1: paper opens after the retries", await wait_for(lambda: visible(page, "player-option-A"), 15))
            gaps = [round(b2 - b1, 1) for b1, b2 in zip(P.begin_times, P.begin_times[1:])]
            check("1: 3 begins, ~3 s apart, before the website's 60", len(P.begin_times) == 3 and all(2.5 <= g <= 4.5 for g in gaps) and P.begin_times[-1] < ru, (len(P.begin_times), gaps))
            check("1: Solution state read again after begin", await wait_for(soon(lambda: P.count("state") >= 1), 8), P.kinds()[-8:])
            await page.close()
        except Exception as e: check("1: ran", False, e)

        # 2. Hidden across the 45 s mark, then shown: no double begin, paper open, same clock.
        try:
            P = Paper(f"fx-t1gr-hide-{RUN}", get_ready=True)
            page = await open2(ctx, P, errors, offset=38)
            ru = P.ru
            await set_hidden(page, True)
            await asyncio.sleep(max(0, P.started_at + 50 - time.time()))
            hidden_begins = len(P.begin_times)
            print("   2: begins sent while hidden:", hidden_begins)
            await set_hidden(page, False)
            check("2: shown again: paper open", await wait_for(lambda: visible(page, "player-option-A"), 12))
            await asyncio.sleep(3)
            check("2: exactly one begin in all", len(P.begin_times) == 1, len(P.begin_times))
            check("2: begin before the website's own 60 s", P.begin_times and P.begin_times[0] < ru, [round(t - P.started_at, 1) for t in P.begin_times])
            await page.close()
        except Exception as e: check("2: ran", False, e)

        # 3. Short website window (20 s): never stretched, begins at or before ready_until.
        try:
            P = Paper(f"fx-t1gr-short-{RUN}", get_ready=True)
            page = await open2(ctx, P, errors, offset=0, window=20)
            ru = P.ru
            s = await secs(page)
            check("3: short window counts from ≤ 20", 0 < s <= 20, s)
            check("3: paper opens by 20 s (website window)", await wait_for(lambda: visible(page, "player-option-A"), 30))
            opened = time.time()
            check("3: never passed the website's 20 s", opened <= ru + 1.5, round(opened - P.started_at, 1))
            print("   3: begins sent by the app in a 20 s window:", [round(t - P.started_at, 1) for t in P.begin_times])
            await page.close()
        except Exception as e: check("3: ran", False, e)

        # 4. Manual Begin at the very moment of the auto begin: at most 2 begins, no error box.
        try:
            P = Paper(f"fx-t1gr-race-{RUN}", get_ready=True)
            page = await open2(ctx, P, errors, offset=42.5)
            await asyncio.sleep(max(0, P.started_at + 44.9 - time.time()))
            try: await page.click(tid("get-ready-begin"), timeout=1500)
            except Exception: pass
            check("4: paper opens", await wait_for(lambda: visible(page, "player-option-A"), 10))
            check("4: begin sent at most twice", 1 <= len(P.begin_times) <= 2, len(P.begin_times))
            await page.close()
        except Exception as e: check("4: ran", False, e)

        check("no page errors", not errors, errors[:3])
        check("nothing written to the real website", not blocked, blocked[:5])
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed  (width {WIDTH})")
    for x in BAD: print("  FAILED:", x)

asyncio.run(main())
