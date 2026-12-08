# RF1 (plan/plan_rapid_web.md): Rapid Fire in the browser (/api/arena) without any match link: a student opens it,
# signs in with mobile + PIN and plays straight away, to the end of the game. TEST A (9000004281) only. Writes go to our
# own server's Rapid Fire records for that test account; any non-GET to the website (/api/jl, outside /auth) is stopped
# (418) and listed. Usage: python3 tests/arena_direct_play_check.py <desktop|iphone|android> <solo|ai>
#   solo = Solo Sprint (30 cards) to its summary; ai = Practice Rival duel (PHY CHEM MATHS) to its result.
# Not a real iPhone: Chromium with an iPhone's screen, touch and user agent (no Safari engine on this machine).
import asyncio, os, sys, time
from playwright.async_api import async_playwright
from web_signin_kit import allow_bounce, website_leave, website_sign_in, website_sign_out

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
DEVICE = sys.argv[1] if len(sys.argv) > 1 else "desktop"
MODE = sys.argv[2] if len(sys.argv) > 2 else "solo"
UA = {
    "iphone": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1",
    "android": "Mozilla/5.0 (Linux; Android 15; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36",
}
VIEW = {"desktop": (1366, 768), "iphone": (390, 844), "android": (412, 915)}[DEVICE]
OUT = "/tmp/arena_rf1"
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked = [], [], []

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        opts = {"viewport": {"width": VIEW[0], "height": VIEW[1]}}
        if DEVICE in UA:
            opts.update(user_agent=UA[DEVICE], is_mobile=True, has_touch=True, device_scale_factor=2)
        ctx = await b.new_context(**opts)
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))

        # 1. Straight to /api/arena, no match link: Rapid Fire at once as "Guest N" (7 Dec 2026), no sign-in page.
        t0 = time.time()
        await page.goto(BASE + "/api/arena")
        await page.wait_for_selector(tid("rapid-fire-home"), timeout=90000)
        await asyncio.sleep(1.5)
        guest = (await page.locator(tid("arena-top-name")).first.text_content() or "").strip()
        check("no link: /api/arena plays at once as a guest", "/api/arena" in page.url and guest.startswith("Guest ") and await page.locator(tid("entry-phone-input")).count() == 0, f"{guest!r} {page.url}")
        # The arena's sign-in page (website contract v2): no number or PIN here; "Sign in on JEELIVE.AI" and Quiz.
        await page.goto(BASE + "/api/arena/entry")
        await page.wait_for_selector(tid("entry-website-signin"), timeout=90000)
        check("the arena's sign-in page asks for no number or PIN", await page.locator(tid("entry-phone-input")).count() == 0)
        # RF3: "Back to jeelive.ai" on the sign-in page, desktop/laptop only.
        await asyncio.sleep(1)
        back = await page.locator(tid("entry-back-website")).count()
        if DEVICE == "desktop":
            label = (await page.locator(tid("entry-back-website-label")).inner_text()).strip() if back else ""
            check("desktop: sign-in page has 'Back to jeelive.ai'", back == 1 and label == "Back to jeelive.ai", label)
        else:
            check(f"{DEVICE}: no 'Back to jeelive.ai' on the sign-in page", back == 0, back)
        await page.screenshot(path=f"{OUT}/{DEVICE}_entry.jpeg", quality=40)
        # TEST A signs in on jeelive.ai itself; "Sign in on JEELIVE.AI" brings them back as themselves (one bounce).
        await website_sign_in(ctx, "9000004281", "4281")
        await allow_bounce(ctx, BASE)
        await page.click(tid("entry-website-signin"))
        await page.wait_for_selector(tid("rapid-fire-home"), timeout=90000)
        await asyncio.sleep(2)
        me = (await page.locator(tid("arena-top-name")).first.text_content() or "").strip()
        check("signed in: the Rapid Fire lobby as the student", me and not me.startswith("Guest"), f"{me!r} {round(time.time() - t0, 1)} s from opening")
        if await page.locator(tid("rf-daily-popup")).count():
            await page.click(tid("rf-daily-popup-exit"))
            await page.wait_for_selector(tid("rf-daily-popup"), state="detached", timeout=15000)
        await page.screenshot(path=f"{OUT}/{DEVICE}_lobby.jpeg", quality=40)

        # 2. A game, chosen like a student would: the tile, then a subject in the picker.
        tile = "rf-start-button" if MODE == "solo" else "rf-duel-ai"
        await page.locator(tid(tile)).scroll_into_view_if_needed()
        await page.click(tid(tile))
        await page.wait_for_selector(tid("rf-scope-sheet"), timeout=15000)
        await page.wait_for_selector('[data-testid^="rf-scope-chapter-"]', timeout=30000)
        await page.click(tid("rf-scope-tab-physics"))
        await page.click(tid("rf-scope-select-all"))
        await page.click(tid("rf-scope-done"))

        cards = 0
        if MODE == "solo":
            await page.wait_for_selector(tid("rf-card"), timeout=60000)
            check("Solo Sprint starts", True)
            for _ in range(60):
                if await page.locator(tid("rf-summary")).count():
                    break
                opt = page.locator(tid("rf-option-0"))
                if await opt.count() and await opt.is_enabled():
                    await opt.click(); cards += 1
                nxt = page.locator(tid("rf-next-button"))
                try:
                    await nxt.wait_for(timeout=3000)
                    if await nxt.is_enabled():
                        await nxt.click()
                except Exception:
                    pass
                await asyncio.sleep(0.35)
            await page.wait_for_selector(tid("rf-summary"), timeout=60000)
            score = (await page.locator(tid("rf-summary-score")).inner_text()).strip()
            check("played to the end: the summary", True, f"{cards} cards answered, score {score!r}")
            await page.screenshot(path=f"{OUT}/{DEVICE}_solo_end.jpeg", quality=40)
        else:
            await page.wait_for_selector(tid("duel-play") + "," + tid("duel-countdown") + "," + tid("duel-waiting"), timeout=60000)
            if await page.locator(tid("duel-seat-rival")).count():
                await page.click(tid("duel-seat-rival"))
            await page.wait_for_selector(tid("duel-play"), timeout=60000)
            check("Practice Rival duel starts", True)
            deadline = time.time() + 240
            while time.time() < deadline and not await page.locator(tid("duel-result")).count():
                opt = page.locator(tid("duel-option-0"))
                if await opt.count():
                    try:
                        if await opt.is_enabled():
                            await opt.click(); cards += 1
                    except Exception:
                        pass
                await asyncio.sleep(0.6)
            got = await page.locator(tid("duel-result")).count()
            check("played to the end: the match result", got == 1, f"{cards} taps")
            if got:
                # RF2: the end card per device (no App Store link is set today).
                await asyncio.sleep(1.5)
                here, store = page.locator(tid("arena-play-here")), page.locator(tid("arena-get-app"))
                if DEVICE == "android":
                    ok = await store.count() == 1 and await here.count() == 0 and await page.locator(tid("arena-get-app-android")).count() == 1
                    check("android: the end card is as before (PLAY IN THE APP + Google Play)", ok)
                    await store.scroll_into_view_if_needed()
                else:
                    lines = [(await page.locator(tid(f"arena-play-here-line-{i}")).inner_text()).strip() for i in (0, 1)] if await here.count() else []
                    want = ["JEELIVE.AI app abhi sirf Android par hai.", "Rapid Fire aur baaki sab yahin website par chalta hai."]
                    check(f"{DEVICE}: the end card has the website's words, no download button",
                          await here.count() == 1 and await store.count() == 0 and lines == want and await page.locator(tid("arena-get-app-android")).count() == 0, lines)
                    await here.scroll_into_view_if_needed()
                    btn = await page.locator(tid("arena-back-website")).count()
                    check(f"{DEVICE}: 'Back to jeelive.ai' at the end {'shown' if DEVICE == 'desktop' else 'not shown'}", btn == (1 if DEVICE == "desktop" else 0), btn)
                await page.screenshot(path=f"{OUT}/{DEVICE}_duel_end.jpeg", quality=40)
                card = here if await here.count() else store
                print("  end card:", (await card.inner_text()).replace("\n", " | ")[:400], flush=True)
                if DEVICE == "desktop" and await page.locator(tid("arena-back-website")).count():
                    went = []
                    async def site(route):
                        went.append(route.request.url); await route.fulfill(status=200, body="jeelive.ai (stand-in)", content_type="text/html")
                    await ctx.route("https://jeelive.ai/**", site)
                    await page.click(tid("arena-back-website"))
                    await asyncio.sleep(2)
                    check("desktop: 'Back to jeelive.ai' goes to https://jeelive.ai/", went[:1] == ["https://jeelive.ai/"], went)

        check("no page errors", not errs, errs[:3])
        check("no website writes", not blocked, blocked)
        await website_leave(ctx)  # the TEST student's website sign-in made above ends here
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed: {BAD}")

asyncio.run(main())
