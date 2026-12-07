# Stories 2.0, pocket 4 (plan/plan.md "jewel-box"): how the six live stories look. TEST A (9000004281), read-only:
# every non-GET under /api/jl outside /auth is stopped (418) and listed.
# Usage: python3 tests/stories_jewel_check.py [width]
# Checks, for each live story: its slide is a jewel tile in the story's own colours, on its own deep world (not black),
# with the two soft lights; a title that starts with a number shows it big and counts up to exactly that number; the
# Rank slide is a tile in that tool's own jewel colour with the diamond; every card stays clear of the buttons (also
# on a short 667-high phone); the buttons are 56 and 48 high. Under Reduce Motion: the number is already whole, nothing
# runs (no CSS animation in the viewer) and the lights stay put.
import asyncio, os, re, sys, time
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
OUT = "/tmp/stories_p4"
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, errs = [], [], [], []
CUR = {"sid": ""}
# The viewer keeps the stories either side mounted (the cube turn): every card lookup stays inside the one in front.
S = lambda sel: tid(f"story-page-{CUR['sid']}") + " " + sel
JEWEL_ANY = lambda: S(tid("story-jewel")) + "," + S("[data-testid^='story-jewel-']")
NAMES = {"friends": "Friends", "pyq": "JEE PYQs", "bitsat": "BITSAT", "bloodline": "Bloodline", "wingfire": "Wing Fire", "chapters": "Chapter-wise"}
TILE = {"friends": "rgb(10, 123, 112)", "pyq": "rgb(217, 18, 34)", "bitsat": "rgb(10, 110, 168)", "bloodline": "rgb(227, 19, 47)",
        "wingfire": "rgb(194, 52, 10)", "chapters": "rgb(242, 193, 78)"}
WORLD = {"friends": "rgb(124, 9, 19)", "pyq": "rgb(74, 10, 28)", "bitsat": "rgb(6, 48, 90)", "bloodline": "rgb(74, 6, 16)",
         "wingfire": "rgb(74, 18, 3)", "chapters": "rgb(74, 46, 6)"}
JEWEL = {"rank": "rgb(188, 31, 85)", "cutoff": "rgb(91, 75, 224)", "target": "rgb(10, 123, 112)", "college": "rgb(209, 15, 42)",
         "compare": "rgb(242, 193, 78)", "dream": "rgb(142, 59, 217)"}
RANK = {"Marks se rank jaano": "rank", "Kis college ka kitna cut off?": "cutoff", "Dream seat ke liye kitne marks?": "target",
        "Apne score se colleges dekho": "college", "Do colleges, side by side": "compare", "Dream college kitna door?": "dream"}

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:400]}]" if info else ""), flush=True)

async def label(page):
    el = page.locator(tid("story-viewer") + " [aria-label]").first
    return (await el.get_attribute("aria-label")) or "" if await el.count() else ""

async def big(page):
    b = page.locator(S(tid("story-slide-big")))
    return (await b.inner_text()).strip() if await b.count() else None

async def gradients(page, sel):
    """Every background gradient drawn inside sel."""
    return await page.evaluate("""s => { const r = document.querySelector(s); if (!r) return [];
        return [r, ...r.querySelectorAll('*')].map(e => getComputedStyle(e).backgroundImage).filter(b => b && b.includes('gradient')); }""", sel)

async def box(page, sel):
    l = page.locator(sel).first
    return await l.bounding_box() if await l.count() else None

async def sign_in(ctx):
    async def jl(route):
        r = route.request
        if r.method != "GET" and "/api/jl/auth" not in r.url:
            blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
        else:
            await route.continue_()
    await ctx.route("**/api/jl/**", jl)
    page = await ctx.new_page()
    page.on("pageerror", lambda e: errs.append(str(e)))
    await page.goto(BASE)
    await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
    await page.fill(tid("entry-phone-input"), "9000004281")
    await page.fill(tid("entry-pin-input"), "4281")
    await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
    await page.click(tid("entry-continue-button"))
    await page.wait_for_selector(tid("home-stories"), timeout=90000)
    await asyncio.sleep(3)
    return page

async def open_story(page, sid):
    """Opens the story from its ring and waits for its live slides; returns the numbers the big number showed meanwhile."""
    name, seen = NAMES[sid], []
    CUR["sid"] = sid
    await page.locator(tid(f"story-ring-{sid}")).scroll_into_view_if_needed()
    await page.click(tid(f"story-ring-{sid}"))
    await page.wait_for_selector(tid(f"story-page-{sid}"), timeout=20000)
    t0 = time.time()
    while time.time() - t0 < 15:
        lab = await label(page)
        n = await big(page)
        if n is not None:
            seen.append(n)
        if lab.startswith(name + ": ") and lab != f"{name}: {name}" and lab != f"{name}: " and (n is None or len(seen) > 1 or time.time() - t0 > 1.5):
            break
        await asyncio.sleep(0.03)
    t1 = time.time()
    while time.time() - t1 < 0.9:  # the count runs 600 ms
        n = await big(page)
        if n is not None:
            seen.append(n)
        await asyncio.sleep(0.04)
    return seen

async def close(page):
    if await page.locator(tid("story-viewer")).count():
        await page.click(tid("story-close"))
    await page.wait_for_selector(tid("home-stories"), timeout=15000)
    await asyncio.sleep(0.8)

async def clear_of_buttons(page, tag, short=False):
    card, top, name = await box(page, JEWEL_ANY()), await box(page, tid("story-action")), await box(page, tid("story-name"))
    ok = bool(card and top and card["y"] + card["height"] <= top["y"] - 2 and card["x"] >= 0 and card["x"] + card["width"] <= W)
    if short and name and card:
        ok = ok and card["y"] >= name["y"] + name["height"]
    check(f"{tag}: the card stays clear of the buttons{' and the name' if short else ''}", ok, (card, top, name))

