# T1 iteration 192: fresh, independent browser checks of Home's Stories (rail, viewer gestures, deep links, 340 layout).
# TEST A (9000004281) only. SAFETY: every non-GET under /api/jl outside /auth is answered 418 and listed. Never starts a
# paper (stops at set-detail-screen), never saves the owner config.  Usage: python3 t1_stories_iter192.py [width] [part]
import asyncio, os, sys, re
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
PART = sys.argv[2] if len(sys.argv) > 2 else "all"
H = 844
OUT = "/tmp/t1_st192"
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, errs, reqs = [], [], [], [], []
ORDER = ["friends", "pyq", "bitsat", "bloodline", "wingfire", "chapters", "comedk", "wb", "advanced"]

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:240]}]" if info != "" else ""), flush=True)

async def label(page):
    el = page.locator(tid("story-viewer") + " [aria-label]").first
    try:
        return (await el.get_attribute("aria-label", timeout=2000)) or ""
    except Exception:
        return ""

async def wait_label(page, pred, t=15):
    for _ in range(int(t * 4)):
        lab = await label(page)
        if pred(lab):
            return lab
        await asyncio.sleep(0.25)
    return await label(page)

async def live_ready(page, name):
    return await wait_label(page, lambda l: l.startswith(name + ": ") and l not in (f"{name}: ", f"{name}: {name}"), 20)

async def bar_scale(page, sid, k):
    return await page.evaluate("""([sid,k]) => { const b = document.querySelector(`[data-testid="story-page-${sid}"] [data-testid="story-bar-${k}"]`);
      if (!b || !b.firstElementChild) return -1; const t = getComputedStyle(b.firstElementChild).transform;
      if (!t || t === 'none') return 1; const m = t.match(/matrix\\(([^,]+)/); return m ? parseFloat(m[1]) : -2; }""", [sid, k])

async def home(page):
    await page.goto(BASE)
    await page.wait_for_selector(tid("home-stories"), timeout=60000)
    await asyncio.sleep(1.5)

async def open_ring(page, sid):
    await page.click(tid(f"story-ring-{sid}"))
    await page.wait_for_selector(tid(f"story-page-{sid}"), timeout=20000)

