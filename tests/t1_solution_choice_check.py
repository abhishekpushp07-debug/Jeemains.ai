# T1 (5 Dec 2026): independent edge checks of the Get Ready "Solution dekhna hai?" choice, on made-up papers (fx-t1c-*)
# answered in the browser with the pack v7 fixture of tests/solution_stage_b_check.py (Paper + handler reused).
# Signed in as TEST 9000004282; every non-GET to the real website outside /api/jl/auth is stopped (418) and listed.
# Run alone (never beside another browser check):  python3 tests/t1_solution_choice_check.py [390|340]
import asyncio, os, sys, time
from playwright.async_api import async_playwright

_src = open("/app/tests/solution_stage_b_check.py").read()
exec(_src[:_src.index("async def main():")] + _src[_src.index("async def _not(page, t)"):_src.index("asyncio.run(main())")], globals())
OUT = f"/tmp/t1_solution_choice_{WIDTH}"
RUN = str(int(time.time()))[-6:]  # fresh attempt ids each run (the choice is kept per attempt id on the phone)

async def stored(page, pid):
    return await page.evaluate("(k) => { for (let i = 0; i < localStorage.length; i++) { const n = localStorage.key(i); if (n.includes(k)) return [n, localStorage.getItem(n)]; } return null; }", f"jl_solution_wanted_{pid}")

