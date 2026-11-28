"""T1 Pocket 4: My Tests kind words + paper page eyebrow for shift. TEST account A only; GETs rewritten in the browser,
every non-GET /api/rf/dream** and /api/jl (outside /auth) faked. Does NOT press Start.
python3 /app/tests/t1_shift_labels_pocket4.py"""
import asyncio, json, re, sys
sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
SET = "jee-main-pyq-2026-04-05-s2"
RES, ERRORS, WRITES = [], [], []


def check(name, ok, info=""):
    RES.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info) if info != "" else ""), flush=True)


def inner(j):
    return j["data"] if isinstance(j, dict) and isinstance(j.get("data"), dict) else j


async def guard(ctx):
    async def h(route):
        req = route.request
        if req.method == "GET" or "/api/jl/auth" in req.url:
            await route.fallback(); return
        WRITES.append((req.method, req.url.split("/api/")[-1][:80]))
        await route.fulfill(status=200, content_type="application/json", body='{"ok":true,"data":{},"dreams":[]}')
    await ctx.route(re.compile(r".*/api/(jl|rf/dream).*"), h)


async def run(b, change):
    ctx = await b.new_context(viewport={"width": 390, "height": 844})
    await guard(ctx)
    picked, rows = {}, {}

    async def tests(route):
        r = await route.fetch()
        j = await r.json()
        items = inner(j).get("items") or []
        if change:
            ch = [t for t in items if t.get("test_kind") == "chapter"]
            if len(ch) >= 2 and not picked:
                ch[0]["test_kind"], ch[1]["test_kind"] = "shift", "matched"
                picked.update({"shift": ch[0]["id"], "matched": ch[1]["id"]})
        for t in items:
            rows.setdefault(t["id"], t.get("test_kind"))
        await route.fulfill(response=r, body=json.dumps(j))
    await ctx.route(re.compile(r".*/api/jl/my/tests\?.*"), tests)

    async def mysets(route):
        if route.request.method != "GET":
            await route.fallback(); return
        r = await route.fetch()
        j = await r.json()
        if change:
            inner(j)["test_kind"] = "shift"
        await route.fulfill(response=r, body=json.dumps(j))
    await ctx.route(re.compile(rf".*/api/jl/my/sets/{SET}(\?.*)?$"), mysets)
    page = await ctx.new_page()
    page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
    await page.goto(BASE + "/", wait_until="domcontentloaded")
    await shine_helpers.sign_in(page, width=390)
    tag = "changed" if change else "unchanged"
    if change:
        await page.goto(f"{BASE}/tests", wait_until="domcontentloaded")
        await page.wait_for_selector('[data-testid^="attempt-exam-"]', timeout=60000)
        await page.wait_for_timeout(3000)
        got = {k: await page.locator(f'[data-testid="attempt-exam-{v}"]').first.inner_text() for k, v in picked.items()}
        check("My Tests shift row = 'JEE Main · Shift paper'", got.get("shift") == "JEE Main · Shift paper", got)
        check("My Tests matched row = 'JEE Main · Matched'", got.get("matched") == "JEE Main · Matched", got)
        others = {}
        for rid, k in rows.items():
            if rid in picked.values():
                continue
            loc = page.locator(f'[data-testid="attempt-exam-{rid}"]')
            if await loc.count():
                others[rid[:8]] = (k, await loc.first.inner_text())
        print("other rows:", others)
        mis = [v for v in others.values() if v[0] == "misfire"]
        check("misfire rows still 'JEE Main · Misfire Mock'", all(v[1] == "JEE Main · Misfire Mock" for v in mis), mis[:3] or "no misfire row in list")
        plain = [v for v in others.values() if v[0] in ("chapter", "pyq", "mock", None)]
        check("chapter/pyq rows still plain exam name", plain and all(" · " not in v[1] for v in plain), plain[:4])
        body = await page.locator("body").inner_text()
        chip = await page.locator('[data-testid*="rank"]:not([data-testid="tab-rank"])').count()  # bottom tab "Rank" is not a chip
        check("no rank chip in My Tests", chip == 0 and not re.search(r"#\d+\s*/\s*[\d,]+", body), [chip])
        await page.screenshot(path="/app/test_reports/tmp_ui_smoke/p4_mytests.jpg", quality=40, type="jpeg")
    await page.goto(f"{BASE}/set/{SET}", wait_until="domcontentloaded")
    await page.wait_for_selector('[data-testid="set-detail-screen"]', timeout=60000)
    await page.wait_for_timeout(2000)
    head = await page.locator('[data-testid="set-detail-screen"]').inner_text()
    want = "JEE MAIN · SHIFT PAPER" if change else "PREVIOUS-YEAR PAPER"
    check(f"paper page ({tag}) eyebrow has '{want}'", want in head.upper() and (change or "SHIFT PAPER" not in head.upper()), head[:140].replace("\n", " | "))
    await page.screenshot(path=f"/app/test_reports/tmp_ui_smoke/p4_set_{tag}.jpg", quality=40, type="jpeg")
    await ctx.close()


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for change in (True, False):
            try:
                await run(b, change)
            except Exception as e:  # noqa: BLE001
                check(f"run change={change} finished", False, repr(e)[:300])
        await b.close()
    check("no page errors", not ERRORS, ERRORS[:3])
    print("faked writes:", WRITES[:20])
    print(f"\n{sum(RES)}/{len(RES)} passed")


asyncio.run(main())
