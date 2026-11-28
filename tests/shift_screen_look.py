"""Pocket 3 look: the 2027 Jan Attempt screen (TEST account A only, reads only; Dream writes are faked, never sent).
python3 /app/tests/shift_screen_look.py -> /tmp/shift_screen_*.jpg. First the real server (preview samples), then a few
states the browser plays by answering /api/shift/session itself (after the countdown, today lit, junk)."""
import asyncio, copy, json, re, sys
sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"  # TEST account A, never the owner's
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
RES, ERRORS, WRITES = [], [], []
MODE = {"m": "real", "real": None}


def check(name, ok, info=""):
    RES.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info) if info != "" else ""), flush=True)


def played(mode):
    d = copy.deepcopy(MODE["real"])
    if mode == "started":  # the session has begun, 21 Jan is today
        d["starts_at"] = 1000
        d["line"] = "5 papers ready"
        for day in d["days"]:
            day["today"] = day["day"] == "2027-01-21"
        d["notice"] = "Shift 2 ka memory based paper raat 9 baje tak."
        d["days"][0]["shifts"][0]["note"] = "Paper raat 9 baje tak"
        d["days"][2]["shifts"][0]["matched"] = 18
    if mode == "junk":
        d["days"][0]["shifts"][0]["state"] = "weird"
        d["days"][0]["shifts"][1]["paper"] = {"set_id": "x"}
        d["days"][1]["shifts"][0]["mine"] = {"action": "resume"}
        d["days"][1]["shifts"][1]["mine"] = {"action": "result", "result_id": "abcdef12", "first": {"score": 50, "rank": 9, "n": 3}}
        d["pills"] = [{"id": "2027-apr", "name": "April"}, {"id": "2027-jan", "name": "January"}]
    return d


async def run(b, width):
    ctx = await b.new_context(viewport={"width": width, "height": 844})

    async def dream(route):
        if route.request.method == "GET":
            await route.fallback(); return
        WRITES.append(route.request.url)
        await route.fulfill(status=200, content_type="application/json", body='{"ok":true}')
    await ctx.route(re.compile(r".*/api/rf/dream.*"), dream)

    async def session(route):
        if MODE["m"] == "real":
            r = await route.fetch()
            MODE["real"] = await r.json()
            await route.fulfill(response=r); return
        await route.fulfill(status=200, content_type="application/json", body=json.dumps(played(MODE["m"])))
    await ctx.route(re.compile(r".*/api/shift/session.*"), session)
    page = await ctx.new_page()
    page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
    await page.goto(BASE + "/", wait_until="domcontentloaded")
    await shine_helpers.sign_in(page, width=width)
    await page.wait_for_selector('[data-testid="home-tile-shift"]', timeout=30000)
    await page.click('[data-testid="home-tile-shift"]')
    await page.wait_for_selector('[data-testid="shift-hero"]', timeout=30000)
    await page.wait_for_timeout(2000)
    t = lambda tid: page.locator(f'[data-testid="{tid}"]').first.inner_text()  # noqa: E731
    check(f"{width}: title + chip", (await t("shift-title")) == "JEE Main · 2027 Jan Attempt" and (await t("shift-chip")) == "JEE MAIN")
    check(f"{width}: countdown before 20 Jan", await page.locator('[data-testid="shift-countdown"]').count() == 1, await t("shift-countdown"))
    days = await page.locator('[data-testid^="shift-day-"][data-testid$="-head"]').count()
    cards = await page.locator('[data-testid^="shift-card-"]').count()
    check(f"{width}: 6 days, 12 shift cards", days == 6 and cards == 12, [days, cards])
    check(f"{width}: sample part paper label + Start", (await t("shift-label-2027-01-20-s1")) == "MEMORY BASED · 62 / 75 SAWAAL".title().upper() or "62 / 75" in await t("shift-label-2027-01-20-s1"),
          await t("shift-label-2027-01-20-s1"))
    check(f"{width}: sample result: score, rank, Result + Re-attempt", "172" in await t("shift-score-2027-01-20-s2") and "#123 / 4,560" in await t("shift-rank-2027-01-20-s2")
          and await page.locator('[data-testid="shift-reattempt-2027-01-20-s2"]').count() == 1, await t("shift-score-2027-01-20-s2"))
    check(f"{width}: before-shift card words", (await t("shift-label-2027-01-24-s1")) == "Paper shift ke baad aayega")
    await page.screenshot(path=f"/tmp/shift_screen_top_{width}.jpg", quality=50, full_page=False)
    await page.locator('[data-testid="shift-day-2027-01-21"]').scroll_into_view_if_needed()
    await page.screenshot(path=f"/tmp/shift_screen_mid_{width}.jpg", quality=50, full_page=False)
    await page.click('[data-testid="shift-start-2027-01-20-s1"]')
    await page.wait_for_timeout(2500)
    check(f"{width}: Start opens the paper page", "/set/jee-main-pyq-2026-04-08-s2" in page.url, page.url)
    await page.go_back(); await page.wait_for_selector('[data-testid="shift-hero"]', timeout=20000)
    for mode in ("started", "junk"):
        MODE["m"] = mode
        await page.evaluate("() => { for (const k of Object.keys(localStorage)) if (k.includes('.shift.')) localStorage.removeItem(k); }")
        await page.reload(wait_until="domcontentloaded")
        await page.wait_for_selector('[data-testid="shift-hero"]', timeout=30000)
        await page.wait_for_timeout(2000)
        if mode == "started":
            check(f"{width}: started: line instead of countdown, notice, today lit", await page.locator('[data-testid="shift-countdown"]').count() == 0
                  and (await t("shift-line")) == "5 papers ready" and await page.locator('[data-testid="shift-day-2027-01-21-today"]').count() == 1
                  and await page.locator('[data-testid="shift-notice"]').count() == 1)
            await page.screenshot(path=f"/tmp/shift_screen_started_{width}.jpg", quality=50, full_page=False)
            await page.locator('[data-testid="shift-day-2027-01-21"]').scroll_into_view_if_needed()
            await page.screenshot(path=f"/tmp/shift_screen_today_{width}.jpg", quality=50, full_page=False)
        else:
            cards = await page.locator('[data-testid^="shift-card-"]').count()
            check(f"{width}: junk: bad shifts left out, bad states drawn safely, pills", cards == 10 and await page.locator('[data-testid="shift-open-2027-01-21-s1"]').count() == 1
                  and await page.locator('[data-testid="shift-session-2027-apr"]').count() == 1, cards)
    MODE["m"] = "real"
    await ctx.close()


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for w in (390, 340):
            try:
                await run(b, w)
            except Exception as e:  # noqa: BLE001
                check(f"{w}: run finished", False, repr(e)[:300])
        await b.close()
    check("no page errors", not ERRORS, ERRORS[:3])
    check("no Dream write sent", not WRITES, WRITES[:3])
    print(f"\n{sum(RES)}/{len(RES)} passed")


asyncio.run(main())
