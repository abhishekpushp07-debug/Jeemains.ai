# Student Choice step 1 (/choice/pick), 2 Dec 2026: "Random sawaal" now stands in the bottom bar beside "Sawaal chuno",
# both as wide, both off until a chapter is ticked; the other StepBars (step 2, Random, High Chance, Misfire) untouched.
# READ-ONLY: TEST account 9000004282; every non-GET under /api/jl outside /auth is stopped (418) and listed.
import asyncio, os
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
OUT = "/tmp/choice_bar"
PHONE, PIN = "9000004282", "4282"
OK, BAD, blocked = [], [], []
tid = lambda t: f'[data-testid="{t}"]'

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
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), PHONE)
        await page.fill(tid("entry-pin-input"), PIN)
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
        await page.goto(BASE + "/choice/pick")
        await page.wait_for_selector(tid("choice-pick-bar"), timeout=60000)
        await page.wait_for_timeout(1500)
        shuffle, go = page.locator(tid("choice-pick-shuffle")), page.locator(tid("choice-pick-bar-go"))
        check("Random in the bar", await page.locator(tid("choice-pick-bar") + " " + tid("choice-pick-shuffle")).count() == 1)
        # Nothing ticked: both shown, both off.
        if await page.locator('[data-testid^="choice-chapter-"][aria-checked="true"]').count():
            print("note: a chapter was already ticked")
        else:
            check("nothing ticked: Random off", await shuffle.get_attribute("aria-disabled") == "true")
            check("nothing ticked: Sawaal chuno off", await go.get_attribute("aria-disabled") == "true")
            await page.screenshot(path=f"{OUT}/none_390.png")
        first = page.locator('[data-testid^="choice-chapter-"][role="checkbox"]').first
        await first.click()
        await page.wait_for_timeout(600)
        check("ticked: Random on", await shuffle.get_attribute("aria-disabled") != "true")
        check("ticked: Sawaal chuno on", await go.get_attribute("aria-disabled") != "true")
        for vw in (390, 340):
            await page.set_viewport_size({"width": vw, "height": 844})
            await page.wait_for_timeout(900)
            a, g = await shuffle.bounding_box(), await go.bounding_box()
            check(f"{vw} side by side, same row", abs(a["y"] - g["y"]) < 2 and a["x"] + a["width"] <= g["x"], (a, g))
            check(f"{vw} both as wide", abs(a["width"] - g["width"]) < 2, (round(a["width"]), round(g["width"])))
            check(f"{vw} 44+ tall", a["height"] >= 44 and g["height"] >= 44, (a["height"], g["height"]))
            for t in ("choice-pick-shuffle-label", "choice-pick-bar-go-label"):
                fits = await page.evaluate("(s) => { const e = document.querySelector(s); return [e.scrollWidth, e.clientWidth]; }", tid(t))
                check(f"{vw} {t} not cut", fits[0] <= fits[1] + 1, (await page.locator(tid(t)).inner_text(), fits))
            await page.screenshot(path=f"{OUT}/ticked_{vw}.png")
        await page.set_viewport_size({"width": 390, "height": 844})
        label = await shuffle.get_attribute("aria-label")
        check("screen-reader name", label == "Random sawaal: bas ginti batao", label)
        await shuffle.click()
        await page.wait_for_url("**/choice/shuffle", timeout=20000)
        check("Random opens /choice/shuffle", page.url.endswith("/choice/shuffle"), page.url)
        await page.wait_for_selector(tid("choice-shuffle-bar") + "," + tid("choice-shuffle-screen"), timeout=30000)
        check("Random screen's own bar unchanged (no Random in it)", await page.locator(tid("choice-shuffle-bar") + " " + tid("choice-pick-shuffle")).count() == 0)
        await page.go_back()
        await page.wait_for_selector(tid("choice-pick-bar"), timeout=30000)
        await go.click()
        await page.wait_for_url("**/choice/questions", timeout=20000)
        check("Sawaal chuno opens /choice/questions", page.url.endswith("/choice/questions"), page.url)
        await page.wait_for_selector(tid("choice-questions-bar"), timeout=30000)
        qb = page.locator(tid("choice-questions-bar"))
        check("step 2 bar as before (one button)", await qb.locator('[role="button"]').count() == 1, await qb.locator('[role="button"]').count())
        await page.screenshot(path=f"{OUT}/step2_390.png")
        check("no page errors", not errors, errors[:3])
        await b.close()
    check("no website writes", not blocked, blocked)
    print(f"\n{len(OK)} passed, {len(BAD)} failed")

asyncio.run(main())
