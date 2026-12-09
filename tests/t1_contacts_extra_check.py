# T1 iteration 197: extra "Dost dhundo" checks (TEST A, read-only: every /api/rf/contacts answer is made in the browser).
# C: 340x720 sheet fits / scrolls, no overflow.  D: consent standing + blocked permission -> card "Settings kholo",
# 7 friends -> "Sab 7 dikhao", stop sheet "Rehne do" sends nothing.  E: batch 500 -> error note.
# F: web without the harness -> no card, no contacts call.  G: guest -> no card / no call.
import asyncio, json, sys, time
from playwright.async_api import async_playwright
sys.argv = [sys.argv[0], "340"]
import importlib.util
spec = importlib.util.spec_from_file_location("cc", "/app/tests/contacts_card_check.py")
src = open("/app/tests/contacts_card_check.py").read().split("async def main")[0]
g = {}
exec(compile(src, "cc", "exec"), g)
BASE, tid, Server, CONTACTS, FRIENDS = g["BASE"], g["tid"], g["Server"], g["CONTACTS"], g["FRIENDS"]
OK, BAD, errs = [], [], []

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def login(b, fake, srv, w=340, h=720, guest=False):
    ctx = await b.new_context(viewport={"width": w, "height": h})
    if fake is not None:
        await ctx.add_init_script("window.__JL_FAKE_CONTACTS__ = " + json.dumps(fake))
    async def jl(route):
        r = route.request
        if r.method != "GET" and "/api/jl/auth" not in r.url:
            await route.fulfill(status=418, body="{}")
        else:
            await route.continue_()
    await ctx.route("**/api/jl/**", jl)
    await ctx.route("**/api/rf/contacts**", srv.handle)
    page = await ctx.new_page()
    page.on("pageerror", lambda x: errs.append(str(x)))
    await page.goto(BASE)
    if guest:
        await page.wait_for_selector(tid("entry-quiz"), timeout=90000)
        return ctx, page
    await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
    await page.fill(tid("entry-phone-input"), "9000004281")
    await page.fill(tid("entry-pin-input"), "4281")
    await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
    await page.click(tid("entry-continue-button"))
    await page.wait_for_selector(tid("home-screen"), timeout=90000)
    return ctx, page

