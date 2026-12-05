# T1 repro: a kind chip chosen on Completed is still applied on Saved (which has no chips to clear it).
# Signed in as TEST 9000004282; GET /api/jl/my/tests answered INSIDE the browser; non-GET to /api/jl outside /auth stopped.
#   python3 tests/t1_my_tests_saved_kind_check.py
import asyncio, json, sys, time
from urllib.parse import parse_qs, urlparse
from playwright.async_api import async_playwright

BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
tid = lambda t: f'[data-testid="{t}"]'
NOW = int(time.time())
blocked = []


def row(n, kind):
    return {"id": f"fx-s-{n}", "set_id": f"fx-s-set-{n}", "title": f"{kind} test {n}", "exam": "JEE Main", "status": "completed", "test_kind": kind,
            "started_at": NOW - 3600 * n, "submitted_at": NOW - 3000 * n, "saved_answers": 5, "count": 25, "resumable": False, "compare_eligible": False,
            "summary": {"score": 40, "maximum": 100, "accuracy": 60}}


SAVED = [{"id": f"fx-saved-row-{i}", "set_id": f"fx-saved-{i}", "title": f"Saved paper {i}", "exam": "JEE Main", "saved_at": NOW - 100 * i, "available": True, "count": 25} for i in range(2)]


def answer(qs):
    tab, kind = qs.get("tab", ["completed"])[0], qs.get("kind", [""])[0]
    if tab == "saved":
        return {"items": SAVED, "page": 1, "pages": 1, "total": 2, "counts": {"completed": 3, "progress": 0, "saved": 2}}
    items = [row(1, "chapter"), row(2, "chapter"), row(3, "pyq")]
    items = [r for r in items if not kind or r["test_kind"] == kind]
    return {"items": items, "page": 1, "pages": 1, "total": len(items), "counts": {"completed": 3, "progress": 0, "saved": 2},
            "kind_counts": {"all": 3, "chapter": 2, "pyq": 1}}


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})

        async def jl(route):
            r = route.request
            if r.method not in ("GET", "HEAD", "OPTIONS") and "/api/jl/auth" not in r.url:
                blocked.append(r.url); await route.fulfill(status=418, body="{}")
            elif "/api/jl/my/tests?" in r.url:
                await route.fulfill(status=200, content_type="application/json", body=json.dumps({"data": answer(parse_qs(urlparse(r.url).query)), "error": None, "meta": {"api_version": "1"}}))
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page()
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004282")
        await page.fill(tid("entry-pin-input"), "4282")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
        await page.goto(f"{BASE}/tests")
        await page.wait_for_selector(tid("my-tests-kind-chapter"), timeout=60000)
        await page.click(tid("my-tests-tab-saved"))
        await asyncio.sleep(3)
        base_saved = await page.locator('[data-testid^="saved-paper-fx-saved-"]').count()
        print("Saved with Sab chosen: saved cards =", base_saved)
        await page.click(tid("my-tests-tab-completed"))
        await asyncio.sleep(2)
        await page.click(tid("my-tests-kind-chapter"))
        await asyncio.sleep(3)
        await page.click(tid("my-tests-tab-saved"))
        await asyncio.sleep(3)
        n = await page.locator('[data-testid^="saved-paper-fx-saved-"]').count()
        empty = await page.locator(tid("my-tests-empty")).count()
        chips = await page.locator(tid("my-tests-kinds")).count()
        print(f"Saved after choosing Chapter-wise on Completed: saved cards = {n}, empty-state = {empty}, chips row = {chips}")
        print("RESULT:", "BUG - saved papers hidden by an invisible kind filter" if base_saved == 2 and n < 2 else "OK")
        await page.screenshot(path="/tmp/t1_saved_kind.jpeg", type="jpeg", quality=40)
        await b.close()
    print("blocked writes:", blocked)

asyncio.run(main())
