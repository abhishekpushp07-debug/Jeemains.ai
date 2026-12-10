# SC2 (plan/plan_contacts_stories.md): the three "Jaldi aa raha" stories made proper. TEST A (9000004281), read-only
# (non-GET under /api/jl outside /auth answered 418 and listed). Usage: python3 tests/stories_soon_check.py [width]
# Checks, for JEE Advanced Mock, WB Mocks and COMEDK Mocks: the ring on Home moves like the others (not grey, not dashed)
# with a JALDI badge; inside, slide 1 has the exam's picture and "It's coming soon"; slide 2 the date (JEE Advanced:
# 23 May 2027, official, days left; WBJEE / COMEDK: not announced, expected + last time) as our server sends it;
# slide 3 the predictor; every slide's button "Rank Predictor kholo" opens the Rank tab's College predictor on that
# exam, the viewer gone; the picture fits the screen with the button visible; no page errors, no website writes.
import asyncio, datetime, os, sys
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
H = 844
OUT = "/tmp/stories_sc2"
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked = [], [], []
NAMES = {"advanced": "JEE Advanced Mock", "wb": "WB Mocks", "comedk": "COMEDK Mocks"}
RANK = {"advanced": "adv", "wb": "wb", "comedk": "comedk"}

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def label(page):
    el = page.locator(tid("story-viewer") + " [aria-label]").first
    return ((await el.get_attribute("aria-label")) or "") if await el.count() else ""

async def button(page):
    b = page.locator(tid("story-action"))
    return (await b.inner_text()).strip().split("\n")[0] if await b.count() else ""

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
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281")
        await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-stories"), timeout=60000)
        await asyncio.sleep(2.5)
        cfg = await page.evaluate("(u) => fetch(u + '/api/app/stories').then(r => r.json())", BASE)
        when = {s["id"]: s.get("when") for s in cfg["items"]}
        check("server sends the dates (when) for the three", all(when.get(i) for i in NAMES), when)
        check("JEE Advanced: 23 May 2027, official", (when.get("advanced") or {}).get("date") == "2027-05-23" and (when.get("advanced") or {}).get("official") is True, when.get("advanced"))

        # 1. On Home: moving like the others (not grey, not dashed), JALDI badge.
        for sid in NAMES:
            ring = page.locator(tid(f"story-ring-{sid}"))
            await ring.scroll_into_view_if_needed()
            moving = await page.locator(tid(f"story-ring-{sid}-new")).count() == 1
            arcs = await page.evaluate(f"""() => document.querySelectorAll('[data-testid="story-ring-{sid}-new"] circle').length""")
            check(f"{sid}: moving 5-colour ring on Home, JALDI badge", moving and arcs == 5 and "JALDI" in (await ring.inner_text()), (moving, arcs))
        await page.screenshot(path=f"{OUT}/rail_end_{W}.jpeg", quality=40, clip={"x": 0, "y": 130, "width": W, "height": 130})

        today = datetime.date.today()
        for sid, name in NAMES.items():
            await page.goto(f"{BASE}/stories/{sid}")
            await page.wait_for_selector(tid(f"story-page-{sid}"), timeout=60000)
            await asyncio.sleep(0.8)
            # Hold the slides still while reading them: press-and-hold pauses, release and tap right to move on.
            seen = []
            for i in range(3):
                lab = await label(page)
                pic = await page.locator(tid(f"story-page-{sid}") + " " + tid("story-picture")).count()
                btn = await button(page)
                bb = await page.locator(tid("story-action")).bounding_box() if btn else None
                seen.append((lab[len(name) + 2:], btn, pic))
                if i == 0:
                    await page.screenshot(path=f"{OUT}/{sid}_picture_{W}.jpeg", quality=45)
                    check(f"{sid}: slide 1 picture + 'It's coming soon'", pic == 1 and lab.endswith("It's coming soon"), (lab, pic))
                    pb = await page.locator(tid(f"story-page-{sid}") + " " + tid("story-picture")).bounding_box()
                    check(f"{sid}: picture fits and the button stays on screen", pb and pb["x"] >= 0 and pb["x"] + pb["width"] <= W + 1 and bb and bb["y"] + bb["height"] <= H, (pb, bb))
                if i == 1:
                    await page.screenshot(path=f"{OUT}/{sid}_date_{W}.jpeg", quality=45)
                    body = await page.locator(tid(f"story-page-{sid}")).inner_text()
                    if sid == "advanced":
                        left = (datetime.date(2027, 5, 23) - today).days
                        check("advanced: slide 2 '23 May 2027', official, Sunday, days left", "23 May 2027" in lab and "OFFICIAL" in body and "Sunday" in body and str(left) in body, (lab, left))
                    else:
                        last = {"wb": "24 May 2026", "comedk": "9 May 2026"}[sid]
                        check(f"{sid}: slide 2 not announced, expected + last time", "Date abhi aayi nahi" in lab and "Ummeed" in body and last in body, (lab, body[:200]))
                if i == 2:
                    check(f"{sid}: slide 3 the predictor", lab.endswith("Kaunsa college milega?"), lab)
                check(f"{sid}: slide {i + 1} has 'Rank World kholo'", btn == "Rank World kholo", btn)  # owner 10 Dec: "predictor" -> "world"
                await page.mouse.click(W * 0.85, H / 2)
                await asyncio.sleep(0.8)
            print(f"  {sid} slides:", seen, flush=True)

            # The button: Rank tab, College predictor, this exam; the viewer gone.
            await page.goto(f"{BASE}/stories/{sid}")
            await page.wait_for_selector(tid(f"story-page-{sid}"), timeout=60000)
            await asyncio.sleep(0.8)
            await page.click(tid("story-action"))
            try:
                await page.wait_for_selector(tid("rank-screen"), timeout=30000)
                await asyncio.sleep(1.5)
                tab = page.locator(tid(f"rank-exam-{RANK[sid]}"))
                sel = await tab.get_attribute("aria-selected") if await tab.count() else None
                gone = await page.locator(tid("story-viewer")).count() == 0
                check(f"{sid}: button opens Rank, College predictor on {RANK[sid]}, viewer gone", sel == "true" and gone, (sel, gone, page.url))
                await page.screenshot(path=f"{OUT}/{sid}_rank_{W}.jpeg", quality=40)
            except Exception as e:
                check(f"{sid}: button opens Rank, College predictor on {RANK[sid]}, viewer gone", False, e)

        check("no page errors", not errs, errs[:3])
        check("no website writes", not blocked, blocked)
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed: {BAD}")

asyncio.run(main())
