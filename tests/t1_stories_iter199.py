# T1 iteration 199: independent Stories QA (edge cases). QA learner READ-ONLY: every non-GET under /api/jl outside
# /auth is stopped (418); story taps (POST /api/app/stories/tap) are answered in the browser (never counted).
# Usage: python3 tests/t1_stories_iter199.py <mode> [W] [H]   modes: rail, walk, edge, rank, motion, edition, guest
import asyncio, json, os, sys, time
from playwright.async_api import async_playwright

BASE = [l.split("=", 1)[1].strip() for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
MODE = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 390; H = int(sys.argv[3]) if len(sys.argv) > 3 else 844
OUT = "/app/tests/out_t1_199"; os.makedirs(OUT, exist_ok=True)
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, errs, cons = [], [], [], [], []
IDS = ["friends", "pyq", "bitsat", "bloodline", "wingfire", "chapters", "comedk", "wb", "advanced"]

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:400]}]" if info != "" else ""), flush=True)

async def label(page):
    el = page.locator(tid("story-viewer") + " [aria-label]").first
    try: return (await el.get_attribute("aria-label", timeout=3000)) or ""
    except Exception: return "<none>"

async def setup(p, reduced=None, fake_now=None, sign_in=True):
    b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    ctx = await b.new_context(viewport={"width": W, "height": H}, reduced_motion=reduced or "no-preference")
    async def jl(route):
        r = route.request
        if r.method != "GET" and "/api/jl/auth" not in r.url:
            blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
        else: await route.continue_()
    await ctx.route("**/api/jl/**", jl)
    await ctx.route("**/api/app/stories/tap", lambda route: route.fulfill(status=204, body=""))
    if fake_now is not None:
        async def st(route):
            resp = await route.fetch(); d = await resp.json()
            n = fake_now(); E = 12 * 3600_000; I = int(5.5 * 3600_000)
            d["now"] = n; d["edition"] = (n + I) // E; d["next_at"] = (d["edition"] + 1) * E - I
            await route.fulfill(status=200, body=json.dumps(d), headers={"content-type": "application/json", "cache-control": "no-store"})
        await ctx.route("**/api/app/stories", st)
    page = await ctx.new_page()
    page.on("pageerror", lambda e: errs.append(str(e)[:200]))
    page.on("console", lambda m: cons.append(m.text[:200]) if m.type == "error" else None)
    await page.goto(BASE)
    if sign_in:
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "7004186276")
        await page.fill(tid("entry-pin-input"), "5524")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-screen"), timeout=60000)
        await asyncio.sleep(2)
    return b, page

async def wait_live(page, sid, tries=60):
    for _ in range(tries):
        if await page.locator(tid("story-action")).count() and await page.locator(tid(f"story-page-{sid}") + " " + tid("story-slide")).count():
            return True
        await asyncio.sleep(0.25)
    return False

async def cur_story(page):
    n = await page.locator(tid("story-viewer") + " [data-testid^='story-page-']").all()
    lab = await label(page)
    return lab.split(":")[0]

async def slide_text(page):
    t = []
    for s in ["story-slide", "story-action", "story-action-2", "story-name"]:
        loc = page.locator(tid("story-viewer") + " " + tid(s))
        for k in range(await loc.count()):
            try:
                if await loc.nth(k).is_visible(): t.append(await loc.nth(k).inner_text())
            except Exception: pass
    return " | ".join(t)

