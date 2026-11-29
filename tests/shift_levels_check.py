"""The strip of levels on a shift card of the 2027 Jan Attempt (Easy, Medium, Hard, Ext. hard: how many questions of each).
TEST account A only, reads only; Dream writes are answered in the browser, never sent. First the real server (the
preview's sample papers, each with made-up counts), then answers the browser plays for /api/shift/session.
python3 /app/tests/shift_levels_check.py [width]   -> /tmp/shots/shift_levels_*.jpg"""
import asyncio
import copy
import json
import os
import re
import sys

sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"  # TEST account A, never the owner's
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
RES, ERRORS, WRITES = [], [], []
MODE = {"m": "real", "real": None}
FILL = {"easy": "rgb(22, 163, 74)", "medium": "rgb(217, 119, 6)", "hard": "rgb(220, 38, 38)", "extreme": "rgb(138, 28, 43)"}
SAMPLE = {"2027-01-20-s1": (18, 24, 13, 7), "2027-01-20-s2": (22, 28, 16, 9), "2027-01-21-s1": (20, 30, 15, 10), "2027-01-21-s2": (21, 26, 15, 8), "2027-01-22-s1": (24, 27, 14, 10)}


def tid(t):
    return f'[data-testid="{t}"]'


def check(name, ok, info=""):
    RES.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info)[:500] if info != "" and not ok else ""), flush=True)


def played(mode):
    d = copy.deepcopy(MODE["real"])
    shifts = {s["id"]: s for day in d["days"] for s in day["shifts"]}
    strip = lambda *n: [{"key": k, "name": w, "n": v} for (k, w), v in zip((("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard"), ("extreme", "Ext. hard")), n)]  # noqa: E731
    if mode == "none":  # the website sends no counts at all: every card as it was before
        for s in shifts.values():
            s.pop("levels", None)
    if mode == "odd":
        shifts["2027-01-20-s1"]["levels"] = strip(0, 0, 0, 0)                      # nothing above 0: no strip
        shifts["2027-01-20-s2"]["levels"] = "20 easy"                              # not a list
        shifts["2027-01-21-s1"]["levels"] = [{"key": "easy", "name": "Easy", "n": 2.5}, {"key": "weird", "name": "Weird", "n": 3}, {"key": "hard", "name": "", "n": 3},
                                             {"key": "medium", "name": "Medium", "n": -1}, None, 7]   # no good piece
        shifts["2027-01-21-s2"]["levels"] = [{"key": "hard", "name": "Hard", "n": 40}, {"key": "hard", "name": "Hard again", "n": 9},
                                             {"key": "extremely hard", "name": "Sabse mushkil", "n": 30}, {"key": "easy", "name": "Easy", "n": 0}]  # good pieces kept, each level once
        shifts["2027-01-22-s1"]["levels"] = strip(75, 0, 0, 0)
        shifts["2027-01-23-s1"]["levels"] = strip(1, 2, 3, 4)                      # a shift without a paper never has a strip
    return d


async def strip_of(page, sid):
    return await page.evaluate("""(sid) => { const box = document.querySelector(`[data-testid="shift-levels-${sid}"]`); if (!box) return null;
        const card = document.querySelector(`[data-testid="shift-card-${sid}"]`).getBoundingClientRect(), b = box.getBoundingClientRect();
        return { label: box.getAttribute('aria-label'), lines: new Set([...box.children].map(c => Math.round(c.getBoundingClientRect().top))).size, height: Math.round(b.height),
          inside: b.left >= card.left && b.right <= card.right + 0.5,
          items: [...box.children].map(c => ({ id: c.getAttribute('data-testid'), dot: getComputedStyle(c.children[0]).backgroundColor, n: c.children[1].textContent, name: c.children[2].textContent,
            cut: [...c.querySelectorAll('[dir]')].some(e => e.scrollWidth > e.clientWidth + 1), right: c.getBoundingClientRect().right <= b.right + 0.5 })) }; }""", sid)


async def reopen(page, mode):
    MODE["m"] = mode
    await page.evaluate("() => { for (const k of Object.keys(localStorage)) if (k.includes('.shift.')) localStorage.removeItem(k); }")
    await page.reload(wait_until="domcontentloaded")
    await page.wait_for_selector(tid("shift-hero"), timeout=30000)
    await page.wait_for_timeout(1800)


