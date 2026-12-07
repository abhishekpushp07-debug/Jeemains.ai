# Rapid Fire guests (the owner, 7 Dec 2026: "Friends aur gangs ke alawa sab", "Guest N", a fresh start on signing in).
# App (not the browser arena). TEST A (9000004281) only; every non-GET under /api/jl outside /auth is stopped (418).
# Usage: python3 tests/rf_guest_check.py [width]
# Checks: the sign-in screen's Quiz key (the tab bar's turning diamond on its dock, the Quiz name, the teal line) fits
# the screen above the untouched sign-in form; one tap plays Rapid Fire as "Guest N" with a Sign in key; Play Friends,
# the lobby's friends strip, the Gang tab and the Trophy friends/gang war boards are a student's; Home leads to the
# sign-in screen; a reload (the app opened again) keeps the same Guest number; a guest never asks the website anything
# and never meets a students-only 403; signing in from a guest gives the student's own Rapid Fire; signing out and
# tapping Quiz again brings back the same guest.
import asyncio, re, sys
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, errs, jl_calls, rf403 = [], [], [], [], [], []
phase = {"guest": False}

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def visible(page, t):
    loc = page.locator(tid(t))
    return await loc.count() > 0 and await loc.first.is_visible()

async def quiz(page):
    """Tap Quiz on the sign-in screen; the guest's name in the arena's top strip."""
    phase["guest"] = True
    await page.click(tid("entry-quiz"))
    await page.wait_for_selector(tid("arena-tab-home"), timeout=60000)
    await asyncio.sleep(2.5)
    if await visible(page, "rf-daily-popup-exit"):
        await page.click(tid("rf-daily-popup-exit")); await asyncio.sleep(1.2)
    return (await page.locator(tid("arena-top-name")).first.text_content()).strip()

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": 844})
        async def jl(route):
            r = route.request
            if phase["guest"]:
                jl_calls.append(f"{r.method} {r.url.split('/api/')[1][:80]}")
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page(); page.on("pageerror", lambda e: errs.append(str(e)))
        page.on("response", lambda r: rf403.append(r.url.split("/api/")[1][:80]) if "/api/rf/" in r.url and r.status == 403 else None)
        await page.goto(BASE + "/entry")
        await page.wait_for_selector(tid("entry-quiz"), timeout=90000); await asyncio.sleep(3)

        # The Quiz key above the sign-in form, all inside the screen.
        boxes = {t: await page.locator(tid(t)).first.bounding_box() for t in ("entry-quiz-dock", "entry-quiz-tab", "entry-quiz-gem", "entry-phone-input")}
        check("Quiz dock, teal tab and diamond are shown", all(boxes[t] for t in ("entry-quiz-dock", "entry-quiz-tab", "entry-quiz-gem")), boxes)
        check("everything fits the screen's width", all(bx and bx["x"] >= 0 and bx["x"] + bx["width"] <= W + 0.5 for bx in boxes.values()), boxes)
        check("no sideways scrolling", await page.evaluate("document.documentElement.scrollWidth") <= W)
        check("the Quiz key stands above the sign-in form", boxes["entry-quiz-tab"]["y"] + boxes["entry-quiz-tab"]["height"] <= boxes["entry-phone-input"]["y"], boxes)
        check("the diamond turns (the tab bar's own gem)", await page.locator(tid("entry-quiz-gem-spin")).count() == 1)
        check("named QUIZ", (await page.inner_text(tid("entry-quiz-label"))).strip() == "QUIZ")
        line = await page.inner_text(tid("entry-quiz-tab"))
        check("the teal line in full", "Challenge yourself in a pen-down fight of Physics, Chemistry and Mathematics concepts." in line and "NO PEN, ONLY BRAIN." in line, line)

        name1 = await quiz(page)
        check("one tap plays as Guest N", re.fullmatch(r"Guest [\d,]+", name1) is not None, name1)
        check("lands in the Rapid Fire lobby", page.url.rstrip("/").endswith("/rapid"), page.url)
        check("the bar's Home key says Sign in", (await page.inner_text(tid("arena-tab-home"))).strip().upper() == "SIGN IN")
        nb = await page.locator(tid("arena-top-name")).first.bounding_box()
        check("the guest's name is shown in the top strip (as a student's)", await visible(page, "arena-top-name") and nb and nb["width"] >= 40, nb)
        check("no friends strip in the lobby", await page.locator(tid("rf-open-gang-tab")).count() == 0)
        await page.click(tid("rf-play-friends")); await asyncio.sleep(1.5)
        check("Play Friends asks to sign in", await visible(page, "rf-guest-friends") and await visible(page, "rf-guest-friends-signin"))
        await page.click(tid("rf-guest-friends-sheet-backdrop"), position={"x": 20, "y": 20}); await asyncio.sleep(1.2)
        await page.click(tid("arena-tab-gang")); await asyncio.sleep(2)
        check("Gang tab: friends and gangs come with signing in", await visible(page, "rf-gang-guest"))
        await page.click(tid("rf-gang-guest-signin"))
        await page.wait_for_selector(tid("entry-quiz"), timeout=30000); await asyncio.sleep(1.5)
        check("Gang's Sign in opens the sign-in screen", await visible(page, "entry-phone-input"))
        n_gang = await quiz(page)
        check("then Quiz: back to the same guest", n_gang == name1, (name1, n_gang))
        check("one Rapid Fire only (none left behind it)", await page.locator(tid("arena-bar")).count() == 1, await page.locator(tid("arena-bar")).count())
        await page.click(tid("arena-tab-trophy")); await asyncio.sleep(2.5)
        check("Trophy: only the All India board (no Friends / Gang War)", await page.locator('[data-testid^="rf-board-kind"]').count() == 0)
        await page.click(tid("arena-tab-home"))
        await page.wait_for_selector(tid("entry-quiz"), timeout=30000); await asyncio.sleep(1.5)
        check("Home leads a guest to the sign-in screen", "/entry" in page.url and await page.locator(tid("home-stories")).count() == 0, page.url)
        name2 = await quiz(page)
        check("Quiz again: the same guest", name2 == name1, (name1, name2))
        check("still one Rapid Fire only", await page.locator(tid("arena-bar")).count() == 1, await page.locator(tid("arena-bar")).count())

        phase["guest"] = False
        await page.reload()
        await page.wait_for_selector(tid("entry-quiz"), timeout=90000); await asyncio.sleep(2.5)
        check("opened again: the sign-in screen, not Home", await page.locator(tid("home-stories")).count() == 0)
        name3 = await quiz(page)
        check("opened again: the same Guest number", name3 == name1, (name1, name3))
        check("a guest never asks the website anything", not jl_calls, jl_calls)
        check("a guest never meets a students-only door", not rf403, rf403)

        # Signing in from a guest: the student's own Rapid Fire.
        phase["guest"] = False
        await page.click(tid("arena-tab-home"))
        await page.wait_for_selector(tid("entry-phone-input"), timeout=30000)
        await page.fill(tid("entry-phone-input"), "9000004281"); await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-stories"), timeout=90000); await asyncio.sleep(3)
        check("signed in: the student's Home", True)
        await page.click(tid("tab-rapid"))
        await page.wait_for_selector(tid("arena-top-name"), timeout=60000); await asyncio.sleep(2.5)
        if await visible(page, "rf-daily-popup-exit"):
            await page.click(tid("rf-daily-popup-exit")); await asyncio.sleep(1)
        student = (await page.inner_text(tid("arena-top-name"))).strip()
        check("Rapid Fire as the student, not the guest", not student.startswith("Guest"), student)
        check("a student's bar says Home again", (await page.inner_text(tid("arena-tab-home"))).strip().upper() == "HOME")
        check("the student's friends strip is back", await page.locator(tid("rf-open-gang-tab")).count() == 1)

        # Signing out, then Quiz: the same guest as before.
        await page.click(tid("arena-tab-home"))
        await page.wait_for_selector(tid("home-account-button"), timeout=30000); await asyncio.sleep(1.5)
        await page.click(tid("home-account-button"))
        await page.wait_for_selector(tid("account-signout-button"), timeout=30000); await asyncio.sleep(1)
        await page.click(tid("account-signout-button")); await asyncio.sleep(2)
        if await visible(page, "signout-keep-drafts"):
            await page.click(tid("signout-keep-drafts"))
        await page.wait_for_selector(tid("entry-quiz"), timeout=45000); await asyncio.sleep(2)
        name4 = await quiz(page)
        check("after signing out, Quiz brings back the same guest", name4 == name1, (name1, name4))
        check("no page errors", not errs, errs)
        check("nothing written to the website", not blocked, blocked)
        await b.close()
    print(f"\n{len(OK)}/{len(OK) + len(BAD)} passed at {W}px", flush=True)
    sys.exit(1 if BAD else 0)

asyncio.run(main())
