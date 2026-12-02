# BITSAT's lists (/catalogue?slug=bitsat&...), 2 Dec 2026: navy + cyan like BITSAT's page; same ids, rows, subjects,
# search and paths. JEE Main's and COMEDK's lists keep the plain look.
# READ-ONLY: TEST account 9000004282; every non-GET under /api/jl outside /auth is stopped (418) and listed.
import asyncio, os
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
OUT = "/tmp/bitsat_list"
OK, BAD, blocked = [], [], []
tid = lambda t: f'[data-testid="{t}"]'
NAVY = "rgb(2, 12, 26)"

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))

async def bg(page, t):
    return await page.evaluate("(s) => getComputedStyle(document.querySelector(s)).backgroundColor", tid(t))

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
                blocked.append(f"{r.method} {r.url}"); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await page.route("**/api/jl/**", jl)
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004282")
        await page.fill(tid("entry-pin-input"), "4282")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
        # From BITSAT's page, as a student goes.
        await page.goto(BASE + "/exam/bitsat")
        await page.wait_for_selector(tid("exam-hub-bitsat") + " " + tid("exam-sections"), timeout=60000)
        first = await page.locator(tid("exam-hub-bitsat") + ' [data-testid^="exam-destination-"]').first.get_attribute("data-testid")
        await page.click(tid(first))
        await page.wait_for_selector(tid("catalogue-bitsat-chapters"), timeout=45000)
        await page.wait_for_function("""() => document.querySelector('[data-testid^="set-title-"]')""", timeout=45000)
        await page.wait_for_timeout(1200)
        L = "catalogue-bitsat-chapters"
        check("chapter list is navy", await bg(page, L) == NAVY, await bg(page, L))
        title = await page.locator(tid("catalogue-title")).inner_text()
        check("header: title white on navy", title != "" and await page.evaluate("(s) => getComputedStyle(document.querySelector(s)).color", tid("catalogue-title")) == "rgb(255, 255, 255)", title)
        chips = await page.locator('[data-testid^="catalogue-subject-"]').evaluate_all("els => els.map(e => [e.getAttribute('data-testid'), e.getAttribute('aria-selected')])")
        check("subjects as chips, one chosen", len(chips) >= 2 and sum(1 for _, s in chips if s == "true") == 1, chips)
        rows = await page.locator('[data-testid^="set-row-"]').count()
        count = await page.locator(tid("catalogue-count")).inner_text()
        check("rows and the count", rows > 0 and "LIVE CHAPTER TESTS" in count, (rows, count))
        row_bg = await page.evaluate("""() => getComputedStyle(document.querySelector('[data-testid^="set-row-"] > div') || document.querySelector('[data-testid^="set-row-"]').firstElementChild).backgroundColor""")
        check("row is dark glass", row_bg.startswith("rgba(255, 255, 255, 0.0"), row_bg)
        await page.screenshot(path=f"{OUT}/chapters_390.png")
        # Another subject: the list changes, still navy.
        other = next(t for t, s in chips if s != "true")
        before = await page.locator('[data-testid^="set-title-"]').first.inner_text()
        await page.click(tid(other))
        await page.wait_for_timeout(2500)
        check("another subject chosen", await page.locator(tid(other)).get_attribute("aria-selected") == "true")
        after = await page.locator('[data-testid^="set-title-"]').first.inner_text() if await page.locator('[data-testid^="set-title-"]').count() else ""
        check("its own tests", after != before, (before, after))
        # Search: nothing matches -> navy empty box.
        await page.fill(tid("catalogue-search-input"), "zzqqxx no such chapter")
        await page.wait_for_selector(tid("catalogue-empty"), timeout=20000)
        check("empty box on navy", (await page.locator(tid("catalogue-empty")).inner_text()).startswith("No matching tests."))
        await page.screenshot(path=f"{OUT}/empty_390.png")
        await page.click(tid("catalogue-clear-search"))
        await page.wait_for_function("""() => document.querySelector('[data-testid^="set-title-"]')""", timeout=30000)
        # A row opens its paper's page (the ready screen); back returns to the navy list.
        row = page.locator('[data-testid^="set-row-"]:not([aria-disabled="true"])').first
        await row.click()
        await page.wait_for_url("**/set/**", timeout=20000)
        check("a row opens its paper", "/set/" in page.url or "/result/" in page.url or "/attempt/" in page.url, page.url)
        await page.go_back()
        await page.wait_for_selector(tid(L), timeout=30000)
        # 340: header, chips, rows fit.
        await page.set_viewport_size({"width": 340, "height": 844})
        await page.wait_for_timeout(900)
        await page.screenshot(path=f"{OUT}/chapters_340.png")
        await page.set_viewport_size({"width": 390, "height": 844})
        await page.click(tid("catalogue-back-button"))
        await page.wait_for_selector(tid("exam-hub-bitsat"), timeout=30000)
        check("back to BITSAT's page", page.url.endswith("/exam/bitsat"), page.url)
        # Results & history: navy too.
        await page.click(tid("exam-hub-bitsat") + " " + tid("exam-destination-history"))
        await page.wait_for_selector(tid("catalogue-bitsat-history"), timeout=30000)
        await page.wait_for_timeout(1500)
        check("history is navy", await bg(page, "catalogue-bitsat-history") == NAVY)
        await page.screenshot(path=f"{OUT}/history_390.png")
        # Other exams: plain, as before.
        for slug in ("comedk", "jee-main"):
            await page.goto(BASE + f"/catalogue?slug={slug}&kind=chapters")
            await page.wait_for_selector(tid(f"catalogue-{slug}-chapters"), timeout=45000)
            await page.wait_for_timeout(1200)
            c = await bg(page, f"catalogue-{slug}-chapters")
            check(f"{slug} list stays plain", c != NAVY and await page.locator(tid("catalogue-title")).count() == 0, c)
        await page.screenshot(path=f"{OUT}/jee_390.png")
        check("no page errors", not errors, errors[:3])
        await b.close()
    check("no website writes", not blocked, blocked)
    print(f"\n{len(OK)} passed, {len(BAD)} failed")

asyncio.run(main())
