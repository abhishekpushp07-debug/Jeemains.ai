# T1 iteration 185 — read-only regression around the set-page Resume change. TEST account B (9000004282), every
# non-GET under /api/jl outside /auth is stopped (418) and listed. Checks: PYQ set page, Student Choice made paper set
# page, Home Continue card (real: none; fixture progress item: shows + taps to /attempt/<fx>), My Tests "In progress"
# tab (real + fixture), /matched list + an existing fixture shift (tests/matched_fixture.py fake_matched).
import asyncio, json, re, sys
from playwright.async_api import async_playwright
sys.path.insert(0, "/app/tests")
from matched_fixture import fake_matched  # noqa: E402

BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
OUT = "/tmp/t1_reg"
CHOICE_SET = "f9bbc00b-2b8b-59dc-a2a3-42ec48f9d24b"  # account B's own finished Student Choice paper
FX = "fx-t1-home-0001"
OK, BAD, errors, stopped = [], [], [], []
tid = lambda t: f'[data-testid="{t}"]'
fake = {"on": False}

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def jl(route):
    r = route.request
    if r.method != "GET" and "/auth" not in r.url:
        stopped.append(f"{r.method} {r.url.split('/api/')[1][:100]}")
        return await route.fulfill(status=418, content_type="application/json", body='{"detail":"stopped by T1"}')
    if FX in r.url:
        return await route.fulfill(status=404, content_type="application/json", body='{"detail":"fixture"}')
    if fake["on"] and "/my/tests" in r.url and "tab=progress" in r.url:
        it = {"id": FX, "set_id": CHOICE_SET, "title": "TEST fixture open paper", "exam": "JEE Main", "status": "active", "mode": "practice",
              "resumable": True, "test_kind": "choice", "started_at": 1796330000, "deadline": 1796399999, "remaining_seconds": 3000, "answered": 1, "count": 3}
        body = {"data": {"items": [it], "total": 1, "page": 1, "per_page": 100, "counts": {"progress": 1, "completed": 11, "saved": 0}}, "error": None, "meta": {"api_version": "1"}}
        return await route.fulfill(status=200, content_type="application/json", body=json.dumps(body))
    await route.continue_()

async def set_page(page, sid, name, eyebrow):
    await page.goto(f"{BASE}/set/{sid}")
    try:
        await page.wait_for_selector(tid("set-start-button"), timeout=60000)
        await asyncio.sleep(3)
        head = await page.locator(tid("set-detail-screen")).inner_text()
        lab = (await page.locator(tid("set-start-button")).inner_text()).strip()
        check(f"{name} set page opens", True)
        check(f"{name} eyebrow {eyebrow}", eyebrow.upper() in head.upper(), head[:120])
        check(f"{name} button Start attempt", lab == "Start attempt", lab)
        e = page.locator(tid("set-error"))
        check(f"{name} no error box", not await e.count() or not (await e.inner_text()).strip())
        await page.screenshot(path=f"{OUT}/{name}.jpg", quality=40, type="jpeg")
    except Exception as ex:
        check(f"{name} set page opens", False, ex)
        await page.screenshot(path=f"{OUT}/{name}_err.jpg", quality=40, type="jpeg")

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.route(re.compile(r".*/api/jl/.*"), jl)
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004282"); await page.fill(tid("entry-pin-input"), "4282")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
        check("signed in as TEST B", True)
        await asyncio.sleep(4)
        check("Home real: no Continue card (nothing open on B)", await page.locator(tid("home-continue-attempt")).count() == 0)
        # PYQ
        try:
            await page.goto(f"{BASE}/pyq")
            await page.wait_for_selector('[data-testid^="pyq-paper-"]', timeout=60000)
            await asyncio.sleep(2)
            ids = await page.eval_on_selector_all('[data-testid^="pyq-paper-"]', "els => els.map(e => e.dataset.testid).filter(t => !/^pyq-paper-(title|meta|solutions|list|start|status|chips|go|open|cta)/.test(t))")
            check("PYQ list shows papers", len(ids) > 0, ids[:4])
            await set_page(page, ids[0].replace("pyq-paper-", ""), "pyq", "Previous-year paper")
        except Exception as ex:
            check("PYQ list shows papers", False, ex)
        await set_page(page, CHOICE_SET, "choice", "Student Choice")
        # My Tests In progress (real)
        try:
            await page.goto(f"{BASE}/tests")
            await page.wait_for_selector(tid("my-tests-tab-progress"), timeout=60000)
            await page.click(tid("my-tests-tab-progress")); await asyncio.sleep(3)
            check("My Tests In progress tab (real) opens", await page.locator(tid("my-tests-screen")).count() == 1)
            await page.screenshot(path=f"{OUT}/tests_progress_real.jpg", quality=40, type="jpeg")
        except Exception as ex:
            check("My Tests In progress tab (real) opens", False, ex)
        # Fixture open attempt: Home Continue, My Tests In progress, set page Resume
        fake["on"] = True
        try:
            await page.goto(BASE + "/")
            await page.wait_for_selector(tid("home-continue-attempt"), timeout=60000)
            check("Home fixture: Continue card shows", True)
            await page.screenshot(path=f"{OUT}/home_continue.jpg", quality=40, type="jpeg")
            await page.click(tid("home-continue-attempt"))
            await asyncio.sleep(3)
            check("Home Continue tap -> /attempt/<fx>", f"/attempt/{FX}" in page.url, page.url)
        except Exception as ex:
            check("Home fixture: Continue card shows", False, ex)
        try:
            await page.goto(f"{BASE}/tests")
            await page.wait_for_selector(tid("my-tests-tab-progress"), timeout=60000)
            await page.click(tid("my-tests-tab-progress"))
            await page.wait_for_selector(tid(f"attempt-card-{FX}"), timeout=20000)
            check("My Tests In progress (fixture) lists the open paper", True)
            lab = (await page.locator(tid(f"attempt-action-label-{FX}")).inner_text()).strip()
            check("My Tests In progress card says Resume", lab.startswith("Resume"), lab)
        except Exception as ex:
            check("My Tests In progress (fixture) lists the open paper", False, ex)
        await page.goto(f"{BASE}/set/{CHOICE_SET}")
        await page.wait_for_selector(tid("set-start-button"), timeout=60000); await asyncio.sleep(3)
        check("choice set page with fixture open attempt says Resume attempt", (await page.locator(tid("set-start-button")).inner_text()).strip() == "Resume attempt")
        fake["on"] = False
        # Matched list + existing fixture shift
        try:
            await fake_matched(page)
            await page.goto(f"{BASE}/matched"); await asyncio.sleep(6)
            body = await page.inner_text("body")
            check("/matched list opens with fixture shifts", "Matched" in body and "Shift" in body, body[:150])
            await page.screenshot(path=f"{OUT}/matched_list.jpg", quality=40, type="jpeg")
            from matched_fixture import SHIFTS
            sid = list(SHIFTS.keys())[0]
            await page.goto(f"{BASE}/matched/{sid}")
            await page.wait_for_selector(tid("matched-pair-0"), timeout=60000)
            check("existing fixture shift opens with pairs", True)
        except Exception as ex:
            check("/matched fixture", False, ex)
        await b.close()
    check("no page errors", not errors, errors[:3])
    print("stopped writes:", stopped)
    print(f"\n{len(OK)} passed, {len(BAD)} failed", flush=True)

asyncio.run(main())
