# Website silent login (website contract v2, backend/rf_website.py): browser Rapid Fire follows the jeelive.ai sign-in.
# The REAL website, TEST accounts only (TEST A 9000004281 and the QA learner of shine_helpers); the website's answer is
# turned to this preview by tests/web_signin_kit.py (the live app is never reached). Every non-GET under /api/jl outside
# /auth is stopped (418) and listed. Nothing personal is printed.
# Usage: python3 tests/rf_website_check.py [width]   (iPhone UA below 1000 px, desktop at 1000 and over)
# Checks: (1) a website student opens /api/arena and is themselves after one bounce, nothing in the address bar;
# (2) a reload and a typed arena path do not bounce again; (3) a match link takes the student to the match page, not a
# sign-in page; (4) signing out on jeelive.ai turns the open tab into this browser's guest within 30 s, no name left;
# (5) opened again: one bounce, the same guest, no loop; (6) the guest's Sign in reaches jeelive.ai's own sign-in page;
# (7) another student signing in on the website in the same browser replaces the first completely; (8) a visitor with
# no website sign-in plays as Guest N after one bounce and the tab never asks about a link it does not have.
import asyncio, re, sys, time
from playwright.async_api import async_playwright
from shine_helpers import PHONE as QA_PHONE, PIN as QA_PIN
from web_signin_kit import SITE, allow_bounce, website_leave, website_sign_in, website_sign_out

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
A_PHONE, A_PIN = "9000004281", "4281"
ROOM = "/api/arena/rapid/room/00000000-0000-4000-8000-000000000000"
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD = [], []

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info != "" else ""), flush=True)

async def visible(page, t):
    loc = page.locator(tid(t))
    return await loc.count() > 0 and await loc.first.is_visible()

async def lobby(page, timeout=90000):
    await page.wait_for_selector(tid("rapid-fire-home"), timeout=timeout); await asyncio.sleep(2.5)
    if await visible(page, "rf-daily-popup-exit"):
        await page.click(tid("rf-daily-popup-exit")); await asyncio.sleep(1.2)
    return (await page.locator(tid("arena-top-name")).first.text_content() or "").strip()

async def turns_guest(page, limit=40):
    """Seconds until the open tab's top strip shows Guest N (None when it did not within `limit`)."""
    t0 = time.time()
    while time.time() - t0 < limit:
        loc = page.locator(tid("arena-top-name"))
        if await loc.count() and re.fullmatch(r"Guest [\d,]+", (await loc.first.text_content() or "").strip()):
            return round(time.time() - t0, 1)
        await asyncio.sleep(1)
    return None

async def new_ctx(b, blocked, errs):
    ctx = await b.new_context(viewport={"width": W, "height": 768 if DESK else 844}, user_agent=UA, has_touch=not DESK, is_mobile=not DESK)
    async def jl(route):
        r = route.request
        if r.method != "GET" and "/api/jl/auth" not in r.url:
            blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
        else:
            await route.continue_()
    await ctx.route("**/api/jl/**", jl)
    page = await ctx.new_page()
    page.on("pageerror", lambda e: errs.append(str(e)[:200]))
    return ctx, page

