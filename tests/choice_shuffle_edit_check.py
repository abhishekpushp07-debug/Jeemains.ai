# "Random sawaal" (/choice/shuffle), 2 Dec 2026: add a subject and add / take away any subject's chapters on the same
# screen (a sheet), with no going back to step 1; step 1 shows the same ticks afterwards.
# READ-ONLY: TEST account 9000004282; every non-GET under /api/jl outside /auth is stopped (418) and listed. The ticks
# live in this browser only.
import asyncio, os
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
OUT = "/tmp/shuffle_edit"
PHONE, PIN = "9000004282", "4282"
OK, BAD, blocked = [], [], []
tid = lambda t: f'[data-testid="{t}"]'
ROWS = '[data-testid^="choice-shuffle-sheet-chapter-"]'

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = await ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url}")
                await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await page.route("**/api/jl/**", jl)
        text = lambda t: page.locator(tid(t)).inner_text()
        count = lambda t: page.locator(tid(t)).count()
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), PHONE)
        await page.fill(tid("entry-pin-input"), PIN)
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
        await page.goto(BASE + "/choice/pick")
        await page.wait_for_selector('[data-testid^="choice-chapter-"][role="checkbox"]', timeout=60000)
        await page.locator('[data-testid^="choice-chapter-"][role="checkbox"]').first.click()
        await page.click(tid("choice-pick-shuffle"))
        await page.wait_for_selector(tid("choice-shuffle-hero"), timeout=30000)
        await page.wait_for_timeout(800)
        url = page.url
        check("Random opens with Physics only", await count("choice-shuffle-physics") == 1 and await count("choice-shuffle-chemistry") == 0)
        check("no 'Chapters badlo' (go back) button", await count("choice-shuffle-change") == 0)
        check("add: Chemistry and Maths offered", await count("choice-shuffle-add-chemistry") == 1 and await count("choice-shuffle-add-mathematics") == 1 and await count("choice-shuffle-add-physics") == 0)
        check("add hint says what is missing", (await text("choice-shuffle-missing")).startswith("Chemistry aur Maths ka koi chapter nahi chuna"), await text("choice-shuffle-missing"))
        await page.locator(tid("choice-shuffle-add")).scroll_into_view_if_needed()
        await page.screenshot(path=f"{OUT}/1_add_390.png")

        # Add Chemistry: the sheet, tick its first chapter, done.
        await page.click(tid("choice-shuffle-add-chemistry"))
        await page.wait_for_selector(tid("choice-shuffle-chapters-sheet"), timeout=10000)
        check("sheet title", "Chemistry ke chapters" in await page.locator(tid("choice-shuffle-chapters-sheet")).inner_text())
        check("sheet: nothing ticked yet", (await text("choice-shuffle-sheet-count")).startswith("Abhi koi nahi chuna"), await text("choice-shuffle-sheet-count"))
        n_chem = await page.locator(ROWS).count()
        check("sheet lists Chemistry's chapters", n_chem > 5, n_chem)
        first = page.locator(ROWS).first
        await first.click()
        await page.wait_for_timeout(300)
        check("tick lands at once", await first.get_attribute("aria-checked") == "true" and (await text("choice-shuffle-sheet-count")).startswith("1 chune"))
        await page.screenshot(path=f"{OUT}/2_sheet_390.png")
        await page.click(tid("choice-shuffle-sheet-done"))
        await page.wait_for_timeout(500)
        check("sheet closed", await count("choice-shuffle-chapters-sheet") == 0)
        check("Chemistry now on the screen", await count("choice-shuffle-chemistry") == 1)
        check("hero: 2 chapters", "chune 2 chapters" in await text("choice-shuffle-intro"), await text("choice-shuffle-intro"))
        check("add: only Maths left", await count("choice-shuffle-add-chemistry") == 0 and await count("choice-shuffle-add-mathematics") == 1)
        check("still on the same screen (no navigation)", page.url == url, page.url)

        # Edit Physics: tick a second chapter, see it, take it away again.
        await page.click(tid("choice-shuffle-physics-edit"))
        await page.wait_for_selector(tid("choice-shuffle-chapters-sheet"), timeout=10000)
        rows = page.locator(ROWS)
        check("Physics sheet: the ticked one shows ticked", await rows.nth(0).get_attribute("aria-checked") == "true")
        await rows.nth(1).click()
        await page.click(tid("choice-shuffle-sheet-done"))
        await page.wait_for_timeout(400)
        phy = await page.locator(tid("choice-shuffle-physics")).inner_text()
        check("Physics: 2 chapters", "2 chapters" in phy, phy.split("\n")[:3])
        await page.click(tid("choice-shuffle-quick-10"))
        await page.wait_for_timeout(300)
        bar = await text("choice-shuffle-bar-count")
        check("count chosen: 10", bar.startswith("10 sawaal"), bar)
        # Take Chemistry's chapter away: Chemistry leaves, the count follows, still here.
        await page.click(tid("choice-shuffle-chemistry-edit"))
        await page.wait_for_selector(tid("choice-shuffle-chapters-sheet"), timeout=10000)
        await page.locator(ROWS + '[aria-checked="true"]').first.click()
        await page.click(tid("choice-shuffle-sheet-done"))
        await page.wait_for_timeout(500)
        check("Chemistry gone again, Chemistry offered to add", await count("choice-shuffle-chemistry") == 0 and await count("choice-shuffle-add-chemistry") == 1)
        bar = await text("choice-shuffle-bar-count")
        check("count still sane after taking a subject away", bar.startswith("10 sawaal") or bar.startswith("5 sawaal") or bar == "Ginti chuno", bar)
        check("no navigation", page.url == url, page.url)

        # Take every chapter away: the screen stays, says so, offers all three.
        await page.click(tid("choice-shuffle-physics-edit"))
        await page.wait_for_selector(tid("choice-shuffle-chapters-sheet"), timeout=10000)
        while await page.locator(ROWS + '[aria-checked="true"]').count():
            await page.locator(ROWS + '[aria-checked="true"]').first.click()
            await page.wait_for_timeout(150)
        await page.click(tid("choice-shuffle-sheet-done"))
        await page.wait_for_timeout(800)
        check("none left: still here", page.url == url and await count("choice-shuffle-none") == 1, page.url)
        check("none left: all three to add", all([await count(f"choice-shuffle-add-{s}") == 1 for s in ("physics", "chemistry", "mathematics")]))
        check("none left: no paper bar", await count("choice-shuffle-bar") == 0)
        await page.screenshot(path=f"{OUT}/3_none_390.png")
        # Add Maths from nothing.
        await page.click(tid("choice-shuffle-add-mathematics"))
        await page.wait_for_selector(tid("choice-shuffle-chapters-sheet"), timeout=10000)
        await page.locator(ROWS).first.click()
        await page.click(tid("choice-shuffle-sheet-done"))
        await page.wait_for_timeout(800)
        check("Maths added from nothing: screen whole again", await count("choice-shuffle-hero") == 1 and await count("choice-shuffle-mathematics") == 1 and await count("choice-shuffle-bar") == 1)

        # 340: the add buttons and the edit row fit.
        await page.set_viewport_size({"width": 340, "height": 844})
        await page.wait_for_timeout(900)
        await page.locator(tid("choice-shuffle-add")).scroll_into_view_if_needed()
        for t in ("choice-shuffle-add-physics", "choice-shuffle-add-chemistry"):
            bb = await page.locator(tid(t)).bounding_box()
            cut = await page.evaluate("(s) => { const e = document.querySelector(s); return e.scrollWidth > e.clientWidth + 1; }", tid(t + "-label"))
            check(f"340 {t} fits, 44+ tall", bb["height"] >= 44 and not cut, bb)
        eb = await page.locator(tid("choice-shuffle-mathematics-edit")).bounding_box()
        check("340 edit row 44+ tall", eb["height"] >= 44, eb)
        await page.screenshot(path=f"{OUT}/4_add_340.png")
        await page.set_viewport_size({"width": 390, "height": 844})

        # Back: step 1 shows the same ticks (Maths 1, Physics 0, Chemistry 0).
        await page.click(tid("choice-shuffle-back"))
        await page.wait_for_selector(tid("choice-pick-screen"), timeout=30000)
        await page.wait_for_timeout(800)
        bar = await text("choice-pick-bar-count")
        check("step 1 agrees: 1 chapter chune", bar == "1 chapter chune", bar)
        check("no page errors", not errors, errors[:3])
        await b.close()
    check("no website writes", not blocked, blocked)
    print(f"\n{len(OK)} passed, {len(BAD)} failed")

asyncio.run(main())
