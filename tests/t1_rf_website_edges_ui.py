# T1 iteration 195: website silent login edge cases in the browser arena (TEST A only; nothing written to the website:
# every non-GET under /api/jl outside /auth is stopped). Usage: python3 tests/t1_rf_website_edges_ui.py [part] [width]
# parts: guest (no website sign-in: hops, no status polling, reload, /api/arena/entry layout), nocookie (real preview
# visitor), student (TEST A: reload, account page rows, arena Sign out, reload after it), phone (root app /entry PIN + Quiz)
import asyncio, re, sys, time
from playwright.async_api import async_playwright
from web_signin_kit import allow_bounce, website_leave, website_sign_in

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
assert "emergent.host" not in BASE
PART = sys.argv[1] if len(sys.argv) > 1 else "guest"
W = int(sys.argv[2]) if len(sys.argv) > 2 else 390
UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1"
A_PHONE, A_PIN = "9000004281", "4281"
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD = [], []

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info != "" else ""), flush=True)

async def visible(page, t):
    loc = page.locator(tid(t))
    return await loc.count() > 0 and await loc.first.is_visible()

async def top_name(page, timeout=90000):
    await page.wait_for_selector(tid("arena-top-name"), timeout=timeout); await asyncio.sleep(2)
    if await visible(page, "rf-daily-popup-exit"):
        await page.click(tid("rf-daily-popup-exit")); await asyncio.sleep(1)
    return (await page.locator(tid("arena-top-name")).first.text_content() or "").strip()

async def new_ctx(b, blocked, errs, reqs):
    ctx = await b.new_context(viewport={"width": W, "height": 844}, user_agent=UA, has_touch=True, is_mobile=True)
    async def jl(route):
        r = route.request
        if r.method != "GET" and "/api/jl/auth" not in r.url:
            blocked.append(f"{r.method} {r.url.split('/api/')[1][:60]}"); await route.fulfill(status=418, body="{}")
        else:
            await route.continue_()
    await ctx.route("**/api/jl/**", jl)
    page = await ctx.new_page()
    page.on("pageerror", lambda e: errs.append(str(e)[:200]))
    page.on("request", lambda r: reqs.append((time.time(), r.method, r.url.replace(BASE, ""))))
    return ctx, page

def count(reqs, part, since=0):
    return sum(1 for t, m, u in reqs if part in u and t >= since)

async def layout(page, name):
    """Overflow and overlaps of the visible testIDs on screen."""
    res = await page.evaluate("""() => {
      const els = [...document.querySelectorAll('[data-testid^="entry-"]')].filter(e => e.offsetParent && !e.querySelector('[data-testid^="entry-"]'));
      const r = els.map(e => [e.dataset.testid, e.getBoundingClientRect()]);
      const over = [];
      for (let i = 0; i < r.length; i++) for (let j = i + 1; j < r.length; j++) {
        const a = r[i][1], b = r[j][1];
        const x = Math.min(a.right, b.right) - Math.max(a.left, b.left), y = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
        if (x > 2 && y > 2 && !r[i][0].startsWith(r[j][0]) && !r[j][0].startsWith(r[i][0])) over.push(r[i][0] + '/' + r[j][0]);
      }
      const clipped = r.filter(([t, b]) => b.left < -1 || b.right > innerWidth + 1).map(([t]) => t);
      const small = [...document.querySelectorAll('[data-testid="entry-website-signin"],[data-testid="entry-website-signup"],[data-testid="entry-quiz"]')]
        .map(e => [e.dataset.testid, Math.round(e.getBoundingClientRect().width), Math.round(e.getBoundingClientRect().height)]);
      return {over, clipped, wide: document.documentElement.scrollWidth > innerWidth + 1, small};
    }""")
    check(f"{name}: no overlaps", not res["over"], res["over"])
    check(f"{name}: nothing clipped / no sideways scroll", not res["clipped"] and not res["wide"], res)
    check(f"{name}: touch targets >= 44px", all(h >= 44 for _, w, h in res["small"]), res["small"])