async def main():
    blocked, errs = [], []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx, page = await new_ctx(b, blocked, errs)
        hops, watch = [], []
        page.on("request", lambda r: watch.append(time.time()) if "/api/rf/web/status" in r.url else None)
        try:
            # (1) TEST A is signed in on jeelive.ai; opening the arena brings them in as themselves.
            await website_sign_in(ctx, A_PHONE, A_PIN)
            await allow_bounce(ctx, BASE, hops)
            t0 = time.time()
            await page.goto(BASE + "/api/arena")
            a_name = await lobby(page)
            check("(1) website student: the arena opens as themselves", a_name and not a_name.startswith("Guest"), f"{len(a_name)} chars, {round(time.time() - t0, 1)} s")
            check("(1) one bounce, and a code came back", hops == ["bounce", "code"], hops)
            check("(1) the address bar holds no code, state or link", not re.search(r"code=|state=|link=|guest=", page.url) and "/api/arena" in page.url, page.url.replace(BASE, ""))
            check("(1) the student's friends strip (a student, not a guest)", await page.locator(tid("rf-open-gang-tab")).count() == 1)
            # (2) a reload and a typed arena path: the browser's own session, no second bounce
            await page.reload()
            check("(2) reload: the same student, no bounce", await lobby(page) == a_name and hops == ["bounce", "code"], hops)
            await page.goto(BASE + "/api/arena/rapid")
            check("(2) typed arena path: the same student, no bounce", await lobby(page) == a_name and hops == ["bounce", "code"], hops)
            # (3) a match link: the student goes to the match page, never a sign-in page
            await page.goto(BASE + ROOM); await asyncio.sleep(6)
            check("(3) match link: no sign-in page for the website student", "/entry" not in page.url and not await page.locator(tid("entry-website-signin")).count(), page.url.replace(BASE, ""))
            await page.goto(BASE + "/api/arena")
            check("(3) and back to the lobby as the student", await lobby(page) == a_name)
            # (4) sign out on jeelive.ai: the open tab plays as this browser's guest within 30 s
            n_watch = len(watch)
            await website_sign_out(ctx)
            took = await turns_guest(page)
            guest = (await page.locator(tid("arena-top-name")).first.text_content() or "").strip()
            check("(4) signed out on jeelive.ai: the open tab is a guest within 30 s", took is not None and took <= 30, f"{took} s")
            check("(4) the tab kept an eye on the link (at least every 25 s)", len(watch) > n_watch, len(watch) - n_watch)
            check("(4) still the arena, no sign-in page", "/api/arena" in page.url and "/entry" not in page.url, page.url.replace(BASE, ""))
            check("(4) the student's name is gone from the screen", await page.get_by_text(a_name, exact=True).count() == 0)
            # (5) opened again: one bounce, the website says nobody, the same guest; no loop
            await page.reload()
            again = await lobby(page)
            await asyncio.sleep(4)
            check("(5) opened again: one bounce, the website answers guest", hops[2:] == ["bounce", "guest"], hops)
            check("(5) the same guest as before", again == guest, (guest, again))
            # (6) the guest's Sign in: jeelive.ai's own sign-in page
            await page.click(tid("arena-tab-gang")); await asyncio.sleep(2)
            await page.click(tid("rf-gang-guest-signin"))
            await page.wait_for_url(SITE + "/**", timeout=30000); await asyncio.sleep(1)
            check("(6) the guest's Sign in: jeelive.ai's own sign-in page", page.url.startswith(SITE + "/") and hops[-1] == "other", f"{page.url.split('?')[0]} {hops[-1:]}")
            # (7) TEST A again, then the QA learner signs in on the website in this same browser: A is replaced completely
            await website_sign_in(ctx, A_PHONE, A_PIN)
            await page.goto(BASE + "/api/arena")
            check("(7) TEST A again: the arena as TEST A", await lobby(page) == a_name)
            await website_sign_in(ctx, QA_PHONE, QA_PIN)
            took = await turns_guest(page)
            check("(7) another student signed in on the website: TEST A's tab is a guest within 30 s", took is not None and took <= 30, f"{took} s")
            await page.reload()
            qa_name = await lobby(page)
            check("(7) opened again: the new student, nothing of TEST A", qa_name and not qa_name.startswith("Guest") and qa_name != a_name
                  and await page.get_by_text(a_name, exact=True).count() == 0, f"{len(qa_name)} chars")
            await website_sign_out(ctx)
        except Exception as e:
            check("the flow ran to its end", False, str(e)[:240]); await page.screenshot(path=f"/tmp/rf_website_{W}.jpeg", quality=40)
        finally:
            await website_leave(ctx)
        check("no page errors", not errs, errs[:3])
        check("the live app was never reached", "LIVE-BLOCKED" not in hops, hops)

        # (8) a visitor with no website sign-in: one bounce, Guest N, and the tab never asks about a link it does not have
        ctx2, page2 = await new_ctx(b, blocked, errs)
        hops2, watch2 = [], []
        page2.on("request", lambda r: watch2.append(r.url) if "/api/rf/web/status" in r.url else None)
        await allow_bounce(ctx2, BASE, hops2)
        await page2.goto(BASE + "/api/arena")
        v = await lobby(page2)
        check("(8) a visitor: Guest N after one bounce", re.fullmatch(r"Guest [\d,]+", v) is not None and hops2 == ["bounce", "guest"], (v, hops2))
        await asyncio.sleep(30)
        check("(8) no loop, and no link checks for a guest without a link", hops2 == ["bounce", "guest"] and not watch2, (hops2, len(watch2)))
        check("nothing written to the website", not blocked, blocked[:5])
        await b.close()
    print(f"\n{len(OK)}/{len(OK) + len(BAD)} passed at {W}px", flush=True)
    sys.exit(1 if BAD else 0)

asyncio.run(main())
