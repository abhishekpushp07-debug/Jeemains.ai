"""Pocket 2 look: Home's grid with the 2027 Jan Attempt tile in COMEDK's place (TEST account A only, reads only).
python3 /app/tests/shift_tile_look.py  -> /tmp/shift_tile_{390,340}.jpg and a few checks. Writes are listed, never sent
for the Dream meter; the tile states are played by the browser answering /api/shift/home."""
import asyncio, json, re, sys
sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"  # TEST account A, never the owner's
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
RES, ERRORS = [], []
TILE = {"mode": "real"}


def check(name, ok, info=""):
    RES.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info) if info != "" else ""), flush=True)


async def run(b, width):
    ctx = await b.new_context(viewport={"width": width, "height": 844})

    async def dream(route):
        if route.request.method == "GET":
            await route.fallback(); return
        await route.fulfill(status=200, content_type="application/json", body='{"ok":true}')
    await ctx.route(re.compile(r".*/api/rf/dream.*"), dream)

    async def tile(route):
        if TILE["mode"] == "real":
            await route.fallback(); return
        body = {"off": {"on": False}, "ready": {"on": True, "id": "2027-jan", "name": "2027 JAN ATTEMPT", "chip": "JEE MAIN", "line": "3 papers ready", "ribbon": "", "ready": 3},
                "junk": {"on": True, "name": 7}}[TILE["mode"]]
        await route.fulfill(status=200, content_type="application/json", body=json.dumps(body))
    await ctx.route(re.compile(r".*/api/shift/home.*"), tile)
    page = await ctx.new_page()
    page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
    await page.goto(BASE + "/", wait_until="domcontentloaded")
    await shine_helpers.sign_in(page, width=width)
    await page.wait_for_selector('[data-testid="home-tile-shift"]', timeout=30000)
    grid = page.locator('[data-testid="home-exam-grid"]')
    await grid.scroll_into_view_if_needed()
    await page.wait_for_timeout(1500)
    ids = await page.locator('[data-testid^="home-tile-"][role="button"], [data-testid^="home-tile-"]').evaluate_all(
        "els => els.map(e => e.dataset.testid).filter(t => /^home-tile-[a-z-]+$/.test(t))")
    t = lambda k: page.locator(f'[data-testid="home-tile-shift-{k}"]').first.inner_text()  # noqa: E731
    check(f"{width}: tile in COMEDK's place (no comedk tile), Student Choice kept", "home-tile-shift" in ids and "home-tile-comedk" not in ids and "home-tile-choice" in ids, ids)
    check(f"{width}: chip, name, line, ribbon", (await t("chip")) == "JEE MAIN" and (await t("title")) == "2027 JAN ATTEMPT" and (await t("description")) == "20 Jan se" and "COMING SOON" in await t("ribbon"),
          [await t("chip"), await t("title"), await t("description"), await t("ribbon")])
    explore = await page.locator('[data-testid="home-explore-comedk"]').count()
    check(f"{width}: COMEDK still under Explore", explore == 1)
    await grid.screenshot(path=f"/tmp/shift_tile_{width}.jpg", quality=60, type="jpeg")
    await page.click('[data-testid="home-tile-shift"]')
    await page.wait_for_timeout(1500)
    check(f"{width}: a tap goes to /shift", page.url.rstrip("/").endswith("/shift"), page.url)
    for mode in ("off", "ready", "junk"):
        TILE["mode"] = mode
        await page.evaluate("() => { for (const k of Object.keys(localStorage)) if (k.includes('shift.home')) localStorage.removeItem(k); }")
        await page.goto(BASE + "/", wait_until="domcontentloaded")
        await page.wait_for_selector('[data-testid="home-exam-grid"]', timeout=45000)
        await page.wait_for_timeout(2500)
        ids = await page.locator('[data-testid^="home-tile-"]').evaluate_all("els => els.map(e => e.dataset.testid).filter(t => /^home-tile-[a-z-]+$/.test(t))")
        if mode == "ready":
            ok = "home-tile-shift" in ids and await page.locator('[data-testid="home-tile-shift-ribbon"]').count() == 0 and (await t("description")) == "3 papers ready"
            await page.locator('[data-testid="home-exam-grid"]').screenshot(path=f"/tmp/shift_tile_ready_{width}.jpg", quality=60, type="jpeg")
        else:
            ok = "home-tile-comedk" in ids and "home-tile-shift" not in ids
        check(f"{width}: server says {mode}", ok, ids)
    TILE["mode"] = "real"
    await ctx.close()


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for w in (390, 340):
            await run(b, w)
        await b.close()
    check("no page errors", not ERRORS, ERRORS[:3])
    print(f"\n{sum(RES)}/{len(RES)} passed")


asyncio.run(main())
