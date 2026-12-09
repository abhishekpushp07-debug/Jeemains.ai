# Stories 2.0 Phase 2: the phone counts story opens and button taps (POST /api/app/stories/tap). TEST A (9000004281),
# read-only: every non-GET under /api/jl outside /auth is stopped, and the tap posts are answered in the browser
# (recorded, nothing counted on our server). Our server's stories answer carries one test card (BITSAT).
# Checks: an open counts once per story shown; the first button counts as main (a card's as card, with its id), the
# Rank button as second; only story, button and card id are sent; with analytics off nothing is sent.
# Usage: python3 tests/stories_taps_check.py [width]
import asyncio, json, sys, time
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
H = 844
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, errs, blocked, taps = [], [], [], [], []
CARD = {"id": "aa11bb22", "story": "bitsat", "title": "Taps card test", "line": "", "label": "PYQ kholo", "to": "pyq", "when": "all", "start": None, "end": None}

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def label(page):
    el = page.locator(tid("story-viewer") + " [aria-label]").first
    return (await el.get_attribute("aria-label")) or "" if await el.count() else ""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H})
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(r.url); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        async def stories(route):
            resp = await route.fetch(); body = await resp.json(); body["cards"] = [CARD]
            await route.fulfill(status=200, json=body, headers={"cache-control": "no-store"})
        async def tap(route):
            taps.append(json.loads(route.request.post_data)); await route.fulfill(status=204, body="")
        await ctx.route("**/api/jl/**", jl)
        await ctx.route("**/api/app/stories", stories)
        await ctx.route("**/api/app/stories/tap", tap)
        page = await ctx.new_page()
        page.on("pageerror", lambda x: errs.append(str(x)))

        async def ring(sid):
            if await page.locator(tid("story-close")).count():
                await page.click(tid("story-close"))
                # Close is a history back: let it land first (a goto during it is aborted or undone; 9 Dec gate).
                await page.wait_for_selector(tid("story-close"), state="detached", timeout=15000)
            await page.goto(BASE)
            await page.wait_for_selector(tid("home-stories"), timeout=90000)
            await asyncio.sleep(1.5)
            await page.locator(tid(f"story-ring-{sid}")).scroll_into_view_if_needed()
            await page.click(tid(f"story-ring-{sid}"))
            await page.wait_for_selector(tid(f"story-page-{sid}"), timeout=20000)
            t0 = time.time()
            while time.time() - t0 < 15 and await page.locator(tid("story-waiting")).count():
                await asyncio.sleep(0.2)
            await asyncio.sleep(1.0)

        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281")
        await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-stories"), timeout=90000)
        await asyncio.sleep(3)

        n0 = len(taps)
        await ring("pyq")
        await asyncio.sleep(2)
        opens = [t for t in taps[n0:] if t["button"] == "open"]
        check("opening a story counts one open for it", opens[:1] == [{"story": "pyq", "button": "open"}] and len([t for t in opens if t["story"] == "pyq"]) == 1, taps[n0:])
        n1 = len(taps)
        await page.click(tid("story-action")); await asyncio.sleep(1.5)
        check("the first button counts as main", taps[n1:n1 + 1] == [{"story": "pyq", "button": "main"}], taps[n1:])
        await ring("pyq")
        n2 = len(taps)
        await page.click(tid("story-action-2")); await asyncio.sleep(1.5)
        check("the Rank button counts as second", taps[n2:n2 + 1] == [{"story": "pyq", "button": "second"}], taps[n2:])
        await ring("bitsat")
        for _ in range(5):
            if "Taps card test" in await label(page):
                break
            await page.mouse.click(W * 0.85, H * 0.4); await asyncio.sleep(0.7)
        n3 = len(taps)
        await page.click(tid("story-action")); await asyncio.sleep(1.5)
        check("an owner card's button counts as card, with its id", taps[n3:n3 + 1] == [{"story": "bitsat", "button": "card", "card": "aa11bb22"}], taps[n3:])
        check("only story, button and card id are ever sent", all(set(t) <= {"story", "button", "card"} for t in taps), taps[:3])
        # Analytics off (Settings > Privacy keeps jl_optout = "1"): nothing is sent.
        await page.evaluate("localStorage.setItem('jl_optout', '1')")
        await page.goto(BASE)
        await page.wait_for_selector(tid("home-stories"), timeout=90000)
        await asyncio.sleep(3)
        n4 = len(taps)
        await ring("pyq")
        await page.click(tid("story-action")); await asyncio.sleep(1.5)
        check("with analytics off nothing is sent", len(taps) == n4, taps[n4:])
        await page.evaluate("localStorage.removeItem('jl_optout')")
        check("no page errors / no website writes", not errs and not blocked, (errs[:2], blocked[:2]))
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed: {BAD}")

asyncio.run(main())
