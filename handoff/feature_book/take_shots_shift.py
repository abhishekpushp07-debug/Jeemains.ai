#!/usr/bin/env python3
"""The pictures of Part 8 of the hand-off (JEE Main · 2027 Jan Attempt), from the app's WEB PREVIEW.
TEST account A only (never the owner's). Signing in is the one write. Every other write to the website, and to the
app's Dream College meter, is answered by the browser and never sent. Nothing is started.
  - y01, y02, y03: Home's tile and the screen, from the preview's made-up sample shifts (backend/tests/shift_sample.py).
  - y04: the Rank Card of a whole paper: one finished attempt of TEST account A, its result made to name a sample's
    paper (so the app's server knows the shift) and its leaderboard played by the browser.

    cd /app/handoff/feature_book && python3 take_shots_shift.py      -> shots/y01 … y04"""
import asyncio
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"  # TEST account A
OUT = Path(__file__).resolve().parent / "shots"
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
AID = "ae9dad9f-db19-4d00-b0c2-8910c7dab382"  # a finished attempt of TEST account A
WHOLE = "jee-main-pyq-2026-04-06-s1"  # the preview sample of 20 Jan, Shift 2 (75 of 75)
BOARD = {"state": "ready", "n": 4560, "title": "x", "rows": [], "around": [], "found": [],
         "you": {"rank": 123, "name": "TEST", "named": True, "handle": "u1", "score": 172, "attempted": 70, "accuracy": 0.8, "time": 9000, "is_you": True}}
OK = json.dumps({"data": {}, "error": None, "meta": {"api_version": "1"}})
taken, errors = [], []


async def shot(page, name, wait=1500):
    await page.wait_for_timeout(wait)
    await page.screenshot(path=str(OUT / f"{name}.jpg"), type="jpeg", quality=72)
    taken.append(name)


async def guards(ctx):
    async def jl(route):
        req = route.request
        if req.method == "GET" or re.search(r"/api/jl/auth/", req.url):
            await route.fallback()
        else:
            await route.fulfill(status=200, content_type="application/json", body=OK)
    await ctx.route(re.compile(r".*/api/jl/.*"), jl)
    await ctx.route(re.compile(r".*/api/rf/dream.*"), lambda route: route.fallback() if route.request.method == "GET"
                    else route.fulfill(status=200, content_type="application/json", body='{"ok":true,"dreams":[]}'))


async def open_signed_in(b, before=False):
    ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    await guards(ctx)
    if before:
        await ctx.route(re.compile(r".*/api/shift/home.*"), lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps(BEFORE)))
    page = await ctx.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)[:200]))
    await page.goto(BASE + "/", wait_until="domcontentloaded")
    await shine_helpers.sign_in(page, board=False)
    return ctx, page


async def scroll_to(page, t, top=110):
    await page.evaluate("""([id, top]) => { const e = [...document.querySelectorAll(`[data-testid="${id}"]`)].find(x => x.offsetParent);
        let sc = e && e.parentElement; while (sc && !(sc.scrollHeight > sc.clientHeight + 4 && /auto|scroll/.test(getComputedStyle(sc).overflowY))) sc = sc.parentElement;
        if (sc) sc.scrollTop += e.getBoundingClientRect().top - top; }""", [t, top])


# Home before the first paper, as every student sees it until then (the preview's samples would show "5 papers ready").
BEFORE = {"on": True, "id": "2027-jan", "name": "2027 JAN ATTEMPT", "chip": "JEE MAIN", "line": "20 Jan se", "ribbon": "COMING SOON", "ready": 0}


async def screen_part(b):
    ctx, page = await open_signed_in(b, before=True)
    tile = page.locator('[data-testid="home-tile-shift"]')
    await tile.wait_for(timeout=60000)
    await scroll_to(page, "home-tile-shift", 330)
    await shot(page, "y01_home_tile")
    await ctx.close()
    ctx, page = await open_signed_in(b)
    await page.locator('[data-testid="home-tile-shift"]').click()
    await page.wait_for_selector('[data-testid="shift-hero"]', timeout=60000)
    await shot(page, "y02_shift_screen", 2500)
    await scroll_to(page, "shift-day-2027-01-21")
    await shot(page, "y03_shift_cards")
    await ctx.close()


async def rank_part(b):
    ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    await guards(ctx)

    async def result(route):
        r = await route.fetch()
        j = await r.json()
        d = j["data"] if isinstance(j, dict) and isinstance(j.get("data"), dict) else j
        if isinstance(d, dict) and d.get("summary"):
            d.update({"test_kind": "shift", "set_id": WHOLE, "count": 75, "title": "JEE Main 20 Jan 2027 · Shift 2 · Memory based"})
            d["summary"].update({"maximum": 300, "score": 172})
        await route.fulfill(response=r, body=json.dumps(j))
    await ctx.route(re.compile(rf".*/api/jl/attempts/{AID}/results.*"), result)
    await ctx.route(re.compile(rf".*/api/jl/attempts/{AID}/leaderboard.*"),
                    lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps(BOARD)))
    page = await ctx.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)[:200]))
    await page.goto(BASE + "/", wait_until="domcontentloaded")
    await shine_helpers.sign_in(page, board=False)
    await page.goto(f"{BASE}/result/{AID}", wait_until="domcontentloaded")
    card = page.locator('[data-testid="shift-rank-card"]')
    await card.wait_for(timeout=60000)
    await page.wait_for_timeout(5000)
    await card.scroll_into_view_if_needed()
    await shot(page, "y04_rank_card")
    await ctx.close()


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        try:
            await screen_part(b)
            await rank_part(b)
        finally:
            await b.close()
    print("taken:", taken, "page errors:", errors[:3])
    assert len(taken) == 4 and not errors


if __name__ == "__main__":
    asyncio.run(main())
