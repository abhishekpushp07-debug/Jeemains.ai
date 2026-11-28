"""Pocket 4 checks: the Dream College meter's rule for shift and Matched papers, and the kind words in My Tests and on a
paper's page. TEST account A only. One real finished attempt of that account (a chapter test) is opened; the browser
changes only its kind, length and marks in the result the website sends. Every Dream write is faked (never sent).
python3 /app/tests/shift_dream_check.py"""
import asyncio, json, re, sys
sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"  # TEST account A, never the owner's
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
AID = "ae9dad9f-db19-4d00-b0c2-8910c7dab382"  # TEST account A's finished chapter test "08 Redox Reactions"
RES, ERRORS = [], []


def check(name, ok, info=""):
    RES.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info) if info != "" else ""), flush=True)


def inner(j):
    return j["data"] if isinstance(j, dict) and isinstance(j.get("data"), dict) else j


async def case(b, label, kind, count, maximum, want):
    ctx = await b.new_context(viewport={"width": 390, "height": 844})
    writes = []

    async def dream(route):
        if route.request.method == "GET":
            await route.fallback(); return
        writes.append((route.request.method, route.request.url.split("/api/rf/")[-1], route.request.post_data or ""))
        await route.fulfill(status=200, content_type="application/json", body='{"ok":true,"dreams":[]}')
    await ctx.route(re.compile(r".*/api/rf/dream.*"), dream)

    async def result(route):
        r = await route.fetch()
        try:
            j = await r.json()
        except Exception:  # noqa: BLE001
            await route.fulfill(response=r); return
        d = inner(j)
        if isinstance(d, dict) and d.get("summary"):
            d["test_kind"] = kind
            d["count"] = count
            d["summary"]["maximum"] = maximum
        await route.fulfill(response=r, body=json.dumps(j))
    await ctx.route(re.compile(rf".*/api/jl/attempts/{AID}/results.*"), result)
    page = await ctx.new_page()
    page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
    await page.goto(BASE + "/", wait_until="domcontentloaded")
    await shine_helpers.sign_in(page, width=390)
    await page.goto(f"{BASE}/result/{AID}", wait_until="domcontentloaded")
    await page.wait_for_selector('[data-testid="result-analysis-panel"]', timeout=60000)
    await page.wait_for_timeout(6000)
    meter = await page.locator('[data-testid="result-dream"]').count()
    posted = [w for w in writes if w[0] == "POST" and w[1].startswith("dream/mocks") and AID in w[2]]
    check(f"{label}: Dream meter {'shown' if want else 'not shown'}, mock {'remembered' if want else 'not remembered'}",
          (meter > 0) == want and bool(posted) == want, [meter, [w[:2] for w in writes]])
    await ctx.close()


async def labels(b):
    ctx = await b.new_context(viewport={"width": 390, "height": 844})
    await ctx.route(re.compile(r".*/api/rf/dream.*"), lambda route: route.fallback() if route.request.method == "GET" else route.fulfill(status=200, body='{"ok":true}'))
    picked = {}

    async def tests(route):
        r = await route.fetch()
        j = await r.json()
        items = inner(j).get("items") or []
        chapters = [t for t in items if t.get("test_kind") == "chapter"]
        if len(chapters) >= 2:
            chapters[0]["test_kind"], chapters[1]["test_kind"] = "shift", "matched"
            picked.update({"shift": chapters[0]["id"], "matched": chapters[1]["id"]})
        await route.fulfill(response=r, body=json.dumps(j))
    await ctx.route(re.compile(r".*/api/jl/my/tests\?.*"), tests)

    async def mysets(route):
        r = await route.fetch()
        j = await r.json()
        inner(j)["test_kind"] = "shift"
        await route.fulfill(response=r, body=json.dumps(j))
    await ctx.route(re.compile(r".*/api/jl/my/sets/jee-main-pyq-2026-04-05-s2$"), mysets)
    page = await ctx.new_page()
    page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
    await page.goto(BASE + "/", wait_until="domcontentloaded")
    await shine_helpers.sign_in(page, width=390)
    await page.goto(f"{BASE}/tests", wait_until="domcontentloaded")
    await page.wait_for_selector('[data-testid^="attempt-exam-"]', timeout=60000)
    await page.wait_for_timeout(2500)
    got = {k: await page.locator(f'[data-testid="attempt-exam-{v}"]').first.inner_text() for k, v in picked.items()}
    check("My Tests: 'JEE Main · Shift paper' and 'JEE Main · Matched'", got.get("shift") == "JEE Main · Shift paper" and got.get("matched") == "JEE Main · Matched", got)
    mis = await page.locator('[data-testid^="attempt-exam-"]').all_inner_texts()
    check("My Tests: Misfire Mock words as before, no rank chip", any(t == "JEE Main · Misfire Mock" for t in mis) and await page.locator('[data-testid*="rank-chip"]').count() == 0, mis[:4])
    await page.goto(f"{BASE}/set/jee-main-pyq-2026-04-05-s2", wait_until="domcontentloaded")
    await page.wait_for_selector('[data-testid="set-detail-screen"]', timeout=60000)
    await page.wait_for_timeout(1500)
    head = await page.locator('[data-testid="set-detail-screen"]').inner_text()
    check("paper page: 'JEE Main · Shift paper'", "JEE MAIN · SHIFT PAPER" in head.upper(), head[:120])
    await ctx.close()


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for args in (("whole shift paper 75/300", "shift", 75, 300, True), ("part shift paper 70/280", "shift", 70, 280, False),
                     ("part shift paper 62/248", "shift", 62, 248, False), ("Matched paper 75/300", "matched", 75, 300, False),
                     ("ordinary full mock 75/300", "mock", 75, 300, True), ("chapter test 75/300", "chapter", 75, 300, False)):
            try:
                await case(b, *args)
            except Exception as e:  # noqa: BLE001
                check(f"{args[0]}: run finished", False, repr(e)[:300])
        try:
            await labels(b)
        except Exception as e:  # noqa: BLE001
            check("labels: run finished", False, repr(e)[:300])
        await b.close()
    check("no page errors", not ERRORS, ERRORS[:3])
    print(f"\n{sum(RES)}/{len(RES)} passed")


asyncio.run(main())