async def guest(b):
    blocked, errs, reqs, hops = [], [], [], []
    ctx, page = await new_ctx(b, blocked, errs, reqs)
    try:
        await website_leave(ctx)  # nobody signed in on the website in this browser
        await allow_bounce(ctx, BASE, hops)
        await page.goto(BASE + "/api/arena")
        name = await top_name(page)
        check("guest: one bounce, website said guest", hops == ["bounce", "guest"], hops)
        check("guest: plays as Guest N", bool(re.fullmatch(r"Guest [\d,]+", name)), name)
        check("guest: address bar clean", "code=" not in page.url and "state=" not in page.url, page.url.replace(BASE, ""))
        t0 = time.time()
        await asyncio.sleep(32)
        await page.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); await asyncio.sleep(2)
        check("guest: no /api/rf/web/status polling in 34 s", count(reqs, "/api/rf/web/status", t0) == 0, count(reqs, "/api/rf/web/status", t0))
        check("guest: no further connect hops while idle", count(reqs, "website-connect", t0) == 0)
        hops.clear(); t1 = time.time()
        await page.reload(); name2 = await top_name(page)
        print(f"INFO guest reload hops={hops} connect={count(reqs, 'website-connect', t1)} name_same={name2 == name}")
        check("guest: reload ends as the same Guest N, no loop", name2 == name and count(reqs, "website-connect", t1) <= 1, (hops, name2))
        # the arena sign-in page
        hops.clear(); t2 = time.time()
        await page.goto(BASE + "/api/arena/entry"); await asyncio.sleep(6)
        print("INFO /api/arena/entry for a guest lands on", page.url.replace(BASE, ""), "hops", hops)
        if await visible(page, "entry-screen"):
            for t in ("entry-phone-input", "entry-pin-input", "entry-continue-button"):
                check(f"entry: no {t}", await page.locator(tid(t)).count() == 0)
            for t in ("entry-website-signin", "entry-website-signup", "entry-quiz"):
                check(f"entry: has {t}", await visible(page, t))
            await page.screenshot(path=f"/tmp/t1_entry_{W}.jpg", quality=40, type="jpeg")
            await layout(page, f"entry {W}")
        else:
            check("entry: arena sign-in page shown at /api/arena/entry", False, page.url.replace(BASE, ""))
        check("guest: no page errors", not errs, errs[:3]); check("guest: nothing written to website", not blocked, blocked)
    finally:
        await website_leave(ctx); await ctx.close()

async def nocookie(b):
    blocked, errs, reqs = [], [], []
    ctx, page = await new_ctx(b, blocked, errs, reqs)
    await ctx.route("https://jeelive.ai/api/rapid-fire/**", lambda r: r.abort())
    try:
        await page.goto(BASE + "/api/arena"); name = await top_name(page)
        await asyncio.sleep(10)
        n = count(reqs, "website-connect")
        check("preview visitor: at most one connect, Guest N", n <= 1 and bool(re.fullmatch(r"Guest [\d,]+", name)), (n, name))
        await page.goto(BASE + "/api/arena/entry"); await asyncio.sleep(5)
        if await visible(page, "entry-website-signin"):
            await layout(page, f"entry(preview) {W}")
            await page.click(tid("entry-website-signin")); await asyncio.sleep(8)
            print("INFO preview visitor Sign in on JEELIVE.AI ends at", page.url.replace(BASE, "")[:80])
            check("preview visitor: sign-in tap ends back in arena (no website)", page.url.startswith(BASE + "/api/arena"), page.url[:80])
        check("preview visitor: no page errors", not errs, errs[:3])
    finally:
        await ctx.close()

async def student(b):
    blocked, errs, reqs, hops = [], [], [], []
    ctx, page = await new_ctx(b, blocked, errs, reqs)
    try:
        await website_sign_in(ctx, A_PHONE, A_PIN)
        await allow_bounce(ctx, BASE, hops)
        await page.goto(BASE + "/api/arena/rapid"); name = await top_name(page)
        check("student: one bounce with a code", hops == ["bounce", "code"], hops)
        check("student: own name", "Guest" not in name and len(name) > 0, name)
        hops.clear(); await page.reload(); n2 = await top_name(page)
        check("student: reload no bounce", not hops and n2 == name, (hops, n2))
        # account page
        await page.click(tid("arena-top-profile")); await asyncio.sleep(3)
        if not await visible(page, "player-account"):
            await page.goto(BASE + "/api/arena/account")
        else:
            await page.click(tid("player-account"))
        await page.wait_for_selector(tid("account-signout-button"), timeout=30000); await asyncio.sleep(2)
        for t in ("account-change-pin-button", "account-pin-help-button", "account-deletion", "account-reenter-button", "account-name-button"):
            check(f"account: {t} hidden", not await visible(page, t))
        await page.screenshot(path=f"/tmp/t1_account_{W}.jpg", quality=40, type="jpeg")
        await page.click(tid("account-signout-button")); await asyncio.sleep(2)
        for c in ("account-signout-confirm", "signout-confirm"):
            if await visible(page, c):
                await page.click(tid(c))
        await asyncio.sleep(6)
        await page.goto(BASE + "/api/arena/rapid") if not await visible(page, "arena-top-name") else None
        g = await top_name(page)
        check("account Sign out: tab is Guest N", bool(re.fullmatch(r"Guest [\d,]+", g)), g)
        body = await page.locator("body").inner_text()
        check("account Sign out: student name gone", name not in body)
        hops.clear(); await page.reload(); g2 = await top_name(page)
        print(f"INFO reload after arena Sign out (website still signed in): hops={hops} name={'GUEST' if 'Guest' in g2 else 'STUDENT'}")
        check("student: no page errors", not errs, errs[:3]); check("student: nothing written to website", not blocked, blocked)
    finally:
        await website_leave(ctx); await ctx.close()