async def main():
    os.makedirs("/tmp/shots", exist_ok=True)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": 844})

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
        await shine_helpers.sign_in(page, width=W)
        await page.wait_for_selector(tid("home-tile-shift"), timeout=30000)
        await page.click(tid("home-tile-shift"))
        await page.wait_for_selector(tid("shift-hero"), timeout=30000)
        await page.wait_for_timeout(2000)

        # ---- the real server: the preview's samples ----------------------------------------------------------------
        real = {s["id"]: s for day in MODE["real"]["days"] for s in day["shifts"]}
        check("server: each sample paper carries its four counts, in order, with the server's words",
              all([(x["key"], x["name"], x["n"]) for x in real[sid]["levels"]] == list(zip(("easy", "medium", "hard", "extreme"), ("Easy", "Medium", "Hard", "Ext. hard"), n)) for sid, n in SAMPLE.items()),
              {sid: real[sid].get("levels") for sid in SAMPLE})
        check("server: a shift without a paper has no counts", all(s["levels"] == [] for s in real.values() if not s["paper"]))
        heights = {}
        for sid, n in SAMPLE.items():
            s = await strip_of(page, sid)
            ok = bool(s) and [(i["id"], i["n"], i["name"], i["dot"]) for i in s["items"]] == [(f"shift-level-{sid}-{k}", str(v), w, FILL[k]) for k, w, v in zip(FILL, ("Easy", "Medium", "Hard", "Ext. hard"), n)]
            check(f"card {sid}: four counts in their colours (green, amber, red, deep maroon)", ok, s)
            check(f"card {sid}: nothing cut, nothing outside the card, at most two lines", bool(s) and s["inside"] and all(i["right"] and not i["cut"] for i in s["items"]) and s["lines"] <= 2, s)
            check(f"card {sid}: read out as one line", bool(s) and s["label"] == "Level: " + ", ".join(f"{v} {w}" for v, w in zip(n, ("Easy", "Medium", "Hard", "Ext. hard"))), s and s["label"])
            heights[sid] = (await page.locator(tid(f"shift-card-{sid}")).bounding_box())["height"]
        if W >= 360:
            check("the strip is one thin line on a usual phone", all([(await strip_of(page, sid))["lines"] == 1 for sid in SAMPLE]))
        check("a card before its shift has no strip", await page.locator(tid("shift-levels-2027-01-24-s1")).count() == 0 and await page.locator('[data-testid^="shift-levels-"]').count() == 5)
        order = await page.evaluate("""() => [...document.querySelector('[data-testid="shift-card-2027-01-20-s2"]').querySelectorAll('[data-testid]')].map(e => e.getAttribute('data-testid')).filter(t => /^shift-(label|meta|levels|score|result)-[0-9-]+s\d$/.test(t))""")
        check("the strip sits under the paper's facts and above the score and the buttons", order == [f"shift-{k}-2027-01-20-s2" for k in ("label", "meta", "levels", "score", "result")], order)
        check("memory based and NTA official cards both have it", "MEMORY" in (await page.locator(tid("shift-label-2027-01-20-s1")).inner_text()) and "NTA" in (await page.locator(tid("shift-label-2027-01-22-s1")).inner_text()))
        check("nothing is wider than the screen", not await page.evaluate("() => document.documentElement.scrollWidth > innerWidth + 1"))
        await page.locator(tid("shift-day-2027-01-20")).scroll_into_view_if_needed()
        await page.screenshot(path=f"/tmp/shots/shift_levels_a_{W}.jpg", type="jpeg", quality=50)
        await page.locator(tid("shift-card-2027-01-21-s1")).scroll_into_view_if_needed()
        await page.screenshot(path=f"/tmp/shots/shift_levels_b_{W}.jpg", type="jpeg", quality=50)

        # ---- no counts from the website: every card exactly as before ------------------------------------------------
        await reopen(page, "none")
        check("no counts sent: no strip anywhere, all 12 cards there", await page.locator('[data-testid^="shift-levels-"]').count() == 0 and await page.locator('[data-testid^="shift-card-"]').count() == 12)
        plain = {sid: (await page.locator(tid(f"shift-card-{sid}")).bounding_box())["height"] for sid in SAMPLE}
        grew = {sid: round(heights[sid] - plain[sid], 1) for sid in SAMPLE}
        check("the strip adds little to a card's height (at most 28 pt on one line, 50 on two)", all(0 < g <= (28 if W >= 360 else 50) for g in grew.values()), grew)

        # ---- odd answers -------------------------------------------------------------------------------------------------
        await reopen(page, "odd")
        got = {sid: await strip_of(page, sid) for sid in list(SAMPLE) + ["2027-01-23-s1"]}
        check("odd: all zero, not a list, no good piece, a shift without a paper: no strip", all(got[s] is None for s in ("2027-01-20-s1", "2027-01-20-s2", "2027-01-21-s1", "2027-01-23-s1")),
              {k: v for k, v in got.items() if v})
        check("odd: good pieces are kept, each level once, with the server's own word", got["2027-01-21-s2"] is not None and [(i["n"], i["name"], i["dot"]) for i in got["2027-01-21-s2"]["items"]]
              == [("40", "Hard", FILL["hard"]), ("30", "Sabse mushkil", FILL["extreme"]), ("0", "Easy", FILL["easy"])], got["2027-01-21-s2"])
        check("odd: a level with 0 is still written when another has questions", got["2027-01-22-s1"] is not None and [i["n"] for i in got["2027-01-22-s1"]["items"]] == ["75", "0", "0", "0"], got["2027-01-22-s1"])
        check("odd: all 12 cards are still drawn, with their buttons", await page.locator('[data-testid^="shift-card-"]').count() == 12 and await page.locator(tid("shift-start-2027-01-20-s1")).count() == 1)
        await ctx.close(); await b.close()
    check("no page error", not ERRORS, ERRORS[:3])
    check("no Dream write sent", not WRITES, WRITES[:3])
    print(f"\n{sum(RES)} / {len(RES)} passed at {W}")
    sys.exit(0 if all(RES) else 1)


asyncio.run(main())
