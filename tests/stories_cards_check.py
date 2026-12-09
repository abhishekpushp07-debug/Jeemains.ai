# Stories 2.0 Phase 2 (plan/plan.md): the owner's own story cards, as a phone shows them. TEST A (9000004281), read-only:
# every non-GET under /api/jl outside /auth is stopped (418); our server's GET /api/app/stories answer is rewritten in the
# browser to carry test cards (the real stories settings are never written), its clock held mid-edition.
# Usage: python3 tests/stories_cards_check.py [width]
# Checks: a card takes the place of the spotlight (same number of slides, at most four) with its title, line and
# button, and the button opens the screen picked; a card set for the other half of the day, or past its last day, is
# never shown; a coming-soon story shows its card after the coming-soon slide with that slide's own button.
import asyncio, os, sys, time
from datetime import datetime, timedelta, timezone
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
H = 844
OUT = "/tmp/stories_cards"
EDITION_S, IST_S = 12 * 3600, 19800
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, errs = [], [], []

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

def edition_of(ms): return (ms // 1000 + IST_S) // EDITION_S

async def label(page):
    el = page.locator(tid("story-viewer") + " [aria-label]").first
    return (await el.get_attribute("aria-label")) or "" if await el.count() else ""

async def words(page, t):
    b = page.locator(tid(t))
    return (await b.inner_text()).strip().split("\n")[0] if await b.count() else ""

async def main():
    os.makedirs(OUT, exist_ok=True)
    real = int(time.time() * 1000)
    e = edition_of(real)
    now = (e * EDITION_S - IST_S + EDITION_S // 2) * 1000
    half, other = ("morning", "evening") if e % 2 == 0 else ("evening", "morning")
    yesterday = (datetime.fromtimestamp(now / 1000, timezone.utc) + timedelta(seconds=IST_S) - timedelta(days=1)).date().isoformat()
    card = lambda cid, story, title, label, to, when="all", **k: {"id": cid, "story": story, "title": title, "line": k.get("line", ""),
                                                                   "label": label, "to": to, "when": when, "start": k.get("start"), "end": k.get("end")}
    test_cards = [card("aa11bb22", "bitsat", "Owner card test", "PYQ kholo", "pyq", line="Ek line owner ki"),
                  card("cc33dd44", "bitsat", "Other half card", "Kuch", "rank", when=other),
                  card("ee55ff66", "pyq", "Expired card", "Kuch", "rank", end=yesterday),
                  card("0a1b2c3d", "wb", "WB card test", "Dekho", "story")]
    server = {"cards": []}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H})
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        async def stories(route):
            resp = await route.fetch()
            body = await resp.json()
            body.update(now=now, edition=e, next_at=((e + 1) * EDITION_S - IST_S) * 1000, cards=server["cards"])
            await route.fulfill(status=200, json=body, headers={"cache-control": "no-store"})
        await ctx.route("**/api/jl/**", jl)
        await ctx.route("**/api/app/stories", stories)
        page = await ctx.new_page()
        page.on("pageerror", lambda x: errs.append(str(x)))

        async def home():
            await page.goto(BASE)
            try:
                await page.wait_for_selector(tid("home-stories"), timeout=90000)
            except Exception:
                # What the page showed instead (the 9 Dec gate: Home never came back at 340 once).
                await page.screenshot(path=f"{OUT}/home_stuck_{W}.jpeg", quality=40)
                print("home stuck at", page.url, (await page.locator("#root").inner_text())[:300].replace("\n", " | "))
                raise
            await asyncio.sleep(2.5)

        async def close():
            if await page.locator(tid("story-close")).count():
                await page.click(tid("story-close"))
                # Close is a history back: let it land first (a goto during it is aborted or undone; 9 Dec gate).
                await page.wait_for_selector(tid("story-close"), state="detached", timeout=15000)

        async def walk(sid):
            """Opens the story and reads every slide: [(label, top button words)]."""
            await page.locator(tid(f"story-ring-{sid}")).scroll_into_view_if_needed()
            await page.click(tid(f"story-ring-{sid}"))
            await page.wait_for_selector(tid(f"story-page-{sid}"), timeout=20000)
            t0 = time.time()
            while time.time() - t0 < 15 and await page.locator(tid("story-waiting")).count():
                await asyncio.sleep(0.2)
            await asyncio.sleep(0.6)
            n = await page.locator(tid(f"story-page-{sid}") + ' [data-testid^="story-bar-"]').count()
            seen = []
            for k in range(n):
                body = page.locator(tid(f"story-page-{sid}") + " " + tid("story-slide")).first
                seen.append((await label(page), await words(page, "story-action"), (await body.inner_text()) if await body.count() else ""))
                if k < n - 1:
                    await page.mouse.click(W * 0.85, H * 0.4)
                    await asyncio.sleep(0.7)
            return n, seen

        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281")
        await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-stories"), timeout=90000)
        await asyncio.sleep(3)

        n0, before = await walk("bitsat")
        await close()
        server["cards"] = test_cards
        await home()
        n1, after = await walk("bitsat")
        mine = [s for s in after if "Owner card test" in s[0]]
        check("bitsat: same number of slides with the card, at most four", n1 == n0 and 0 < n1 <= 4, (n0, n1))
        check("bitsat: the card is one of the slides, with its line", len(mine) == 1 and "Ek line owner ki" in mine[0][2] and "JEELIVE SE" in mine[0][2], mine)
        check("bitsat: its button carries the owner's words", bool(mine) and mine[0][1] == "PYQ kholo", mine)
        check("bitsat: the other half's card is not shown", not any("Other half card" in s[0] for s in after), after)
        if mine:
            # Back to the card slide (it is the spotlight: the slide before the last one).
            await close()
            await home()
            await page.click(tid("story-ring-bitsat"))
            await page.wait_for_selector(tid("story-page-bitsat"), timeout=20000)
            for _ in range(5):
                if "Owner card test" in await label(page):
                    break
                await page.mouse.click(W * 0.85, H * 0.4)
                await asyncio.sleep(0.7)
            await page.screenshot(path=f"{OUT}/card_{W}.jpeg", quality=40)
            await page.click(tid("story-action"))
            try:
                await page.wait_for_selector(tid("pyq-total"), timeout=30000)
                check("bitsat: the card's button opens the PYQ list", await page.locator(tid("story-viewer")).count() == 0)
            except Exception as x:
                check("bitsat: the card's button opens the PYQ list", False, x)
        else:
            await close()
        await home()
        _, pyq = await walk("pyq")
        check("pyq: a card past its last day is never shown", pyq and not any("Expired card" in s[0] for s in pyq), pyq)
        await close()
        await home()
        state = await page.locator(tid("story-ring-wb")).count()
        if state:
            n, wb = await walk("wb")
            await page.screenshot(path=f"{OUT}/wb_{W}.jpeg", quality=40)
            soon = n == 2 and "WB card test" in wb[1][0]
            check("wb (coming soon): its card follows the coming-soon slide", soon, wb)
            check("wb: the card keeps the coming-soon slide's button", soon and wb[1][1] == wb[0][1] and bool(wb[0][1]), wb)
            await close()
        else:
            check("wb ring on Home", False)
        check("no page errors", not errs, errs[:3])
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed")

asyncio.run(main())
