# T1 (iteration 193): browser copy /api/arena per device: sign-in Back link, direct play (no match link) to the end,
# end card per device (website lines / Back button / Android store card), arena guard, plus the normal app untouched.
# TEST A (9000004281 / 4281) only. Every non-GET under /api/jl outside /auth -> 418 (listed); https://jeelive.ai/** stubbed.
# Usage: python3 tests/t1_arena_devices_check.py <device> <flow>
#   device: desktop | macdesk | iphone | ipad | macipad | android     flow: entry | ai | solo | guard | app
# Chromium with device UA/touch only (no real Safari on this machine).
import asyncio, os, sys, time
from playwright.async_api import async_playwright
from web_signin_kit import allow_bounce, website_leave, website_sign_in, website_sign_out

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
assert "emergent.host" not in BASE
DEV, FLOW = sys.argv[1], sys.argv[2]
WIDTH = int(sys.argv[3]) if len(sys.argv) > 3 else None
UA = {
    "desktop": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36", (1366, 768), False),
    "macdesk": ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Safari/605.1.15", (1440, 900), False),
    "iphone": ("Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1", (390, 844), True),
    "ipad": ("Mozilla/5.0 (iPad; CPU OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1", (820, 1180), True),
    "macipad": ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Safari/605.1.15", (820, 1180), True),
    "android": ("Mozilla/5.0 (Linux; Android 15; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36", (412, 915), True),
}
OUT = "/tmp/t1_arena"; os.makedirs(OUT, exist_ok=True)
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, site, prod = [], [], [], [], []
LINES = ["JEELIVE.AI app abhi sirf Android par hai.", "Rapid Fire aur baaki sab yahin website par chalta hai."]

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:260]}]" if info != "" else ""), flush=True)

OVERLAP_JS = """(ids) => { const r = [], W = document.documentElement.clientWidth;
  const boxes = ids.map(i => [i, document.querySelector(`[data-testid="${i}"]`)]).filter(x => x[1]).map(([i, e]) => [i, e.getBoundingClientRect()]);
  for (const [i, b] of boxes) if (b.left < -1 || b.right > W + 1) r.push(`${i} clipped ${Math.round(b.left)}..${Math.round(b.right)} of ${W}`);
  for (let a = 0; a < boxes.length; a++) for (let c = a + 1; c < boxes.length; c++) { const [i, x] = boxes[a], [j, y] = boxes[c];
    const ov = Math.min(x.right, y.right) - Math.max(x.left, y.left), oh = Math.min(x.bottom, y.bottom) - Math.max(x.top, y.top);
    if (ov > 2 && oh > 2) r.push(`${i} overlaps ${j} (${Math.round(ov)}x${Math.round(oh)})`); }
  const sw = document.documentElement.scrollWidth; if (sw > W + 1) r.push(`page scrolls sideways ${sw} > ${W}`);
  return r; }"""
ENTRY_IDS = ["entry-back-website", "entry-brand", "entry-eyebrow", "entry-title", "entry-description", "entry-tabs-x", "entry-tab-login", "entry-tab-signup",
             "entry-phone-input", "entry-pin-input", "entry-forgot-pin", "entry-continue-button", "entry-privacy-link", "entry-sync-note", "entry-pin-notice"]

# The arena's sign-in page since website contract v2 (no number or PIN; "Sign in on JEELIVE.AI" and Quiz).
ARENA_ENTRY_IDS = ["entry-back-website", "entry-brand", "entry-eyebrow", "entry-title", "entry-description", "entry-quiz",
                   "entry-website-signin", "entry-website-signup", "entry-sync-note"]

async def sign_in(page, arena):
    if arena:  # TEST A signs in on jeelive.ai itself; "Sign in on JEELIVE.AI" brings them back as themselves
        await website_sign_in(page.context, "9000004281", "4281")
        await allow_bounce(page.context, BASE)
        await page.click(tid("entry-website-signin"))
        return
    await page.fill(tid("entry-phone-input"), "9000004281")
    await page.fill(tid("entry-pin-input"), "4281")
    await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
    await page.click(tid("entry-continue-button"))