async def rail(page):
    rail = page.locator(tid("home-stories"))
    bb = await rail.bounding_box()
    check("rail visible", bb is not None and bb["height"] > 80, bb)
    rings = [await page.locator(tid(f"story-ring-{s}")).bounding_box() for s in IDS]
    check("nine rings in DOM", all(rings), [s for s, r in zip(IDS, rings) if not r])
    clipped = await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="story-ring-"]')].filter(e=>!/-new$/.test(e.dataset.testid)).map(e => {
        const t = [...e.querySelectorAll('div[dir], div')].reverse().find(d => d.children.length===0 && d.textContent.trim());
        return t ? {id:e.dataset.testid, text:t.textContent, over: t.scrollHeight > t.clientHeight+1 || t.scrollWidth > t.clientWidth+1} : null }).filter(x=>x && x.over)""")
    check("ring labels not clipped", not clipped, clipped)
    # scroll
    sw = await page.evaluate("""() => { const r=document.querySelector('[data-testid="home-stories"]'); const s=[...r.querySelectorAll('div')].find(d=>d.scrollWidth>d.clientWidth+5 && getComputedStyle(d).overflowX!='visible') || r; return {sw:s.scrollWidth, cw:s.clientWidth} }""")
    await page.mouse.move(W / 2, bb["y"] + 40); await page.mouse.wheel(600, 0); await asyncio.sleep(0.6)
    after = await page.locator(tid("story-ring-advanced")).bounding_box()
    check("rail scrolls horizontally (last ring reachable)", after and after["x"] + after["width"] <= W + 1, {"sw": sw, "adv": after})
    # overlap with whatever sits below the rail
    below = await page.evaluate("""(bottom) => { const r=document.querySelector('[data-testid="home-stories"]').getBoundingClientRect();
        return [...document.querySelectorAll('[data-testid^="home-"]')].filter(e=>e.dataset.testid!=='home-stories' && e.dataset.testid!=='home-screen' && !e.closest('[data-testid="home-stories"]') && !e.contains(document.querySelector('[data-testid="home-stories"]'))).map(e=>({id:e.dataset.testid,b:e.getBoundingClientRect()}))
          .filter(x=>x.b.height>0 && x.b.top < r.bottom-1 && x.b.bottom > r.top+1 && x.b.left < r.right && x.b.right > r.left).map(x=>x.id+":"+Math.round(x.b.top)) }""", 0)
    check("nothing overlaps the rail", not below, below)
    await page.mouse.wheel(-1200, 0); await asyncio.sleep(0.4)
    await page.screenshot(path=f"{OUT}/home_rail_{W}x{H}.jpeg", quality=40)

async def walk(page):
    # Every story, every slide: two buttons, no 'predictor', safe area (bars/close not under each other, buttons on screen)
    await page.click(tid("story-ring-friends")); await page.wait_for_selector(tid("story-viewer"), timeout=20000)
    seen_names, slides, problems, last = [], 0, [], None
    t0 = time.time()
    while time.time() - t0 < 240:
        if not await page.locator(tid("story-viewer")).count():
            break
        name = await cur_story(page)
        sid = None
        for s in IDS:
            if await page.locator(tid(f"story-page-{s}")).count() and await page.locator(tid(f"story-page-{s}")).bounding_box() and (await page.locator(tid(f"story-page-{s}")).bounding_box())["x"] == 0:
                sid = s
        await wait_live(page, sid or "friends", 20)
        txt = await slide_text(page)
        key = (name, txt)
        if key == last:
            await asyncio.sleep(0.3)
        else:
            last = key; slides += 1
            if name not in seen_names: seen_names.append(name)
            a1, a2 = page.locator(tid("story-action")), page.locator(tid("story-action-2"))
            if await a1.count() != 1 or await a2.count() != 1: problems.append(f"{name}: buttons {await a1.count()}/{await a2.count()} '{txt[:60]}'")
            if "predictor" in txt.lower(): problems.append(f"{name}: predictor in '{txt}'")
            for b_ in (a1, a2):
                if await b_.count():
                    bb = await b_.bounding_box()
                    if bb and (bb["y"] + bb["height"] > H or bb["height"] < 44): problems.append(f"{name}: button off-screen/small {bb}")
            cb = await page.locator(tid("story-close")).bounding_box()
            sb = await page.locator(tid("story-viewer") + " " + tid("story-slide")).first.bounding_box() if await page.locator(tid("story-viewer") + " " + tid("story-slide")).count() else None
            # slide content top must start below the close button
            vis = await page.evaluate("""() => { const c=document.querySelector('[data-testid="story-close"]').getBoundingClientRect();
               const pg=[...document.querySelectorAll('[data-testid^="story-page-"]')].find(e=>Math.abs(e.getBoundingClientRect().left)<2);
               if(!pg) return null; const s=pg.querySelector('[data-testid="story-slide"]'); if(!s) return null;
               const hits=[...s.querySelectorAll('div')].filter(d=>d.children.length===0 && d.textContent.trim()).map(d=>d.getBoundingClientRect()).filter(r=>r.height>0 && r.top < c.bottom && r.right > c.left && r.bottom > c.top);
               const foot=document.querySelector('[data-testid="story-action"]'); const f=foot?foot.getBoundingClientRect().top:9999;
               const under=[...s.querySelectorAll('div')].filter(d=>d.children.length===0 && d.textContent.trim()).map(d=>({t:d.textContent.slice(0,30),r:d.getBoundingClientRect()})).filter(x=>x.r.height>0 && x.r.bottom > f+2 && x.r.top < 9000).map(x=>x.t);
               return {closeHits:hits.length, underButtons:under} }""")
            if vis and (vis["closeHits"] or vis["underButtons"]): problems.append(f"{name}/{txt[:30]}: {vis}")
            print(f"  slide {slides}: {name} :: {txt[:140]}", flush=True)
            if slides in (1, 5, 30): await page.screenshot(path=f"{OUT}/walk_{W}x{H}_{slides}.jpeg", quality=40)
        await page.mouse.click(W * 0.85, H * 0.45); await asyncio.sleep(0.9)
    check("walk visited all nine stories in order", len(seen_names) == 9, seen_names)
    check("walk: last story's last slide closes viewer", await page.locator(tid("story-viewer")).count() == 0 and await page.locator(tid("home-screen")).count() > 0)
    check("walk: every slide two buttons, no predictor, nothing under close/buttons", not problems, problems)
    seen_rings = [s for s in IDS if await page.locator(tid(f"story-ring-{s}-new")).count() == 0]
    check("all rings grey after viewing", len(seen_rings) == 9, seen_rings)

async def edge(page):
    # quick double tap on a ring, then close -> Home (not a second viewer)
    r = page.locator(tid("story-ring-pyq"))
    await r.click(); await r.click(force=True, timeout=2000) if await r.count() else None
    await page.wait_for_selector(tid("story-viewer"), timeout=20000); await asyncio.sleep(1)
    check("double tap: one viewer", await page.locator(tid("story-viewer")).count() == 1, await page.locator(tid("story-viewer")).count())
    await page.click(tid("story-close")); await asyncio.sleep(1.5)
    check("double tap: one close back to Home", await page.locator(tid("story-viewer")).count() == 0 and await page.locator(tid("home-screen")).is_visible(), page.url)
    # double tap on close + double tap right
    await page.click(tid("story-ring-bitsat")); await page.wait_for_selector(tid("story-viewer")); await wait_live(page, "bitsat")
    await page.mouse.dblclick(W * 0.85, H * 0.45); await asyncio.sleep(1)
    check("dblclick right still in viewer", await page.locator(tid("story-viewer")).count() == 1, await label(page))
    await page.dblclick(tid("story-close")); await asyncio.sleep(1.5)
    check("double tap close: Home, app not left", await page.locator(tid("home-screen")).count() > 0 and BASE in page.url, page.url)
    # browser back from viewer
    await page.click(tid("story-ring-wingfire")); await page.wait_for_selector(tid("story-viewer")); await asyncio.sleep(1)
    await page.go_back(); await asyncio.sleep(1.5)
    check("browser back closes viewer -> Home", await page.locator(tid("story-viewer")).count() == 0 and await page.locator(tid("home-screen")).is_visible(), page.url)
    await page.go_forward(); await asyncio.sleep(2)
    print("  after forward:", page.url, await page.locator(tid("story-viewer")).count(), await label(page))
    if await page.locator(tid("story-viewer")).count():
        await page.click(tid("story-close")); await asyncio.sleep(1.5)
    # direct URL
    await page.goto(f"{BASE}/stories/chapters"); await page.wait_for_selector(tid("story-viewer"), timeout=60000); await wait_live(page, "chapters")
    check("direct URL opens Chapter-wise", (await label(page)).startswith("Chapter-wise"), await label(page))
    await page.click(tid("story-close")); await asyncio.sleep(2)
    check("direct URL close -> Home", await page.locator(tid("home-screen")).count() > 0 and await page.locator(tid("story-viewer")).count() == 0, page.url)
    # unknown id
    await page.goto(f"{BASE}/stories/doesnotexist"); await asyncio.sleep(6)
    print("  unknown id:", page.url, "viewer:", await page.locator(tid("story-viewer")).count(), "label:", await label(page))
    await page.screenshot(path=f"{OUT}/unknown_{W}x{H}.jpeg", quality=40)
    check("unknown id does not open a real story silently", not (await label(page)).startswith("Friends"), await label(page))
    # quick open right after load (late data)
    await page.goto(BASE); await page.wait_for_selector(tid("story-ring-bloodline"), timeout=60000)
    await page.click(tid("story-ring-bloodline"))
    labs = []
    for _ in range(24):
        labs.append((await label(page))[:50]); await asyncio.sleep(0.25)
    bars = await page.locator(tid("story-page-bloodline") + " [data-testid^='story-bar-']").count()
    print("  late data labels:", labs[:3], "...", labs[-2:], "bars", bars)
    uniq = []
    [uniq.append(l) for l in labs if not uniq or uniq[-1] != l]
    check("late data: no going back to an earlier slide", len(uniq) <= 3, uniq)

async def selected_tool(page):
    return await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="rank-tool-"]')].filter(e=>/^rank-tool-[a-z]+$/.test(e.dataset.testid) && e.getAttribute('aria-selected')==='true' && e.offsetParent).map(e=>e.dataset.testid)""")

