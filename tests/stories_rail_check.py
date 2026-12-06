# Stories P4 (plan/plan_contacts_stories.md, B1): the Stories row on Home. TEST A (9000004281), read-only: every
# non-GET under /api/jl outside /auth is stopped (418) and listed. Usage: python3 tests/stories_rail_check.py [width]
# Checks: the row is on Home under the greeting, in our server's order, with its names; the three "Jaldi aa raha" ones
# dashed with a badge; Home does not jump while it loads; the row scrolls to its last story; a tap opens that story,
# closing returns Home and that ring turns grey (the others stay coloured); Home's other sections are all still there.
import asyncio, json, os, sys
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
H = 844
OUT = "/tmp/stories_p4"
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked = [], [], []

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def box(page, t):
    b = await page.locator(tid(t)).first.bounding_box()
    return (round(b["x"]), round(b["y"]), round(b["width"]), round(b["height"])) if b else None

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H})
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281")
        await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-screen"), timeout=60000)

        # 1. The row is there at once, under the greeting, and Home does not jump while it loads.
        await page.wait_for_selector(tid("home-stories"), timeout=10000)
        nxt = "home-matched-view-all" if await page.locator(tid("home-matched-view-all")).count() else "home-series-view-all"
        early = (await box(page, "home-stories"), await box(page, "home-exams-label"), await box(page, nxt))
        await asyncio.sleep(4)
        late = (await box(page, "home-stories"), await box(page, "home-exams-label"), await box(page, nxt))
        check("row on Home", early[0] is not None, early)
        check("row's height is fixed (no jump while loading)", early[0] and late[0] and early[0][3] == late[0][3], (early[0], late[0]))
        # The section right under the row must not move; Practice further down may still settle as the cards above it
        # fill in (that was so before the row: printed for the record, not judged here).
        check("the section under the row does not move while it loads", early[2] == late[2], (nxt, early[2], late[2]))
        print("  note: Practice early/late", early[1], late[1], flush=True)
        g = await box(page, "home-greeting")
        check("row sits under the greeting", g and late[0] and late[0][1] > g[1], (g, late[0]))
        await page.screenshot(path=f"{OUT}/home_{W}.jpeg", quality=40)

        # 2. Our server's order and names; hidden ones absent.
        cfg = await page.evaluate("(u) => fetch(u + '/api/app/stories').then(r => r.json())", BASE)
        want = [s["id"] for s in cfg["items"] if s["state"] != "hidden"]
        got = await page.eval_on_selector_all("[data-testid^='story-ring-']:not([data-testid$='-new'])", "els => els.map(e => e.getAttribute('data-testid').slice(11))")
        check("nine stories in our server's order", got == want and len(got) == 9, (got, want))
        labels = await page.eval_on_selector_all("[data-testid^='story-ring-']:not([data-testid$='-new'])", "els => els.map(e => e.innerText.trim())")
        names = [s["name"] for s in cfg["items"] if s["state"] != "hidden"]
        check("each ring shows its name", all(n in l for n, l in zip(names, labels)), (labels, names))

        # 3. The "Jaldi aa raha" ones: no colour ring, a JALDI badge; live ones coloured (new today).
        soon = [s["id"] for s in cfg["items"] if s["state"] == "soon"]
        live = [s["id"] for s in cfg["items"] if s["state"] == "live"]
        badge_ok = all(["JALDI" in (await page.locator(tid(f"story-ring-{i}")).inner_text()) for i in soon])
        check("soon stories carry the JALDI badge", badge_ok and set(soon) >= {"comedk", "wb", "advanced"}, soon)
        new_ok = all([await page.locator(tid(f"story-ring-{i}-new")).count() == 1 for i in live])
        check("live stories show a coloured ring", new_ok, live)

        # 4. The row scrolls to its last story (narrow phones too).
        last = want[-1]
        await page.locator(tid(f"story-ring-{last}")).scroll_into_view_if_needed()
        lb = await box(page, f"story-ring-{last}")
        check("the last story can be scrolled into view", lb and lb[0] >= 0 and lb[0] + lb[2] <= W + 1, lb)
        await page.screenshot(path=f"{OUT}/home_scrolled_{W}.jpeg", quality=40)

        # 5. A tap opens that story; closing returns Home; that ring is grey now, the others still coloured.
        await page.locator(tid("story-ring-pyq")).scroll_into_view_if_needed()
        await page.click(tid("story-ring-pyq"))
        try:
            await page.wait_for_selector(tid("story-page-pyq"), timeout=20000)
            check("tapping JEE PYQs opens its story", True)
        except Exception as e:
            check("tapping JEE PYQs opens its story", False, e)
        await asyncio.sleep(1.5)
        await page.click(tid("story-close"))
        try:
            await page.wait_for_selector(tid("home-stories"), timeout=15000)
            await asyncio.sleep(0.8)
            check("closing returns Home", await page.locator(tid("story-viewer")).count() == 0)
        except Exception as e:
            check("closing returns Home", False, e)
        check("JEE PYQs ring is grey after opening", await page.locator(tid("story-ring-pyq-new")).count() == 0)
        others = [i for i in live if i != "pyq"]
        check("the stories not opened stay coloured", all([await page.locator(tid(f"story-ring-{i}-new")).count() == 1 for i in others]), others)

        # 6. Home's other sections are all still there.
        for t in ("home-header", "home-greeting", "home-exams-label", "home-my-tests-entry", "home-rapid-fire-entry"):
            check(f"Home still has {t}", await page.locator(tid(t)).count() >= 1)
        series = await page.locator(tid("home-series-view-all")).count() + await page.locator(tid("home-matched-view-all")).count()
        check("Home still has its series / Matched section", series >= 1)

        check("no page errors", not errs, errs[:3])
        check("no website writes", not blocked, blocked)
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed: {BAD}")

asyncio.run(main())
