# Stories P3 (plan/plan_contacts_stories.md): each live story's slides come from live data, one sub-feature each, and
# each slide's button lands on the right screen. TEST A (9000004281), read-only: every non-GET under /api/jl outside
# /auth is stopped (418) and listed. Usage: python3 tests/stories_slides_check.py [width]
import asyncio, os, re, sys, time
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
H = 844
OUT = "/tmp/stories_p3"
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked = [], [], []
NAMES = {"friends": "Friends", "pyq": "JEE PYQs", "bitsat": "BITSAT", "bloodline": "Bloodline", "wingfire": "Wing Fire", "chapters": "Chapter-wise"}

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def label(page):
    el = page.locator(tid("story-viewer") + " [aria-label]").first
    return (await el.get_attribute("aria-label")) or "" if await el.count() else ""

async def button(page):
    b = page.locator(tid("story-action"))
    return (await b.inner_text()).strip().split("\n")[0] if await b.count() else ""  # its words (the arrow icon is a glyph)

async def open_story(page, sid):
    """Opens the story and waits for its live slides; returns how long they took after the viewer was up."""
    name = NAMES[sid]
    await page.goto(f"{BASE}/stories/{sid}")
    await page.wait_for_selector(tid(f"story-page-{sid}"), timeout=60000)
    t0 = time.time()
    while time.time() - t0 < 20:
        lab = await label(page)
        if lab.startswith(name + ": ") and lab not in (f"{name}: {name}", f"{name}: "):
            break
        await asyncio.sleep(0.1)
    took = time.time() - t0
    await asyncio.sleep(0.4)
    return took

async def slides_of(page, sid):
    """Every slide of the story in front, in order: (title, button). Held still by a finger between taps."""
    name, seen = NAMES[sid], []
    for _ in range(8):
        lab = await label(page)
        if not lab.startswith(name + ": "):
            break
        seen.append((lab[len(name) + 2:], await button(page)))
        await page.mouse.click(W * 0.85, H / 2)
        await asyncio.sleep(0.7)
    return seen

async def to_slide(page, sid, i):
    await open_story(page, sid)
    for _ in range(i):
        await page.mouse.click(W * 0.85, H / 2)
        await asyncio.sleep(0.7)

