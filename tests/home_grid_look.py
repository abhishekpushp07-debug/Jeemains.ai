"""Home's grid of boxes after the JEE Main page began to share it (frontend/src/components/home/HomeParts.tsx ExamGrid):
its ids, its ribbon and its taps are as before. TEST account A only (never the owner's), reads only.

    python3 /app/tests/home_grid_look.py [width]        # 390 by default

The 2027 Jan Attempt tile is played by the browser answering GET /api/shift/home (coming soon, ready, off), so the
check does not depend on what the preview's own server says today. Every write to the website and to /api/rf (but the
sign-in and the pass) is stopped in the browser."""
import asyncio
import json
import re
import sys

sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"  # TEST account A
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
W = next((int(a) for a in sys.argv[1:] if a.isdigit()), 390)
TILE = {"mode": "soon"}
BODY = {"soon": {"on": True, "id": "2027-jan", "name": "2027 JAN ATTEMPT", "chip": "JEE MAIN", "line": "20 Jan se", "ribbon": "COMING SOON", "ready": 0},
        "ready": {"on": True, "id": "2027-jan", "name": "2027 JAN ATTEMPT", "chip": "JEE MAIN", "line": "3 papers ready", "ribbon": "", "ready": 3},
        "off": {"on": False}}
RES, ERRORS = [], []
tid = lambda t: f'[data-testid="{t}"]'  # noqa: E731


def check(name, ok, info=""):
    RES.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info)[:400] if info != "" and not ok else ""), flush=True)


async def text(page, t):
    loc = page.locator(tid(t))
    return re.sub(r"\s*\n\s*", " | ", (await loc.first.inner_text()).strip()) if await loc.count() else ""


async def home(page, mode):
    TILE["mode"] = mode
    await page.evaluate("() => { for (const k of Object.keys(localStorage)) if (k.includes('shift.home')) localStorage.removeItem(k); }")
    await page.goto(BASE + "/", wait_until="domcontentloaded")
    await page.wait_for_selector(tid("home-exam-grid"), timeout=60000)
    await page.wait_for_timeout(2500)
    return await page.locator('[data-testid^="home-tile-"]').evaluate_all("els => els.map(e => e.dataset.testid).filter(t => /^home-tile-[a-z-]+$/.test(t) && !/-(title|description|badge|ribbon|chip|label)$/.test(t))")


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": 844})

        async def guard(route):
            req = route.request
            if req.method == "GET" or "/auth" in req.url or req.url.split("?")[0].endswith("/api/rf/access"):
                await route.fallback(); return
            await route.fulfill(status=200, content_type="application/json", body='{"ok":true,"dreams":[]}')
        await ctx.route(re.compile(r".*/api/(jl|rf)/.*"), guard)

        async def tile(route):
            await route.fulfill(status=200, content_type="application/json", body=json.dumps(BODY[TILE["mode"]]))
        await ctx.route(re.compile(r".*/api/shift/home.*"), tile)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
        await page.goto(BASE + "/", wait_until="domcontentloaded")
        await shine_helpers.sign_in(page, board=False, width=W)

        ids = await home(page, "soon")
        check("Home: the grid keeps its own id and its boxes' ids", await page.locator(tid("home-exam-grid")).count() == 1 and "home-tile-jee-main" in ids and "home-tile-choice" in ids and "home-tile-shift" in ids, ids)
        check("Home: none of the JEE Main page's ids are here", await page.locator('[data-testid^="exam-destination-"]').count() == 0 and await page.locator(tid("exam-sections")).count() == 0)
        check("Home: the session's box: chip, name, line", [await text(page, f"home-tile-shift-{k}") for k in ("chip", "title", "description")] == ["JEE MAIN", "2027 JAN ATTEMPT", "20 Jan se"],
              [await text(page, f"home-tile-shift-{k}") for k in ("chip", "title", "description")])
        check("Home: its ribbon says COMING SOON (12 letters: the size it always had)", await text(page, "home-tile-shift-ribbon") == "COMING SOON", await text(page, "home-tile-shift-ribbon"))
        size = await page.evaluate("() => { const e = document.querySelector('[data-testid=\"home-tile-shift-ribbon\"] div, [data-testid=\"home-tile-shift-ribbon\"] span') || document.querySelector('[data-testid=\"home-tile-shift-ribbon\"]'); return getComputedStyle(e).fontSize; }")
        check("Home: the ribbon's letters are not made smaller", size in (("8px",) if W < 360 else ("9.5px",)), size)
        check("Home: JEE Main's box as before (PYQ badge, 'pyq papers', one line)", await text(page, "home-tile-jee-main-badge-label") == "PYQ" and await text(page, "home-tile-jee-main-description") == "pyq papers"
              and await text(page, "home-tile-jee-main-title") == "JEE MAIN", (await text(page, "home-tile-jee-main-title"), await text(page, "home-tile-jee-main-description")))
        check("Home: Student Choice's box as before", await text(page, "home-tile-choice-title") == "STUDENT CHOICE" and await text(page, "home-tile-choice-description") == "apne chapters chuno" and await text(page, "home-tile-choice-badge-label") == "NEW")
        wide = await page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
        check(f"Home: nothing runs off the side at {W}", wide <= 0, wide)
        await page.locator(tid("home-exam-grid")).screenshot(path=f"/tmp/shots/home_grid_{W}.jpg", type="jpeg", quality=50)

        await page.click(tid("home-tile-jee-main"))
        try:
            await page.wait_for_selector(tid("jee-high-chance"), timeout=40000)
        except Exception:  # noqa: BLE001
            pass
        check("Home: JEE MAIN's box opens the new page", page.url.endswith("/exam/jee-main") and await page.locator(tid("jee-high-chance")).count() == 1, page.url)
        await page.click(tid("exam-hub-back-jee-main"))
        await page.wait_for_selector(tid("home-exam-grid"), timeout=30000)
        check("the page's back goes to Home", await page.locator(tid("home-screen")).count() == 1)
        await page.click(tid("home-tile-shift"))
        await page.wait_for_timeout(1500)
        check("Home: the session's box still opens /shift", page.url.rstrip("/").endswith("/shift"), page.url)

        ids = await home(page, "ready")
        check("Home: a ready session: no ribbon, its line", "home-tile-shift" in ids and await page.locator(tid("home-tile-shift-ribbon")).count() == 0 and await text(page, "home-tile-shift-description") == "3 papers ready", ids)
        ids = await home(page, "off")
        check("Home: the session off: COMEDK's box is back", "home-tile-comedk" in ids and "home-tile-shift" not in ids, ids)
        check("nothing threw on any screen", not ERRORS, ERRORS[:3])
        await ctx.unroute_all(behavior="ignoreErrors")
        await b.close()
    print(f"\n{sum(RES)} / {len(RES)} passed at {W}")
    sys.exit(0 if all(RES) else 1)


asyncio.run(main())