async def overflow(page):
    return await page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]")

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        undet = {"granted": False, "status": "undetermined", "canAskAgain": True}
        # ---- C: 340x720 first card + sheet
        try:
            srv = Server()
            ctx, page = await login(b, {"access": undet, "afterAsk": undet, "contacts": CONTACTS}, srv)
            await page.click(tid("tab-mission")); await page.wait_for_selector(tid("contacts-card"), timeout=30000)
            await page.locator(tid("contacts-card")).scroll_into_view_if_needed()
            await page.screenshot(path="/tmp/t1_c_card_340.jpeg", quality=40, type="jpeg")
            await page.click(tid("contacts-start")); await page.wait_for_selector(tid("contacts-sheet")); await asyncio.sleep(0.8)
            await page.screenshot(path="/tmp/t1_c_sheet_340.jpeg", quality=40, type="jpeg")
            for t in ("contacts-yes", "contacts-not-now"):
                await page.locator(tid(t)).scroll_into_view_if_needed()
                bb = await page.locator(tid(t)).bounding_box()
                check(f"C {t} reachable inside 340x720 and >=44 tall", bb and bb["y"] >= 0 and bb["y"] + bb["height"] <= 720 and bb["height"] >= 44 and bb["x"] >= 0 and bb["x"] + bb["width"] <= 340, bb)
            check("C no sideways overflow with sheet open", (await overflow(page))[0] <= 340, await overflow(page))
            await page.screenshot(path="/tmp/t1_c_sheet_bottom_340.jpeg", quality=40, type="jpeg")
            await ctx.close()
        except Exception as e:
            check("C ran", False, e)

        # ---- D: consent standing, blocked, 7 friends
        try:
            srv = Server()
            many = [dict(FRIENDS[0], pid=f"P000000{i:02X}", saved_as=f"Dost number {i} with a really long saved contact name", friend=i % 2 == 0) for i in range(7)]
            srv.state.update(consent={"version": "c1", "ts": time.time()}, kept=1234, friends=many)
            ctx, page = await login(b, {"access": {"granted": False, "status": "denied", "canAskAgain": False}, "contacts": CONTACTS}, srv)
            await page.click(tid("tab-mission")); await page.wait_for_selector(tid("contacts-card"), timeout=30000)
            await page.locator(tid("contacts-card")).scroll_into_view_if_needed(); await asyncio.sleep(1.5)
            card = await page.locator(tid("contacts-card")).inner_text()
            check("D title 7 dost and kept count en-IN", "7 dost JEELIVE par" in card and "1,234 contacts dekhe gaye" in card, card[:200])
            acc = page.locator(tid("contacts-access"))
            check("D blocked after consent -> card shows Settings kholo", await acc.count() and "Settings kholo" in await acc.inner_text())
            check("D only 5 friends shown at first", await page.locator('[data-testid^="contacts-friend-"]').count() == 5)
            await page.click(tid("contacts-more")); await asyncio.sleep(0.5)
            check("D Sab 7 dikhao shows all 7", await page.locator('[data-testid^="contacts-friend-"]').count() == 7)
            check("D no sideways overflow with long names", (await overflow(page))[0] <= 340, await overflow(page))
            small = await page.evaluate("""[...document.querySelectorAll('[data-testid^="contacts-"][role="button"]')].filter(e => e.offsetParent)
                .map(e => [e.getAttribute('data-testid'), Math.round(e.getBoundingClientRect().height), Math.round(e.getBoundingClientRect().width)]).filter(x => x[1] < 44 || x[2] < 44)""")
            check("D all card buttons >= 44x44", small == [], small)
            await page.screenshot(path="/tmp/t1_d_card_340.jpeg", quality=40, type="jpeg")
            n0 = len(srv.calls)
            await page.click(tid("contacts-stop")); await page.wait_for_selector(tid("contacts-stop-sheet"))
            await page.click(tid("contacts-stop-no")); await page.wait_for_selector(tid("contacts-stop-sheet"), state="detached", timeout=5000)
            check("D Rehne do closes, nothing posted", not [c for c in srv.calls[n0:] if c[0] == "POST"], srv.calls[n0:])
            await ctx.close()
        except Exception as e:
            check("D ran", False, e)

        # ---- E: batch fails
        try:
            srv = Server()
            orig = srv.handle
            async def failing(route):
                if route.request.url.split("?")[0].endswith("/batch"):
                    return await route.fulfill(status=500, json={"detail": "boom"})
                return await orig(route)
            srv.handle = failing
            ctx, page = await login(b, {"access": {"granted": True, "status": "granted", "canAskAgain": True}, "contacts": CONTACTS[:3]}, srv, 390, 844)
            await page.click(tid("tab-mission")); await page.wait_for_selector(tid("contacts-card"), timeout=30000)
            await page.click(tid("contacts-start")); await page.click(tid("contacts-yes"))
            await page.wait_for_selector(tid("contacts-note"), timeout=20000)
            check("E batch error shows a note", "nahi bhej paaye" in await page.locator(tid("contacts-note")).inner_text())
            await ctx.close()
        except Exception as e:
            check("E ran", False, e)

        # ---- F: no harness on web
        try:
            srv = Server()
            ctx, page = await login(b, None, srv, 390, 844)
            await page.click(tid("tab-mission")); await page.wait_for_selector(tid("mission-screen"), timeout=30000); await asyncio.sleep(4)
            check("F web without harness: no card", await page.locator(tid("contacts-card")).count() == 0)
            check("F web without harness: no contacts call", srv.calls == [], srv.calls)
            await ctx.close()
        except Exception as e:
            check("F ran", False, e)

        # ---- G: guest
        try:
            srv = Server()
            ctx, page = await login(b, {"access": undet, "contacts": CONTACTS}, srv, 390, 844, guest=True)
            await page.click(tid("entry-quiz")); await asyncio.sleep(6)
            await page.goto(BASE + "/mission"); await asyncio.sleep(6)
            check("G guest: no contacts card", await page.locator(tid("contacts-card")).count() == 0, await page.evaluate("location.pathname"))
            check("G guest: no contacts call", srv.calls == [], srv.calls)
            await page.screenshot(path="/tmp/t1_g_guest.jpeg", quality=40, type="jpeg")
            await ctx.close()
        except Exception as e:
            check("G ran", False, e)
        check("no page errors", errs == [], errs[:3])
        await b.close()
    print(f"{len(OK)} passed, {len(BAD)} failed")

asyncio.run(main())
