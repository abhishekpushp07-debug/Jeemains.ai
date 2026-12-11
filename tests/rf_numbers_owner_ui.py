# Rapid Fire Phase 3 owner page (/api/owner/rapid) in a phone browser: sign-in when not signed in, the five guest
# tiles, 14 days newest first, Refresh, an error note, Sign out, no sideways scroll, nothing but the owner doors.
# The owner's answers are made up in the browser; nothing is written. Usage: python3 tests/rf_numbers_owner_ui.py 390|340
import asyncio
import json
import sys
from datetime import date, timedelta

from playwright.async_api import async_playwright

W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
BASE = [l.split("=", 1)[1].strip().strip('"') for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL")][0]
TODAY = date(2026, 12, 8)
DAYS = [(TODAY - timedelta(days=i)).isoformat() for i in range(13, -1, -1)]
BODY = {"who": "ow***@test", "from": DAYS[0], "to": DAYS[-1],
        "totals": {"guests": 304, "seen_1d": 12, "seen_7d": 57, "seen_30d": 190, "guests_played": 88},
        "rows": [{"date": d, "new_guests": i, "guest_players": i * 2, "guest_matches": i * 3, "student_players": 100 + i,
                  "jee_players": 90 + i, "neet_players": 10 + i} for i, d in enumerate(DAYS)]}
ok = bad = 0


def check(name, cond, info=""):
    global ok, bad
    if cond:
        ok += 1
        print(f"PASS {W}: {name}")
    else:
        bad += 1
        print(f"FAIL {W}: {name} {info}")


async def main():
    state = {"signed": False, "fail": False, "gets": 0, "logout": 0, "session": 0}
    other, errors = [], []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        page = await b.new_page(viewport={"width": W, "height": 800})
        page.on("pageerror", lambda e: errors.append(str(e)))
        # The browser logs every made-up 401/500 above as "Failed to load resource"; those are expected, others are not.
        page.on("console", lambda m: m.type == "error" and not m.text.startswith("Failed to load resource: the server responded with a status of") and errors.append(m.text))

        async def route(r):
            u, m = r.request.url, r.request.method
            if r.request.resource_type == "document" and u.endswith("/api/owner/rapid"):
                return await r.continue_()  # the page itself, from the real server
            if u.endswith("/api/owner/rapid/data") and m == "GET":
                state["gets"] += 1
                if state["fail"]:
                    return await r.fulfill(status=500, json={"detail": "Numbers could not be read. Please try again."})
                return await r.fulfill(status=200, json=BODY) if state["signed"] else await r.fulfill(status=401, json={"detail": "Please sign in to the owner panel."})
            if u.endswith("/api/owner/session") and m == "POST":
                state["session"] += 1
                sent = json.loads(r.request.post_data or "{}")
                state["signed"] = sent.get("email") == "ow@test" and sent.get("password") == "pw"
                return await r.fulfill(status=200 if state["signed"] else 401, json={"who": "ow***@test"} if state["signed"] else {"detail": "Wrong email or password."})
            if u.endswith("/api/owner/logout") and m == "POST":
                state["logout"] += 1
                state["signed"] = False
                return await r.fulfill(status=200, json={})
            other.append(f"{m} {u}")
            return await r.continue_()

        await page.route("**/api/owner/**", route)
        await page.goto(BASE + "/api/owner/rapid")
        tid = page.get_by_test_id
        await tid("rapid-login").wait_for()
        check("not signed in: sign-in shown, numbers hidden", await tid("rapid-login").is_visible() and not await page.locator("#panel").is_visible())

        await tid("rapid-email").fill("ow@test")
        await tid("rapid-password").fill("nope")
        await tid("rapid-login-submit").click()
        await page.get_by_text("Wrong email or password.").wait_for()
        check("wrong password: message, still signed out", await tid("rapid-login").is_visible())

        await tid("rapid-password").fill("pw")
        await tid("rapid-password").press("Enter")
        await tid("rapid-tiles").locator(".tile").first.wait_for()
        check("signed in: password box emptied", await tid("rapid-password").input_value() == "")
        check("who and dates", (await tid("rapid-who").inner_text()) == f"Signed in as ow***@test · {DAYS[0]} to {DAYS[-1]}")
        tiles = {k: await tid(f"rapid-tile-{k}").inner_text() for k in BODY["totals"]}
        check("five tiles with the numbers", all(str(BODY["totals"][k]) in t for k, t in tiles.items()) and len(tiles) == 5, tiles)
        check("tile words", "Guests ever" in tiles["guests"] and "Guests who played a match" in tiles["guests_played"] and "last 24 h" in tiles["seen_1d"])
        heads = await page.locator("#days th").all_inner_texts()
        check("table heads", heads == ["Date", "New guests", "Guests played", "Guest matches", "Students played", "JEE players", "NEET players"], heads)
        dates = await page.locator("#days tbody tr td:first-child").all_inner_texts()
        check("14 days, newest first", dates == DAYS[::-1], dates[:3])
        cells = await tid(f"rapid-day-{DAYS[-1]}").locator("td").all_inner_texts()
        check("today's row", cells == [DAYS[-1], "13", "26", "39", "113", "103", "23"], cells)
        sw = await page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]")
        check("no sideways scroll", sw[0] <= sw[1], sw)
        tall = await page.evaluate("Math.min(...[...document.querySelectorAll('button')].filter(b=>b.offsetParent).map(b=>b.getBoundingClientRect().height))")
        check("buttons at least 44 px tall", tall >= 44, tall)
        await page.screenshot(path=f"/tmp/rapid_numbers_{W}.jpeg", quality=40, type="jpeg")

        gets = state["gets"]
        await tid("rapid-refresh").click()
        for _ in range(50):
            if state["gets"] > gets:
                break
            await asyncio.sleep(0.1)
        check("Refresh reads again", state["gets"] == gets + 1, state["gets"])

        state["fail"] = True
        await tid("rapid-refresh").click()
        await page.get_by_text("Numbers could not be read. Please try again.").wait_for()
        check("error: note shown, still on numbers", await page.locator("#panel").is_visible() and await tid("rapid-tiles").locator(".tile").count() == 5)
        state["fail"] = False

        await tid("rapid-logout").click()
        await tid("rapid-login").wait_for(state="visible")
        check("Sign out: back to sign-in", state["logout"] == 1 and not await page.locator("#panel").is_visible())

        check("only the owner doors were asked", other == [], other)
        check("no page errors", errors == [], errors[:3])
        await b.close()
    print(f"{ok} passed, {bad} failed at {W}")


asyncio.run(main())
sys.exit(1 if bad else 0)  # a failed check must fail the suite (it printed failures with exit 0 before)
