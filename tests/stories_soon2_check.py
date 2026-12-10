# Stories 2.0, pocket 5 (plan/plan.md): the three coming-soon stories. TEST A (9000004281), read-only: every non-GET
# under /api/jl outside /auth is stopped (418) and listed. Our server's GET /api/app/stories answer is rewritten in the
# browser (its clock held mid-edition, and the exam dates set per case), so nothing on the server changes. The owner
# page is checked with its two doors answered in the browser too (no sign-in, nothing saved).
# (tests/stories_soon_check.py is the older SC2 design's check, kept as it was.)
# Usage: python3 tests/stories_soon2_check.py [width]
# Checks: the row's faces in the new colours with a gold JALDI badge; one 5-second slide per story with its picture
# (from our server, a real 800x600 picture), a drawn scene beneath it, the gold "IT'S COMING SOON" pill, the exam's
# name and its date state (not announced / days to go, exactly / today / over), two buttons that both open Rank tools
# of that exam; a picture that cannot load leaves the drawn scene; /api/app/stories/art answers; the owner page sends
# the date the owner writes, and "Remove" sends no date.
import asyncio, datetime as dt, json, os, re, sys, time
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
H = 844
OUT = "/tmp/stories_p5"
EDITION_S, IST_S, DAY_MS = 12 * 3600, 19800, 86_400_000
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, errs = [], [], [], []
SOON = {"comedk": ("COMEDK Mocks", "COMEDK", "comedk"), "wb": ("WB Mocks", "WBJEE", "wb"), "advanced": ("JEE Advanced Mock", "JEE ADVANCED", "adv")}
FACE = {"comedk": "rgb(255, 153, 51)", "wb": "rgb(16, 185, 129)", "advanced": "rgb(124, 58, 237)"}
WORLD = {"comedk": "rgb(122, 42, 4)", "wb": "rgb(6, 78, 59)", "advanced": "rgb(59, 22, 117)"}
GOLD = "rgb(242, 193, 78)"
RANK_LABELS = {"Rank predict karo": "rank", "Cut off dekho": "cutoff", "Target marks dekho": "target", "Colleges dekho": "college"}

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:400]}]" if info else ""), flush=True)

