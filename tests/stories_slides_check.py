# Stories 2.0, pocket 3 (plan/plan.md §2–4): every live story's shape and its 12-hour rotation. TEST A (9000004281),
# read-only: every non-GET under /api/jl outside /auth is stopped (418) and listed. Our server's answer to
# GET /api/app/stories is rewritten in the browser so its clock can move on 12 hours (nothing on the server changes).
# Usage: python3 tests/stories_slides_check.py [width]
# Checks, for the six live stories, in this edition and the next one: 2 to 4 slides — the hero first, the Rank slide
# last; two buttons on every slide (labels on one line, at most 22 letters); below = the edition's Rank tool on every
# slide but the last, whose buttons are turned round (Rank on top, the story's own feature below); side by side,
# stories of the same exam show different Rank tools; the next edition changes every story's Rank tool and spotlight.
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
EDITION_S, IST_S = 12 * 3600, 19800
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, errs = [], [], [], []
NAMES = {"friends": "Friends", "pyq": "JEE PYQs", "bitsat": "BITSAT", "bloodline": "Bloodline", "wingfire": "Wing Fire", "chapters": "Chapter-wise"}
HOME = {"friends": "Rapid Fire kholo", "pyq": "Papers dekho", "bitsat": "Mocks kholo", "bloodline": "Bloodline kholo", "wingfire": "Wing Fire kholo", "chapters": "Chapters kholo"}
HERO = {"friends": r"(\d+ dost (online hain|jude hain)|Dost jodo, saath khelo)$", "pyq": r"\d+ asli papers$", "bitsat": r"\d+ full mocks$",
        "bloodline": r"Push to 160$", "wingfire": r"Fly to 200$", "chapters": r"\d+ chapter tests$"}
RANK = {"Marks se rank jaano": ("rank", "Rank predict karo"), "Kis college ka kitna cut off?": ("cutoff", "Cut off dekho"),
        "Dream seat ke liye kitne marks?": ("target", "Target marks dekho"), "Apne score se colleges dekho": ("college", "Colleges dekho"),
        "Do colleges, side by side": ("compare", "Colleges compare karo"), "Dream college kitna door?": ("dream", "Dream college chuno")}

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:400]}]" if info else ""), flush=True)

def edition_of(ms): return (ms // 1000 + IST_S) // EDITION_S

async def label(page):
    el = page.locator(tid("story-viewer") + " [aria-label]").first
    return (await el.get_attribute("aria-label")) or "" if await el.count() else ""

async def words(page, t):
    b = page.locator(tid(t))
    return (await b.inner_text()).strip().split("\n")[0] if await b.count() else ""

async def front(page):
    return await page.eval_on_selector_all("[data-testid^='story-page-']", "els => els.map(e => e.getAttribute('data-testid').slice(11))")

async def collect(page, sid):
    """The story's slides in order: (title, top button, bottom button). Opened from its ring on Home."""
    name = NAMES[sid]
    await page.locator(tid(f"story-ring-{sid}")).scroll_into_view_if_needed()
    await page.click(tid(f"story-ring-{sid}"))
    await page.wait_for_selector(tid(f"story-page-{sid}"), timeout=20000)
    t0 = time.time()
    while time.time() - t0 < 15:  # the live slides, not the plain one
        lab = await label(page)
        if lab.startswith(name + ": ") and lab != f"{name}: {name}" and lab != f"{name}: ":
            break
        await asyncio.sleep(0.1)
    await asyncio.sleep(0.4)
    seen = []
    for _ in range(6):
        lab = await label(page)
        if not lab.startswith(name + ": "):
            break
        seen.append((lab[len(name) + 2:], await words(page, "story-action"), await words(page, "story-action-2")))
        await page.mouse.click(W * 0.85, H * 0.4)
        await asyncio.sleep(0.7)
    if await page.locator(tid("story-viewer")).count():
        await page.click(tid("story-close"))
    await page.wait_for_selector(tid("home-stories"), timeout=15000)
    await asyncio.sleep(0.8)
    return seen

async def edition_round(page, tag):
    got = {}
    for sid in NAMES:
        s = await collect(page, sid)
        got[sid] = s
        print(f"  [{tag}] {sid}:", s, flush=True)
        ok = 2 <= len(s) <= 4 and bool(s)
        check(f"{tag} {sid}: 2 to 4 slides", ok, len(s))
        if not s:
            continue
        check(f"{tag} {sid}: the hero first", bool(re.match(HERO[sid], s[0][0])), s[0])
        last = s[-1]
        tool = RANK.get(last[0])
        check(f"{tag} {sid}: the Rank slide last", tool is not None, last)
        check(f"{tag} {sid}: two buttons on every slide, one line, at most 22 letters", all(a and b and len(a) <= 22 and len(b) <= 22 for _, a, b in s), s)
        if tool:
            check(f"{tag} {sid}: Rank slide turned round (Rank on top, {HOME[sid]} below)", last[1] == tool[1] and last[2] == HOME[sid], last)
            check(f"{tag} {sid}: below = the edition's Rank tool on every other slide", all(b == tool[1] for _, _, b in s[:-1]), s)
        got[sid] = {"slides": s, "tool": tool[0] if tool else None, "spot": s[-2][0] if len(s) >= 3 else None}
    return got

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
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281")
        await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-stories"), timeout=90000)
        await asyncio.sleep(3)

        a = await edition_round(page, "E")
        await page.screenshot(path=f"{OUT}/home_{W}.jpeg", quality=40)
        for left, right in (("friends", "pyq"), ("bloodline", "wingfire"), ("wingfire", "chapters")):
            ta, tb = a[left]["tool"] if isinstance(a[left], dict) else None, a[right]["tool"] if isinstance(a[right], dict) else None
            check(f"E: side by side, {left} and {right} show different Rank tools", ta and tb and ta != tb, (ta, tb))

        # The next edition: the server's clock 12 hours on; Home reads it again.
        server["shift"] += EDITION_S * 1000
        # A story's close can still be running: wait only for the new page to begin (once more if the first is cut
        # short); Home showing its Stories row below is the real check.
        for attempt in (1, 2):
            try:
                await page.goto(BASE, wait_until="commit", timeout=45000)
                break
            except Exception:
                if attempt == 2:
                    raise
                await asyncio.sleep(2)
        await page.wait_for_selector(tid("home-stories"), timeout=90000)
        await asyncio.sleep(3)
        nb = await edition_round(page, "E+1")
        for sid in NAMES:
            x, y = a.get(sid), nb.get(sid)
            if isinstance(x, dict) and isinstance(y, dict):
                check(f"E+1 {sid}: a different Rank tool", x["tool"] != y["tool"], (x["tool"], y["tool"]))
                check(f"E+1 {sid}: a different spotlight", x["spot"] != y["spot"], (x["spot"], y["spot"]))
        await page.click(tid("story-ring-pyq"))
        await page.wait_for_selector(tid("story-action-2"), timeout=20000)
        await asyncio.sleep(2)
        await page.screenshot(path=f"{OUT}/pyq_{W}.jpeg", quality=40)
        await page.click(tid("story-close"))

        check("no page errors", not errs, errs[:3])
        check("no website writes", not blocked, blocked)
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed: {BAD}")

asyncio.run(main())
