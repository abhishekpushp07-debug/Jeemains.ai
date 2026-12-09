# Peek (read only): the QA learner's real Mock 1 (AITS, 9 Dec) shown as if it were still open, to see how questions
# fit at phone sizes. The attempt's own answer is changed in the browser only (status active, a deadline ahead, no
# answers); its pictures come from the real website by GET. Every non-GET is stopped (418).
# Usage: python3 tests/player_fit_peek.py <width> <height> <q numbers comma-separated> [tag]
import asyncio, json, sys, time
from playwright.async_api import async_playwright
sys.path.insert(0, "/app/tests")
from shine_helpers import PHONE, PIN

BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
AID = "1beba008-0be8-5b0d-bce8-fc62fe9b922e"
W, H = int(sys.argv[1]), int(sys.argv[2])
NUMS = [int(x) for x in sys.argv[3].split(",")]
TAG = sys.argv[4] if len(sys.argv) > 4 else "now"
tid = lambda t: f'[data-testid="{t}"]'

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H})
        blocked = []
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(r.url); return await route.fulfill(status=418, body="{}")
            if r.url.split("?")[0].endswith("/attempts/" + AID):
                res = await route.fetch()
                body = await res.json()
                d = body["data"]
                d.update(status="active", deadline=time.time() + 3 * 3600, submitted_at=None, summary=None, answers={}, ready_until=None,
                         server_now=time.time(), visited=[], receipt=None, solution=None)
                return await route.fulfill(status=200, content_type="application/json", body=json.dumps(body))
            await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page()
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), PHONE)
        await page.fill(tid("entry-pin-input"), PIN)
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-screen"), timeout=90000)
        await page.goto(BASE + "/attempt/" + AID)
        await page.wait_for_selector(tid("player-piece-stem"), timeout=90000)
        seen = 1
        for n in NUMS:
            while seen < n:
                nxt = tid("player-next-button") if await page.locator(tid("player-next-button")).count() else tid("player-next-subject")
                await page.click(nxt); seen += 1
                await asyncio.sleep(0.15)
            await asyncio.sleep(2.5)
            m = await page.evaluate("""() => {
              const r = e => e ? Math.round(e.getBoundingClientRect().height) : null;
              const stem = document.querySelector('[data-testid="player-piece-stem"]'), opts = document.querySelector('[data-testid="player-piece-options"]');
              let s = stem; while (s && !(s.scrollHeight > s.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(s).overflowY))) s = s.parentElement;
              if (!s) { s = stem; while (s && !/auto|scroll/.test(getComputedStyle(s).overflowY)) s = s.parentElement; }
              return {scroll: s ? [s.scrollHeight, s.clientHeight] : null, stem: r(stem), options: r(opts),
                      pos: document.querySelector('[data-testid="player-subject-position"]')?.textContent};
            }""")
            print(W, "q", n, m)
            await page.screenshot(path=f"/tmp/fit_{TAG}_{W}_q{n}.jpeg", quality=45, type="jpeg")
        print("blocked", blocked)
        await b.close()

asyncio.run(main())
