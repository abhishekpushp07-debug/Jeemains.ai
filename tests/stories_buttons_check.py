# Stories 2.0, pocket 3 (plan/plan.md §3): where every kind of story button lands. TEST A (9000004281), read-only:
# every non-GET under /api/jl outside /auth is stopped (418) and listed; our server's GET /api/app/stories answer is
# rewritten in the browser so its clock can move on 12 hours at a time to reach a given spotlight (never back).
# Usage: python3 tests/stories_buttons_check.py [width]
# Checks: "Papers dekho" -> the PYQ list with the same count, Back -> Home; the Rank button below -> the Rank tab on that
# tool and exam; the Rank slide's top button -> the same; BITSAT's Rank tool opens on BITSAT; "Mocks kholo" -> BITSAT's
# list; a track's "<name> kholo" -> the track; "Chemistry chapters" -> the list on Chemistry; "Gang kholo" -> Rapid Fire
# on Gang, Back never reopens the story; "Shuru karo" -> the mock's start page (nothing started).
import asyncio, os, re, sys, time
from urllib.parse import parse_qs, urlparse
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
H = 844
OUT = "/tmp/stories_p3b"
EDITION_S, IST_S = 12 * 3600, 19800
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, errs, reqs = [], [], [], [], []
NAMES = {"friends": "Friends", "pyq": "JEE PYQs", "bitsat": "BITSAT", "bloodline": "Bloodline", "wingfire": "Wing Fire", "chapters": "Chapter-wise"}
SWITCH = {"rank": "rp-exam", "cutoff": "cut-exam", "target": "tm-exam", "college": "rank-exam"}

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

