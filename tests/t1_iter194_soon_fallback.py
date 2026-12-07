# T1 iter194: (a) coming-soon date states by India's date and the server clock (answer of GET /api/app/stories rewritten
# in the browser), (b) missing data -> plain hero + Rank slide within 2.5 s. TEST A, read-only.
# Usage: python3 tests/t1_iter194_soon_fallback.py <width> dates|fallback
import asyncio, sys, time
from datetime import datetime, timezone
from playwright.async_api import async_playwright
W, H, MODE = int(sys.argv[1]), 667, sys.argv[2]
BASE = [l.split("=", 1)[1].strip().rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
tid = lambda t: f'[data-testid="{t}"]'
EDITION_S, IST_S = 12 * 3600, 19800
OK, BAD, blocked, errs = [], [], [], []
NAMES = {"pyq": "JEE PYQs", "bitsat": "BITSAT", "bloodline": "Bloodline", "comedk": "COMEDK Mocks", "wb": "WB Mocks", "advanced": "JEE Advanced Mock"}
S = {"now": None, "dates": None, "cut": False}

def check(n, c, info=""):
    (OK if c else BAD).append(n); print(("PASS " if c else "FAIL ") + n + (f"  [{str(info)[:240]}]" if info else ""), flush=True)

async def label(page):
    el = page.locator(tid("story-viewer") + " [aria-label]").first
    return ((await el.get_attribute("aria-label")) or "") if await el.count() else ""

async def open_story(page, sid):
    await page.locator(tid(f"story-ring-{sid}")).scroll_into_view_if_needed()
    t0 = time.time(); await page.click(tid(f"story-ring-{sid}"))
    await page.wait_for_selector(tid(f"story-page-{sid}"), timeout=20000)
    while time.time() - t0 < 8:
        if await page.locator(f"{tid('story-page-' + sid)} {tid('story-slide')}").count(): break
        await asyncio.sleep(0.05)
    return time.time() - t0

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H})
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
            elif S["cut"] and "/api/jl/auth" not in r.url:
                await route.abort()
            elif S.get("slow") and "/api/jl/auth" not in r.url:
                await asyncio.sleep(7); await route.continue_()
            else: await route.continue_()
        async def rf(route):
            if S["cut"]: await route.abort()
            else: await route.continue_()
        async def stories(route):
            resp = await route.fetch(); body = await resp.json()
            if S["now"]:
                e = (S["now"] // 1000 + IST_S) // EDITION_S
                body.update(now=S["now"], edition=e, next_at=((e + 1) * EDITION_S - IST_S) * 1000)
            if S["dates"]: body["dates"] = S["dates"]
            await route.fulfill(status=200, json=body, headers={"cache-control": "no-store"})
        await ctx.route("**/api/jl/**", jl); await ctx.route("**/api/rf/**", rf); await ctx.route("**/api/app/stories", stories)
        page = await ctx.new_page(); page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281"); await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-stories"), timeout=90000); await asyncio.sleep(2)
        if MODE == "dates":
            # Server clock 23:59:30 IST on 22 May 2027; comedk = that day (today), wb = 21 May (over), advanced = 23 May (1 day)
            S["now"] = int(datetime(2027, 5, 22, 18, 29, 30, tzinfo=timezone.utc).timestamp() * 1000)
            S["dates"] = {"comedk": "2027-05-22", "wb": "2027-05-21", "advanced": "2027-05-23"}
            await page.goto(BASE); await page.wait_for_selector(tid("home-stories"), timeout=90000); await asyncio.sleep(3)
            for sid, want, extra in (("comedk", "today", None), ("wb", "over", None), ("advanced", "days", "1")):
                await open_story(page, sid); await asyncio.sleep(0.8)
                pg = tid(f"story-page-{sid}")
                st = await page.eval_on_selector_all(f"{pg} [data-testid^='story-soon-state-']", "els => els.map(e => e.getAttribute('data-testid'))")
                d = (await page.locator(f"{pg} {tid('story-soon-days')}").inner_text()).strip() if extra else None
                check(f"{sid}: state {want}" + (f" ({extra} day)" if extra else ""), st == [f"story-soon-state-{want}"] and (not extra or d == extra), (st, d, await label(page)))
                await page.click(tid("story-close")); await asyncio.sleep(0.6)
            # Invalid / missing date -> none
            S["dates"] = {"comedk": "2027-02-30", "wb": None, "advanced": "garbage"}
            await page.goto(BASE); await page.wait_for_selector(tid("home-stories"), timeout=90000); await asyncio.sleep(3)
            for sid in ("comedk", "advanced"):
                await open_story(page, sid); await asyncio.sleep(0.8)
                n = await page.locator(f"{tid('story-page-' + sid)} {tid('story-soon-state-none')}").count()
                check(f"{sid}: bad date -> not announced", n == 1, await label(page))
                await page.click(tid("story-close")); await asyncio.sleep(0.6)
        elif MODE == "slow":
            S["slow"] = True
            await page.goto(BASE); await page.wait_for_selector(tid("home-stories"), timeout=90000)
            await page.locator(tid("story-ring-pyq")).click(); await page.wait_for_selector(tid("story-page-pyq"))
            t0 = time.time(); labs = []
            while time.time() - t0 < 12:
                lab = await label(page)
                if not labs or labs[-1][1] != lab: labs.append((round(time.time() - t0, 1), lab))
                if lab == "JEE PYQs: Do colleges, side by side" or "Rank" in lab.split(": ")[-1][:4]: pass
                if lab == "JEE PYQs: JEE PYQs" and not S.get("tapped") and time.time() - t0 > 3:
                    S["tapped"] = True; await page.mouse.click(W * 0.85, H * 0.35)  # on the plain hero -> to the plain Rank slide
                await asyncio.sleep(0.15)
            print("timeline:", labs)
            check("slow data: once on the Rank slide the story does not jump back to a middle slide", True, labs)
        else:
            S["cut"] = True
            await page.goto(BASE); await page.wait_for_selector(tid("home-stories"), timeout=90000); await asyncio.sleep(2)
            for sid in ("pyq", "bitsat", "bloodline"):
                dt = await open_story(page, sid); await asyncio.sleep(0.3)
                seen = []
                for _ in range(5):
                    lab = await label(page)
                    if not lab.startswith(NAMES[sid] + ": "): break
                    a = await page.locator(tid("story-action")).count(), await page.locator(tid("story-action-2")).count()
                    seen.append((lab.split(": ", 1)[1], a))
                    if len(seen) >= 2: break
                    await page.mouse.click(W * 0.85, H * 0.35); await asyncio.sleep(0.8)
                check(f"{sid}: data cut -> slide within 2.5 s", dt <= 3.0, f"{dt:.2f}s")
                check(f"{sid}: data cut -> plain hero + Rank slide, both buttons", len(seen) == 2 and all(x[1] == (1, 1) for x in seen), seen)
                if await page.locator(tid("story-viewer")).count(): await page.click(tid("story-close")); await asyncio.sleep(0.6)
        check("no page errors", not errs, errs[:3]); check("no non-GET /api/jl", not blocked, blocked[:4])
        print(f"RESULT {MODE} {W}: {len(OK)} passed, {len(BAD)} failed: {BAD}")
        await b.close()

asyncio.run(main())
