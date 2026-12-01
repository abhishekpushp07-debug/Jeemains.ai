# BITSAT card's "Bijli Core" check (2 Dec 2026): resting look (reduced motion) at 390 and 340 with the cyan line clear of
# the core and the standing arrow, a few frames of the strike in motion, the two track cards still there, and the card
# still opening BITSAT's own page. READ-ONLY: TEST account 9000004282; every non-GET under /api/jl outside /auth is
# stopped (418) and listed.
import asyncio, os
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
OUT = "/tmp/bitsat_core"
PHONE, PIN = "9000004282", "4282"
OK, BAD, blocked = [], [], []

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))

async def open_score200(b, motion):
    ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, reduced_motion=motion)
    page = await ctx.new_page()
    async def jl(route):
        r = route.request
        if r.method != "GET" and "/api/jl/auth" not in r.url:
            blocked.append(f"{r.method} {r.url}")
            await route.fulfill(status=418, body="{}")
        else:
            await route.continue_()
    await page.route("**/api/jl/**", jl)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    await page.goto(BASE)
    await page.wait_for_selector('[data-testid="entry-phone-input"]', timeout=90000)
    await page.fill('[data-testid="entry-phone-input"]', PHONE)
    await page.fill('[data-testid="entry-pin-input"]', PIN)
    await page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])', timeout=45000)
    await page.click('[data-testid="entry-continue-button"]')
    await page.wait_for_selector('[data-testid="home-tile-score200"]', timeout=60000)
    await page.click('[data-testid="home-tile-score200"]')
    await page.wait_for_selector('[data-testid="s200-bitsat-title"]', timeout=45000)
    await page.locator('[data-testid="s200-bitsat"]').scroll_into_view_if_needed()
    await page.wait_for_timeout(2000)
    return ctx, page, errors

def clear_of(a, b):
    return a["x"] + a["width"] <= b["x"] or a["y"] + a["height"] <= b["y"]

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        # 1. Resting (reduced motion): the arrow stands in the core.
        ctx, page, errors = await open_score200(b, "reduce")
        card = page.locator('[data-testid="s200-bitsat"]')
        for vw in (390, 340):
            await page.set_viewport_size({"width": vw, "height": 844})
            await page.wait_for_timeout(1200)
            ln = await page.locator('[data-testid="s200-bitsat-line"]').bounding_box()
            core = await page.locator('[data-testid="s200-bitsat-target"]').bounding_box()
            txt = await page.locator('[data-testid="s200-bitsat-line"]').inner_text()
            check(f"{vw} line text", txt == "Full syllabus test series /\nPYQs / Chapter-wise", repr(txt))
            check(f"{vw} line is two lines", 30 <= ln["height"] <= 40, ln)
            check(f"{vw} line clear of core", clear_of(ln, core), (ln, core))
            bb = await card.bounding_box()
            check(f"{vw} card 216 tall", round(bb["height"]) == 216, bb)
            await page.screenshot(path=f"{OUT}/rest_{vw}.png", clip={"x": 0, "y": bb["y"] - 12, "width": vw, "height": bb["height"] + 24})
        await page.set_viewport_size({"width": 390, "height": 844})
        await page.wait_for_timeout(800)
        tag = (await page.locator('[data-testid="s200-bitsat-tag"]').inner_text()).strip()
        check("tab says — Beyond JEE", tag == "— Beyond JEE", tag)
        label = await card.get_attribute("aria-label")
        check("screen-reader name", label and "Full syllabus test series, PYQs and chapter-wise" in label, label)
        for t in ("wingfire", "bloodline"):
            check(f"{t} card still there", await page.locator(f'[data-testid="s200-card-{t}"]').is_visible())
        check("no ripples at rest", await page.evaluate("""() => { const t = document.querySelector('[data-testid="s200-bitsat-target"]');
            return [...t.parentElement.children].filter(e => getComputedStyle(e).borderTopWidth === '2px').length; }""") == 0)
        await card.click()
        await page.wait_for_url("**/exam/bitsat", timeout=20000)
        check("card opens /exam/bitsat", page.url.endswith("/exam/bitsat"), page.url)
        check("no page errors (rest)", not errors, errors[:3])
        await ctx.close()
        # 2. In motion: frames through one strike.
        ctx, page, errors = await open_score200(b, "no-preference")
        card = page.locator('[data-testid="s200-bitsat"]')
        bb = await card.bounding_box()
        ops, standing = [], []
        for i in range(16):
            await page.screenshot(path=f"{OUT}/motion_{i}.png", clip={"x": 0, "y": bb["y"] - 12, "width": 390, "height": bb["height"] + 24})
            # glow opacity, and whether the arrow is visible (its own opacity chain) while the glow is flaring
            ops.append(await page.evaluate("""() => { const t = document.querySelector('[data-testid="s200-bitsat-target"]');
                return parseFloat(getComputedStyle(t.previousElementSibling).opacity); }"""))
            standing.append(await page.evaluate("""() => { let e = document.querySelector('[data-testid="s200-bitsat-arrow"]'), o = 1;
                const svgs = e.querySelectorAll('svg'); let body = svgs[svgs.length - 1]; let n = body;
                while (n && n !== e.parentElement) { o *= parseFloat(getComputedStyle(n).opacity || 1); n = n.parentElement; } return o; }"""))
            await page.wait_for_timeout(200)
        check("core glow flares (opacity changes)", len(set(ops)) > 1, ops)
        flare = [s for o, s in zip(ops, standing) if o > 0.8]
        check("arrow stays visible while the core flares", flare and min(flare) > 0.9, list(zip(ops, standing)))
        check("no page errors (motion)", not errors, errors[:3])
        await ctx.close()
        await b.close()
    check("no website writes", not blocked, blocked)
    print(f"\n{len(OK)} passed, {len(BAD)} failed")

asyncio.run(main())
