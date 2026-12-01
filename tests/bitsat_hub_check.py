# BITSAT's own page (/exam/bitsat), 2 Dec 2026: dark navy + cyan like the WingFire / Bloodline pages, the Bijli Core in
# the hero, the hub's same boxes (same test ids) opening the same lists; COMEDK's hub unchanged; the card still opens it.
# READ-ONLY: TEST account 9000004282; every non-GET under /api/jl outside /auth is stopped (418) and listed.
import asyncio, os
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
OUT = "/tmp/bitsat_hub"
OK, BAD, blocked = [], [], []
tid = lambda t: f'[data-testid="{t}"]'
HUB = tid("exam-hub-bitsat")

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))

async def signed_in(b, motion):
    ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, reduced_motion=motion)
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
    return ctx, page, errors

def clear_of(a, b):
    return a["x"] + a["width"] <= b["x"] or b["x"] + b["width"] <= a["x"] or a["y"] + a["height"] <= b["y"] or b["y"] + b["height"] <= a["y"]

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        # 1. From the Score 200 card, resting look (reduced motion: the arrow stands in the core).
        ctx, page, errors = await signed_in(b, "reduce")
        await page.click(tid("home-tile-score200"))
        await page.wait_for_selector(tid("s200-bitsat"), timeout=45000)
        await page.click(tid("s200-bitsat"))
        await page.wait_for_selector(HUB + " " + tid("exam-sections"), timeout=45000)
        await page.wait_for_timeout(1500)
        check("card opens /exam/bitsat", page.url.endswith("/exam/bitsat"), page.url)
        bg = await page.evaluate("(s) => getComputedStyle(document.querySelector(s)).backgroundColor", HUB)
        check("page is dark navy", bg == "rgb(2, 12, 26)", bg)
        check("hero: BITSAT. / Beyond JEE", (await page.locator(HUB + " " + tid("exam-hub-title")).inner_text()).startswith("BITSAT")
              and await page.locator(HUB + " " + tid("exam-hub-tag")).inner_text() == "Beyond JEE")
        check("hero line", await page.locator(HUB + " " + tid("exam-hub-description")).inner_text() == "Full syllabus test series / PYQs / Chapter-wise")
        check("core and arrow in the hero", await page.locator(tid("bitsat-hub-target")).count() == 1 and await page.locator(tid("bitsat-hub-arrow")).count() == 1)
        rows = await page.locator(HUB + ' [data-testid^="exam-destination-"]').evaluate_all("els => els.map(e => e.getAttribute('data-testid'))")
        check("boxes: the website's sections then history", len(rows) >= 2 and rows[-1] == "exam-destination-history", rows)
        tests = await page.locator(tid("bitsat-hub-stat-tests")).inner_text()
        check("stats: tests, subjects, sections", tests != "" and await page.locator(tid("bitsat-hub-stat-sections")).inner_text() == str(len(rows) - 1), (tests, len(rows)))
        for vw in (390, 340):
            await page.set_viewport_size({"width": vw, "height": 844})
            await page.wait_for_timeout(900)
            arrow = await page.evaluate("""() => { const r = document.querySelector('[data-testid="bitsat-hub-arrow"] svg:last-of-type').getBoundingClientRect(); return {x:r.x,y:r.y,width:r.width,height:r.height}; }""")
            for t in ("exam-hub-title", "exam-hub-tag", "exam-hub-description"):
                box = await page.locator(HUB + " " + tid(t)).bounding_box()
                # the arrow is turned: test its tail end (left 45%) only, where it comes nearest the words
                tail = {"x": arrow["x"], "y": arrow["y"], "width": arrow["width"] * 0.45, "height": arrow["height"]}
                check(f"{vw} standing arrow clear of {t}", clear_of(tail, box), (tail, box))
            await page.screenshot(path=f"{OUT}/rest_{vw}.png")
        await page.set_viewport_size({"width": 390, "height": 844})
        await page.mouse.wheel(0, 900)
        await page.wait_for_timeout(600)
        await page.screenshot(path=f"{OUT}/rest_bottom_390.png")
        # A box opens its list, as before; back returns here, then to Score 200.
        first = rows[0]
        await page.click(HUB + " " + tid(first))
        await page.wait_for_url("**/catalogue**", timeout=20000)
        check(f"{first} opens the catalogue", "/catalogue" in page.url and "slug=bitsat" in page.url, page.url)
        await page.go_back()
        await page.wait_for_selector(HUB + " " + tid("exam-sections"), timeout=30000)
        await page.click(HUB + " " + tid("exam-destination-history"))
        await page.wait_for_url("**/catalogue**", timeout=20000)
        check("history opens", "kind=history" in page.url, page.url)
        await page.go_back()
        await page.wait_for_selector(HUB + " " + tid("exam-hub-back-bitsat"), timeout=30000)
        await page.click(HUB + " " + tid("exam-hub-back-bitsat"))
        await page.wait_for_url("**/score200", timeout=20000)
        check("back returns to Score 200", page.url.endswith("/score200"), page.url)
        check("no page errors (rest)", not errors, errors[:3])
        await ctx.close()
        # 2. In motion, straight from the address; COMEDK's hub as it was.
        ctx, page, errors = await signed_in(b, "no-preference")
        await page.goto(BASE + "/exam/bitsat")
        await page.wait_for_selector(HUB + " " + tid("exam-sections"), timeout=60000)
        await page.wait_for_timeout(1200)
        ops = []
        for i in range(10):
            ops.append(await page.evaluate("""() => getComputedStyle(document.querySelector('[data-testid="bitsat-hub-target"]').previousElementSibling).opacity"""))
            await page.wait_for_timeout(250)
        check("hero core flares (moving)", len(set(ops)) > 1, ops)
        await page.screenshot(path=f"{OUT}/motion_390.png")
        await page.goto(BASE + "/exam/comedk")
        await page.wait_for_selector(tid("exam-hub-comedk"), timeout=60000)
        await page.wait_for_timeout(1200)
        cbg = await page.evaluate("(s) => getComputedStyle(document.querySelector(s)).backgroundColor", tid("exam-hub-comedk"))
        check("COMEDK hub unchanged (light)", cbg != "rgb(2, 12, 26)" and await page.locator(tid("exam-hub-theme-comedk")).count() in (0, 1), cbg)
        await page.screenshot(path=f"{OUT}/comedk_390.png")
        check("no page errors (motion)", not errors, errors[:3])
        await b.close()
    check("no website writes", not blocked, blocked)
    print(f"\n{len(OK)} passed, {len(BAD)} failed")

asyncio.run(main())