def edition_of(ms): return (ms // 1000 + IST_S) // EDITION_S

async def label(page):
    el = page.locator(tid("story-viewer") + " [aria-label]").first
    return (await el.get_attribute("aria-label")) or "" if await el.count() else ""

async def words(page, t):
    b = page.locator(tid(t))
    return (await b.inner_text()).strip().split("\n")[0] if await b.count() else ""

async def gone(page):
    return await page.locator(tid("story-viewer")).count() == 0

class Run:
    def __init__(self, page, server):
        self.page, self.server = page, server

    async def home(self):
        for attempt in range(2):
            try:
                await self.page.goto(BASE)
                break
            except Exception as e:  # the story's own close can still be navigating (net::ERR_ABORTED, 8 Dec gate): once more
                if attempt or "ERR_ABORTED" not in str(e):
                    raise
                await asyncio.sleep(1.5)
        await self.page.wait_for_selector(tid("home-stories"), timeout=90000)
        await asyncio.sleep(2.5)

    async def open(self, sid):
        page, name = self.page, NAMES[sid]
        await page.locator(tid(f"story-ring-{sid}")).scroll_into_view_if_needed()
        await page.click(tid(f"story-ring-{sid}"))
        await page.wait_for_selector(tid(f"story-page-{sid}"), timeout=20000)
        t0 = time.time()
        while time.time() - t0 < 15:
            lab = await label(page)
            if lab.startswith(name + ": ") and lab != f"{name}: {name}" and lab != f"{name}: ":
                break
            await asyncio.sleep(0.1)
        await asyncio.sleep(0.4)

    async def find(self, sid, want, tries=5):
        """Opens the story on the slide whose top button starts with `want`, moving the edition on until one does."""
        page, name = self.page, NAMES[sid]
        for _ in range(tries):
            await self.open(sid)
            for _ in range(5):
                lab = await label(page)
                if not lab.startswith(name + ": "):
                    break
                if (await words(page, "story-action")).startswith(want):
                    return True
                await page.mouse.click(W * 0.85, H * 0.4)
                await asyncio.sleep(0.7)
            if not await gone(page):
                await page.click(tid("story-close"))
            self.server["shift"] += EDITION_S * 1000
            await self.home()
        return False

    async def rank_landed(self, tag, tool, exam):
        page = self.page
        try:
            await page.wait_for_selector(tid("rank-screen"), timeout=30000)
        except Exception as e:
            check(f"{tag}: the Rank tab opens", False, e); return
        await asyncio.sleep(2.5)
        q = parse_qs(urlparse(page.url).query)
        on = await page.eval_on_selector_all("[data-testid^='rank-tool-'][aria-selected='true']", "els => els.map(e => e.getAttribute('data-testid').slice(10))")
        check(f"{tag}: Rank opens on {tool}", on == [tool] and q.get("tool") == [tool] and await gone(page), (on, page.url))
        if exam and tool in SWITCH:
            sel = await page.locator(tid(f"{SWITCH[tool]}-{exam}")).first.get_attribute("aria-selected")
            check(f"{tag}: on {exam}", sel == "true" and q.get("exam") == [exam], (sel, page.url))

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H})
        # The server's clock is held in the middle of this edition (6 hours from either 12 o'clock), so a real
        # 12 o'clock during the run never moves the edition on by itself.
        real = int(time.time() * 1000)
        server = {"shift": ((edition_of(real) * EDITION_S - IST_S + EDITION_S // 2) * 1000) - real}
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        async def stories(route):
            resp = await route.fetch()
            body = await resp.json()
            now = int(time.time() * 1000) + server["shift"]
            e = edition_of(now)
            body.update(now=now, edition=e, next_at=((e + 1) * EDITION_S - IST_S) * 1000)
            await route.fulfill(status=200, json=body, headers={"cache-control": "no-store"})
        await ctx.route("**/api/jl/**", jl)
        await ctx.route("**/api/app/stories", stories)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.on("request", lambda r: reqs.append(r.url) if "/api/jl/" in r.url else None)
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281")
        await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-stories"), timeout=90000)
        await asyncio.sleep(3)
        run = Run(page, server)

        # JEE PYQs: the hero's "Papers dekho" -> the list, same count; Back -> Home.
        await run.open("pyq")
        n = re.match(r"JEE PYQs: (\d+) asli papers", await label(page))
        await page.click(tid("story-action"))
        await page.wait_for_selector(tid("pyq-total"), timeout=30000)
        total = (await page.locator(tid("pyq-total")).inner_text()).strip()
        check("pyq: 'Papers dekho' opens the list, same count", bool(n) and total.lower().startswith(n.group(1) + " paper") and await gone(page), (total, n and n.group(1)))
        await page.go_back()
        try:
            await page.wait_for_selector(tid("home-screen"), timeout=20000); check("pyq: Back from the list returns Home", True)
        except Exception as e:
            check("pyq: Back from the list returns Home", False, e)
        await asyncio.sleep(1.5)

        # The Rank button below (hero) and the Rank slide's top button.
        await run.open("pyq")
        below = await words(page, "story-action-2")
        await page.click(tid("story-action-2"))
        tool = {"Rank predict karo": "rank", "Cut off dekho": "cutoff", "Target marks dekho": "target", "Colleges dekho": "college", "Colleges compare karo": "compare", "Dream college chuno": "dream"}.get(below)
        check("pyq: a Rank button below", tool is not None, below)
        if tool:
            await run.rank_landed("pyq Rank button below", tool, "jee")
        await page.screenshot(path=f"{OUT}/rank_from_pyq_{W}.jpeg", quality=40)
        await run.home()
        await run.open("bitsat")
        for _ in range(4):
            if (await words(page, "story-action-2")) == "Mocks kholo":
                break
            await page.mouse.click(W * 0.85, H * 0.4); await asyncio.sleep(0.7)
        top = await words(page, "story-action")
        btool = {"Cut off dekho": "cutoff", "Target marks dekho": "target", "Colleges dekho": "college"}.get(top)
        check("bitsat: the Rank slide's top button is a BITSAT tool", btool is not None, top)
        if btool:
            await page.click(tid("story-action"))
            await run.rank_landed("bitsat Rank slide", btool, "bitsat")
        await run.home()

        # BITSAT's list; a track's own screen.
        await run.open("bitsat")
        await page.click(tid("story-action"))
        try:
            await page.wait_for_selector("[data-testid^='set-row-']", timeout=30000)
            check("bitsat: 'Mocks kholo' opens the BITSAT mock list", await gone(page))
        except Exception as e:
            check("bitsat: 'Mocks kholo' opens the BITSAT mock list", False, e)
        await run.home()
        for sid in ("bloodline", "wingfire"):
            await run.open(sid)
            await page.click(tid("story-action"))
            try:
                await page.wait_for_selector(tid(f"s200-track-{sid}"), timeout=30000)
                check(f"{sid}: '{NAMES[sid]} kholo' opens the track", await gone(page))
            except Exception as e:
                check(f"{sid}: '{NAMES[sid]} kholo' opens the track", False, e)
            await run.home()

        # Spotlights reached by moving the edition on.
        if await run.find("chapters", "Chemistry chapters"):
            await page.click(tid("story-action"))
            try:
                await page.wait_for_selector(tid("catalogue-subject-chemistry"), timeout=30000)
                for _ in range(40):
                    if any("catalogue?" in u and "subject=Chemistry" in u for u in reqs): break
                    await asyncio.sleep(0.25)
                check("chapters: 'Chemistry chapters' opens the list on Chemistry", any("catalogue?" in u and "subject=Chemistry" in u for u in reqs) and await gone(page))
            except Exception as e:
                check("chapters: 'Chemistry chapters' opens the list on Chemistry", False, e)
        else:
            check("chapters: a 'Chemistry chapters' spotlight within 5 editions", False)
        await run.home()
        if await run.find("friends", "Gang kholo"):
            await page.click(tid("story-action"))
            try:
                await page.wait_for_selector(tid("arena-gang"), timeout=30000)
                await asyncio.sleep(1)
                check("friends: 'Gang kholo' opens Rapid Fire on Gang, the viewer gone", await gone(page))
            except Exception as e:
                check("friends: 'Gang kholo' opens Rapid Fire on Gang, the viewer gone", False, e)
            await page.go_back(); await asyncio.sleep(2)
            check("friends: Back afterwards does not reopen the story", await gone(page), page.url)
        else:
            check("friends: a 'Gang kholo' slide within 5 editions", False)
        await run.home()
        if await run.find("bitsat", "Shuru karo"):
            await page.click(tid("story-action"))
            try:
                await page.wait_for_selector(tid("set-detail-screen"), timeout=30000)
                check("bitsat: 'Shuru karo' opens the mock's start page", await gone(page))
            except Exception as e:
                check("bitsat: 'Shuru karo' opens the mock's start page", False, e)
        else:
            print("  note: no 'Shuru karo' spotlight for BITSAT within 5 editions (every mock done or none open)", flush=True)

        check("no page errors", not errs, errs[:3])
        check("no website writes", not blocked, blocked)
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed: {BAD}")

asyncio.run(main())