async def gone(page):
    return await page.locator(tid("story-viewer")).count() == 0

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
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page()
        errs, reqs = [], []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.on("request", lambda r: reqs.append(r.url) if "/api/jl/" in r.url else None)
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281")
        await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-screen"), timeout=60000)

        # JEE PYQs: the count, years and the newest papers; "Papers dekho" -> the PYQ list with the same count.
        took = await open_story(page, "pyq")
        check("pyq: live slides within 6 s of opening (cold page)", took < 6, round(took, 1))
        await page.screenshot(path=f"{OUT}/pyq_{W}.jpeg", quality=40)
        s = await slides_of(page, "pyq")
        print("  pyq slides:", s, flush=True)
        n = re.match(r"(\d+) asli papers", s[0][0]) if s else None
        check("pyq: first slide '<n> asli papers'", bool(n), s[:1])
        check("pyq: a 'Sabse naye' slide (JEE Main <year>)", any(t.startswith("JEE Main 20") for t, _ in s), s)
        await open_story(page, "pyq")
        await page.click(tid("story-action"))
        await page.wait_for_selector(tid("pyq-total"), timeout=30000)
        total = (await page.locator(tid("pyq-total")).inner_text()).strip()
        check("pyq: 'Papers dekho' opens the list, same count", n and total.lower().startswith(n.group(1) + " paper") and await gone(page), (total, n and n.group(1)))
        await page.go_back()
        try:
            await page.wait_for_selector(tid("home-screen"), timeout=20000); check("pyq: Back from the list returns Home", True)
        except Exception as e:
            check("pyq: Back from the list returns Home", False, e)

        # BITSAT: "<n> full mocks"; the next mock's slide; "Shuru karo" -> that mock's start page (nothing started).
        await open_story(page, "bitsat")
        await page.screenshot(path=f"{OUT}/bitsat_{W}.jpeg", quality=40)
        s = await slides_of(page, "bitsat")
        print("  bitsat slides:", s, flush=True)
        check("bitsat: first slide '<n> full mocks', button 'Mocks kholo'", bool(s) and re.match(r"\d+ full mocks", s[0][0]) and s[0][1].startswith("Mocks kholo"), s[:1])
        nxt = next((i for i, (_, btn) in enumerate(s) if btn.startswith(("Shuru karo", "Jaari rakho"))), None)
        check("bitsat: a next-mock slide", nxt is not None, s)
        if nxt is not None and s[nxt][1].startswith("Shuru karo"):
            await to_slide(page, "bitsat", nxt)
            await page.click(tid("story-action"))
            try:
                await page.wait_for_selector(tid("set-detail-screen"), timeout=30000)
                check("bitsat: 'Shuru karo' opens the mock's start page", await gone(page))
            except Exception as e:
                check("bitsat: 'Shuru karo' opens the mock's start page", False, e)
        await open_story(page, "bitsat")
        await page.click(tid("story-action"))
        await page.wait_for_selector("[data-testid^='set-row-']", timeout=30000)
        check("bitsat: 'Mocks kholo' opens the BITSAT mock list", await gone(page))

        # Bloodline and Wing Fire: the track's promise, mocks done / best / target; the button opens the track.
        for sid, tag in (("bloodline", "bloodline"), ("wingfire", "wingfire")):
            await open_story(page, sid)
            await page.screenshot(path=f"{OUT}/{sid}_{W}.jpeg", quality=40)
            s = await slides_of(page, sid)
            print(f"  {sid} slides:", s, flush=True)
            check(f"{sid}: a track slide with its button", bool(s) and s[0][1].endswith("kholo"), s[:1])
            await open_story(page, sid)
            await page.click(tid("story-action"))
            try:
                await page.wait_for_selector(tid(f"s200-track-{tag}"), timeout=30000)
                check(f"{sid}: the button opens the track", await gone(page))
            except Exception as e:
                check(f"{sid}: the button opens the track", False, e)

        # Chapter-wise: the total, one slide per subject; "Chemistry chapters" -> the list on Chemistry.
        await open_story(page, "chapters")
        await page.screenshot(path=f"{OUT}/chapters_{W}.jpeg", quality=40)
        s = await slides_of(page, "chapters")
        print("  chapters slides:", s, flush=True)
        check("chapters: first slide '<n> chapter tests'", bool(s) and re.match(r"\d+ chapter tests", s[0][0]), s[:1])
        titles = [t for t, _ in s]
        check("chapters: Physics, Chemistry and Mathematics slides", all(x in titles for x in ("Physics", "Chemistry", "Mathematics")), titles)
        if "Chemistry" in titles:
            await to_slide(page, "chapters", titles.index("Chemistry"))
            check("chapters: Chemistry slide's button", (await button(page)).startswith("Chemistry chapters"), await button(page))
            await page.click(tid("story-action"))
            try:
                await page.wait_for_selector(tid("catalogue-subject-chemistry"), timeout=30000)
                # The chips carry no aria-selected: the list read for Chemistry (its own request) is the proof.
                for _ in range(40):
                    if any("catalogue?" in u and "subject=Chemistry" in u for u in reqs): break
                    await asyncio.sleep(0.25)
                chem = [u for u in reqs if "catalogue?" in u and "subject=Chemistry" in u]
                check("chapters: the list opens on Chemistry", bool(chem) and await gone(page), chem[:1])
            except Exception as e:
                check("chapters: the list opens on Chemistry", False, e)

        # Friends: the friends slide and the Friend Code slide; "Gang kholo" -> Rapid Fire with Gang in front.
        await open_story(page, "friends")
        await page.screenshot(path=f"{OUT}/friends_{W}.jpeg", quality=40)
        s = await slides_of(page, "friends")
        print("  friends slides:", s, flush=True)
        check("friends: first slide opens Rapid Fire", bool(s) and s[0][1].startswith("Rapid Fire kholo"), s[:1])
        gi = next((i for i, (_, btn) in enumerate(s) if btn.startswith("Gang kholo")), None)
        check("friends: a Friend Code slide", gi is not None and (re.match(r"^[A-Z0-9]{4} [A-Z0-9]+$", s[gi][0]) or s[gi][0] == "Friend Code"), s)
        if gi is not None:
            await to_slide(page, "friends", gi)
            await page.click(tid("story-action"))
            try:
                await page.wait_for_selector(tid("arena-gang"), timeout=30000)
                await asyncio.sleep(1)
                check("friends: 'Gang kholo' opens Rapid Fire on Gang, the viewer gone", await gone(page), await page.locator(tid("story-viewer")).count())
            except Exception as e:
                check("friends: 'Gang kholo' opens Rapid Fire on Gang, the viewer gone", False, e)
            # Back from Rapid Fire's Gang: Arena first (its own Back rule), then Home — never the story again.
            await page.go_back(); await asyncio.sleep(2)
            check("friends: Back afterwards does not reopen the story", await gone(page), page.url)

        check("no page errors", not errs, errs[:3])
        check("no website writes", not blocked, blocked)
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed: {BAD}")

asyncio.run(main())