async def main():
    ua, view, touch = UA[DEV]
    if WIDTH: view = (WIDTH, view[1])
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": view[0], "height": view[1]}, user_agent=ua, has_touch=touch, is_mobile=touch and DEV != "macipad", device_scale_factor=2 if touch else 1)
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        async def stub_site(route):
            site.append(route.request.url); await route.fulfill(status=200, body="<html><body>jeelive.ai stand-in</body></html>", content_type="text/html")
        async def stop_prod(route):
            prod.append(route.request.url); await route.abort()
        await ctx.route("**/api/jl/**", jl)
        await ctx.route("https://jeelive.ai/**", stub_site)
        await ctx.route("https://jeelive-mobile.emergent.host/**", stop_prod)
        IOS = os.environ.get("T1_IOS") == "1"  # stand-in: the App Store link set on our server (browser-only answer)
        if IOS:
            async def sw(route):
                await route.fulfill(status=200, content_type="application/json", body='{"pictures":5,"matched":false,"classes":1,"keep":10,"background":1,"stores":{"android":"https://play.google.com/store/apps/details?id=com.emergent.jeelivemobile.kt2g15","ios":"https://apps.apple.com/app/id000000000"},"tags":true}')
            await ctx.route("**/api/app/switches*", sw)
        page = await ctx.new_page()
        errs, loops = [], []
        page.on("pageerror", lambda e: errs.append(str(e)[:200]))
        page.on("console", lambda m: loops.append(m.text[:160]) if "Maximum update depth" in m.text else None)
        arena = FLOW not in ("app", "appentry")
        # The arena's sign-in page (since 7 Dec 2026 /api/arena itself opens Rapid Fire as a guest).
        await page.goto(BASE + ("/api/arena/entry" if arena else "/"))
        await page.wait_for_selector(tid("entry-website-signin" if arena else "entry-phone-input"), timeout=120000)
        await asyncio.sleep(1.5)
        tag = f"{DEV}_{FLOW}_{view[0]}"
        info = await page.evaluate("() => ({w: window.innerWidth, touch: 'ontouchend' in document, path: location.pathname})")
        print("  env:", info)
        back = await page.locator(tid("entry-back-website")).count()
        want_back = arena and DEV in ("desktop", "macdesk")
        check(f"{tag}: entry Back link {'shown' if want_back else 'absent'}", back == (1 if want_back else 0), back)
        if back:
            lab = (await page.locator(tid("entry-back-website-label")).inner_text()).strip()
            bb = await page.locator(tid("entry-back-website")).bounding_box(); brand = await page.locator(tid("entry-brand")).bounding_box()
            check(f"{tag}: Back label + at the top (above brand), >=44 tall", lab == "Back to jeelive.ai" and bb["y"] < brand["y"] and bb["height"] >= 44, f"{lab!r} {bb}")
        issues = await page.evaluate(OVERLAP_JS, ARENA_ENTRY_IDS if arena else ENTRY_IDS)
        check(f"{tag}: entry layout no overlap/clip", not issues, issues)
        await page.screenshot(path=f"{OUT}/{tag}_entry.jpeg", quality=40)
        if FLOW == "entry" and back:
            await page.click(tid("entry-back-website"))
            await page.wait_for_url("https://jeelive.ai/**", timeout=15000)
            check(f"{tag}: entry Back -> https://jeelive.ai/", page.url == "https://jeelive.ai/" and site[:1] == ["https://jeelive.ai/"], page.url)
        if FLOW in ("entry", "appentry"):
            return await done(b, errs, loops)

        t0 = time.time()
        await sign_in(page, arena)
        await page.wait_for_selector(tid("rapid-fire-home") if arena else tid("home-screen") + "," + '[data-testid^="home-"]', timeout=90000)
        check(f"{tag}: signed in -> {'lobby' if arena else 'Home'}", True, f"{round(time.time() - t0, 1)} s, {page.url}")
        await asyncio.sleep(2.5)
        if await page.locator(tid("rf-daily-popup")).count():
            await page.click(tid("rf-daily-popup-exit")); await page.wait_for_selector(tid("rf-daily-popup"), state="detached", timeout=15000)
            print("  closed All India popup")

        if FLOW == "app":
            await page.screenshot(path=f"{OUT}/{tag}_home.jpeg", quality=40)
            sw = await page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            check(f"{tag}: Home no sideways scroll", sw <= 1, sw)
            await page.goto(BASE + "/rapid"); await page.wait_for_selector(tid("rapid-fire-home"), timeout=60000); await asyncio.sleep(3)
            if await page.locator(tid("rf-daily-popup")).count():
                await page.click(tid("rf-daily-popup-exit")); await asyncio.sleep(1)
            n = await page.locator(tid("arena-play-here") + "," + tid("arena-get-app") + "," + tid("arena-back-website")).count()
            check(f"{tag}: app Rapid Fire tab has no arena cards", n == 0, n)
            await page.screenshot(path=f"{OUT}/{tag}_rapid.jpeg", quality=40)
            return await done(b, errs, loops)

        if FLOW == "daily":  # All India result end card, all of /api/rf/daily start/answer/finish answered in the browser
            sys.path.insert(0, "/app/tests"); from rf_daily_fixture import fake_daily_done
            await fake_daily_done(page)
            await page.goto(BASE + "/api/arena/rapid/daily")
            try:
                await page.wait_for_selector(tid("arena-play-here") + "," + tid("arena-get-app"), timeout=60000)
            except Exception: pass
            await asyncio.sleep(2)
            here = page.locator(tid("arena-play-here"))
            if await here.count(): await here.scroll_into_view_if_needed()
            await page.screenshot(path=f"{OUT}/{tag}_daily.jpeg", quality=40)
            lines = [(await page.locator(tid(f"arena-play-here-line-{i}")).inner_text()).strip() for i in (0, 1)] if await here.count() else []
            btn = await page.locator(tid("arena-back-website")).count()
            want = DEV in ("desktop", "macdesk")
            check(f"{tag}: All India result end card = website lines, Back {'shown' if want else 'absent'}", lines == LINES and btn == (1 if want else 0) and await page.locator(tid("arena-get-app")).count() == 0, f"{lines} btn={btn} url={page.url}")
            return await done(b, errs, loops)

        if FLOW == "guard":
            seen_jl = []
            page.on("request", lambda r: seen_jl.append(r.url.split("/api/", 1)[-1]) if "/api/jl/" in r.url else None)
            for path in ("/api/arena/pyq", "/api/arena/stories/pyq", "/api/arena/(tabs)", "/api/arena/live"):
                n0 = len(seen_jl)
                await page.goto(BASE + path)
                try:
                    await page.wait_for_selector(tid("rapid-fire-home"), timeout=60000); await asyncio.sleep(2)
                    home = await page.locator(tid("home-screen")).count()
                    check(f"guard {path} -> lobby", "/api/arena" in page.url and home == 0, page.url)
                    # Since iteration 193's note: Home draws and reads nothing in the arena (not even under the lobby).
                    home_reads = [u for u in seen_jl[n0:] if any(k in u for k in ("my/tests?tab=progress", "my/misfire", "series/", "test-pass/"))]
                    check(f"guard {path}: no Home reads under the lobby", not home_reads, home_reads[:4])
                except Exception as e:
                    await page.screenshot(path=f"{OUT}/guard_fail.jpeg", quality=40)
                    check(f"guard {path} -> lobby", False, f"{page.url} {str(e)[:100]}")
            if await page.locator(tid("rf-daily-popup")).count():
                await page.click(tid("rf-daily-popup-exit")); await asyncio.sleep(1)
            await page.click(tid("arena-tab-home"))
            try:
                await page.wait_for_url("https://jeelive.ai/**", timeout=15000)
            except Exception: pass
            check("arena bar home -> https://jeelive.ai/", page.url == "https://jeelive.ai/", page.url)
            return await done(b, errs, loops)

        tile = "rf-start-button" if FLOW == "solo" else "rf-duel-ai"
        await page.locator(tid(tile)).scroll_into_view_if_needed(); await page.click(tid(tile))
        await page.wait_for_selector(tid("rf-scope-sheet"), timeout=20000)
        await page.wait_for_selector('[data-testid^="rf-scope-chapter-"]', timeout=30000)
        await page.click(tid("rf-scope-tab-physics")); await page.click(tid("rf-scope-select-all")); await page.click(tid("rf-scope-done"))
        n = 0
        if FLOW == "solo":
            await page.wait_for_selector(tid("rf-card"), timeout=60000)
            for _ in range(80):
                if await page.locator(tid("rf-summary")).count(): break
                o = page.locator(tid("rf-option-0"))
                try:
                    if await o.count() and await o.is_enabled(): await o.click(timeout=3000); n += 1
                except Exception: pass
                nx = page.locator(tid("rf-next-button"))
                try:
                    await nx.wait_for(timeout=3000)
                    if await nx.is_enabled(): await nx.click(timeout=3000)
                except Exception: pass
                await asyncio.sleep(0.3)
            got = await page.locator(tid("rf-summary")).count()
            check(f"{tag}: Solo Sprint to rf-summary", got == 1, f"{n} answered")
            await page.screenshot(path=f"{OUT}/{tag}_end.jpeg", quality=40)
        else:
            await page.wait_for_selector(tid("duel-play") + "," + tid("duel-countdown") + "," + tid("duel-waiting"), timeout=60000)
            if await page.locator(tid("duel-seat-rival")).count(): await page.click(tid("duel-seat-rival"))
            await page.wait_for_selector(tid("duel-play"), timeout=60000)
            dl = time.time() + 260
            while time.time() < dl and not await page.locator(tid("duel-result")).count():
                o = page.locator(tid("duel-option-0"))
                try:
                    if await o.count() and await o.is_enabled(): await o.click(timeout=2000); n += 1
                except Exception: pass
                await asyncio.sleep(0.6)
            got = await page.locator(tid("duel-result")).count()
            check(f"{tag}: duel to duel-result", got == 1, f"{n} taps")
            if got:
                await asyncio.sleep(2)
                here, store = page.locator(tid("arena-play-here")), page.locator(tid("arena-get-app"))
                card = here if await here.count() else store
                if await card.count(): await card.scroll_into_view_if_needed(); await asyncio.sleep(0.8)
                await page.screenshot(path=f"{OUT}/{tag}_end.jpeg", quality=40)
                txt = (await card.inner_text()).replace("\n", " | ")[:300] if await card.count() else ""
                print("  end card:", txt)
                gp, ios, btn = [await page.locator(tid(t)).count() for t in ("arena-get-app-android", "arena-get-app-ios", "arena-back-website")]
                if IOS and DEV in ("iphone", "ipad", "macipad"):
                    check(f"{tag}: ios link set -> store card with APP STORE only", await store.count() == 1 and await here.count() == 0 and ios == 1 and gp == 0 and btn == 0, f"ios={ios} gp={gp}")
                elif IOS and DEV == "android":
                    check(f"{tag}: ios link set -> Android still Google Play only", await store.count() == 1 and gp == 1 and ios == 0, f"ios={ios} gp={gp}")
                elif DEV == "android":
                    title = (await page.locator(tid("arena-get-app-title")).inner_text()).strip() if await store.count() else ""
                    check(f"{tag}: Android old card (PLAY IN THE APP + Google Play), no play-here", await store.count() == 1 and await here.count() == 0 and gp == 1 and title == "PLAY IN THE APP" and btn == 0, f"title={title!r} gp={gp}")
                else:
                    lines = [(await page.locator(tid(f"arena-play-here-line-{i}")).inner_text()).strip() for i in (0, 1)] if await here.count() else []
                    title = (await page.locator(tid("arena-play-here-title")).inner_text()).strip() if await here.count() else ""
                    check(f"{tag}: KEEP PLAYING HERE + website lines, no store card/buttons", await here.count() == 1 and await store.count() == 0 and lines == LINES and title == "KEEP PLAYING HERE" and gp == 0 and ios == 0, f"{title!r} {lines}")
                    low = txt.lower()
                    check(f"{tag}: no 'download'/'google play'/'app store' words", not any(w in low for w in ("download", "google play", "app store")), txt)
                    want = DEV in ("desktop", "macdesk")
                    check(f"{tag}: end Back button {'shown' if want else 'absent'}", btn == (1 if want else 0), btn)
                    if btn:
                        lab = (await page.locator(tid("arena-back-website")).inner_text()).replace("\n", " ")
                        bb = await page.locator(tid("arena-back-website")).bounding_box()
                        check(f"{tag}: end Back label", "BACK TO JEELIVE.AI" in lab and bb["height"] >= 44, f"{lab!r} h={bb['height']}")
                        await page.click(tid("arena-back-website"))
                        try: await page.wait_for_url("https://jeelive.ai/**", timeout=15000)
                        except Exception: pass
                        check(f"{tag}: end Back -> https://jeelive.ai/", page.url == "https://jeelive.ai/", page.url)
        await done(b, errs, loops)

async def done(b, errs, loops):
    check("no page errors", not errs, errs[:3])
    check("no 'Maximum update depth'", not loops, loops[:2])
    check("no website writes (blocked non-GET /api/jl)", not blocked, blocked)
    check("no production host calls", not prod, prod[:3])
    print("  jeelive.ai stub hits:", site[:3])
    for c in b.contexts:
        await website_leave(c)  # the TEST student's website sign-in (arena flows) ends here
    await b.close()
    print(f"\nRESULT {DEV} {FLOW}: {len(OK)} passed, {len(BAD)} failed: {BAD}")

asyncio.run(main())
