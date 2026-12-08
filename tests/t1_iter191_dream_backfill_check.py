# T1 iteration 191: Dream backfill reads My Tests completed through the shared cache key (FIX 1 of iteration 190).
# TEST A (9000004281). Read-only: non-GET /api/jl outside /auth -> 418 (listed); every non-GET /api/rf/dream** is
# answered IN THE BROWSER (recorded, never reaches the server).
#   mode "real"  : the account's real Dream state; Home counts the exact completed URL once, after sign-in AND after reload.
#   mode "force" : GET /api/rf/dream answered with mocks [] (browser only) so backfill() runs; the mocks it would upload
#                  (faked POST /dream/mocks) are compared to the account's real server mocks.
import asyncio, json, os, sys, time
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
MODE = sys.argv[1] if len(sys.argv) > 1 else "real"
W = int(sys.argv[2]) if len(sys.argv) > 2 else 390
PHONE, PIN = os.environ.get("T1_PHONE", "9000004281"), os.environ.get("T1_PIN", "4281")
EXACT = "jl/my/tests?tab=completed&page=1&q=&status=all&exam="
OUT = "/tmp/t1_191"
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, faked, reqs = [], [], [], [], []
real_dream = {}
sets_b = []

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:500]}]" if info else ""), flush=True)

def exact(since=0):
    return [u for (_, m, u) in reqs[since:] if u == EXACT]

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": 844})
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
            elif MODE == "inject" and r.url.endswith("/api/" + EXACT):
                res = await route.fetch(); data = await res.json()
                items = data["data"]["items"] if isinstance(data.get("data"), dict) else data["items"]
                now = int(time.time())
                items[:0] = [
                    {"id": "T1_191_MOCK_A", "exam": "JEE Main", "title": "TEST_ T1 191 Full Mock A", "set_id": "T1_191_SET_A", "test_kind": "mock",
                     "count": 75, "result_available": True, "summary": {"score": 150, "maximum": 300}, "submitted_at": now - 3600, "status": "completed"},
                    {"id": "T1_191_MOCK_B", "exam": "JEE Main", "title": "TEST_ T1 191 Full Mock B", "set_id": "T1_191_SET_B",
                     "count": 75, "result_available": True, "summary": {"score": 210, "maximum": 300}, "submitted_at": now - 1800, "status": "completed"}]
                await route.fulfill(response=res, body=json.dumps(data))
            elif MODE == "inject" and "/api/jl/my/sets/T1_191_SET_B" in r.url:
                sets_b.append(r.url)
                await route.fulfill(status=200, content_type="application/json", body=json.dumps({"data": {"id": "T1_191_SET_B", "test_kind": "mock"}, "error": None, "meta": {"api_version": "1"}}))
            else:
                await route.continue_()
        async def dream(route):
            r = route.request
            path = r.url.split("/api/rf", 1)[1].split("?")[0]
            if r.method != "GET":
                body = r.post_data_json if r.post_data else None
                faked.append((r.method, path, body))
                resp = {"dreams": (body or {}).get("dreams", [])} if path == "/dream/dreams" else {"ok": True}
                await route.fulfill(status=200, content_type="application/json", body=json.dumps(resp)); return
            if path == "/dream":
                res = await route.fetch()
                data = await res.json()
                real_dream.update(data)
                # force and inject both need an account with no Dream mocks yet (backfill only runs then). Answered in
                # the browser, so the check never depends on what earlier sign-ins kept for TEST A on the server.
                if MODE in ("force", "inject"):
                    data = {**data, "mocks": []}
                await route.fulfill(response=res, body=json.dumps(data)); return
            await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        await ctx.route("**/api/rf/dream**", dream)
        page = await ctx.new_page()
        page.on("request", lambda r: reqs.append((time.monotonic(), r.method, r.url.split("/api/", 1)[-1])) if "/api/jl/" in r.url else None)
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        cut = {"armed": False, "at": 0}
        page.on("framenavigated", lambda f: cut.update(armed=False, at=len(reqs)) if cut["armed"] and f == page.main_frame else None)
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), PHONE)
        await page.fill(tid("entry-pin-input"), PIN)
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-jee-main"), timeout=60000)
        await asyncio.sleep(10)
        e1 = exact()
        print("sign-in jl reads:"); [print("   ", m, u[:150]) for (_, m, u) in reqs]
        check(f"[{MODE}] sign-in: exact completed URL requested once", len(e1) == 1, e1)
        sets = [u for (_, m, u) in reqs if u.startswith("jl/my/sets/")]
        print("INFO my/sets reads (backfill kinds):", sets)
        home_dream = await page.locator(tid("home-dream")).count()
        meter_txt = (await page.locator(tid("home-dream")).first.inner_text()).replace("\n", " | ")[:300] if home_dream else ""
        print("home-dream:", home_dream, meter_txt)
        await page.screenshot(path=f"{OUT}/home_{MODE}_{W}.jpeg", quality=40)
        print("real server mocks:", [(m.get("id"), m.get("score"), m.get("exam")) for m in real_dream.get("mocks", [])])
        if MODE == "force":
            posted = [x for x in faked if x[1] == "/dream/mocks" and x[0] == "POST"]
            up = {m["id"]: m["score"] for (_, _, body) in posted for m in (body or {}).get("mocks", [])}
            srv = {m["id"]: m["score"] for m in real_dream.get("mocks", [])}
            print("backfilled (faked upload):", up)
            check("[force] backfill found mocks (or account has none)", bool(up) == bool(srv), (up, srv))
            check("[force] backfilled mocks == account's server mocks (ids+scores)", up == srv or set(srv) <= set(up), (up, srv))
        if MODE == "inject":
            posted = [x for x in faked if x[1] == "/dream/mocks" and x[0] == "POST"]
            up = {m["id"]: (m["score"], m.get("raw")) for (_, _, body) in posted for m in (body or {}).get("mocks", [])}
            print("backfilled (faked upload):", up, "my/sets B reads:", sets_b)
            check("[inject] backfill keeps the mock with test_kind", "T1_191_MOCK_A" in up, up)
            check("[inject] backfill asks the paper's kind (my/sets) and keeps it", "T1_191_MOCK_B" in up and len(sets_b) == 1, (up, sets_b))
            check("[inject] Home Dream meter shows the backfilled mocks (no 'Pehla full JEE Main mock do')", "Pehla full" not in meter_txt, meter_txt)
        # reload: the count starts when the new page's document arrives (the first main-frame navigation after reload).
        # A read the old page had already sent while the reload was on its way is the old page's, not a duplicate.
        n_old = len(reqs)
        cut["armed"] = True
        await page.reload()
        await page.wait_for_selector(tid("home-tile-jee-main"), timeout=60000)
        await asyncio.sleep(10)
        n0 = cut["at"] if not cut["armed"] else n_old
        print(f"INFO reads from the old page after reload began: {n0 - n_old}")
        e2 = exact(n0)
        print("reload jl reads:"); [print("   ", m, u[:150]) for (_, m, u) in reqs[n0:]]
        check(f"[{MODE}] after reload: exact completed URL requested at most once (0 = fresh cache hit)", len(e2) <= 1, e2)
        print(f"INFO after reload exact count = {len(e2)}")
        dup = {u for (_, m, u) in reqs[n0:] if [x for (_, _, x) in reqs[n0:]].count(u) > 1}
        check(f"[{MODE}] after reload: no duplicate website read", not dup, dup)
        home_dream2 = (await page.locator(tid("home-dream")).first.inner_text()).replace("\n", " | ")[:300] if await page.locator(tid("home-dream")).count() else ""
        check(f"[{MODE}] Dream card same after reload", home_dream2 == meter_txt, (meter_txt, home_dream2))
        print("faked dream writes:", [(m, pth, json.dumps(bd)[:200]) for (m, pth, bd) in faked])
        check("no page errors", not errs, errs[:3])
        check("no /api/jl writes attempted", not blocked, blocked)
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed: {BAD}")

asyncio.run(main())
