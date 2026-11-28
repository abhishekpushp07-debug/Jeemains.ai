"""Pocket 5 look: the shift paper's Rank Card in Analysis (TEST account A only; Dream writes faked, never sent).
One real finished attempt of TEST account A is opened; the browser makes its result name a preview sample's paper (so our
server's /api/shift/paper answers) and plays the leaderboard. python3 /app/tests/shift_rankcard_look.py"""
import asyncio, json, re, sys
sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"  # TEST account A, never the owner's
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
AID = "ae9dad9f-db19-4d00-b0c2-8910c7dab382"
RES, ERRORS = [], []
WHOLE, PART = "jee-main-pyq-2026-04-06-s1", "jee-main-pyq-2026-04-08-s2"  # preview samples: 20 Jan Shift 2 (75/75), Shift 1 (62/75)
BOARD = {"state": "ready", "n": 4560, "title": "x", "rows": [], "around": [], "found": [],
         "you": {"rank": 123, "name": "TEST", "named": True, "handle": "u1", "score": 172, "attempted": 70, "accuracy": 0.8, "time": 9000, "is_you": True}}


def check(name, ok, info=""):
    RES.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info) if info != "" else ""), flush=True)


def inner(j):
    return j["data"] if isinstance(j, dict) and isinstance(j.get("data"), dict) else j


async def case(b, label, set_id, count, maximum, board, width=390):
    ctx = await b.new_context(viewport={"width": width, "height": 844})
    await ctx.route(re.compile(r".*/api/rf/dream.*"), lambda route: route.fallback() if route.request.method == "GET" else route.fulfill(status=200, body='{"ok":true,"dreams":[]}'))

    async def result(route):
        r = await route.fetch()
        j = await r.json()
        d = inner(j)
        if isinstance(d, dict) and d.get("summary") and set_id:
            d.update({"test_kind": "shift", "set_id": set_id, "count": count})
            d["summary"].update({"maximum": maximum, "score": 172})
        await route.fulfill(response=r, body=json.dumps(j))
    await ctx.route(re.compile(rf".*/api/jl/attempts/{AID}/results.*"), result)

    async def lb(route):
        if board is None:
            await route.fallback(); return
        await route.fulfill(status=200, content_type="application/json", body=json.dumps(board))
    await ctx.route(re.compile(rf".*/api/jl/attempts/{AID}/leaderboard.*"), lb)
    page = await ctx.new_page()
    page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
    await page.goto(BASE + "/", wait_until="domcontentloaded")
    await shine_helpers.sign_in(page, board=False, width=width)  # its own made-up leaderboard is not wanted here
    await page.goto(f"{BASE}/result/{AID}", wait_until="domcontentloaded")
    await page.wait_for_selector('[data-testid="result-analysis-panel"]', timeout=60000)
    await page.wait_for_timeout(7000)
    card = page.locator('[data-testid="shift-rank-card"]')
    has = await card.count()
    txt = (await card.first.inner_text()) if has else ""
    if has:
        await card.first.scroll_into_view_if_needed()
        await page.wait_for_timeout(800)
        await page.screenshot(path=f"/tmp/shift_rank_{label}_{width}.jpg", quality=50)
    await ctx.close()
    return has, txt


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        try:
            has, t = await case(b, "whole", WHOLE, 75, 300, BOARD)
            check("whole paper: rank, top %, students, score, shift, expected JEE Main, WhatsApp, College predictor", has and "#123" in t and "TOP 2.7%" in t
                  and "4,560 STUDENTS" in t and "172 / 300" in t and "20 Jan 2027" in t and "EXPECTED JEE MAIN" in t and "PERCENTILE" in t.upper() and "WhatsApp" in t
                  and "College predictor" in t and "MEMORY BASED" in t, t[:600])
            has, t = await case(b, "whole340", WHOLE, 75, 300, BOARD, 340)
            check("340 px: card drawn", has and "#123" in t, t[:200])
            has, t = await case(b, "part", PART, 62, 248, BOARD)
            check("part paper: mock rank only, no expected rank", has and "#123" in t and "EXPECTED JEE MAIN" not in t and "62 / 75" in t and "College predictor" not in t, t[:400])
            has, t = await case(b, "wait", WHOLE, 75, 300, {"state": "sealed", "n": 0, "rows": [], "around": [], "found": []})
            check("rank not ready: the score and one line", has and "172 / 300" in t and "RANK SABKA TIME KHATAM HONE PAR AAYEGA" in t.upper() and "#" not in t.split("STUDENT")[0], t[:300])
            has, t = await case(b, "retry", WHOLE, 31, 300, BOARD)
            check("a mistake retry (31 of the 75 questions): no Rank Card", not has, t[:100])
            has, t = await case(b, "plain", "", 0, 0, None)
            check("an ordinary result: no Rank Card", not has, t[:100])
        except Exception as e:  # noqa: BLE001
            check("run finished", False, repr(e)[:300])
        await b.close()
    check("no page errors", not ERRORS, ERRORS[:3])
    print(f"\n{sum(RES)}/{len(RES)} passed")


asyncio.run(main())
