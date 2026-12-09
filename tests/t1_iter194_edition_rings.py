# T1 iter194: rings fresh each edition, opening marks seen, edition never goes back (server clock rewritten in the browser).
import asyncio, sys, time
from playwright.async_api import async_playwright
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
BASE = [l.split("=", 1)[1].strip().rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
tid = lambda t: f'[data-testid="{t}"]'
EDITION_S, IST_S = 12 * 3600, 19800
OK, BAD, blocked, errs = [], [], [], []
IDS = ["friends", "pyq", "bitsat", "bloodline", "wingfire", "chapters", "comedk", "wb", "advanced"]
def check(n, c, info=""):
    (OK if c else BAD).append(n); print(("PASS " if c else "FAIL ") + n + (f"  [{str(info)[:240]}]" if info else ""), flush=True)
ed = lambda ms: (ms // 1000 + IST_S) // EDITION_S

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": 844})
        real = int(time.time() * 1000)
        S = {"shift": ((ed(real) * EDITION_S - IST_S + EDITION_S // 2) * 1000) - real}
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(r.url); await route.fulfill(status=418, body="{}")
            else: await route.continue_()
        async def stories(route):
            resp = await route.fetch(); body = await resp.json()
            now = int(time.time() * 1000) + S["shift"]; e = ed(now)
            body.update(now=now, edition=e, next_at=((e + 1) * EDITION_S - IST_S) * 1000)
            await route.fulfill(status=200, json=body, headers={"cache-control": "no-store"})
        await ctx.route("**/api/jl/**", jl); await ctx.route("**/api/app/stories", stories)
        page = await ctx.new_page(); page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281"); await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-stories"), timeout=90000); await asyncio.sleep(3)
        fresh = lambda: page.eval_on_selector_all("[data-testid$='-new']", "els => els.map(e => e.getAttribute('data-testid').slice(11, -4))")
        async def reload():
            await page.goto(BASE); await page.wait_for_selector(tid("home-stories"), timeout=90000); await asyncio.sleep(3)
        async def view(sid):
            await page.locator(tid(f"story-ring-{sid}")).scroll_into_view_if_needed()
            await page.click(tid(f"story-ring-{sid}")); await page.wait_for_selector(tid(f"story-page-{sid}")); await asyncio.sleep(1.5)
            await page.click(tid("story-close")); await page.wait_for_selector(tid("story-close"), state="detached", timeout=15000); await asyncio.sleep(1)  # history back lands before any reload
        # Edition E+1 (fresh for sure): all nine new
        S["shift"] += EDITION_S * 1000; await reload()
        f0 = await fresh(); check("new edition: all nine rings fresh", sorted(f0) == sorted(IDS), f0)
        await view("pyq"); f1 = await fresh(); check("opening pyq marks it seen", "pyq" not in f1 and len(f1) == 8, f1)
        await reload(); check("seen survives reload", "pyq" not in await fresh())
        S["shift"] += EDITION_S * 1000; await reload()
        await view("friends"); f2 = await fresh(); check("E+2: pyq fresh again, friends seen", "pyq" in f2 and "friends" not in f2, f2)
        S["shift"] -= EDITION_S * 1000; await reload()
        f3 = await fresh(); check("server clock back to E+1: edition stays E+2 (pyq still fresh, friends still seen)", "pyq" in f3 and "friends" not in f3, f3)
        check("no page errors", not errs, errs[:3]); check("no non-GET /api/jl", not blocked, blocked[:3])
        print(f"RESULT {W}: {len(OK)} passed, {len(BAD)} failed: {BAD}")
        await b.close()
asyncio.run(main())
