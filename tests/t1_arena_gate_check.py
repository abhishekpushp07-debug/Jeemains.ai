# T1 (iteration 194): arena screen gate (src/arenaGate.tsx). Signed-out /api/arena -> sign-in; TEST A sign-in -> lobby;
# typed non-arena paths -> lobby with NO Home/Tests/Mission/Rank/PYQ/Live reads and no non-arena screen ever mounted.
# Usage: python3 tests/t1_arena_gate_check.py <width>   (iPhone UA, Chromium; desktop if width >= 1000)
import asyncio, os, re, sys, time
from playwright.async_api import async_playwright
from web_signin_kit import allow_bounce, website_leave, website_sign_in, website_sign_out

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL") or env("EXPO_BACKEND_URL")
assert "emergent.host" not in BASE
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
DESK = W >= 1000
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36" if DESK else
      "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1")
PHONE = "9000004281"
tid = lambda t: f'[data-testid="{t}"]'
FORBID = re.compile(r"^(my/tests|misfire|series|me/test-pass|pyq|live)")
# Any testid that belongs to a non-arena screen (Home/Tests/Mission/Rank/PYQ/Live) seen even for a moment.
WATCH_JS = """() => { window.__seen = new Set(); const bad = /^(home-|tests-|mytests-|mission-|rank-|pyq-|live-|stories-)/;
  const scan = (n) => { if (n.nodeType !== 1) return; const t = n.getAttribute && n.getAttribute('data-testid'); if (t && bad.test(t)) window.__seen.add(t);
    n.querySelectorAll && n.querySelectorAll('[data-testid]').forEach(e => { const x = e.getAttribute('data-testid'); if (bad.test(x)) window.__seen.add(x); }); };
  new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(scan))).observe(document, {childList: true, subtree: true}); }"""
OK, BAD = [], []
def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info != "" else ""), flush=True)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": 768 if DESK else 844}, user_agent=UA, has_touch=not DESK, is_mobile=not DESK)
        blocked = []
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(r.method + " " + r.url.split("/api/")[1][:60]); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        await ctx.route("https://jeelive.ai/**", lambda r: r.fulfill(status=200, body="stand-in", content_type="text/html"))
        await ctx.route("https://jeelive-mobile.emergent.host/**", lambda r: r.abort())
        await ctx.add_init_script(f"({WATCH_JS})()")
        page = await ctx.new_page()
        errs = []; page.on("pageerror", lambda e: errs.append(str(e)[:200]))
        jlreq = []; page.on("request", lambda r: jlreq.append(r.url.split("/api/jl/", 1)[1]) if "/api/jl/" in r.url else None)
        # (a) signed out: Rapid Fire at once as "Guest N" (7 Dec 2026), never a sign-in wall, nothing outside Rapid Fire
        await page.goto(BASE + "/api/arena")
        try:
            await page.wait_for_selector(tid("rapid-fire-home"), timeout=120000); await asyncio.sleep(2)
            name = (await page.locator(tid("arena-top-name")).first.text_content() or "").strip()
            check("(a) signed out /api/arena -> lobby as a guest", name.startswith("Guest ") and await page.locator(tid("entry-phone-input")).count() == 0, f"{name!r} {page.url}")
        except Exception as e:
            check("(a) signed out /api/arena -> lobby as a guest", False, f"{page.url} {e}"[:200]); await page.screenshot(path="/tmp/gate_a.jpeg", quality=40); return
        # signed out typed paths (a tab, an unknown path, the route list) -> the guest's lobby too
        for path in ("/api/arena/(tabs)/tests", "/api/arena/nothing-here", "/api/arena/_sitemap"):
            n0 = len(jlreq)
            await page.goto(BASE + path)
            try:
                await page.wait_for_selector(tid("rapid-fire-home"), timeout=60000); await asyncio.sleep(2.5)
                seen = await page.evaluate("() => [...window.__seen]")
                reads = [u for u in jlreq[n0:] if FORBID.match(u)]
                check(f"signed out {path} -> guest lobby", "/api/arena" in page.url and not seen and not reads, f"{page.url} {seen[:4]} {reads[:3]}")
            except Exception:
                check(f"signed out {path} -> guest lobby", False, page.url); await page.screenshot(path="/tmp/gate_signed_out.jpeg", quality=40)
        # the arena's sign-in page (website contract v2: no number or PIN; "Sign in on JEELIVE.AI" and Quiz)
        await page.goto(BASE + "/api/arena/entry")
        await page.wait_for_selector(tid("entry-website-signin"), timeout=60000); await asyncio.sleep(1.5)
        check(f"(f) Back link {'shown' if DESK else 'absent'} on sign-in", await page.locator(tid("entry-back-website")).count() == (1 if DESK else 0))
        check("(f) no number or PIN on the arena's sign-in page", await page.locator(tid("entry-phone-input")).count() == 0)
        # (b) TEST A signs in on jeelive.ai itself; the one bounce brings them back as themselves
        await website_sign_in(ctx, PHONE, PHONE[-4:])
        await allow_bounce(ctx, BASE)
        await page.click(tid("entry-website-signin"))
        try:
            await page.wait_for_selector(tid("rapid-fire-home"), timeout=90000)
            check("(b) TEST A sign-in -> Rapid Fire lobby", True, page.url)
        except Exception:
            check("(b) TEST A sign-in -> Rapid Fire lobby", False, page.url); await page.screenshot(path="/tmp/gate_b.jpeg", quality=40); return
        await asyncio.sleep(3)
        base_reads = [u for u in jlreq if FORBID.match(u)]
        check("lobby after sign-in: no forbidden reads", not base_reads, base_reads[:5])
        # (c) typed paths
        for path in ("/api/arena/(tabs)", "/api/arena/(tabs)/tests", "/api/arena/(tabs)/mission", "/api/arena/(tabs)/rank",
                     "/api/arena/live", "/api/arena/pyq", "/api/arena/stories/pyq", "/api/arena/nothing-here", "/api/arena/_sitemap", "/api/arena/(tabs)/rapid", "/api/arena"):
            n0 = len(jlreq)
            await page.goto(BASE + path)
            try:
                await page.wait_for_selector(tid("rapid-fire-home"), timeout=60000); await asyncio.sleep(4)
                seen = await page.evaluate("() => [...window.__seen]")
                reads = [u for u in jlreq[n0:] if FORBID.match(u)]
                check(f"(c) {path} -> lobby (url {page.url.split('.com')[1]})", "/api/arena" in page.url and await page.locator(tid("home-screen")).count() == 0)
                check(f"(c) {path}: no forbidden reads", not reads, reads[:5])
                check(f"(c) {path}: no non-arena screen mounted", not seen, seen[:6])
                print("   jl reads:", sorted(set(u.split("?")[0] for u in jlreq[n0:]))[:14])
            except Exception as e:
                await page.screenshot(path=f"/tmp/gate_fail_{len(BAD)}.jpeg", quality=40)
                check(f"(c) {path} -> lobby", False, f"{page.url} {str(e)[:120]}")
        await page.screenshot(path=f"/tmp/gate_lobby_{W}.jpeg", quality=40)
        check("no page errors", not errs, errs[:3])
        check("no writes blocked outside auth", not blocked, blocked[:5])
        print(f"RESULT {len(OK)} pass / {len(BAD)} fail")
        await website_leave(ctx)  # the TEST student's website sign-in made above ends here
        await b.close()

asyncio.run(main())