def edition_of(ms): return (ms // 1000 + IST_S) // EDITION_S
real = int(time.time() * 1000)
server = {"shift": ((edition_of(real) * EDITION_S - IST_S + EDITION_S // 2) * 1000) - real, "dates": None}
def fake_now(): return int(time.time() * 1000) + server["shift"]
def ist_day(ms): return (ms + IST_S * 1000) // DAY_MS
def iso(day): return (dt.date(1970, 1, 1) + dt.timedelta(days=day)).isoformat()

CUR = {"sid": ""}
async def words(page, t):
    """The first line of t's text, inside the story in front (the viewer keeps its neighbours mounted)."""
    b = page.locator(tid(f"story-page-{CUR['sid']}") + " " + tid(t)) if t.startswith("story-soon") else page.locator(tid(t))
    return (await b.inner_text()).strip().split("\n")[0] if await b.count() else ""

async def gradients(page, sel):
    return await page.evaluate("""s => { const r = document.querySelector(s); if (!r) return [];
        return [r, ...r.querySelectorAll('*')].map(e => getComputedStyle(e).backgroundImage).filter(b => b && b.includes('gradient')); }""", sel)

async def open_soon(page, sid):
    CUR["sid"] = sid
    await page.locator(tid(f"story-ring-{sid}")).scroll_into_view_if_needed()
    await page.click(tid(f"story-ring-{sid}"))
    await page.wait_for_selector(tid(f"story-page-{sid}") + " " + tid("story-soon"), timeout=20000)
    return time.time()

async def close(page):
    if await page.locator(tid("story-viewer")).count():
        await page.click(tid("story-close"))
    await page.wait_for_selector(tid("home-stories"), timeout=15000)
    await asyncio.sleep(0.8)

async def home_again(page):
    await page.goto(BASE)
    await page.wait_for_selector(tid("home-stories"), timeout=90000)
    await asyncio.sleep(3)

async def one_story(page, sid, want, days=None, art=True):
    name, exam, rexam = SOON[sid]
    await open_soon(page, sid)
    await asyncio.sleep(1.0)
    pg = tid(f"story-page-{sid}")
    check(f"{sid} ({want}): one slide", await page.locator(pg + " [data-testid^='story-bar-']").count() == 1)
    if want == "over":  # once the exam is over there is no gold pill (iteration 199 copy fix)
        check(f"{sid} ({want}): no gold pill once the exam is over", await page.locator(pg + " " + tid("story-soon-pill")).count() == 0)
    else:
        pill = "IT'S TODAY" if want == "today" else "IT'S COMING SOON"
        check(f"{sid} ({want}): the gold {pill} pill", (await words(page, "story-soon-pill")) == pill, await words(page, "story-soon-pill"))
    check(f"{sid} ({want}): the exam's name in big letters", (await words(page, "story-soon-exam")) == exam, await words(page, "story-soon-exam"))
    check(f"{sid}: date state = {want}", await page.locator(pg + " " + tid(f"story-soon-state-{want}")).count() == 1,
          await page.eval_on_selector_all(pg + " [data-testid^='story-soon-state-']", "els => els.map(e => e.getAttribute('data-testid'))"))
    if want == "days":
        await asyncio.sleep(0.6)
        check(f"{sid}: exactly {days} days to go", (await words(page, "story-soon-days")) == str(days), await words(page, "story-soon-days"))
    check(f"{sid} ({want}): a drawn scene under the picture", await page.locator(pg + " " + tid("story-soon-scene")).count() == 1)
    w = await gradients(page, pg)
    check(f"{sid} ({want}): its own deep world", any(WORLD[sid] in x for x in w), w[:2])
    if art:
        t0 = time.time(); size = None
        while time.time() - t0 < 10:
            size = await page.evaluate("""s => { const i = document.querySelector(s + ' img');
                return i && i.complete ? [i.naturalWidth, i.naturalHeight, i.currentSrc || i.src] : null; }""", pg)
            if size and size[0]:
                break
            await asyncio.sleep(0.25)
        check(f"{sid} ({want}): its picture from our server, 800x600", bool(size and size[0] == 800 and size[1] == 600 and "/api/app/stories/art/" + sid in size[2]), size)
    a, b = await words(page, "story-action"), await words(page, "story-action-2")
    check(f"{sid} ({want}): two buttons, both Rank tools, not the same", a in RANK_LABELS and b in RANK_LABELS and a != b, (a, b))
    b1, b2 = await page.locator(tid("story-action")).bounding_box(), await page.locator(tid("story-action-2")).bounding_box()
    check(f"{sid} ({want}): buttons 56 and 48 high", bool(b1 and b2 and abs(b1["height"] - 56) <= 1 and abs(b2["height"] - 48) <= 1), (b1, b2))
    soon = await page.locator(pg + " " + tid("story-soon")).bounding_box()
    check(f"{sid} ({want}): the slide stays clear of the buttons", bool(soon and b1 and soon["y"] + soon["height"] <= b1["y"] - 2), (soon, b1))
    await page.screenshot(path=f"{OUT}/{sid}_{want}_{W}.jpeg", quality=40)
    return a, rexam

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
        async def stories(route):
            resp = await route.fetch()
            body = await resp.json()
            now = fake_now(); e = edition_of(now)
            body.update(now=now, edition=e, next_at=((e + 1) * EDITION_S - IST_S) * 1000)
            if server["dates"] is not None:
                body["dates"] = server["dates"]
            await route.fulfill(status=200, json=body, headers={"cache-control": "no-store"})
        await ctx.route("**/api/jl/**", jl)
        await ctx.route("**/api/app/stories", stories)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errs.append(str(e)))

        # Our server's picture door.
        pub = await (await page.request.get(f"{BASE}/api/app/stories")).json()
        check("the row's answer names a picture for each coming-soon story", all(isinstance((pub.get("art") or {}).get(s), str) for s in SOON), pub.get("art"))
        check("JEE Advanced 2027 ships with its official date, 23 May 2027", (pub.get("dates") or {}).get("advanced") == "2027-05-23", pub.get("dates"))
        for s in SOON:
            v = (pub.get("art") or {}).get(s, "")
            r = await page.request.get(f"{BASE}/api/app/stories/art/{s}?v={v}")
            body = await r.body()
            check(f"art {s}: 200 webp, at most 64 KB", r.status == 200 and r.headers.get("content-type") == "image/webp" and len(body) <= 64_000,
                  (r.status, r.headers.get("content-type"), len(body)))
            # The preview's proxy writes no-store on every /api answer; our server's own header is checked on 8001.
            own = await page.request.get(f"http://localhost:8001/api/app/stories/art/{s}?v={v}")
            check(f"art {s}: our server keeps it a year for its version", "immutable" in (own.headers.get("cache-control") or ""), own.headers.get("cache-control"))
        r = await page.request.get(f"{BASE}/api/app/stories/art/friends")
        check("art for a story without a picture: 404", r.status == 404, r.status)

        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281")
        await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-stories"), timeout=90000)
        await asyncio.sleep(3)

        # The row: new faces, a gold JALDI badge.
        for sid in SOON:
            g = await gradients(page, tid(f"story-ring-{sid}"))
            check(f"row {sid}: its face in the new colours", any(FACE[sid] in x for x in g), g[:2])
            bg = await page.evaluate("""s => { const b = [...document.querySelectorAll(s + ' *')].find(e => e.textContent === 'JALDI' && e.children.length === 0);
                return b ? getComputedStyle(b.parentElement).backgroundColor : null; }""", tid(f"story-ring-{sid}"))
            check(f"row {sid}: a gold JALDI badge", bg == GOLD, bg)
        await page.screenshot(path=f"{OUT}/row_{W}.jpeg", quality=40)

        # Case 1: as shipped (WBJEE and COMEDK not announced; Advanced on 23 May 2027).
        today = ist_day(fake_now())
        adv_days = (dt.date(2027, 5, 23) - dt.date(1970, 1, 1)).days - today
        server["dates"] = {"comedk": None, "wb": None, "advanced": "2027-05-23"}
        await home_again(page)
        await one_story(page, "comedk", "none"); await close(page)
        await one_story(page, "wb", "none"); await close(page)
        label, rexam = await one_story(page, "advanced", "days", days=adv_days)
        await page.click(tid("story-action"))
        await page.wait_for_url(re.compile(r".*/rank.*"), timeout=15000)
        url = page.url
        check("advanced: its top button opens Rank on that tool, JEE Advanced", f"tool={RANK_LABELS.get(label)}" in url and "exam=adv" in url, url)
        check("advanced: the viewer is gone", await page.locator(tid("story-viewer")).count() == 0)
        await home_again(page)

        # A 5-second slide: COMEDK moves on to WB by itself after about 5 seconds.
        t0 = await open_soon(page, "comedk")
        moved = None
        while time.time() - t0 < 9:
            el = page.locator(tid("story-viewer") + " [aria-label]").first
            lab = (await el.get_attribute("aria-label")) or "" if await el.count() else ""
            if lab.startswith("WB Mocks: "):  # the story in front (its neighbours stay mounted)
                moved = time.time() - t0; break
            await asyncio.sleep(0.1)
        check("a coming-soon slide runs 5 seconds", moved is not None and 4.6 <= moved <= 6.8, moved)
        await close(page)

        # Case 2: COMEDK today, WB yesterday (over), Advanced in 3 days.
        server["dates"] = {"comedk": iso(today), "wb": iso(today - 1), "advanced": iso(today + 3)}
        await home_again(page)
        await one_story(page, "comedk", "today"); await close(page)
        await one_story(page, "wb", "over"); await close(page)
        await one_story(page, "advanced", "days", days=3); await close(page)

        # A picture that cannot load (a fresh phone, our server's picture door failing): the drawn scene stays.
        ctx2 = await b.new_context(viewport={"width": W, "height": H})
        await ctx2.route("**/api/jl/**", jl)
        await ctx2.route("**/api/app/stories", stories)
        await ctx2.route("**/api/app/stories/art/**", lambda route: route.fulfill(status=503, body=""))
        p2 = await ctx2.new_page()
        p2.on("pageerror", lambda e: errs.append(str(e)))
        await p2.goto(BASE)
        await p2.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await p2.fill(tid("entry-phone-input"), "9000004281")
        await p2.fill(tid("entry-pin-input"), "4281")
        await p2.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await p2.click(tid("entry-continue-button"))
        await p2.wait_for_selector(tid("home-stories"), timeout=90000)
        await asyncio.sleep(3)
        await open_soon(p2, "wb")
        await asyncio.sleep(1.5)
        check("no picture: the drawn scene is there", await p2.locator(tid("story-page-wb") + " " + tid("story-soon-scene")).count() == 1)
        check("no picture: no broken picture shown", await p2.evaluate("""() => [...document.querySelectorAll('[data-testid="story-page-wb"] img')].every(i => !i.complete || i.naturalWidth > 0 || getComputedStyle(i).opacity === '0' || i.offsetParent === null)"""))
        await p2.screenshot(path=f"{OUT}/wb_noart_{W}.jpeg", quality=40)
        await ctx2.close()

        # The owner page: both doors answered here; nothing is saved anywhere.
        sent = []
        defaults = [{"id": i, "name": n, "state": s} for i, n, s in (("friends", "Friends", "live"), ("pyq", "JEE PYQs", "live"), ("bitsat", "BITSAT", "live"),
                    ("bloodline", "Bloodline", "live"), ("wingfire", "Wing Fire", "live"), ("chapters", "Chapter-wise", "live"),
                    ("comedk", "COMEDK Mocks", "soon"), ("wb", "WB Mocks", "soon"), ("advanced", "JEE Advanced Mock", "soon"))]
        dates = {"comedk": {"date": None, "source": None}, "wb": {"date": None, "source": None}, "advanced": {"date": "2027-05-23", "source": "https://jeeadv.ac.in"}}
        def owner_body():
            return {"who": "te***@test", "version": "x", "items": defaults, "defaults": defaults, "updated_at": None, "updated_by": None, "dates": dates}
        async def owner(route):
            r = route.request
            if r.url.endswith("/owner/stories/dates") and r.method == "PUT":
                body = json.loads(r.post_data or "{}"); sent.append(body)
                dates[body["id"]] = {"date": body.get("date"), "source": body.get("source")}
                await route.fulfill(status=200, json=owner_body())
            elif r.url.endswith("/owner/stories/data") and r.method == "GET":
                await route.fulfill(status=200, json=owner_body())
            elif r.url.endswith("/owner/stories/taps") and r.method == "GET":  # the page's taps table (read only)
                await route.fulfill(status=200, json={"from": "2026-11-25", "to": "2026-12-08", "stories": [], "days": [], "cards": {}})
            else:
                blocked.append(f"owner {r.method} {r.url[-40:]}"); await route.fulfill(status=418, body="{}")
        await page.route("**/api/owner/stories/**", owner)
        await page.goto(f"{BASE}/api/owner/stories")
        await page.wait_for_selector(tid("stories-date-advanced"), timeout=20000)
        check("owner page: Advanced shows 23 May 2027", await page.input_value(tid("stories-date-advanced")) == "2027-05-23")
        check("owner page: WBJEE is empty (not announced)", await page.input_value(tid("stories-date-wb")) == "")
        await page.fill(tid("stories-date-wb"), "2027-04-26")
        await page.fill(tid("stories-source-wb"), "https://wbjeeb.nic.in")
        await page.click(tid("stories-date-save-wb"))
        await page.wait_for_function("() => document.querySelector('[data-testid=\"stories-date-note-wb\"]').textContent.includes('Saved')", timeout=10000)
        check("owner page: Save sends that date and its source", sent[-1:] == [{"id": "wb", "date": "2027-04-26", "source": "https://wbjeeb.nic.in"}], sent)
        await page.click(tid("stories-date-remove-wb"))
        await page.wait_for_function("() => document.querySelector('[data-testid=\"stories-date-note-wb\"]').textContent.includes('Removed')", timeout=10000)
        check("owner page: Remove sends no date", sent[-1:] == [{"id": "wb", "date": None, "source": None}], sent)
        check("owner page: the box is empty again", await page.input_value(tid("stories-date-wb")) == "")
        await page.screenshot(path=f"{OUT}/owner_{W}.jpeg", quality=40, full_page=True)

        check("no page errors", not errs, errs[:3])
        check("no website writes", not blocked, blocked)
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed: {BAD}")

asyncio.run(main())
