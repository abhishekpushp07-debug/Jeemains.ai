# T1 (iteration 194): the normal app (preview root, NOT the arena) is untouched by src/arenaGate.tsx: Home (stories, cards),
# tabs Tests / Rapid / Mission / Rank, /live (from Home) and /pyq (from Home) mount and read normally. Plus arena extras:
# signed-out unknown path and /_sitemap in the arena.  Usage: python3 tests/t1_app_gate_untouched_check.py <width> [arena-extras]
import asyncio, sys
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL") or env("EXPO_BACKEND_URL")
assert "emergent.host" not in BASE
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
EXTRAS = len(sys.argv) > 2
UA = "Mozilla/5.0 (Linux; Android 15; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36"
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD = [], []
def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:240]}]" if info != "" else ""), flush=True)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": 844}, user_agent=UA, has_touch=True, is_mobile=True)
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url: await route.fulfill(status=418, body="{}")
            else: await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        await ctx.route("https://jeelive.ai/**", lambda r: r.fulfill(status=200, body="stand-in", content_type="text/html"))
        await ctx.route("https://jeelive-mobile.emergent.host/**", lambda r: r.abort())
        page = await ctx.new_page()
        errs = []; page.on("pageerror", lambda e: errs.append(str(e)[:200]))
        jl_reads = []; page.on("request", lambda r: jl_reads.append(r.url.split("/api/jl/", 1)[1].split("?")[0]) if "/api/jl/" in r.url else None)
        if EXTRAS:  # arena, signed out: unknown path, then the sitemap
            for path in ("/api/arena/nothing-here", "/api/arena/_sitemap"):
                await page.goto(BASE + path); await asyncio.sleep(6)
                body = (await page.inner_text("body"))[:160].replace("\n", " | ")
                entry = await page.locator(tid("entry-phone-input")).count()
                check(f"arena signed-out {path} -> sign-in", entry == 1, f"url={page.url.split('.com')[1]} body={body}")
                await page.screenshot(path=f"/tmp/t1_extra_{path.split('/')[-1]}.jpeg", quality=40)
            await b.close(); print(f"RESULT {len(OK)} pass / {len(BAD)} fail"); return
        await page.goto(BASE + "/")
        await page.wait_for_selector(tid("entry-phone-input"), timeout=120000)
        await page.fill(tid("entry-phone-input"), "9000004281"); await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-screen"), timeout=90000); await asyncio.sleep(4)
        check("app: signed in -> Home", True, page.url)
        check("app: Home stories rail + greeting", await page.locator(tid("home-stories")).count() == 1 and await page.locator(tid("home-greeting")).count() == 1)
        home_reads = sorted(set(jl_reads)); print("   Home jl reads:", home_reads[:20])
        check("app: Home reads the website (my/tests or series)", any(u.startswith(("my/tests", "series", "misfire", "me/test-pass")) for u in home_reads), home_reads[:10])
        await page.screenshot(path=f"/tmp/t1_app_home_{W}.jpeg", quality=40)
        if await page.locator(tid("rf-daily-popup")).count(): await page.click(tid("rf-daily-popup-exit"))
        for tab, screen in (("tab-tests", "my-tests-screen"), ("tab-mission", "mission-screen"), ("tab-rank", "rank-screen"), ("tab-index", "home-screen")):
            try:
                await page.click(tid(tab)); await page.wait_for_selector(tid(screen), state="visible", timeout=30000); await asyncio.sleep(1.5)
                if await page.locator(tid("rf-daily-popup")).count(): await page.click(tid("rf-daily-popup-exit")); await asyncio.sleep(0.8)
                vis = await page.locator(tid(screen)).first.is_visible()
                check(f"app: {tab} -> {screen} visible", vis, page.url.split(".com")[1])
            except Exception as e:
                await page.screenshot(path=f"/tmp/t1_app_fail_{tab}.jpeg", quality=40); check(f"app: {tab} -> {screen}", False, str(e)[:120])
        try:
            await page.locator(tid("home-series-view-all")).scroll_into_view_if_needed(); await page.click(tid("home-series-view-all"))
            await page.wait_for_selector(tid("series-hub"), timeout=30000); await asyncio.sleep(2)
            check("app: Home -> /live (series hub) mounts", "/live" in page.url, page.url.split(".com")[1])
            await page.click(tid("header-back-button")); await page.wait_for_selector(tid("home-screen"), state="visible", timeout=20000)
        except Exception as e:
            check("app: Home -> /live", False, str(e)[:120])
        try:
            t = page.get_by_text("pyq papers", exact=False).first
            await t.scroll_into_view_if_needed(); await t.click(); await asyncio.sleep(3)
            if not await page.locator(tid("pyq-screen")).count():  # Home's tile opens the JEE Main hub first; its PYQ tile opens /pyq
                print("   via", page.url.split(".com")[1]); await page.get_by_text("pyq papers", exact=False).locator("visible=true").first.click()
            await page.wait_for_selector(tid("pyq-screen"), timeout=30000); await asyncio.sleep(3)
            n0 = len(jl_reads)
            check("app: Home -> /pyq mounts", "/pyq" in page.url, page.url.split(".com")[1])
            check("app: /pyq lists papers", await page.locator(tid("pyq-paper-list")).count() == 1)
            await page.screenshot(path=f"/tmp/t1_app_pyq_{W}.jpeg", quality=40)
        except Exception as e:
            await page.screenshot(path=f"/tmp/t1_app_fail_pyq.jpeg", quality=40); check("app: Home -> /pyq", False, str(e)[:120])
        try:  # Rapid tab last: it has its own Rapid Fire bar (app design), the app tab bar is not on it
            await page.goto(BASE + "/"); await page.wait_for_selector(tid("home-screen"), timeout=60000); await asyncio.sleep(2)
            await page.click(tid("tab-rapid")); await page.wait_for_selector(tid("rapid-fire-home"), timeout=30000)
            check("app: tab-rapid -> rapid-fire-home", True, page.url.split(".com")[1])
        except Exception as e:
            check("app: tab-rapid -> rapid-fire-home", False, str(e)[:120])
        sw = await page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
        check("app: no sideways scroll", sw <= 1, sw)
        check("app: no page errors", not errs, errs[:3])
        print(f"RESULT {len(OK)} pass / {len(BAD)} fail")
        await b.close()

asyncio.run(main())