async def phone(b):
    blocked, errs, reqs = [], [], []
    ctx, page = await new_ctx(b, blocked, errs, reqs)
    try:
        await page.goto(BASE + "/entry"); await page.wait_for_selector(tid("entry-phone-input"), timeout=60000)
        check("phone app: no website-signin button", await page.locator(tid("entry-website-signin")).count() == 0)
        await page.fill(tid("entry-phone-input"), A_PHONE); await page.fill(tid("entry-pin-input"), A_PIN)
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_function("() => !location.pathname.startsWith('/entry')", timeout=45000); await asyncio.sleep(4)
        check("phone app: PIN sign-in leaves /entry", True, page.url.replace(BASE, ""))
        check("phone app: never calls /api/rf/web or website-connect", count(reqs, "/api/rf/web/") == 0 and count(reqs, "website-connect") == 0)
        await page.screenshot(path=f"/tmp/t1_phone_home_{W}.jpg", quality=40, type="jpeg")
        ctx2, p2 = await new_ctx(b, blocked, errs, reqs)
        await p2.goto(BASE + "/entry"); await p2.wait_for_selector(tid("entry-quiz"), timeout=60000)
        await p2.click(tid("entry-quiz"), force=True)
        await p2.wait_for_selector(tid("rapid-fire-home"), timeout=60000)
        n = await top_name(p2) if await p2.locator(tid("arena-top-name")).count() else "(no top strip)"
        print("INFO phone Quiz guest name:", n, p2.url.replace(BASE, ""))
        check("phone app: Quiz opens Rapid Fire as guest", True)
        await ctx2.close()
        check("phone: no page errors", not errs, errs[:3]); check("phone: nothing written to website", not blocked, blocked)
    finally:
        await ctx.close()

async def webout(b):
    """TEST A on the website, arena open; signs out ON the website -> Guest N within 30 s; then the guest tab stops polling."""
    from web_signin_kit import website_sign_out
    blocked, errs, reqs, hops = [], [], [], []
    ctx, page = await new_ctx(b, blocked, errs, reqs)
    try:
        await website_sign_in(ctx, A_PHONE, A_PIN); await allow_bounce(ctx, BASE, hops)
        await page.goto(BASE + "/api/arena/rapid"); name = await top_name(page)
        check("webout: student in", "Guest" not in name, name)
        await website_sign_out(ctx); t0 = time.time(); took = None
        while time.time() - t0 < 40:
            n = (await page.locator(tid("arena-top-name")).first.text_content() or "").strip()
            if re.fullmatch(r"Guest [\d,]+", n):
                took = round(time.time() - t0, 1); break
            await asyncio.sleep(1)
        check("webout: Guest N within 30 s", took is not None and took <= 30, took)
        check("webout: no page reload/bounce for it", not [h for h in hops[2:] if h == "bounce"], hops)
        await asyncio.sleep(3); t1 = time.time(); await asyncio.sleep(32)
        await page.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); await asyncio.sleep(2)
        check("webout: guest tab stops polling status", count(reqs, "/api/rf/web/status", t1) == 0, count(reqs, "/api/rf/web/status", t1))
        check("webout: name gone from page", name not in await page.locator("body").inner_text())
        check("webout: no page errors", not errs, errs[:3]); check("webout: nothing written", not blocked, blocked)
    finally:
        await website_leave(ctx); await ctx.close()

async def name(b):
    """A website student in the arena: does the app have a website session for the website's own doors (name change)?"""
    blocked, errs, reqs, hops = [], [], [], []
    ctx, page = await new_ctx(b, blocked, errs, reqs)
    jl = []
    page.on("response", lambda r: jl.append(f"{r.status} {r.request.method} {r.url.split('/api/')[1][:50]}") if "/api/jl/" in r.url else None)
    try:
        await website_sign_in(ctx, A_PHONE, A_PIN); await allow_bounce(ctx, BASE, hops)
        await page.goto(BASE + "/api/arena/rapid"); await top_name(page)
        st = await page.evaluate("async () => (await fetch('/api/jl/auth/me', {credentials: 'include'})).status")
        print("INFO arena web student GET /api/jl/auth/me ->", st)
        # The arena has no website session, so the website's own name change is not offered there (iteration 195 #1):
        # the name, PIN and account are changed on jeelive.ai, and the sign-out note says so.
        await page.goto(BASE + "/api/arena/account"); await page.wait_for_selector(tid("account-signout-button"), timeout=30000)
        await asyncio.sleep(2)
        await page.screenshot(path=f"/tmp/t1_name_{W}.jpg", quality=40, type="jpeg")
        check("name: no 'Change your name' in the arena (it is jeelive.ai's)", not await visible(page, "account-name-button"))
        note = (await page.locator(tid("account-signout-note")).first.text_content() or "")
        check("name: the sign-out note sends name, PIN and account to JEELIVE.AI", "JEELIVE.AI" in note and "shared computer" in note, note[:160])
        check("name: no page errors", not errs, errs[:3]); check("name: nothing written to website", not blocked, blocked)
    finally:
        await website_leave(ctx); await ctx.close()

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        try:
            await {"guest": guest, "nocookie": nocookie, "student": student, "phone": phone, "webout": webout, "name": name}[PART](b)
        except Exception as e:
            check(f"{PART}: ran to the end", False, repr(e)[:300])
        await b.close()
    print(f"RESULT {PART} {W}: {len(OK)} pass, {len(BAD)} fail", BAD)

asyncio.run(main())
