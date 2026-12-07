# T1 iteration 195: APP guest - students-only doors beyond the lobby (cups, player page, store), typed routes, match link.
# Usage: python3 tests/t1_rf_guest_doors.py [width] [height]
import asyncio, re, sys, uuid
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
H = int(sys.argv[2]) if len(sys.argv) > 2 else 844
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, errs, jl_calls, rf_bad = [], [], [], [], []
phase = {"guest": False}

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def vis(page, t):
    loc = page.locator(tid(t))
    return await loc.count() > 0 and await loc.first.is_visible()

async def quiz(page):
    await page.goto(BASE + "/entry")
    await page.wait_for_selector(tid("entry-quiz"), timeout=90000); await asyncio.sleep(1.5)
    phase["guest"] = True
    await page.click(tid("entry-quiz"))
    await page.wait_for_selector(tid("rapid-fire-home"), timeout=60000); await asyncio.sleep(2.5)
    if await vis(page, "rf-daily-popup-exit"):
        await page.click(tid("rf-daily-popup-exit")); await asyncio.sleep(1.2)
    return (await page.locator(tid("arena-top-name")).first.text_content()).strip()

async def spa(page, path):
    await page.evaluate("p => { window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate')); }", path)
    await asyncio.sleep(3)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H})
        async def jl(route):
            r = route.request
            if phase["guest"]:
                jl_calls.append(f"{r.method} {r.url.split('/api/')[1][:80]}")
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page(); page.on("pageerror", lambda e: errs.append(str(e)[:200]))
        page.on("response", lambda r: rf_bad.append(f"{r.status} {r.url.split('/api/')[1][:70]}") if "/api/rf/" in r.url and r.status >= 400 else None)

        # Match link while signed out -> /entry with Quiz
        room = str(uuid.uuid4())
        await page.goto(BASE + "/rapid/room/" + room); await asyncio.sleep(1)
        await page.wait_for_selector(tid("entry-quiz"), timeout=90000); await asyncio.sleep(1)
        check("signed-out match link -> /entry with Quiz", "/entry" in page.url and await vis(page, "entry-phone-input"), page.url)
        await page.screenshot(path=f"/tmp/t1_entry_{W}x{H}.jpg", quality=40, type="jpeg")
        # layout at this size
        boxes = {t: await page.locator(tid(t)).first.bounding_box() for t in ("entry-quiz", "entry-quiz-tab", "entry-quiz-gem", "entry-phone-input", "entry-pin-input")}
        check("entry: nothing wider than the screen", all(bx and bx["x"] >= 0 and bx["x"] + bx["width"] <= W + 0.5 for bx in boxes.values()), boxes)
        check("entry: no sideways scroll", await page.evaluate("document.documentElement.scrollWidth") <= W)
        qb = boxes["entry-quiz"]
        check("entry: Quiz key touch target >= 44px", qb and qb["height"] >= 44 and qb["width"] >= 44, qb)

        name = await quiz(page)
        check("guest", re.fullmatch(r"Guest [\d,]+", name) is not None, name)

        # Cups: open cups only
        try:
            await page.click(tid("rf-knockout")); await asyncio.sleep(3)
            check("cups page opens", await vis(page, "cup-hub") or await vis(page, "cup-create"), page.url)
            check("cups: no Open/Friends kind segment", await page.locator('[data-testid^="cup-kind-"]:not([data-testid="cup-kind-note"])').count() == 0)
            check("cups: no friend/gang invite rows", await page.locator('[data-testid^="cup-friend-"], [data-testid^="cup-gang-"]').count() == 0)
            await page.screenshot(path=f"/tmp/t1_cups_{W}.jpg", quality=40, type="jpeg")
            await page.go_back(); await asyncio.sleep(2)
        except Exception as e:
            check("cups flow", False, e)

        # Player page of another player (from the Trophy board) and the guest's own page
        try:
            await page.click(tid("arena-tab-trophy")); await asyncio.sleep(3)
            rows = page.locator('[data-testid^="rf-board-row-"]')
            target = None
            for i in range(min(await rows.count(), 6)):
                txt = (await rows.nth(i).inner_text())
                if "(you)" not in txt:
                    target = rows.nth(i); break
            await target.click(); await page.wait_for_selector(tid("player-screen"), timeout=20000); await asyncio.sleep(2.5)
            bad = [t for t in ("player-add-friend", "player-challenge", "player-remove", "player-block", "player-share-code", "player-add-to-gang", "player-more") if await page.locator(tid(t)).count()]
            check("other player's page: no add-friend/challenge/remove/block/share/more", not bad, bad)
            await page.screenshot(path=f"/tmp/t1_player_{W}.jpg", quality=40, type="jpeg")
            await page.go_back(); await asyncio.sleep(2)
            await page.click(tid("arena-top-name")); await asyncio.sleep(3)
            if await vis(page, "player-screen"):
                own_bad = [t for t in ("player-share-code", "player-add-friend", "player-code-note") if await page.locator(tid(t)).count()]
                check("own player page: no share code", not own_bad, own_bad)
                check("own page name is Guest N", name in (await page.inner_text(tid("player-screen"))))
                print("  own page account button:", await page.locator(tid("player-account")).count())
                await page.go_back(); await asyncio.sleep(2)
        except Exception as e:
            check("player page flow", False, e)

        # Store works
        try:
            await page.click(tid("arena-tab-store")); await asyncio.sleep(3)
            txt = await page.locator("body").inner_text()
            check("store opens with items", await page.locator('[data-testid^="shop-"]').count() > 0, await page.locator('[data-testid^="shop-"]').count())
            check("store shows no error", "error" not in txt.lower()[:3000] and await page.locator('[data-testid$="-error"]').count() == 0)
            await page.click(tid("arena-tab-arena")) if await page.locator(tid("arena-tab-arena")).count() else None
            await asyncio.sleep(2)
        except Exception as e:
            check("store flow", False, e)

        # Typed routes inside the app (SPA navigation) -> back to the Rapid Fire lobby
        for path in ("/", "/rank", "/tests", "/dream", "/account", "/stories", "/rapid/gang/new", "/rapid/challenge"):
            try:
                await spa(page, path)
                url = page.url
                home = await page.locator(tid("home-stories")).count()
                lob = await vis(page, "rapid-fire-home")
                check(f"typed {path} -> Rapid Fire lobby", lob and not home and url.rstrip("/").endswith("/rapid"), f"url={url} lobby={lob} home={home}")
            except Exception as e:
                check(f"typed {path}", False, e)
        await spa(page, "/rapid/room/" + room)
        await asyncio.sleep(2)
        check("guest match link -> /entry (sign in to take the seat) with Quiz", "/entry" in page.url and await vis(page, "entry-quiz"), page.url)
        if await vis(page, "entry-quiz"):
            await page.click(tid("entry-quiz")); await page.wait_for_selector(tid("rapid-fire-home"), timeout=60000); await asyncio.sleep(2)
            n2 = (await page.locator(tid("arena-top-name")).first.text_content()).strip()
            check("Quiz from the match-link sign-in -> same guest", n2 == name, (name, n2))
            check("one Rapid Fire stack", await page.locator(tid("arena-bar")).count() == 1, await page.locator(tid("arena-bar")).count())

        # Full reload of a typed non-RF URL as a guest
        await page.goto(BASE + "/rank"); await asyncio.sleep(6)
        check("reload /rank as guest: no Rank/Home screen leaks", await page.locator(tid("home-stories")).count() == 0 and ("/entry" in page.url or await vis(page, "rapid-fire-home")), page.url)

        check("no /api/jl outside /auth as guest", not [c for c in jl_calls if "jl/auth" not in c], [c for c in jl_calls if "jl/auth" not in c][:8])
        check("no 403 from /api/rf", not [x for x in rf_bad if x.startswith("403")], rf_bad[:10])
        print("rf>=400:", rf_bad[:15]); print("page errors:", errs[:5])
        print(f"RESULT {len(OK)} passed, {len(BAD)} failed: {BAD}")
        await b.close()

asyncio.run(main())