async def normal(b):
    ctx = await b.new_context(viewport={"width": W, "height": 844})
    page = await sign_in(ctx)
    counted = []
    for sid, name in NAMES.items():
        seen = await open_story(page, sid)
        lab = await label(page)
        title = lab[len(name) + 2:]
        m = re.match(r"^(\d+) ", title)
        if m:
            final = await big(page)
            check(f"{sid}: the big number ends on exactly the title's {m.group(1)}", final == m.group(1), (final, title))
            nums = [int(x) for x in seen if x and x.isdigit()]
            check(f"{sid}: it counts up, never down", nums == sorted(nums), nums[:20])
            counted.append(len(set(nums)) > 1)
        else:
            check(f"{sid}: no big number for a title without one", await big(page) is None, title)
        g = await gradients(page, S(tid("story-jewel")))
        check(f"{sid}: a jewel tile in the story's own colour", any(TILE[sid] in x for x in g), g[:3])
        w = await gradients(page, tid(f"story-page-{sid}"))
        check(f"{sid}: on its own deep world, not black", any(WORLD[sid] in x for x in w), w[:2])
        check(f"{sid}: two soft lights", await page.locator(tid(f"story-page-{sid}") + " " + tid("story-glow") + " circle").count() == 2)
        a1, a2 = await box(page, tid("story-action")), await box(page, tid("story-action-2"))
        check(f"{sid}: buttons 56 and 48 high", bool(a1 and a2 and abs(a1["height"] - 56) <= 1 and abs(a2["height"] - 48) <= 1), (a1, a2))
        await clear_of_buttons(page, f"{sid} hero")
        await page.screenshot(path=f"{OUT}/{sid}_hero_{W}.jpeg", quality=40)
        for _ in range(4):  # on to the Rank slide, the last
            lab = await label(page)
            if lab[len(name) + 2:] in RANK:
                break
            await page.mouse.click(W * 0.85, 844 * 0.4)
            await asyncio.sleep(0.8)
            if await page.locator(JEWEL_ANY()).count():
                await clear_of_buttons(page, f"{sid} slide")
        tool = RANK.get((await label(page))[len(name) + 2:])
        check(f"{sid}: reaches its Rank slide", tool is not None, await label(page))
        if tool:
            g = await gradients(page, S(tid(f"story-jewel-{tool}")))
            check(f"{sid}: the Rank slide is the {tool} tool's own jewel colour", any(JEWEL[tool] in x for x in g), g[:3])
            check(f"{sid}: with the diamond in its corner", await page.locator(S(tid(f"story-jewel-{tool}")) + " " + tid("story-gem")).count() == 1)
            await page.screenshot(path=f"{OUT}/{sid}_rank_{W}.jpeg", quality=40)
        await close(page)
    check("the big numbers count up from 0 (seen moving at least once)", any(counted), counted)
    await ctx.close()

async def short_phone(b):
    ctx = await b.new_context(viewport={"width": W, "height": 667})
    page = await sign_in(ctx)
    for sid in ("friends", "pyq", "chapters"):
        await open_story(page, sid)
        for k in range(4):
            if not await page.locator(tid(f"story-page-{sid}")).count():
                break
            if await page.locator(JEWEL_ANY()).count():
                await clear_of_buttons(page, f"667 high, {sid} slide {k + 1}", short=True)
            await page.screenshot(path=f"{OUT}/short_{sid}_{k}_{W}.jpeg", quality=40)
            lab = await label(page)
            if lab[len(NAMES[sid]) + 2:] in RANK:
                break
            await page.mouse.click(W * 0.85, 667 * 0.4)
            await asyncio.sleep(0.8)
        await close(page)
    await ctx.close()

async def calm(b):
    ctx = await b.new_context(viewport={"width": W, "height": 844}, reduced_motion="reduce")
    page = await sign_in(ctx)
    seen = await open_story(page, "pyq")
    lab = await label(page)
    await asyncio.sleep(2.5)
    still_here = await page.locator(tid("story-page-pyq")).count() == 1 and (await label(page)) == lab
    check("Reduce Motion: a slide still waits its full time (the viewer does not race ahead)", still_here and lab.startswith("JEE PYQs: "), (lab, await label(page)))
    m = re.match(r"^(\d+) ", lab[len("JEE PYQs") + 2:])
    nums = [x for x in seen if x]
    check("Reduce Motion: the number is already whole (no count)", bool(m) and nums and all(x == m.group(1) for x in nums), (lab, m and m.group(1), nums[:10]))
    running = await page.evaluate("""() => [...document.querySelectorAll('[data-testid="story-viewer"] *')]
        .filter(e => { const s = getComputedStyle(e); return s.animationName && s.animationName !== 'none' && s.animationPlayState !== 'paused'; }).length""")
    check("Reduce Motion: nothing runs in the viewer", running == 0, running)
    t = lambda: page.evaluate("""() => [...document.querySelectorAll('[data-testid="story-page-pyq"] [data-testid="story-glow"] > *')].map(e => getComputedStyle(e).transform).join('|')""")
    before = await t(); await asyncio.sleep(1.5); after = await t()
    check("Reduce Motion: the lights stay put", before == after, (before[:80], after[:80]))
    await close(page)
    await ctx.close()

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        await normal(b)
        await short_phone(b)
        await calm(b)
        check("no page errors", not errs, errs[:3])
        check("no website writes", not blocked, blocked)
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed: {BAD}")

asyncio.run(main())