async def swipe(page, dx, dy=0):
    x0, y0 = W / 2, H / 2
    await page.mouse.move(x0, y0); await page.mouse.down()
    for i in range(1, 11):
        await page.mouse.move(x0 + dx * i / 10, y0 + dy * i / 10); await asyncio.sleep(0.02)
    await page.mouse.up()
    await asyncio.sleep(1.0)

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H})
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('/api/')[1][:90]}"); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errs.append(str(e)[:200]))
        page.on("console", lambda m: errs.append("console: " + m.text[:200]) if m.type == "error" and ("Maximum update" in m.text or "Too many re-renders" in m.text) else None)
        page.on("request", lambda r: reqs.append(r.url) if "catalogue" in r.url else None)
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281")
        await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-screen"), timeout=60000)
        await asyncio.sleep(2.5)

        if PART == "fallback":
            async def slow(route):
                await asyncio.sleep(6); await route.continue_()
            await ctx.route("**/api/jl/pyq/**", lambda r: r.abort())
            await ctx.route("**/api/jl/exam-navigation/bitsat/**", slow)
            await page.goto(f"{BASE}/stories/pyq")
            await page.wait_for_selector(tid("story-page-pyq"), timeout=30000)
            lab = await wait_label(page, lambda l: l == "JEE PYQs: JEE PYQs", 8)
            txt = await page.locator(tid("story-action")).inner_text() if await page.locator(tid("story-action")).count() else ""
            check("FB1 pyq read fails -> plain slide 'JEE PYQs kholo'", lab == "JEE PYQs: JEE PYQs" and "JEE PYQs kholo" in txt, (lab, txt))
            await page.click(tid("story-action")); await asyncio.sleep(2)
            check("FB2 plain button opens /pyq", "/pyq" in page.url, page.url)
            await page.goto(f"{BASE}/stories/bitsat")
            await page.wait_for_selector(tid("story-page-bitsat"), timeout=30000)
            await asyncio.sleep(1.2)
            w1 = await page.locator(tid("story-waiting")).count()
            lab = await wait_label(page, lambda l: l == "BITSAT: BITSAT", 4)
            check("FB3 slow read: waiting first, plain slide after ~2.5s", w1 == 1 and lab == "BITSAT: BITSAT", (w1, lab))
            lab2 = await wait_label(page, lambda l: "full mocks" in l, 10)
            print("INFO bitsat after slow data arrives:", lab2)
            await page.screenshot(path=f"{OUT}/fallback_{W}.jpeg", quality=40)
            print(f"BLOCKED writes: {blocked}  ERRORS: {errs[:3]}")
            print(f"\nRESULT {W}: {len(OK)} passed, {len(BAD)} failed: {BAD}")
            await b.close(); return

        if PART == "extra":
            # X1 baseline: Home -> Rapid tab -> browser Back
            await page.click(tid("tab-rapid")); await asyncio.sleep(2)
            await page.go_back(); await asyncio.sleep(2)
            print("INFO baseline Home->tab-rapid->Back url:", page.url)
            await home(page)
            # X2 Rapid Fire kholo -> arena tab
            await open_ring(page, "friends"); await live_ready(page, "Friends")
            await page.click(tid("story-action")); await asyncio.sleep(2.5)
            arena_on = await page.locator(tid("arena-tab-arena") + '[aria-selected="true"]').count()
            check("X2 Rapid Fire kholo -> rapid, viewer gone", "/rapid" in page.url and await page.locator(tid("story-viewer")).count() == 0, (page.url, arena_on))
            print("INFO arena tab selected:", arena_on, "gang visible:", await page.locator(tid("arena-gang")).count())
            # X3 back to Home via Rapid's own HOME tab; viewer must not reappear
            await asyncio.sleep(1.5)
            if await page.locator(tid("rf-daily-popup-backdrop")).count():
                print("INFO rf daily popup shown over Rapid after story button")
                await page.click(tid("rf-daily-popup-backdrop"), force=True); await asyncio.sleep(1)
            try:
                cnt = await page.locator(tid("arena-tab-home")).count()
                print("INFO arena-tab-home count", cnt)
                await page.locator(tid("arena-tab-home") + ":visible").first.click(force=True, timeout=8000); await asyncio.sleep(2)
            except Exception as e:
                print("INFO X3 could not click arena home:", str(e)[:120]); await page.screenshot(path=f"{OUT}/x3_{W}.jpeg", quality=40)
            if True:
                check("X3 Rapid HOME tab -> Home, no viewer", await page.locator(tid("story-viewer")).count() == 0 and await page.locator(tid("home-stories")).count() > 0, page.url)
            # X4 double tap on a ring opens one viewer
            await home(page)
            await page.locator(tid("story-ring-wingfire")).dblclick(); await asyncio.sleep(1.5)
            await page.click(tid("story-close")); await asyncio.sleep(1.5)
            check("X4 double-tap ring then close -> Home (no 2nd viewer underneath)", await page.locator(tid("story-viewer")).count() == 0 and await page.locator(tid("home-stories")).count() > 0, page.url)
            # X5 Escape closes
            await open_ring(page, "chapters"); await asyncio.sleep(1)
            await page.keyboard.press("Escape"); await asyncio.sleep(1.2)
            check("X5 Escape closes", await page.locator(tid("story-viewer")).count() == 0, page.url)
            # X6 deep link /stories/<id> cold, close -> Home
            await page.goto(f"{BASE}/stories/wb"); await page.wait_for_selector(tid("story-page-wb"), timeout=30000)
            await page.click(tid("story-close")); await asyncio.sleep(2)
            check("X6 cold deep link close -> Home", await page.locator(tid("home-stories")).count() > 0, page.url)
            # X7 unknown id
            await page.goto(f"{BASE}/stories/nope"); await asyncio.sleep(4)
            print("INFO /stories/nope shows:", await label(page))
            # X8 tracks
            for sid, nm in [("bloodline", "Bloodline"), ("wingfire", "Wing Fire")]:
                await home(page); await open_ring(page, sid); await live_ready(page, nm)
                await page.click(tid("story-action"))
                try:
                    await page.wait_for_selector(tid(f"s200-track-{sid}"), timeout=30000); ok = True
                except Exception:
                    ok = False
                check(f"X8 {sid} -> s200-track-{sid}", ok, page.url)
            # X9 rapid repeated taps right across all stories quickly (no errors, closes at end)
            await home(page); await open_ring(page, "friends"); await asyncio.sleep(3)
            for _ in range(40):
                if not await page.locator(tid("story-viewer")).count(): break
                await page.mouse.click(W * 0.85, H / 2); await asyncio.sleep(0.15)
            await asyncio.sleep(1)
            check("X9 fast tapping through all stories closes viewer", await page.locator(tid("story-viewer")).count() == 0, page.url)
            print(f"BLOCKED writes: {blocked}  ERRORS: {errs[:3]}")
            check("Z no page errors", not errs, errs[:3])
            print(f"\nRESULT {W}: {len(OK)} passed, {len(BAD)} failed: {BAD}")
            await b.close(); return

        # A. Rail
        rail = page.locator(tid("home-stories"))
        rb = await rail.bounding_box()
        gb = await page.locator(tid("home-greeting")).bounding_box()
        check("A1 rail under greeting", rb and gb and rb["y"] >= gb["y"] + gb["height"] - 1, (rb, gb))
        check("A2 rail height 114 (fixed; two-line names since iteration 192)", rb and abs(rb["height"] - 114) <= 1, rb and rb["height"])
        ids = await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="story-ring-"]')].map(e => e.dataset.testid).filter(t => !t.endsWith('-new'))""")
        check("A3 ring order", [i.replace("story-ring-", "") for i in ids] == ORDER, ids)
        names = [await page.locator(tid(f"story-ring-{i}")).inner_text() for i in ORDER]
        check("A4 ring names", all(e in n for n, e in zip(names, ["Friends", "JEE PYQs", "BITSAT", "Bloodline", "Wing Fire", "Chapter-wise", "COMEDK Mocks", "WB Mocks", "JEE Advanced Mock"])), names)
        news = [i for i in ORDER if await page.locator(tid(f"story-ring-{i}-new")).count()]
        # Stories 2.0 (plan/plan.md §1): in a new 12-hour edition all nine rings are new, "Jaldi aa raha" ones too.
        check("A5 all 9 rings new (fresh browser)", news == ORDER, news)
        jaldi = [i for i in ORDER if "JALDI" in await page.locator(tid(f"story-ring-{i}")).inner_text()]
        check("A6 JALDI on soon only", jaldi == ["comedk", "wb", "advanced"], jaldi)
        for t in ["home-header", "home-greeting", "home-exams-label", "home-my-tests-entry", "home-rapid-fire-entry"]:
            check(f"A7 regression {t}", await page.locator(tid(t)).count() > 0)
        # ring label clipping (text inside 72px item)
        clip = await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="story-ring-"]')].filter(e=>!e.dataset.testid.endsWith('-new')).map(e => { const t=[...e.querySelectorAll('div')].filter(d=>d.childElementCount===0&&d.textContent&&d.textContent!=='JALDI').pop(); return t ? [e.dataset.testid, t.scrollWidth > t.clientWidth+1, t.textContent] : null; }).filter(Boolean)""")
        trunc = [c for c in clip if c[1]]
        print("INFO ring labels truncated:", trunc)
        y_before = (await page.locator(tid("home-exams-label")).bounding_box())["y"]
        # scroll to last
        await rail.evaluate("e => { const s = e.scrollWidth ? e : e.firstElementChild; e.scrollLeft = 99999; }")
        await asyncio.sleep(0.5)
        ab = await page.locator(tid("story-ring-advanced")).bounding_box()
        check("A8 last ring reachable/visible after scroll", ab and ab["x"] >= 0 and ab["x"] + ab["width"] <= W + 1, ab)
        await page.screenshot(path=f"{OUT}/home_{W}.jpeg", quality=40)
        await rail.evaluate("e => { e.scrollLeft = 0; }")

        # B. Viewer from Home: pyq. hold pauses, resumes; taps slides; last slide -> next story
        await open_ring(page, "pyq")
        check("B1 url /stories/pyq", "/stories/pyq" in page.url, page.url)
        lab = await live_ready(page, "JEE PYQs")
        m = re.search(r"(\d+) asli papers", lab)
        n_pyq = m.group(1) if m else None
        check("B2 pyq first slide '<n> asli papers'", bool(m), lab)
        nbars = await page.locator(tid("story-page-pyq") + " [data-testid^='story-bar-']").count()
        check("B3 bars >=2", nbars >= 2, nbars)
        act = page.locator(tid("story-action"))
        check("B4 button Papers dekho", await act.count() == 1 and "Papers dekho" in await act.inner_text())
        await page.screenshot(path=f"{OUT}/pyq_{W}.jpeg", quality=40)
        # hold
        await page.mouse.move(W / 2, H / 2); await page.mouse.down()
        await asyncio.sleep(1.0); s1 = await bar_scale(page, "pyq", 0)
        await asyncio.sleep(5.5); s2 = await bar_scale(page, "pyq", 0)
        held_lab = await label(page)
        check("B5 hold pauses (same slide after 6.5s)", held_lab == lab, held_lab)
        check("B6 bar frozen while held", abs(s2 - s1) < 0.03, (s1, s2))
        await page.mouse.up()
        await asyncio.sleep(1.2); s3 = await bar_scale(page, "pyq", 0)
        check("B7 bar resumes after release (not restarted)", s3 > s2 + 0.05, (s2, s3))
        nxt = await wait_label(page, lambda l: l != lab, 6)
        check("B8 auto-advance after resume", nxt != lab and nxt.startswith("JEE PYQs"), nxt)
        # tap left -> previous
        await page.mouse.click(W * 0.12, H / 2); await asyncio.sleep(0.8)
        check("B9 tap left = previous slide", await label(page) == lab, await label(page))
        await page.mouse.click(W * 0.85, H / 2); await asyncio.sleep(0.8)
        check("B10 tap right = next slide", await label(page) == nxt, await label(page))
        # go to last slide then tap right -> bitsat
        for _ in range(nbars):
            if await page.locator(tid("story-page-bitsat")).count() and (await label(page)).startswith("BITSAT"):
                break
            await page.mouse.click(W * 0.85, H / 2); await asyncio.sleep(0.8)
        check("B11 past last slide -> next story BITSAT", (await label(page)).startswith("BITSAT"), await label(page))
        # swipe right -> previous story pyq; swipe left -> bitsat
        await swipe(page, W * 0.6)
        check("B12 swipe right -> previous story (pyq)", (await label(page)).startswith("JEE PYQs"), await label(page))
        await swipe(page, -W * 0.6)
        check("B13 swipe left -> next story (bitsat)", (await label(page)).startswith("BITSAT"), await label(page))
        await swipe(page, -W * 0.6)
        check("B14 swipe left again -> bloodline", (await label(page)).startswith("Bloodline"), await label(page))
        # swipe down closes
        await swipe(page, 0, 300)
        await asyncio.sleep(1)
        check("B15 swipe down closes viewer", await page.locator(tid("story-viewer")).count() == 0 and await page.locator(tid("home-stories")).count() > 0, page.url)
        await asyncio.sleep(0.8)
        grey = {i: await page.locator(tid(f"story-ring-{i}-new")).count() == 0 for i in ORDER[:6]}
        check("B16 opened rings grey (pyq,bitsat,bloodline), others still new", grey["pyq"] and grey["bitsat"] and grey["bloodline"] and not grey["friends"] and not grey["wingfire"] and not grey["chapters"], grey)
        y_after = (await page.locator(tid("home-exams-label")).bounding_box())["y"]
        check("B17 Home did not jump (exams label y)", abs(y_after - y_before) < 2, (y_before, y_after))

        # C. soon stories (Stories 2.0, pocket 5): exam + date state, two Rank buttons; past last story closes
        await open_ring(page, "comedk")
        lab = await wait_label(page, lambda l: l.startswith("COMEDK Mocks:"), 5)
        check("C1 comedk exam + date slide", lab.startswith("COMEDK Mocks: COMEDK · "), lab)
        check("C2 comedk has its two Rank buttons", await page.locator(tid("story-action")).count() == 1 and await page.locator(tid("story-action-2")).count() == 1)
        await page.mouse.click(W * 0.85, H / 2); await asyncio.sleep(0.8)
        lab = await label(page)
        check("C3 tap right -> WB Mocks, with buttons", lab.startswith("WB Mocks: WBJEE · ") and await page.locator(tid("story-action")).count() == 1, lab)
        await page.mouse.click(W * 0.85, H / 2); await asyncio.sleep(0.8)
        lab = await label(page)
        check("C4 -> JEE Advanced Mock, with buttons", lab.startswith("JEE Advanced Mock: JEE Advanced · ") and await page.locator(tid("story-action")).count() == 1, lab)
        await page.screenshot(path=f"{OUT}/advanced_{W}.jpeg", quality=40)
        await page.mouse.click(W * 0.85, H / 2); await asyncio.sleep(1.2)
        check("C5 past last story closes", await page.locator(tid("story-viewer")).count() == 0, page.url)
        # close button
        await open_ring(page, "wingfire")
        await page.click(tid("story-close")); await asyncio.sleep(1.0)
        check("C6 story-close returns Home", await page.locator(tid("story-viewer")).count() == 0 and await page.locator(tid("home-stories")).count() > 0, page.url)

        # D. Friends Gang kholo via dismissTo
        await open_ring(page, "friends")
        lab = await live_ready(page, "Friends")
        check("D1 friends slide has Rapid Fire kholo", "Rapid Fire kholo" in await page.locator(tid("story-action")).inner_text(), lab)
        await page.mouse.click(W * 0.85, H / 2); await asyncio.sleep(0.8)
        txt = await page.locator(tid("story-action")).inner_text()
        check("D2 code slide 'Gang kholo'", "Gang kholo" in txt, (await label(page), txt))
        await page.click(tid("story-action"))
        await asyncio.sleep(2.5)
        check("D3 on rapid with arena-gang visible", await page.locator(tid("arena-gang")).first.is_visible() if await page.locator(tid("arena-gang")).count() else False, page.url)
        check("D4 viewer gone", await page.locator(tid("story-viewer")).count() == 0)
        await page.screenshot(path=f"{OUT}/gang_{W}.jpeg", quality=40)
        await page.go_back(); await asyncio.sleep(2)
        check("D5 Back does not reopen the story", await page.locator(tid("story-viewer")).count() == 0, page.url)
        print("INFO after back url:", page.url)

        # E. PYQ Papers dekho -> pyq-total
        await home(page)
        await open_ring(page, "pyq")
        await live_ready(page, "JEE PYQs")
        await page.click(tid("story-action"))
        await page.wait_for_selector(tid("pyq-total"), timeout=30000)
        tot = await page.locator(tid("pyq-total")).inner_text()
        check("E1 pyq-total matches story n", n_pyq and tot.lower().startswith(f"{n_pyq} paper"), (n_pyq, tot))
        check("E2 viewer gone on pyq", await page.locator(tid("story-viewer")).count() == 0)
        await page.go_back(); await asyncio.sleep(2)
        check("E3 Back from /pyq -> Home, story not reopened", await page.locator(tid("story-viewer")).count() == 0 and await page.locator(tid("home-stories")).count() > 0, page.url)

        # F. BITSAT Mocks kholo + Shuru karo -> start page only
        await home(page)
        await open_ring(page, "bitsat")
        lab = await live_ready(page, "BITSAT")
        check("F1 bitsat '<n> full mocks'", re.search(r"\d+ full mocks", lab) is not None, lab)
        await page.click(tid("story-action"))
        try:
            await page.wait_for_selector("[data-testid^='set-row-']", timeout=30000); ok = True
        except Exception:
            ok = False
        check("F2 BITSAT list rows set-row-*", ok, page.url)
        await home(page)
        await open_ring(page, "bitsat")
        await live_ready(page, "BITSAT")
        await page.mouse.click(W * 0.85, H / 2); await asyncio.sleep(0.8)
        txt = await page.locator(tid("story-action")).inner_text() if await page.locator(tid("story-action")).count() else ""
        print("INFO bitsat slide2:", await label(page), txt)
        # Slide 2 is the half-done mock if any, else this 12-hour edition's ONE spotlight (src/stories/slides.ts:
        # pool[edition mod pool size]): "Shuru karo" (the next mock) in some editions, "Mocks kholo" (count or pattern)
        # in the others. Whichever this edition shows, its key goes where it says and starts nothing.
        if "Shuru karo" in txt or "Jaari rakho" in txt:
            await page.click(tid("story-action"))
            try:
                await page.wait_for_selector(tid("set-detail-screen"), timeout=30000); ok = True
            except Exception:
                ok = False
            check("F3 Shuru karo -> set-detail-screen (nothing started)", ok and "/set/" in page.url, page.url)
        else:
            await page.click(tid("story-action"))
            try:
                await page.wait_for_selector("[data-testid^='set-row-']", timeout=30000); ok = True
            except Exception:
                ok = False
            check("F3 this edition's BITSAT spotlight 'Mocks kholo' -> the mocks list (nothing started)", "Mocks kholo" in txt and ok, (txt, page.url))

        # G. Tracks
        for sid, nm in [("bloodline", "Bloodline"), ("wingfire", "Wing Fire")]:
            await home(page)
            await open_ring(page, sid)
            await live_ready(page, nm)
            txt = await page.locator(tid("story-action")).inner_text()
            await page.click(tid("story-action"))
            try:
                await page.wait_for_selector(tid(f"s200-track-{sid}"), timeout=30000); ok = True
            except Exception:
                ok = False
            check(f"G {sid} '{txt.strip()}' -> s200-track-{sid}", ok and f"{nm.replace(' ', '')}kholo" in txt.replace(' ', ''), (ok, page.url))

        # H. Chapters: Chemistry deep link
        await home(page)
        await open_ring(page, "chapters")
        lab = await live_ready(page, "Chapter-wise")
        check("H1 '<n> chapter tests'", re.search(r"\d+ chapter tests", lab) is not None, lab)
        # Slide 2 is a half-done chapter test if any, else this 12-hour edition's ONE spotlight (src/stories/slides.ts:
        # pool[edition mod pool size]): Physics, Chemistry or Mathematics, or "Physics · kitne baaki". Whichever this
        # edition shows, its key opens the catalogue on that subject.
        await page.mouse.click(W * 0.85, H / 2); await asyncio.sleep(0.8)
        txt = await page.locator(tid("story-action")).inner_text()
        if "Jaari rakho" in txt:
            await page.mouse.click(W * 0.85, H / 2); await asyncio.sleep(0.8)
            txt = await page.locator(tid("story-action")).inner_text()
        m = re.search(r"(Physics|Chemistry|Maths) chapters", txt)
        subj = {"Physics": "Physics", "Chemistry": "Chemistry", "Maths": "Mathematics"}[m.group(1)] if m else ""
        lab2 = await label(page)
        check(f"H2 this edition's chapter-wise slide has its subject key ({subj or '?'})", bool(subj) and lab2.startswith("Chapter-wise"), (lab2, txt))
        await page.screenshot(path=f"{OUT}/chem_{W}.jpeg", quality=40)
        n0 = len(reqs)
        await page.click(tid("story-action")); await asyncio.sleep(4)
        check(f"H3 url has subject={subj or '?'}", bool(subj) and f"subject={subj}" in page.url, page.url)
        chem = [u for u in reqs[n0:] if subj and f"subject={subj}" in u]
        # Physics is the list Home already read for this story (src/stories/parts.ts chaptersRead, the same cached key):
        # the catalogue paints it with no new request. Then the list itself must be on Physics, with its rows.
        warm, seen = False, None
        if subj == "Physics" and not chem:
            # The shared Chip says it is picked only by its colour (src/components/ui.tsx): Physics' differs from Chemistry's.
            bg = lambda s: page.locator(tid(f"catalogue-subject-{s}")).first.evaluate("e => getComputedStyle(e).backgroundColor")
            on = await bg("physics") != await bg("chemistry") if await page.locator(tid("catalogue-subject-chemistry")).count() else None
            rows = await page.locator('[data-testid^="set-row-"]').count()
            seen = (on, rows, page.url[-60:])
            warm = on is True and rows > 0
        check(f"H4 catalogue list on subject={subj or '?'} (asked for, or Physics from Home's own read)", len(chem) > 0 or warm,
              (seen, [u.split("/api/")[-1][:90] for u in reqs[n0:]][:4]))
        await page.screenshot(path=f"{OUT}/chem_list_{W}.jpeg", quality=40)
        # I. catalogue without subject
        n0 = len(reqs)
        await page.goto(f"{BASE}/catalogue?slug=jee-main&kind=chapters"); await asyncio.sleep(5)
        subs = [re.search(r"subject=([^&]*)", u).group(1) for u in reqs[n0:] if "jee-main" in u and "subject=" in u]
        print("INFO catalogue w/o subject requested subjects:", subs)
        check("I1 catalogue w/o subject opens (requests made)", len(subs) > 0, subs)

        # J. 340 / viewer text layout: direct story page overflow check (visible text only: the cube's neighbouring
        # faces sit turned 90 degrees at opacity 0, and their thin projected sliver at the edge is never seen)
        for sid in ["chapters", "advanced", "friends"]:
            await page.goto(f"{BASE}/stories/{sid}")
            await page.wait_for_selector(tid(f"story-page-{sid}"), timeout=30000); await asyncio.sleep(3)
            ov = await page.evaluate("""(W) => { const r=[]; document.querySelectorAll('[data-testid="story-viewer"] div').forEach(d => { if (d.childElementCount===0 && d.textContent.trim() && !(() => { for (let e = d; e; e = e.parentElement) if (getComputedStyle(e).opacity === '0') return true; return false; })()) { const b=d.getBoundingClientRect(); if (b.width && (b.left < -1 || b.right > W+1) && b.left > -W/2 && b.left < W) r.push(d.textContent.slice(0,30)); } }); return r; }""", W)
            check(f"J {sid} viewer text inside screen", len(ov) == 0, ov)

        print(f"\nBLOCKED writes: {blocked}")
        print(f"PAGE ERRORS: {errs[:6]}")
        check("Z no page errors / render loops", not errs, errs[:3])
        print(f"\nRESULT {W}: {len(OK)} passed, {len(BAD)} failed: {BAD}")
        await b.close()

asyncio.run(main())
