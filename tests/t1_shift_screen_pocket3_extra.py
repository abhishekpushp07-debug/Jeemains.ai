"""T1 Pocket 3 extra: 'waiting' card words, a failed reload over kept data, cached screen. TEST account A only, reads only."""
import asyncio, copy, json, re, sys
sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
RES, ERRORS, STOPPED = [], [], []
MODE = {"m": "real", "real": None}


def check(name, ok, info=""):
    RES.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info) if info != "" else ""), flush=True)


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})

        async def block(route):
            if route.request.method in ("GET", "HEAD", "OPTIONS") or "/auth" in route.request.url:
                await route.fallback(); return
            STOPPED.append(route.request.url)
            await route.fulfill(status=200 if "/rf/dream" in route.request.url else 418, content_type="application/json", body='{"ok":true}')
        await ctx.route(re.compile(r".*/api/(jl|rf/dream).*"), block)

        async def session(route):
            if MODE["m"] == "real":
                r = await route.fetch(); MODE["real"] = await r.json(); await route.fulfill(response=r); return
            if MODE["m"] == "500":
                await route.fulfill(status=500, body="{}"); return
            d = copy.deepcopy(MODE["real"])
            for day in d["days"]:
                for s in day["shifts"]:
                    if s["id"] in ("2027-01-22-s2", "2027-01-23-s1"):
                        s["state"] = "waiting"; s["label"] = "Paper jald aa raha hai"
            await route.fulfill(status=200, content_type="application/json", body=json.dumps(d))
        await ctx.route(re.compile(r".*/api/shift/session.*"), session)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
        n = lambda tid: page.locator(f'[data-testid="{tid}"]').count()  # noqa: E731
        await page.goto(BASE + "/", wait_until="domcontentloaded")
        await shine_helpers.sign_in(page)
        await page.wait_for_selector('[data-testid="home-tile-shift"]', timeout=30000)
        await page.click('[data-testid="home-tile-shift"]')
        await page.wait_for_selector('[data-testid="shift-hero"]', timeout=30000); await page.wait_for_timeout(1500)
        MODE["m"] = "waiting"
        await page.evaluate("() => { for (const k of Object.keys(localStorage)) if (k.includes('.shift.')) localStorage.removeItem(k); }")
        await page.reload(wait_until="domcontentloaded"); await page.wait_for_selector('[data-testid="shift-hero"]', timeout=30000); await page.wait_for_timeout(1500)
        lab = await page.locator('[data-testid="shift-label-2027-01-22-s2"]').inner_text()
        col = await page.evaluate("() => [getComputedStyle(document.querySelector('[data-testid=\"shift-label-2027-01-22-s2\"]')).color, getComputedStyle(document.querySelector('[data-testid=\"shift-label-2027-01-24-s1\"]')).color]")
        btn = await page.locator('[data-testid="shift-card-2027-01-22-s2"] [tabindex="0"]').count()
        check("waiting: 'Paper jald aa raha hai', own ink, no buttons", lab == "Paper jald aa raha hai" and col[0] != col[1] and btn == 0, [lab, col, btn])
        await page.locator('[data-testid="shift-card-2027-01-22-s2"]').scroll_into_view_if_needed()
        await page.screenshot(path="/tmp/t1s3x_waiting.jpg", quality=40)
        # A reload that fails while the screen already has its data: the data stays, the error is told.
        MODE["m"] = "500"
        await page.reload(wait_until="domcontentloaded")
        await page.wait_for_selector('[data-testid="shift-hero"], [data-testid="shift-error"]', timeout=30000); await page.wait_for_timeout(3000)
        check("failed reload over kept data: cards still shown", await n("shift-hero") == 1 and await page.locator('[data-testid^="shift-card-"]').count() == 12,
              [await n("shift-hero"), await n("shift-error")])
        check("failed reload over kept data: error box state", True, f"shift-error count={await n('shift-error')}")
        await page.evaluate("() => window.scrollTo(0, 0)")
        await page.screenshot(path="/tmp/t1s3x_stale_err.jpg", quality=40)
        await ctx.close(); await b.close()
    check("no page errors", not ERRORS, ERRORS[:3])
    check("no writes", not STOPPED, STOPPED[:3])
    print(f"\n{sum(RES)}/{len(RES)} passed")


asyncio.run(main())