async def clipped(page, root):
    # texts inside `root` whose content is wider/taller than their box (cut), or that leave the screen
    return await page.evaluate("""([sel, w]) => { const r = document.querySelector(sel); if (!r) return ['no root'];
      const bad = []; r.querySelectorAll('div[dir], div').forEach(e => { if (!e.childElementCount && e.textContent.trim()) {
        const b = e.getBoundingClientRect(); if (e.scrollWidth > e.clientWidth + 1 || b.right > w + 0.5 || b.left < -0.5) bad.push(e.textContent.slice(0, 40)); } });
      return bad; }""", [tid(root), WIDTH])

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
        # What the browser saw of the paper's Begin (8 Dec gate: B's own begin never reached the fixture once, the same as
        # get_ready_30 once on 5 Dec; cause not established yet). Shown with B's check when it fails.
        diag, t_ref = [], time.time()
        ctx.on("request", lambda r: diag.append(f"{round(time.time() - t_ref, 1)} sent {r.method} {r.url.split('/api/')[-1][:70]}") if "/begin" in r.url else None)
        ctx.on("requestfailed", lambda r: diag.append(f"{round(time.time() - t_ref, 1)} failed {r.method} {r.url.split('/api/')[-1][:70]} {r.failure}") if "/api/" in r.url else None)
        ctx.on("console", lambda m: diag.append(f"{round(time.time() - t_ref, 1)} console {m.type}: {m.text[:140]}") if m.type in ("error", "warning") else None)
        page = await ctx.new_page()
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004282")
        await page.fill(tid("entry-pin-input"), "4282")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
        await page.close()

        # A. Get Ready: place, words, role; rapid taps; the choice survives a reload during Get Ready; layout.
        P = Paper(f"fx-t1c-rapid-{RUN}", get_ready=True)
        page = await open_paper(ctx, P, errors, wait="get-ready-solution-toggle")
        cd = await page.locator(tid("get-ready-countdown")).bounding_box()
        ti = await page.locator(tid("get-ready-paper")).bounding_box()
        cb = await page.locator(tid("get-ready-solution-choice")).bounding_box()
        rb = await page.locator(tid("get-ready-rules")).bounding_box()
        check("A: card below countdown/hero and above the rules", cd and ti and cb and rb and cb["y"] >= ti["y"] + ti["height"] - 1 and cb["y"] + cb["height"] <= rb["y"] + 1, (cd, ti, cb, rb))
        check("A: question words", await _is(page, "get-ready-solution-choice-question", "Kya sawaalon par Solution dekhna hai?"), await text_of(page, "get-ready-solution-choice-question"))
        check("A: role switch, checked by default", await _attr(page, "get-ready-solution-toggle", "role", "switch") and await _attr(page, "get-ready-solution-toggle", "aria-checked", "true"))
        check("A: three rule lines on a timed paper", all([await visible(page, f"get-ready-solution-choice-line-{i}") for i in range(3)]))
        tb = await page.locator(tid("get-ready-solution-toggle")).bounding_box()
        check("A: toggle >= 48 px and inside the screen", tb and tb["height"] >= 48 and tb["x"] >= 0 and tb["x"] + tb["width"] <= WIDTH, tb)
        cut = await clipped(page, "get-ready-solution-choice")
        check("A: no text cut or off-screen in the card (on)", not cut, cut)
        await page.screenshot(path=f"{OUT}/A_on.png")
        cx, cy = tb["x"] + tb["width"] / 2, tb["y"] + tb["height"] / 2
        for _ in range(9):
            await page.mouse.click(cx, cy)
        await asyncio.sleep(1)
        check("A: 9 rapid taps end OFF", await _attr(page, "get-ready-solution-toggle", "aria-checked", "false"), await page.locator(tid("get-ready-solution-toggle")).get_attribute("aria-checked"))
        check("A: label follows (Nahi dekhne) and the off line shows", await _is(page, "get-ready-solution-choice-label", "Nahi dekhne") and await visible(page, "get-ready-solution-choice-off") and not await visible(page, "get-ready-solution-choice-line-0"))
        for _ in range(10):
            await page.mouse.click(cx, cy, delay=5)
        await asyncio.sleep(1)
        check("A: 10 more rapid taps stay OFF", await _attr(page, "get-ready-solution-toggle", "aria-checked", "false"))
        check("A: kept on the phone for this attempt", (await stored(page, P.pid) or [None, ""])[1] in ("false",) or "false" in str(await stored(page, P.pid)), await stored(page, P.pid))
        cut = await clipped(page, "get-ready-solution-choice")
        check("A: no text cut or off-screen in the card (off)", not cut, cut)
        await page.screenshot(path=f"{OUT}/A_off.png")
        await page.reload()
        await page.wait_for_selector(tid("get-ready-solution-toggle"), timeout=60000)
        await asyncio.sleep(1.2)
        check("A: reload during Get Ready keeps OFF", await _attr(page, "get-ready-solution-toggle", "aria-checked", "false"))
        check("A: no begin sent while choosing", P.count("begin") == 0, P.kinds())
        await page.close()

        # B. Countdown ends by itself with the toggle off (no Begin press): band on every question; offline stays band.
        # (5 Dec: the 30 shown seconds last 45; at 45 s the app begins the paper itself, before the website's 60.)
        P = Paper(f"fx-t1c-auto-{RUN}", get_ready=True)
        # 20 s before the app's own begin (at 45 s): room for a slow page load before the toggle is pressed.
        P.started_at = time.time() - 25; P.ready_until = P.started_at + 60
        page = await open_paper(ctx, P, errors, wait="get-ready-solution-toggle")
        await page.click(tid("get-ready-solution-toggle"))
        check("B: off before the wait ends", await wait_for(lambda: _attr(page, "get-ready-solution-toggle", "aria-checked", "false"), 4))
        check("B: the paper opens by itself at 45 s", await wait_for(lambda: visible(page, "player-option-A"), 30), round(time.time() - P.started_at, 1))
        check("B: the app sent Begin itself, once, before the website's own end", P.count("begin") == 1 and time.time() < P.started_at + 60, (P.kinds(), round(time.time() - P.started_at, 1), blocked[-3:], f"opened at {round(P.started_at + 25 - t_ref, 1)}+25 s", diag[-8:]))
        check("B: Solution band on Q1", await wait_for(lambda: _is(page, "player-solution-label", "Solution band"), 6), await text_of(page, "player-solution-label"))
        check("B: aria-disabled true", await disabled(page, "player-solution-button"))
        check("B: no toggle and no old rule card in the paper", not await visible(page, "get-ready-solution-toggle") and await page.locator(tid("player-solution-rules")).count() == 0)
        for _ in range(3):
            await page.locator(tid("player-solution-button")).click(force=True)
        await asyncio.sleep(1.5)
        check("B: presses send no open, no sheet", P.count("open") == 0 and not await visible(page, "solution-sheet"), P.kinds())
        puts = P.count("put")
        await page.click(tid("player-option-B"))
        check("B: option saves", await wait_for(soon(lambda: P.count("put") > puts), 8))
        await page.click(tid("player-star-button"))
        check("B: star saves", await wait_for(soon(lambda: P.count("put") > puts + 1), 8))
        check("B: Mark for review + How sure? open", not await disabled(page, "player-mark-button") and await visible(page, "player-confidence"))
        await page.screenshot(path=f"{OUT}/B_band.png")
        for n in (2, 3):
            await page.click(tid("player-next-button") if n == 2 else tid("player-next-subject"))
            check(f"B: Solution band on Q{n}", await wait_for(lambda: _is(page, "player-solution-label", "Solution band"), 6), await text_of(page, "player-solution-label"))
        P.put_mode = "abort"
        await page.click(tid("player-option-D"))
        labels, saves = set(), set()
        for _ in range(24):
            labels.add(await text_of(page, "player-solution-label")); saves.add(await text_of(page, "player-save-label")); await asyncio.sleep(0.5)
        check("B: the app really went Offline", "Offline" in saves, saves)
        check("B: offline (saves lost) still Solution band, never Internet chahiye", labels == {"Solution band"}, labels)
        await page.screenshot(path=f"{OUT}/B_offline.png")
        P.put_mode = None
        await asyncio.sleep(3)
        check("B: line back, still band", await _is(page, "player-solution-label", "Solution band"))
        await page.close()

        # C. A second attempt id starts at the default ON; Solution opens as before.
        P = Paper(f"fx-t1c-second-{RUN}", get_ready=True)
        page = await open_paper(ctx, P, errors, wait="get-ready-solution-toggle")
        await asyncio.sleep(1.2)
        check("C: new attempt starts ON", await _attr(page, "get-ready-solution-toggle", "aria-checked", "true") and await _is(page, "get-ready-solution-choice-label", "Haan, dekhne hain"))
        await page.click(tid("get-ready-begin"))
        check("C: Solution enabled", await wait_for(lambda: _is(page, "player-solution-label", "Solution"), 15) and not await disabled(page, "player-solution-button"))
        await page.click(tid("player-solution-button"))
        check("C: sheet opens (one open POST)", await wait_for(lambda: visible(page, "solution-sheet"), 10) and P.count("open") == 1, P.kinds())
        await page.click(tid("solution-sheet-close"))
        check("C: closes", await wait_for(soon(lambda: P.closes == ["sbq1"]), 6))
        await page.close()

        # D. Choice off, then a sheet opened on another device: the sheet is recovered and closes normally.
        P = Paper(f"fx-t1c-remote-{RUN}", get_ready=True)
        page = await open_paper(ctx, P, errors, wait="get-ready-solution-toggle")
        await page.click(tid("get-ready-solution-toggle"))
        await wait_for(lambda: _attr(page, "get-ready-solution-toggle", "aria-checked", "false"), 4)
        await page.click(tid("get-ready-begin"))
        check("D: band after Begin", await wait_for(lambda: _is(page, "player-solution-label", "Solution band"), 15))
        now = time.time(); left = P.deadline - now
        P.open = {"question_id": "sbq2", "opened_at": now, "until": now + 600, "question_left": 600.0, "paper_left": left, "ends_paper": False}
        P.deadline = now + left + 600; P.q["sbq2"]["locked"] = True; P.version += 1
        await page.reload()
        await page.wait_for_selector(tid("player-option-A"), timeout=60000)
        check("D: the other device's sheet shows", await wait_for(lambda: visible(page, "solution-sheet"), 12))
        check("D: its content was read", await wait_for(soon(lambda: P.count("content") >= 1), 8), P.kinds()[-6:])
        await page.screenshot(path=f"{OUT}/D_remote.png")
        if await visible(page, "solution-sheet-close"):
            await page.click(tid("solution-sheet-close"))
        check("D: close reaches the fixture", await wait_for(soon(lambda: P.closes == ["sbq2"]), 8), P.closes)
        check("D: after close, still Solution band; no open POST ever", await wait_for(lambda: _is(page, "player-solution-label", "Solution band"), 6) and P.count("open") == 0, (await text_of(page, "player-solution-label"), P.kinds()[-5:]))
        await page.close()

        # E. offered:false with Get Ready: no card, no row.
        P = Paper(f"fx-t1c-off-{RUN}", get_ready=True, offered=False)
        page = await open_paper(ctx, P, errors, wait="get-ready-screen")
        await asyncio.sleep(1.5)
        check("E: no choice card", not await visible(page, "get-ready-solution-choice"))
        await page.click(tid("get-ready-begin"))
        await page.wait_for_selector(tid("player-option-A"), timeout=15000)
        await asyncio.sleep(1)
        check("E: no Solution row", not await visible(page, "player-solution-row"))
        await page.close()

        await b.close()
    check("no page errors", not errors, errors[:3])
    check("nothing written to the website", not blocked, blocked[:5])
    print(f"\n{len(OK)} passed, {len(BAD)} failed  (width {WIDTH})", flush=True)

asyncio.run(main())
