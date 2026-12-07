# Stories 2.0, pocket 1 (plan/plan.md §1): 12-hour editions. TEST A (9000004281), read-only: every non-GET under /api/jl
# outside /auth is stopped (418) and listed. Our server's answer (GET /api/app/stories) is rewritten here so its clock
# says a 12 o'clock is about to come; nothing on the server changes. Usage: python3 tests/stories_edition_check.py [width]
# A. Home open at 12 o'clock: the opened story's ring lights up again in place (no reload, the row does not move).
# B. A story being watched at 12 o'clock goes on; after closing, every ring is new (the new edition shows next time).
# C. A phone whose clock is 3 days behind shows the server's edition; offline it keeps it; and the edition never goes
#    back when the server's answer is older.
import asyncio, os, sys, time
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
OUT = "/tmp/stories_edition"
EDITION_S, IST_S = 12 * 3600, 19800
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, errs = [], [], [], []

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

def edition_of(ms): return (ms // 1000 + IST_S) // EDITION_S
def next_at(ms): return ((edition_of(ms) + 1) * EDITION_S - IST_S) * 1000

BEHIND = """(() => { const shift = -3 * 864e5, RD = Date;
  class D extends RD { constructor(...a) { if (a.length) super(...a); else super(RD.now() + shift); } static now() { return RD.now() + shift; } }
  window.Date = D; })()"""

async def context(b, server, offline=None, behind=False):
    ctx = await b.new_context(viewport={"width": W, "height": 844})
    if behind:
        await ctx.add_init_script(BEHIND)
    async def jl(route):
        r = route.request
        if r.method != "GET" and "/api/jl/auth" not in r.url:
            blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
        else:
            await route.continue_()
    async def stories(route):
        if offline and offline["on"]:
            await route.abort(); return
        resp = await route.fetch()
        body = await resp.json()
        now = int(time.time() * 1000) + server["shift"]
        body.update(now=now, edition=edition_of(now), next_at=next_at(now))
        await route.fulfill(status=200, json=body, headers={"cache-control": "no-store"})
    await ctx.route("**/api/jl/**", jl)
    await ctx.route("**/api/app/stories", stories)
    page = await ctx.new_page()
    page.on("pageerror", lambda e: errs.append(str(e)))
    return ctx, page

async def sign_in(page):
    await page.goto(BASE)
    await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
    await page.fill(tid("entry-phone-input"), "9000004281")
    await page.fill(tid("entry-pin-input"), "4281")
    await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
    await page.click(tid("entry-continue-button"))
    await page.wait_for_selector(tid("home-stories"), timeout=90000)
    await asyncio.sleep(2)

async def new_rings(page):
    return await page.eval_on_selector_all("[data-testid$='-new'][data-testid^='story-ring-']", "els => els.map(e => e.getAttribute('data-testid').slice(11, -4))")

async def rail_box(page):
    b = await page.locator(tid("home-stories")).bounding_box()
    return (round(b["y"]), round(b["height"])) if b else None

async def open_close(page, sid, stay=1.5):
    await page.locator(tid(f"story-ring-{sid}")).scroll_into_view_if_needed()
    await page.click(tid(f"story-ring-{sid}"))
    await page.wait_for_selector(tid(f"story-page-{sid}"), timeout=20000)
    await asyncio.sleep(stay)
    await page.click(tid("story-close"))
    await page.wait_for_selector(tid("home-stories"), timeout=15000)
    await asyncio.sleep(1.2)

async def until(seconds_left, label):
    if seconds_left > 0:
        print(f"  waiting {seconds_left:.0f} s for {label}", flush=True)
        await asyncio.sleep(seconds_left)

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])

        # A. Home open at 12 o'clock.
        start = int(time.time() * 1000)
        server = {"shift": next_at(start) - 100_000 - start}  # the server's 12 o'clock comes 100 s from now
        ctx, page = await context(b, server)
        await sign_in(page)
        check("A: every ring is new on a fresh phone", len(await new_rings(page)) == 9, await new_rings(page))
        await open_close(page, "pyq")
        check("A: JEE PYQs is seen after opening", "pyq" not in await new_rings(page))
        before = await rail_box(page)
        await page.evaluate("window.__sameHome = 1")
        await until(100 - (time.time() * 1000 - start) / 1000 + 3, "the server's 12 o'clock")
        rings = await new_rings(page)
        check("A: at 12 o'clock JEE PYQs lights up again in place", "pyq" in rings and len(rings) == 9, rings)
        check("A: no reload", await page.evaluate("window.__sameHome === 1"))
        check("A: the row did not move", await rail_box(page) == before, (before, await rail_box(page)))
        await page.screenshot(path=f"{OUT}/a_{W}.jpeg", quality=40)
        await open_close(page, "pyq")
        check("A: opened in the new edition, it is seen again", "pyq" not in await new_rings(page))
        await ctx.close()

        # B. A story being watched at 12 o'clock.
        start = int(time.time() * 1000)
        server = {"shift": next_at(start) - 75_000 - start}
        ctx, page = await context(b, server)
        await sign_in(page)
        await open_close(page, "pyq")
        check("B: JEE PYQs seen before 12", "pyq" not in await new_rings(page))
        await page.click(tid("story-ring-friends"))
        await page.wait_for_selector(tid("story-page-friends"), timeout=20000)
        await until(75 - (time.time() * 1000 - start) / 1000 + 3, "12 o'clock with the viewer open")
        check("B: the viewer is still open after 12 o'clock", await page.locator(tid("story-viewer")).count() == 1)
        on = await page.eval_on_selector_all("[data-testid^='story-page-']", "els => els.map(e => e.getAttribute('data-testid').slice(11))")
        print("  story pages drawn at 12:00+3s:", on, flush=True)
        await page.screenshot(path=f"{OUT}/b_viewer_{W}.jpeg", quality=40)
        await page.click(tid("story-close"))
        await page.wait_for_selector(tid("home-stories"), timeout=15000)
        await asyncio.sleep(1.5)
        rings = await new_rings(page)
        check("B: after closing, every ring is new (watched ones were in the old edition)", len(rings) == 9, rings)
        await ctx.close()

        # C. A phone clock 3 days behind; offline; never back.
        server, offline = {"shift": 0}, {"on": False}
        ctx, page = await context(b, server, offline, behind=True)
        await sign_in(page)
        phone = await page.evaluate("Date.now()")
        check("C: the phone's clock is really 3 days behind", time.time() * 1000 - phone > 2.9 * 864e5, phone)
        await open_close(page, "pyq")
        check("C: JEE PYQs seen", "pyq" not in await new_rings(page))
        await page.reload()
        await page.wait_for_selector(tid("home-stories"), timeout=90000); await asyncio.sleep(3)
        check("C: after a reload it stays seen (the server's edition, not the phone's)", "pyq" not in await new_rings(page), await new_rings(page))
        offline["on"] = True
        await page.reload()
        await page.wait_for_selector(tid("home-stories"), timeout=90000); await asyncio.sleep(3)
        check("C: offline, the kept clock still gives the same edition", "pyq" not in await new_rings(page), await new_rings(page))
        offline["on"] = False
        server["shift"] = -24 * 3600_000
        await page.reload()
        await page.wait_for_selector(tid("home-stories"), timeout=90000); await asyncio.sleep(3)
        check("C: a server answer from an older edition never takes the edition back", "pyq" not in await new_rings(page), await new_rings(page))
        await page.screenshot(path=f"{OUT}/c_{W}.jpeg", quality=40)
        await ctx.close()

        check("no page errors", not errs, errs[:3])
        check("no website writes", not blocked, blocked)
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed: {BAD}")

asyncio.run(main())
