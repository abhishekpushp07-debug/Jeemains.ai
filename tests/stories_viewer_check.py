# Stories P2 (plan/plan_contacts_stories.md): the full-screen story viewer, opened at /stories/<id>.
# TEST A (9000004281), read-only: every non-GET under /api/jl outside /auth is stopped (418) and listed.
# Checks: opens on the asked story, bars, name, button; auto-advance; tap right / left; hold pauses; swipe down closes;
# the button opens the feature; a "Jaldi aa raha" story has no button; past the last story closes.
# Since P3 a live story has several slides (its sub-features): taps move between slides, swipes between stories.
import asyncio, os, sys
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
H = 844
OUT = "/tmp/stories_p2"
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked = [], [], []

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def label(page):
    el = page.locator(tid("story-viewer") + " [aria-label]").first
    return (await el.get_attribute("aria-label")) or ""

NAMES = {"pyq": "JEE PYQs", "bitsat": "BITSAT", "bloodline": "Bloodline", "wingfire": "Wing Fire", "friends": "Friends", "chapters": "Chapter-wise"}

async def open_story(page, sid):
    await page.goto(f"{BASE}/stories/{sid}")
    await page.wait_for_selector(tid("story-viewer"), timeout=60000)
    await page.wait_for_selector(tid(f"story-page-{sid}"), timeout=30000)
    # A live story first waits for its numbers (P3): until its live slide is in front (not the plain "<name>" one).
    name = NAMES.get(sid)
    for _ in range(80):
        lab = await label(page)
        if not name or (lab.startswith(name + ": ") and lab != f"{name}: {name}" and lab != f"{name}: "):
            break
        await asyncio.sleep(0.25)
    await asyncio.sleep(0.6)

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

        # 1. Opens on the asked story with its bars (one per slide), name and button.
        await open_story(page, "pyq")
        lab = await label(page)
        first = lab
        check("opens on JEE PYQs", lab.startswith("JEE PYQs"), lab)
        bars = await page.locator(tid("story-page-pyq") + " [data-testid^='story-bar-']").count()
        check("one bar per slide (two or more)", bars >= 2, bars)
        act = page.locator(tid("story-action"))
        check("button says 'Papers dekho'", await act.count() == 1 and "Papers dekho" in (await act.inner_text()), await act.count())
        await page.screenshot(path=f"{OUT}/pyq_{W}.jpeg", quality=40)

        # 2. Hold pauses: 6.5 s held in the middle, still the same slide.
        await page.mouse.move(W / 2, H / 2)
        await page.mouse.down()
        await asyncio.sleep(6.5)
        held = await label(page)
        await page.mouse.up()
        check("holding pauses (no move on after 6.5 s)", held == first, held)

        # 3. Auto-advance: about 5 s later the story's next slide is in front.
        await asyncio.sleep(6.0)
        second = await label(page)
        check("moves on by itself to the next slide", second.startswith("JEE PYQs") and second != first, second)

        # 4. Tap left = the slide before, tap right = the next one.
        await page.mouse.click(W * 0.1, H / 2)
        await asyncio.sleep(0.8)
        lab = await label(page)
        check("tap left -> back to the first slide", lab == first, lab)
        await page.mouse.click(W * 0.85, H / 2)
        await asyncio.sleep(0.8)
        lab = await label(page)
        check("tap right -> the next slide", lab == second, lab)

        # 5. Swipe left = next story with the cube; swipe right = back.
        async def drag(x0, y0, x1, y1, steps=12):
            await page.mouse.move(x0, y0); await page.mouse.down()
            for i in range(1, steps + 1):
                await page.mouse.move(x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps); await asyncio.sleep(0.016)
            await page.mouse.up(); await asyncio.sleep(0.9)
        await drag(W * 0.8, H / 2, W * 0.1, H / 2)
        lab = await label(page)
        check("swipe left -> BITSAT", lab.startswith("BITSAT"), lab)
        await drag(W * 0.2, H / 2, W * 0.9, H / 2)
        lab = await label(page)
        check("swipe right -> back to JEE PYQs", lab.startswith("JEE PYQs"), lab)

        # 6. A coming-soon story (Stories 2.0, pocket 5): its exam and where its date stands, two Rank buttons.
        await open_story(page, "comedk")
        lab = await label(page)
        check("COMEDK Mocks says its exam and date state", lab.startswith("COMEDK Mocks: COMEDK · "), lab)
        check("two Rank buttons on a soon story", await page.locator(tid("story-action")).count() == 1 and await page.locator(tid("story-action-2")).count() == 1)
        await page.screenshot(path=f"{OUT}/comedk_{W}.jpeg", quality=40)

        # 7. Past the last story closes (tap right on JEE Advanced Mock).
        await open_story(page, "advanced")
        await page.mouse.click(W * 0.85, H / 2)
        try:
            await page.wait_for_selector(tid("home-screen"), timeout=15000)
            check("tap right on the last story closes", await page.locator(tid("story-viewer")).count() == 0)
        except Exception as e:
            check("tap right on the last story closes", False, e)

        # 8. Swipe down closes.
        await open_story(page, "wingfire")
        await drag(W / 2, H * 0.35, W / 2, H * 0.85)
        try:
            await page.wait_for_selector(tid("home-screen"), timeout=15000)
            check("swipe down closes", await page.locator(tid("story-viewer")).count() == 0)
        except Exception as e:
            check("swipe down closes", False, e)

        # 9. The close button closes.
        await open_story(page, "bloodline")
        await page.click(tid("story-close"))
        try:
            await page.wait_for_selector(tid("home-screen"), timeout=15000)
            check("close button closes", await page.locator(tid("story-viewer")).count() == 0)
        except Exception as e:
            check("close button closes", False, e)

        # 10. The button opens the feature (JEE PYQs -> the PYQ list).
        await open_story(page, "pyq")
        await page.click(tid("story-action"))
        try:
            await page.wait_for_selector(tid("pyq-screen"), timeout=30000)
            check("button opens the PYQ list", await page.locator(tid("story-viewer")).count() == 0)
        except Exception as e:
            check("button opens the PYQ list", False, e)

        check("no page errors", not errs, errs[:3])
        check("no website writes", not blocked, blocked)
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed: {BAD}")

asyncio.run(main())