async def rank(page):
    await page.click(tid("tab-rank")); await asyncio.sleep(3)
    before = await selected_tool(page)
    inputs_before = await page.evaluate("() => JSON.stringify(Object.keys(localStorage).filter(k=>/rank/i.test(k)).map(k=>[k,localStorage.getItem(k).slice(0,200)]))")
    print("  rank before:", before)
    await page.click(tid("tab-index")); await page.wait_for_selector(tid("home-screen")); await asyncio.sleep(1)
    found = None
    for sid in ["bitsat", "pyq", "friends", "comedk"]:
        await page.click(tid(f"story-ring-{sid}")); await page.wait_for_selector(tid("story-viewer")); await wait_live(page, sid)
        b2 = page.locator(tid("story-action-2"))
        lab2 = await b2.inner_text() if await b2.count() else ""
        print(f"  {sid} action-2: {lab2}")
        if await b2.count():
            await b2.click(); found = sid; break
    await asyncio.sleep(3)
    check("Rank button: viewer gone", await page.locator(tid("story-viewer")).count() == 0, page.url)
    during = await selected_tool(page)
    print("  rank via story:", page.url, during)
    check("Rank button: rank tab on a tool", bool(during) and "/rank" in page.url, (page.url, during))
    await page.screenshot(path=f"{OUT}/rank_from_story_{W}x{H}.jpeg", quality=40)
    await page.click(tid("tab-index")); await asyncio.sleep(1.5)
    await page.click(tid("tab-rank")); await asyncio.sleep(2.5)
    after = await selected_tool(page)
    check("direct Rank tab tap gives back earlier tool", after == before, (before, during, after))
    inputs_after = await page.evaluate("() => JSON.stringify(Object.keys(localStorage).filter(k=>/rank/i.test(k)).map(k=>[k,localStorage.getItem(k).slice(0,200)]))")
    check("saved Rank inputs not overwritten", inputs_before == inputs_after, (inputs_before[:300], inputs_after[:300]))
    # browser back after Rank button: should not reopen the viewer
    await page.click(tid("tab-index")); await asyncio.sleep(1)
    await page.click(tid("story-ring-pyq")); await page.wait_for_selector(tid("story-viewer")); await wait_live(page, "pyq")
    await page.click(tid("story-action-2")); await asyncio.sleep(2.5)
    await page.go_back(); await asyncio.sleep(2)
    print("  back after rank button:", page.url, "viewer", await page.locator(tid("story-viewer")).count())
    check("browser back after story Rank button: not back into viewer", await page.locator(tid("story-viewer")).count() == 0, page.url)

