# T1 iter194: Stories 2.0 independent edge checks. TEST A (9000004281), read-only (every non-GET /api/jl outside /auth
# is stopped and listed). Usage: python3 tests/t1_iter194_stories_edges.py <width> <height> main|rm
import asyncio, json, os, re, sys, time
from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qs, urlparse
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W, H, MODE = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
EDITION_S, IST_S = 12 * 3600, 19800
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, errs, arts = [], [], [], [], []
ORDER = ["friends", "pyq", "bitsat", "bloodline", "wingfire", "chapters", "comedk", "wb", "advanced"]
NAMES = {"friends": "Friends", "pyq": "JEE PYQs", "bitsat": "BITSAT", "bloodline": "Bloodline", "wingfire": "Wing Fire",
         "chapters": "Chapter-wise", "comedk": "COMEDK Mocks", "wb": "WB Mocks", "advanced": "JEE Advanced Mock"}
RANK_TITLES = ["Marks se rank jaano", "Kis college ka kitna cut off?", "Dream seat ke liye kitne marks?",
               "Apne score se colleges dekho", "Do colleges, side by side", "Dream college kitna door?"]

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:260]}]" if info else ""), flush=True)

def edition_of(ms): return (ms // 1000 + IST_S) // EDITION_S

async def label(page):
    el = page.locator(tid("story-viewer") + " [aria-label]").first
    return ((await el.get_attribute("aria-label")) or "") if await el.count() else ""

async def gone(page): return await page.locator(tid("story-viewer")).count() == 0

async def box(page, sel):
    loc = page.locator(sel)
    for i in range(await loc.count()):
        b = await loc.nth(i).bounding_box()
        if b and b["width"] > 0 and 0 <= b["x"] < W:  # the one in front (cube neighbours sit off-screen)
            return b
    return None

async def rank_keys(page):
    return await page.evaluate("() => Object.fromEntries(Object.keys(localStorage).filter(k => k.startsWith('rank.')).sort().map(k => [k, localStorage.getItem(k)]))")

async def open_story(page, sid):
    await page.locator(tid(f"story-ring-{sid}")).scroll_into_view_if_needed()
    await page.click(tid(f"story-ring-{sid}"))
    await page.wait_for_selector(tid(f"story-page-{sid}"), timeout=20000)
    t0 = time.time()
    while time.time() - t0 < 10:
        lab = await label(page)
        if lab.startswith(NAMES[sid] + ": ") and len(lab) > len(NAMES[sid]) + 2: break
        await asyncio.sleep(0.1)
    return time.time() - t0

async def home(page):
    await page.goto(BASE)
    await page.wait_for_selector(tid("home-stories"), timeout=90000)
    await asyncio.sleep(2.5)

async def main_mode(page):
    # Row
    ids = await page.eval_on_selector_all("[data-testid^='story-ring-']", "els => els.map(e => e.getAttribute('data-testid').slice(11)).filter(x => !x.includes('-'))")
    check("row: nine rings in owner order", ids == ORDER, ids)
    rb = await page.locator(tid("home-stories")).bounding_box()
    print("row height", rb and rb["height"])
    for sid in ORDER[6:]:
        txt = await page.locator(tid(f"story-ring-{sid}")).inner_text()
        check(f"row: {sid} has JALDI badge", "JALDI" in txt.upper(), txt)
    s0 = await rank_keys(page)
    print("saved rank keys:", list(s0))
    # Every live story: slides, buttons, overlap on this viewport
    for sid in ORDER[:6]:
        await open_story(page, sid)
        seen, overlaps = [], []
        for _ in range(5):
            lab = await label(page)
            if not lab.startswith(NAMES[sid] + ": "): break
            title = lab.split(": ", 1)[1]
            if seen and seen[-1] == title: await asyncio.sleep(0.3); continue
            seen.append(title)
            pg = tid(f"story-page-{sid}")
            jb = await box(page, f"{pg} [data-testid^='story-jewel']")
            a1, a2 = await box(page, tid("story-action")), await box(page, tid("story-action-2"))
            if not (a1 and a2): overlaps.append(f"missing button on '{title}'")
            elif jb and jb["y"] + jb["height"] > a1["y"] + 1: overlaps.append(f"'{title}' jewel bottom {jb['y']+jb['height']:.0f} > button top {a1['y']:.0f}")
            if a1 and a1["height"] < 55: overlaps.append(f"top btn h={a1['height']}")
            if a2 and a2["height"] < 47: overlaps.append(f"2nd btn h={a2['height']}")
            if title in RANK_TITLES: break
            await page.mouse.click(W * 0.85, H * 0.35); await asyncio.sleep(0.8)
        check(f"{sid}: 2-4 slides, last = Rank slide", 2 <= len(seen) <= 4 and seen[-1] in RANK_TITLES, seen)
        check(f"{sid}: both buttons, no jewel/button overlap at {W}x{H}", not overlaps, overlaps)
        if not await gone(page): await page.click(tid("story-close")); await asyncio.sleep(0.6)
    # BITSAT Rank button from hero -> exam=bitsat; saved inputs untouched
    await open_story(page, "bitsat")
    words2 = (await page.locator(tid("story-action-2")).first.inner_text()).strip()
    await page.click(tid("story-action-2"))
    await page.wait_for_selector(tid("rank-screen"), timeout=30000); await asyncio.sleep(2.5)
    q = parse_qs(urlparse(page.url).query)
    check("bitsat hero 2nd button -> Rank with tool & exam=bitsat", await gone(page) and q.get("exam") == ["bitsat"] and q.get("tool"), (words2, page.url))
    s1 = await rank_keys(page)
    check("saved Rank inputs unchanged after story open", s1 == s0, (s0, s1))
    # Advanced coming-soon
    await home(page)
    arts.clear()
    await open_story(page, "advanced")
    pg = tid("story-page-advanced")
    await asyncio.sleep(1.5)
    pill = (await page.locator(f"{pg} {tid('story-soon-pill')}").inner_text()).strip()
    exam = (await page.locator(f"{pg} {tid('story-soon-exam')}").inner_text()).strip()
    ist_today = (datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)).date()
    want = (datetime(2027, 5, 23).date() - ist_today).days
    days = (await page.locator(f"{pg} {tid('story-soon-days')}").inner_text()).strip() if await page.locator(f"{pg} {tid('story-soon-days')}").count() else ""
    check("advanced: pill / exam / state-days", pill == "IT'S COMING SOON" and exam == "JEE ADVANCED" and await page.locator(f"{pg} {tid('story-soon-state-days')}").count() == 1, (pill, exam))
    check(f"advanced: exact days left = {want}", days == str(want), days)
    check("advanced: scene present", await page.locator(f"{pg} {tid('story-soon-scene')}").count() == 1)
    nat = await page.evaluate("""() => { const im = [...document.querySelectorAll('[data-testid="story-page-advanced"] img')]; return im.map(i => [i.naturalWidth, i.naturalHeight, i.src.split('/api/')[1]]) }""")
    check("advanced: picture 800x600 from /api/app/stories/art/advanced?v=", any(n[0] == 800 and n[1] == 600 and n[2].startswith("app/stories/art/advanced?v=") for n in nat), (nat, arts))
    b1, b2 = (await page.locator(tid("story-action")).inner_text()).strip(), (await page.locator(tid("story-action-2")).inner_text()).strip()
    check("advanced: two different Rank buttons", b1 and b2 and b1 != b2, (b1, b2))
    await page.click(tid("story-action"))
    await page.wait_for_selector(tid("rank-screen"), timeout=30000); await asyncio.sleep(2)
    q1 = parse_qs(urlparse(page.url).query)
    check("advanced top button -> Rank exam=adv", q1.get("exam") == ["adv"], page.url)
    # Normal Rank tab open: own saved choice
    await home(page)
    tab = page.get_by_role("tab", name=re.compile("Rank", re.I))
    if await tab.count(): await tab.first.click()
    else: await page.goto(BASE + "/rank")
    await page.wait_for_selector(tid("rank-screen"), timeout=30000); await asyncio.sleep(2)
    check("normal Rank tab open has no story params", "exam=" not in page.url, page.url)
    s2 = await rank_keys(page)
    check("saved Rank inputs still unchanged at the end", s2 == s0, (s0, s2))

