# T1 iteration 195: an APP guest plays real games to the result (Solo Sprint, All India daily, Quick Match, Practice Rival),
# then Trophy board, cups, player page, store, typed routes. Every non-GET /api/jl outside /auth is stopped (418).
# Usage: python3 tests/t1_rf_guest_games.py [width] [height]
import asyncio, re, sys
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
H = int(sys.argv[2]) if len(sys.argv) > 2 else 844
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, errs, jl_calls, rf_bad = [], [], [], [], [], []
phase = {"guest": False}

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def vis(page, t):
    loc = page.locator(tid(t))
    return await loc.count() > 0 and await loc.first.is_visible()

async def close_popup(page, enter=False):
    if enter and await vis(page, "rf-daily-popup-enter"):
        await page.click(tid("rf-daily-popup-enter")); return "popup"
    if await vis(page, "rf-daily-popup-exit"):
        await page.click(tid("rf-daily-popup-exit")); await asyncio.sleep(1.2)

async def lobby(page):
    await page.goto(BASE + "/entry")
    await page.wait_for_selector(tid("entry-quiz"), timeout=90000); await asyncio.sleep(1.5)
    await page.click(tid("entry-quiz"))
    await page.wait_for_selector(tid("rapid-fire-home"), timeout=60000); await asyncio.sleep(2.5)
    await close_popup(page)