async def motion(page):
    await page.click(tid("story-ring-pyq")); await page.wait_for_selector(tid("story-viewer")); await wait_live(page, "pyq")
    a = await label(page); await asyncio.sleep(3)
    b = await label(page); await asyncio.sleep(3.5)
    c = await label(page)
    check("reduce motion: same slide after 3 s", a == b, (a, b))
    check("reduce motion: moved on after ~6.5 s (timer runs)", c != a and c.startswith("JEE PYQs"), (a, c))
    await asyncio.sleep(8)
    d = await label(page)
    check("reduce motion: still JEE PYQs/next story, not raced to the end", await page.locator(tid("story-viewer")).count() == 1, d)
    await page.mouse.click(W * 0.85, H * 0.45); await asyncio.sleep(0.8)
    check("reduce motion: tap right works", await label(page) != d, await label(page))

async def edition(page):
    # The server says it is 20 s before 12:00/00:00 IST: rings light up again at the boundary; an open viewer stays put.
    await asyncio.sleep(1)
    await page.click(tid("story-ring-friends")); await page.wait_for_selector(tid("story-viewer")); await asyncio.sleep(1)
    await page.click(tid("story-close")); await asyncio.sleep(1)
    check("edition: friends grey before boundary", await page.locator(tid("story-ring-friends-new")).count() == 0)
    await page.click(tid("story-ring-pyq")); await page.wait_for_selector(tid("story-viewer")); await wait_live(page, "pyq")
    await asyncio.sleep(1.2)
    act = lambda: page.locator(tid("story-page-pyq")).inner_text()
    a = await act() + " || " + await page.locator(tid("story-action")).inner_text() + " / " + await page.locator(tid("story-action-2")).inner_text()
    bars_a = await page.locator(tid("story-page-pyq") + " [data-testid^='story-bar-']").count()
    await page.mouse.move(W / 2, H * 0.45); await page.mouse.down()
    await asyncio.sleep(24)  # cross the boundary while holding
    b = await act() + " || " + await page.locator(tid("story-action")).inner_text() + " / " + await page.locator(tid("story-action-2")).inner_text()
    bars_b = await page.locator(tid("story-page-pyq") + " [data-testid^='story-bar-']").count()
    await page.mouse.up(); await asyncio.sleep(0.5)
    check("edition: viewer frozen across boundary", a == b and bars_a == bars_b, (a, b, bars_a, bars_b))
    await page.click(tid("story-close")); await asyncio.sleep(2)
    check("edition: rings lit again after boundary", await page.locator(tid("story-ring-friends-new")).count() == 1 and await page.locator(tid("story-ring-pyq-new")).count() == 1)

