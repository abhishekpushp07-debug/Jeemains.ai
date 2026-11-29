"""Look only: the Analysis "Report download" card and Misfire's "Naya mock banao" buttons (TEST account A, never the owner's).
Opens one finished result's Analysis (never its Solutions) and the Misfire "Mock" / "Offline Misfire" tabs. Nothing is pressed
except tabs; every write to the website and to /api/rf/dream is stopped in the browser.
python3 /app/tests/ruby_look.py [tag] [width]"""
import asyncio, re, sys
sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"  # TEST account A
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
AID = "ae9dad9f-db19-4d00-b0c2-8910c7dab382"
TAG = sys.argv[1] if len(sys.argv) > 1 else "now"
WIDTH = int(sys.argv[2]) if len(sys.argv) > 2 else 390
ERRORS, STOPPED = [], []


async def guard(route):
    req = route.request
    if req.method == "GET" or "/auth" in req.url or req.url.split("?")[0].endswith("/api/rf/access"):
        await route.fallback(); return
    STOPPED.append(req.method + " " + req.url.split("/api/")[-1][:80])
    await route.fulfill(status=200, content_type="application/json", body='{"ok":true,"dreams":[]}')


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": WIDTH, "height": 844})
        await ctx.route(re.compile(r".*/api/(jl|rf)/.*"), guard)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
        await page.goto(BASE + "/", wait_until="domcontentloaded")
        await shine_helpers.sign_in(page, board=False, width=WIDTH)
        await page.goto(f"{BASE}/result/{AID}", wait_until="domcontentloaded")
        await page.wait_for_selector('[data-testid="a2-download-report"]', timeout=60000)
        await page.wait_for_timeout(2500)
        card = page.locator('[data-testid="a2-download-report"]').first
        await card.scroll_into_view_if_needed()
        box = await card.bounding_box()
        print("report card box", box, flush=True)
        await page.screenshot(path=f"/tmp/look_report_{TAG}_{WIDTH}.jpg", quality=60, clip={"x": 0, "y": max(0, box["y"] - 20), "width": WIDTH, "height": min(420, box["height"] + 140)})
        await page.goto(f"{BASE}/misfire", wait_until="domcontentloaded")
        for tab in ("web", "mock"):
            sel = f'[data-testid="misfire-tab-{tab}"]'
            try:
                await page.wait_for_selector(sel, timeout=30000)
            except Exception:  # noqa: BLE001
                print("no tab", tab, flush=True); continue
            await page.click(sel)
            btn = page.locator('[data-testid="misfire-web-new"]' if tab == "web" else '[data-testid="misfire-mock-new"]').first
            await btn.wait_for(timeout=30000)
            await page.wait_for_timeout(1500)
            bb = await btn.bounding_box()
            print(tab, "button box", bb, flush=True)
            await page.screenshot(path=f"/tmp/look_misfire_{tab}_{TAG}_{WIDTH}.jpg", quality=60)
        await ctx.close(); await b.close()
    print("page errors", ERRORS[:3]); print("stopped writes", STOPPED[:6])


asyncio.run(main())
