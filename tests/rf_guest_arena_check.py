# Rapid Fire guests in the browser arena (/api/arena; the owner, 7 Dec 2026: Rapid Fire never asks anyone to sign in).
# TEST A (9000004281) only; every non-GET under /api/jl outside /auth is stopped (418); jeelive.ai is a stand-in page.
# Usage: python3 tests/rf_guest_arena_check.py [width]   (iPhone UA below 1000 px, desktop at 1000 and over)
# Checks: /api/arena opens the lobby at once as "Guest N" (no sign-in page); a reload keeps the Guest number; typed
# friends/gang paths lead to the lobby and a match link to the sign-in page; Quiz there and the Gang tab's Sign in come
# back to the same guest; a guest reads nothing from the website; Home still leads to jeelive.ai; TEST A signs in on the
# arena's sign-in page and plays as themselves; signing out goes on as the same guest.
import asyncio, re, sys, time
from playwright.async_api import async_playwright
from web_signin_kit import allow_bounce, website_sign_in, website_sign_out

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
assert "emergent.host" not in BASE
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
DESK = W >= 1000
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36" if DESK else
      "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1")
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, errs, jl_reads, rf403 = [], [], [], [], [], []
phase = {"guest": False}

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def visible(page, t):
    loc = page.locator(tid(t))
    return await loc.count() > 0 and await loc.first.is_visible()

async def lobby(page, timeout=90000):
    await page.wait_for_selector(tid("rapid-fire-home"), timeout=timeout); await asyncio.sleep(2.5)
    if await visible(page, "rf-daily-popup-exit"):
        await page.click(tid("rf-daily-popup-exit")); await asyncio.sleep(1.2)
    return (await page.locator(tid("arena-top-name")).first.text_content() or "").strip()

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": 768 if DESK else 844}, user_agent=UA, has_touch=not DESK, is_mobile=not DESK)
        async def jl(route):
            r = route.request
            if phase["guest"] and "/api/jl/auth" not in r.url:
                jl_reads.append(f"{r.method} {r.url.split('/api/')[1][:80]}")
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        await ctx.route("https://jeelive.ai/**", lambda r: r.fulfill(status=200, body="stand-in", content_type="text/html"))
        await ctx.route("https://jeelive-mobile.emergent.host/**", lambda r: r.abort())
        page = await ctx.new_page(); page.on("pageerror", lambda e: errs.append(str(e)[:200]))
        page.on("response", lambda r: rf403.append(r.url.split("/api/")[1][:80]) if "/api/rf/" in r.url and r.status == 403 else None)
        asked = []  # the arena asking the website about a sign-in (backend/rf_website.py)
        page.on("request", lambda r: asked.append(r.url) if "/api/arena/website-connect" in r.url else None)

        phase["guest"] = True
        t0 = time.time()
        await page.goto(BASE + "/api/arena")
        name1 = await lobby(page)
        check("/api/arena: the lobby at once as Guest N", re.fullmatch(r"Guest [\d,]+", name1) is not None and "/api/arena" in page.url, f"{name1!r} {round(time.time() - t0, 1)} s")
        check("no sign-in page on the way", await page.locator(tid("entry-phone-input")).count() == 0)
        check("the bar's Home key still says Home (the website)", (await page.inner_text(tid("arena-tab-home"))).strip().upper() == "HOME")
        await page.reload()
        check("reload: the same Guest number", await lobby(page) == name1)
        await page.goto(BASE + "/api/arena/rapid/gang/new")
        n = await lobby(page, 60000)
        check("typed gang path: the guest's lobby", "/gang/new" not in page.url and n == name1, page.url)
        await page.goto(BASE + "/api/arena/rapid/room/00000000-0000-4000-8000-000000000000")
        await page.wait_for_selector(tid("entry-website-signin"), timeout=60000); await asyncio.sleep(1.5)
        check("a match link asks a guest to sign in (on jeelive.ai, no number or PIN here)", "/entry" in page.url and await page.locator(tid("entry-phone-input")).count() == 0, page.url)
        check("and Quiz is there too (no dead end for a guest)", await visible(page, "entry-quiz"))
        await page.click(tid("entry-quiz"))
        check("Quiz there: back to the same guest", await lobby(page, 60000) == name1)
        await page.click(tid("arena-tab-gang")); await asyncio.sleep(2)
        check("Gang tab: friends and gangs come with signing in", await visible(page, "rf-gang-guest"))
        n_asked = len(asked)
        await page.click(tid("rf-gang-guest-signin"))
        # Sign in is jeelive.ai's own (website contract v2); this preview browser has no pass to ask the website, so
        # the arena comes straight back, as the same guest (tests/rf_website_check.py follows it to the website).
        back = await lobby(page, 60000)
        check("Gang's Sign in: asks jeelive.ai's sign-in (prompt=login)", any("prompt=login" in u for u in asked[n_asked:]), asked[n_asked:][:2])
        check("and comes back as the same guest", back == name1, (name1, back))
        check("one Rapid Fire only", await page.locator(tid("arena-bar")).count() == 1, await page.locator(tid("arena-bar")).count())
        check("a guest reads nothing from the website", not jl_reads, jl_reads[:6])
        check("a guest never meets a students-only door", not rf403, rf403[:4])

        # TEST A signs in on jeelive.ai itself (website contract v2): the arena's one bounce brings them in as themselves.
        phase["guest"] = False
        await website_sign_in(ctx, "9000004281", "4281")
        await allow_bounce(ctx, BASE)
        await page.goto(BASE + "/api/arena")
        student = await lobby(page)
        check("signed in: Rapid Fire as the student", student and not student.startswith("Guest"), student)
        check("the student's friends strip", await page.locator(tid("rf-open-gang-tab")).count() == 1)
        # Signing out: the same guest goes on.
        await page.click(tid("arena-top-profile"))
        await page.wait_for_selector(tid("player-account"), timeout=45000); await asyncio.sleep(1)
        await page.click(tid("player-account"))
        await page.wait_for_selector(tid("account-signout-button"), timeout=30000); await asyncio.sleep(1)
        await page.click(tid("account-signout-button")); await asyncio.sleep(2)
        if await visible(page, "signout-keep-drafts"):
            await page.click(tid("signout-keep-drafts"))
        phase["guest"] = True
        after = await lobby(page, 60000)
        check("signed out: Rapid Fire goes on as the same guest", after == name1, (name1, after))
        await page.click(tid("arena-tab-home"))
        await page.wait_for_url("https://jeelive.ai/**", timeout=20000)
        check("Home leads to jeelive.ai", page.url.startswith("https://jeelive.ai/"), page.url)
        check("no page errors", not errs, errs[:3])
        check("nothing written to the website", not blocked, blocked[:5])
        await website_sign_out(ctx)  # the TEST student's website sign-in made above ends here
        await b.close()
    print(f"\n{len(OK)}/{len(OK) + len(BAD)} passed at {W}px", flush=True)
    sys.exit(1 if BAD else 0)

asyncio.run(main())