async def main():
    async with async_playwright() as p:
        if MODE == "edition":
            E = 12 * 3600_000; I = int(5.5 * 3600_000); real0 = time.time() * 1000
            nb = ((int(real0) + I) // E + 1) * E - I
            shift = nb - 20_000 - real0
            b, page = await setup(p, fake_now=lambda: int(time.time() * 1000 + shift))
        elif MODE == "guest":
            b, page = await setup(p, sign_in=False)
            await page.wait_for_selector(tid("entry-screen"), timeout=60000)
            await page.goto(f"{BASE}/stories/pyq"); await asyncio.sleep(6)
            print("  guest/direct story url:", page.url, "viewer", await page.locator(tid("story-viewer")).count())
            await page.screenshot(path=f"{OUT}/guest_story_{W}x{H}.jpeg", quality=40)
        else:
            b, page = await setup(p, reduced="reduce" if MODE == "motion" else None)
        if MODE != "guest":
            await {"rail": rail, "walk": walk, "edge": edge, "rank": rank, "motion": motion, "edition": edition}[MODE](page)
        await b.close()
    check("no page errors", not errs, errs[:5])
    print("console errors:", cons[:6])
    print("blocked writes:", blocked)
    print(f"RESULT {MODE} {W}x{H}: {len(OK)} pass, {len(BAD)} fail: {BAD}")

asyncio.run(main())