async def rm_mode(page):
    # Reduce Motion: slide timing, numbers still, no CSS animations
    t_open = await open_story(page, "pyq")
    lab0 = await label(page); t0 = time.time()
    big = page.locator(f"{tid('story-page-pyq')} {tid('story-slide-big')}")
    v1 = (await big.first.inner_text()).strip() if await big.count() else ""
    await asyncio.sleep(0.25)
    v2 = (await big.first.inner_text()).strip() if await big.count() else ""
    check("RM: big number final at once", v1 == v2 and (not v1 or v1 in lab0), (v1, v2, lab0))
    anims = await page.evaluate("() => document.getAnimations().filter(a => a.playState === 'running' && document.querySelector('[data-testid=story-viewer]')?.contains(a.effect?.target)).map(a => a.animationName || a.constructor.name)")
    check("RM: no running CSS animations in viewer", not anims, anims)
    while await label(page) == lab0 and time.time() - t0 < 9: await asyncio.sleep(0.1)
    dt = time.time() - t0
    check("RM: first slide waits ~5 s", 4.3 <= dt <= 6.5, f"{dt:.2f}s ({lab0} -> {await label(page)})")
    # Hold pauses
    lab1 = await label(page)
    await page.mouse.move(W * 0.5, H * 0.35); await page.mouse.down(); await asyncio.sleep(6.5)
    lab_h = await label(page); await page.mouse.up(); await asyncio.sleep(0.4)
    check("hold pauses the slide", lab_h == lab1, (lab1, lab_h))
    # Tap left goes back
    await page.mouse.click(W * 0.12, H * 0.35); await asyncio.sleep(0.8)
    check("tap left goes back one slide", await label(page) == lab0, (lab0, await label(page)))
    # Swipe down closes
    await page.mouse.move(W * 0.5, H * 0.3); await page.mouse.down()
    for k in range(1, 12): await page.mouse.move(W * 0.5, H * 0.3 + k * 30); await asyncio.sleep(0.02)
    await page.mouse.up(); await asyncio.sleep(1.2)
    check("swipe down closes", await gone(page))
    # Past the last story closes (advanced is last, one slide)
    await open_story(page, "advanced")
    await asyncio.sleep(3.5)
    mid = not await gone(page)
    await asyncio.sleep(3)
    check("RM: last story stays ~5 s then viewer closes", mid and await gone(page), mid)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H}, reduced_motion="reduce" if MODE == "rm" else "no-preference")
        real = int(time.time() * 1000)
        shift = ((edition_of(real) * EDITION_S - IST_S + EDITION_S // 2) * 1000) - real
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
            else: await route.continue_()
        async def stories(route):
            resp = await route.fetch(); body = await resp.json()
            now = int(time.time() * 1000) + shift; e = edition_of(now)
            body.update(now=now, edition=e, next_at=((e + 1) * EDITION_S - IST_S) * 1000)
            await route.fulfill(status=200, json=body, headers={"cache-control": "no-store"})
        await ctx.route("**/api/jl/**", jl)
        await ctx.route("**/api/app/stories", stories)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.on("request", lambda r: arts.append(r.url.split("/api/")[1]) if "/stories/art/" in r.url else None)
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281"); await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-stories"), timeout=90000); await asyncio.sleep(3)
        try:
            await (main_mode(page) if MODE == "main" else rm_mode(page))
        except Exception as e:
            check("run finished without exception", False, e)
            await page.screenshot(path=f"/tmp/t1_194_{MODE}_{W}.png")
        check("no page errors", not errs, errs[:3])
        check("no non-GET /api/jl outside auth", not blocked, blocked[:5])
        print(f"RESULT {MODE} {W}x{H}: {len(OK)} passed, {len(BAD)} failed: {BAD}")
        await b.close()

asyncio.run(main())
