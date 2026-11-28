"""T1 Pocket 4 (extends shift_dream_check.py): Dream College meter rule for shift / Matched papers on /result/<id>,
plus the 'older build remembered a part shift paper' DELETE path. TEST account A only. Every non-GET to /api/rf/dream**
is faked (200) and every non-GET /api/jl outside /auth is faked and listed, so nothing reaches the server.
python3 /app/tests/t1_shift_dream_pocket4.py"""
import asyncio, json, re, sys, time
sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"  # TEST account A
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
AID = "ae9dad9f-db19-4d00-b0c2-8910c7dab382"
RES, ERRORS, JL_WRITES = [], [], []


def check(name, ok, info=""):
    RES.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info) if info != "" else ""), flush=True)


def inner(j):
    return j["data"] if isinstance(j, dict) and isinstance(j.get("data"), dict) else j


async def case(b, label, kind, count, maximum, want, exam=None, seeded=False, want_delete=False):
    ctx = await b.new_context(viewport={"width": 390, "height": 844})
    writes = []

    async def dream(route):
        req = route.request
        if req.method == "GET":
            if not seeded or not re.search(r"/api/rf/dream(\?|$)", req.url):
                await route.fallback(); return
            r = await route.fetch()
            j = await r.json()
            d = inner(j)
            d.setdefault("mocks", [])
            d["mocks"] = [m for m in d["mocks"] if m.get("id") != AID] + [{"id": AID, "exam": "jee", "score": 210, "max": 300, "raw": 210,
                          "rawMax": 300, "title": "TEST old build shift", "at": int(time.time() * 1000) - 3600000}]
            await route.fulfill(response=r, body=json.dumps(j)); return
        writes.append((req.method, req.url.split("/api/rf/")[-1], req.post_data or ""))
        await route.fulfill(status=200, content_type="application/json", body='{"ok":true,"dreams":[]}')
    await ctx.route(re.compile(r".*/api/rf/dream.*"), dream)

    async def jl(route):
        req = route.request
        if req.method == "GET" or "/api/jl/auth" in req.url:
            await route.fallback(); return
        JL_WRITES.append((label, req.method, req.url.split("/api/jl/")[-1][:80]))
        await route.fulfill(status=200, content_type="application/json", body='{"data":{},"error":null,"meta":{"api_version":"1"}}')
    await ctx.route(re.compile(r".*/api/jl/.*"), jl)

    async def result(route):
        r = await route.fetch()
        try:
            j = await r.json()
        except Exception:  # noqa: BLE001
            await route.fulfill(response=r); return
        d = inner(j)
        if isinstance(d, dict) and d.get("summary"):
            d["test_kind"], d["count"], d["summary"]["maximum"] = kind, count, maximum
            if exam:
                d["exam"] = exam
        await route.fulfill(response=r, body=json.dumps(j))
    await ctx.route(re.compile(rf".*/api/jl/attempts/{AID}/results.*"), result)
    page = await ctx.new_page()
    page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
    await page.goto(BASE + "/", wait_until="domcontentloaded")
    await shine_helpers.sign_in(page, width=390)
    await page.goto(f"{BASE}/result/{AID}", wait_until="domcontentloaded")
    await page.wait_for_selector('[data-testid="result-analysis-panel"]', timeout=60000)
    await page.wait_for_timeout(7000)
    meter = await page.locator('[data-testid="result-dream"]').count()
    mtxt = (await page.locator('[data-testid="result-dream"]').first.inner_text())[:90].replace("\n", " | ") if meter else ""
    posted = [w for w in writes if w[0] == "POST" and w[1].startswith("dream/mocks") and AID in w[2]]
    deleted = [w for w in writes if w[0] == "DELETE" and AID in w[1]]
    ok = (meter > 0) == want and bool(posted) == want and bool(deleted) == want_delete
    check(f"{label}: meter={'Y' if want else 'N'} POST={'Y' if want else 'N'} DELETE={'Y' if want_delete else 'N'}", ok,
          [meter, mtxt, [w[:2] for w in writes], posted[0][2][:160] if posted else ""])
    await page.screenshot(path=f"/app/test_reports/tmp_ui_smoke/p4_{re.sub(r'[^a-z0-9]+', '_', label.lower())}.jpg", quality=40, type="jpeg")
    await ctx.close()


CASES = [
    ("shift 75/300", "shift", 75, 300, True),
    ("shift 70/280", "shift", 70, 280, False),
    ("shift 62/248", "shift", 62, 248, False),
    ("shift 75/290", "shift", 75, 290, False),
    ("shift 74/300", "shift", 74, 300, False),
    ("matched 75/300", "matched", 75, 300, False),
    ("mock 75/300", "mock", 75, 300, True),
    ("pyq 75/300", "pyq", 75, 300, True),
    ("chapter 75/300", "chapter", 75, 300, False),
    ("choice 75/300", "choice", 75, 300, False),
    ("misfire 75/300", "misfire", 75, 300, False),
    ("BITSAT mock 130/390", "mock", 130, 390, True, "BITSAT"),
]
SEEDED = [
    ("seeded part shift 70/280 -> DELETE", "shift", 70, 280, False, None, True, True),
    ("seeded shift 74/300 -> DELETE", "shift", 74, 300, False, None, True, True),
    ("seeded matched 75/300 -> DELETE", "matched", 75, 300, False, None, True, True),
]


async def main():
    only = sys.argv[1] if len(sys.argv) > 1 else "all"
    todo = (CASES if only in ("all", "cases") else []) + (SEEDED if only in ("all", "seeded") else [])
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for args in todo:
            try:
                await case(b, *args)
            except Exception as e:  # noqa: BLE001
                check(f"{args[0]}: run finished", False, repr(e)[:300])
        await b.close()
    check("no page errors", not ERRORS, ERRORS[:3])
    print("JL non-GET writes faked:", JL_WRITES[:20])
    print(f"\n{sum(RES)}/{len(RES)} passed")


asyncio.run(main())
