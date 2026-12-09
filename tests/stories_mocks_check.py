# Stories 2.0 Phase 2, mocks on: COMEDK / WB / JEE Advanced once the owner puts them live. TEST A (9000004281),
# read-only (every non-GET under /api/jl outside /auth is stopped). In the browser only: our server's stories answer
# says comedk, wb and advanced are live; COMEDK's mock list is answered with BITSAT's real one (the website has no
# COMEDK mock yet); WB is the website's real answer (no list: 404); JEE Advanced is answered with an empty list.
# Checks: COMEDK shows its full-mocks slides (at most four, "Mocks kholo" opens COMEDK's list); WB and JEE Advanced keep
# the coming-soon story; nothing breaks. Usage: python3 tests/stories_mocks_check.py [width]
import asyncio, os, sys, time
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
H = 844
OUT = "/tmp/stories_mocks"
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, errs, blocked, asked = [], [], [], [], []

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def label(page):
    el = page.locator(tid("story-viewer") + " [aria-label]").first
    return (await el.get_attribute("aria-label")) or "" if await el.count() else ""

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H})
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(r.url); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        async def comedk(route):
            asked.append("comedk")
            resp = await route.fetch(url=route.request.url.replace("/comedk/", "/bitsat/"))
            await route.fulfill(status=resp.status, json=await resp.json())
        async def advanced(route):
            asked.append("advanced")
            resp = await route.fetch()
            body = await resp.json() if resp.status == 200 else {"data": None, "error": None, "meta": {"api_version": "1"}}
            data = body.get("data") if isinstance(body, dict) and "data" in body else body
            if isinstance(data, dict):
                data.update(items=[], total=0)
            else:
                body = {"items": [], "total": 0}
            await route.fulfill(status=200, json=body)
        async def wb(route):
            asked.append("wb"); await route.continue_()
        async def stories(route):
            resp = await route.fetch()
            body = await resp.json()
            for it in body["items"]:
                if it["id"] in ("comedk", "wb", "advanced"):
                    it["state"] = "live"
            await route.fulfill(status=200, json=body, headers={"cache-control": "no-store"})
        await ctx.route("**/api/jl/**", jl)
        await ctx.route("**/api/jl/exam-navigation/comedk/catalogue**", comedk)
        await ctx.route("**/api/jl/exam-navigation/jee-advanced/catalogue**", advanced)
        await ctx.route("**/api/jl/exam-navigation/wbjee/catalogue**", wb)
        await ctx.route("**/api/app/stories", stories)
        page = await ctx.new_page()
        page.on("pageerror", lambda x: errs.append(str(x)))

        async def walk(sid):
            await page.locator(tid(f"story-ring-{sid}")).scroll_into_view_if_needed()
            await page.click(tid(f"story-ring-{sid}"))
            await page.wait_for_selector(tid(f"story-page-{sid}"), timeout=20000)
            t0 = time.time()
            while time.time() - t0 < 15 and await page.locator(tid("story-waiting")).count():
                await asyncio.sleep(0.2)
            await asyncio.sleep(1.5)
            n = await page.locator(tid(f"story-page-{sid}") + ' [data-testid^="story-bar-"]').count()
            first = page.locator(tid(f"story-page-{sid}") + " " + tid("story-slide")).first
            text = (await first.inner_text()) if await first.count() else ""
            act = page.locator(tid("story-action"))
            return n, text, (await act.inner_text()).strip().split("\n")[0] if await act.count() else ""

        async def home():
            if await page.locator(tid("story-close")).count():
                await page.click(tid("story-close"))
                # Close is a history back: let it land first (a goto during it is aborted or undone; 9 Dec gate).
                await page.wait_for_selector(tid("story-close"), state="detached", timeout=15000)
            await page.goto(BASE)
            await page.wait_for_selector(tid("home-stories"), timeout=90000)
            await asyncio.sleep(2.5)

        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281")
        await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-stories"), timeout=90000)
        await asyncio.sleep(3)

        n, text, act = await walk("comedk")
        await page.screenshot(path=f"{OUT}/comedk_{W}.jpeg", quality=40)
        check("COMEDK live: its mock list was read", "comedk" in asked, asked)
        check("COMEDK: full-mocks slides, at most four", "COMEDK · FULL MOCKS" in text and "full mocks" in text and 2 <= n <= 4, (n, text[:160]))
        check("COMEDK: the first button opens its mocks", act == "Mocks kholo", act)
        await page.click(tid("story-action"))
        try:
            await page.wait_for_url("**/catalogue**", timeout=20000)
            check("COMEDK: 'Mocks kholo' opens COMEDK's list", "slug=comedk" in page.url and "kind=mocks" in page.url, page.url)
        except Exception as x:
            check("COMEDK: 'Mocks kholo' opens COMEDK's list", False, x)
        for sid, why in (("wb", "no list on the website (404)"), ("advanced", "an empty list")):
            await home()
            n, text, act = await walk(sid)
            await page.screenshot(path=f"{OUT}/{sid}_{W}.jpeg", quality=40)
            check(f"{sid} live with {why}: its list was asked for", sid in asked, asked)
            check(f"{sid}: keeps the coming-soon story (one slide, no full-mocks slide)", n == 1 and "FULL MOCKS" not in text and bool(act), (n, text[:160], act))
        await home()
        n, text, _ = await walk("bitsat")
        check("BITSAT unchanged: its own full-mocks slides", "BITSAT · FULL MOCKS" in text, text[:120])
        check("no page errors / no website writes", not errs and not blocked, (errs[:2], blocked[:2]))
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed: {BAD}")

asyncio.run(main())