async def scope_play(page):
    await asyncio.sleep(1.5)
    if await vis(page, "rf-scope-select-all"):
        await page.click(tid("rf-scope-select-all")); await asyncio.sleep(0.8)
    for t in ("rf-scope-play", "rf-scope-done"):
        if await vis(page, t):
            print("  sheet button:", t, (await page.inner_text(tid(t))).replace("\n", " ")[:80])
            await page.click(tid(t)); return True
    await page.screenshot(path="/tmp/t1_sheet.jpg", quality=40, type="jpeg")
    return False

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H})
        async def jl(route):
            r = route.request
            if phase["guest"]:
                jl_calls.append(f"{r.method} {r.url.split('/api/')[1][:80]}")
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page(); page.on("pageerror", lambda e: errs.append(str(e)[:200]))
        page.on("response", lambda r: rf_bad.append(f"{r.status} {r.url.split('/api/')[1][:70]}") if "/api/rf/" in r.url and r.status >= 400 else None)
        await page.goto(BASE + "/entry")
        await page.wait_for_selector(tid("entry-quiz"), timeout=90000); await asyncio.sleep(2.5)
        phase["guest"] = True
        await page.click(tid("entry-quiz"))
        await page.wait_for_selector(tid("rapid-fire-home"), timeout=60000); await asyncio.sleep(2.5)
        await close_popup(page)
        name = (await page.locator(tid("arena-top-name")).first.text_content()).strip()
        check("guest name", re.fullmatch(r"Guest [\d,]+", name) is not None, name)

        # ---- Solo Sprint to the result
        try:
            await page.click(tid("rf-start-button"))
            check("Solo Sprint sheet opens with PLAY", await scope_play(page))
            await page.wait_for_selector(tid("rf-session-screen"), timeout=40000)
            played = 0
            for _ in range(140):
                if await vis(page, "rf-summary"):
                    break
                nb = page.locator(tid("rf-next-button"))
                if await nb.count() and await nb.first.is_visible() and await nb.first.is_enabled():
                    try:
                        await nb.first.click(timeout=2000); await asyncio.sleep(0.25); continue
                    except Exception:
                        pass
                opt = page.locator('[data-testid^="rf-option-"]:not([data-testid^="rf-option-text"])')
                if await opt.count() and await opt.first.is_visible():
                    try:
                        await opt.nth(played % max(1, await opt.count())).click(timeout=3000); played += 1
                    except Exception:
                        pass
                await asyncio.sleep(0.5)
            await asyncio.sleep(2)
            check("sprint reaches the summary", await vis(page, "rf-summary"), f"answered {played}")
            score = (await page.inner_text(tid("rf-summary-score"))) if await page.locator(tid("rf-summary-score")).count() else ""
            check("sprint score shown (from server)", bool(score.strip()), score)
            check("sprint summary guest nudge", await vis(page, "rf-summary-guest-nudge") or await page.locator(tid("rf-summary-guest-nudge")).count() > 0)
            if await page.locator(tid("rf-summary-guest-nudge")).count():
                print("  nudge:", (await page.inner_text(tid("rf-summary-guest-nudge")))[:120])
            await page.screenshot(path=f"/tmp/t1_sprint_{W}.jpg", quality=40, type="jpeg")
        except Exception as e:
            check("sprint flow", False, e)

        # ---- All India daily to the result
        try:
            await page.goto(BASE + "/entry")
            await page.wait_for_selector(tid("entry-quiz"), timeout=90000); await asyncio.sleep(1.5)
            await page.click(tid("entry-quiz"))
            await page.wait_for_selector(tid("rapid-fire-home"), timeout=60000); await asyncio.sleep(3)
            how = await close_popup(page, enter=True)
            if how != "popup":
                await page.click(tid("rf-all-india"))
            print("  daily opened via", how)
            await page.wait_for_selector(tid("rf-daily-screen"), timeout=30000); await asyncio.sleep(2)
            for _ in range(400):
                if await vis(page, "rf-daily-result"):
                    break
                for t in ("rf-daily-option-0", "rf-daily-option-A"):
                    if await vis(page, t) and await page.locator(tid(t)).first.is_enabled():
                        try:
                            await page.click(tid(t), timeout=2000)
                        except Exception:
                            pass
                await asyncio.sleep(0.4)
            await asyncio.sleep(2)
            check("daily reaches the result", await vis(page, "rf-daily-result"))
            if await page.locator(tid("rf-daily-score")).count():
                print("  daily score:", (await page.inner_text(tid("rf-daily-score")))[:60], "rank:", (await page.inner_text(tid("rf-daily-rank")))[:60] if await page.locator(tid("rf-daily-rank")).count() else "")
            check("daily guest nudge", await page.locator(tid("rf-daily-guest-nudge")).count() > 0)
            await page.screenshot(path=f"/tmp/t1_daily_{W}.jpg", quality=40, type="jpeg")
        except Exception as e:
            check("daily flow", False, e)

        # ---- Trophy: All India board shows the guest
        try:
            await lobby(page)
            await page.click(tid("arena-tab-trophy")); await asyncio.sleep(3)
            names = [(await x.text_content() or "").strip() for x in await page.locator('[data-testid^="rf-board-name-"]').all()]
            your = (await page.inner_text(tid("rf-board-your-rank"))) if await page.locator(tid("rf-board-your-rank")).count() else ""
            check("Trophy has no Friends/Gang War segment", await page.locator('[data-testid^="rf-board-kind"]').count() == 0)
            check("All India board lists the guest as Guest N (or your-rank strip)", name in names or bool(your.strip()), f"rows={names[:8]} your={your[:80]}")
            check("board lists other guests as 'Guest N'", any(n.startswith("Guest ") for n in names), names[:10])
            await page.screenshot(path=f"/tmp/t1_trophy_{W}.jpg", quality=40, type="jpeg")
        except Exception as e:
            check("trophy flow", False, e)

        # ---- Quick Match via the subjects sheet -> rival -> result
        for label, opener in (("Quick Match", "rf-chapter-picker"), ("Practice Rival", "rf-duel-ai")):
            try:
                await lobby(page)
                await page.click(tid(opener))
                check(f"{label}: sheet PLAY", await scope_play(page))
                await page.wait_for_selector(tid("duel-screen"), timeout=40000)
                for _ in range(300):
                    if await vis(page, "duel-result"):
                        break
                    if await vis(page, "duel-seat-rival"):
                        await page.click(tid("duel-seat-rival"))
                    opt = page.locator('[data-testid^="duel-option-"]:not([data-testid^="duel-option-text"])')
                    if await opt.count() and await opt.first.is_visible():
                        try:
                            await opt.first.click(timeout=2000)
                        except Exception:
                            pass
                    await asyncio.sleep(0.5)
                check(f"{label}: reaches the result", await vis(page, "duel-result"))
                check(f"{label}: guest nudge", await page.locator(tid("duel-guest-nudge")).count() > 0)
                check(f"{label}: practice rival seated", await page.locator(tid("duel-rival-practice")).count() > 0 or await page.locator(tid("duel-practice-rival-label")).count() > 0)
                await page.screenshot(path=f"/tmp/t1_duel_{label[:5]}_{W}.jpg", quality=40, type="jpeg")
            except Exception as e:
                check(f"{label} flow", False, e)
                await page.screenshot(path=f"/tmp/t1_duel_err_{W}.jpg", quality=40, type="jpeg")

        check("no /api/jl call as guest", not [c for c in jl_calls if "/auth" not in c], jl_calls[:8])
        check("no 403 from /api/rf", not [x for x in rf_bad if x.startswith("403")], rf_bad[:10])
        print("rf>=400:", rf_bad[:15]); print("page errors:", errs[:5]); print("blocked:", blocked[:5])
        print(f"RESULT {len(OK)} passed, {len(BAD)} failed: {BAD}")
        await b.close()

asyncio.run(main())
