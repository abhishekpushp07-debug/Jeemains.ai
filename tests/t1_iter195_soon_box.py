# T1 iter195: the WHOLE coming-soon card (story-soon) ends above story-action, the picture (story-soon-scene) gives up
# height on short screens and stays large on tall ones; today/over states (GET /api/app/stories rewritten in the
# browser) also fit; screen-reader label per state. Usage: python3 tests/t1_iter195_soon_box.py <w> <h> [rm]. Read-only.
import asyncio, sys
from datetime import datetime, timezone
from playwright.async_api import async_playwright
W, H, RM = int(sys.argv[1]), int(sys.argv[2]), (len(sys.argv) > 3 and sys.argv[3] == "rm")
BASE = [l.split("=", 1)[1].strip().rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, errs, blocked = [], [], [], []
S = {"now": None, "dates": None}
IST_S, EDITION_S = 19800, 12 * 3600
def check(n, c, info=""):
    (OK if c else BAD).append(n); print(("PASS " if c else "FAIL ") + n + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def front_box(page, sel):
    loc = page.locator(sel)
    for i in range(await loc.count()):
        bb = await loc.nth(i).bounding_box()
        if bb and bb["width"] > 0 and 0 <= bb["x"] < W: return bb
    return None

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H}, reduced_motion="reduce" if RM else "no-preference")
        async def jl(route):
            if route.request.method != "GET" and "/api/jl/auth" not in route.request.url:
                blocked.append(route.request.url); await route.fulfill(status=418, body="{}")
            else: await route.continue_()
        async def stories(route):
            resp = await route.fetch(); body = await resp.json()
            if S["now"]:
                e = (S["now"] // 1000 + IST_S) // EDITION_S
                body.update(now=S["now"], edition=e, next_at=((e + 1) * EDITION_S - IST_S) * 1000)
            if S["dates"]: body["dates"] = S["dates"]
            await route.fulfill(status=200, json=body, headers={"cache-control": "no-store"})
        await ctx.route("**/api/jl/**", jl); await ctx.route("**/api/app/stories", stories)
        page = await ctx.new_page(); page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281"); await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-stories"), timeout=90000); await asyncio.sleep(3)
        passes = [("real", None, None),
                  ("rewritten", int(datetime(2027, 5, 22, 6, 30, tzinfo=timezone.utc).timestamp() * 1000), {"comedk": "2027-05-22", "wb": "2027-05-01", "advanced": "2027-05-23"})]
        want = {"real": {"comedk": "none", "wb": "none", "advanced": "days"}, "rewritten": {"comedk": "today", "wb": "over", "advanced": "days"}}
        said = {"none": "Tareekh abhi announce nahi hui", "today": "Aaj exam hai", "over": "Exam ho gaya", "days": "din baaki"}
        for name, now, dates in passes:
            if now:
                S["now"], S["dates"] = now, dates
                await page.goto(BASE); await page.wait_for_selector(tid("home-stories"), timeout=90000); await asyncio.sleep(3)
            for sid in ("comedk", "wb", "advanced"):
                await page.locator(tid(f"story-ring-{sid}")).scroll_into_view_if_needed()
                await page.click(tid(f"story-ring-{sid}")); await page.wait_for_selector(tid(f"story-page-{sid}")); await asyncio.sleep(1.5)
                pg = tid(f"story-page-{sid}")
                card, scene, act = await front_box(page, f"{pg} {tid('story-soon')}"), await front_box(page, f"{pg} {tid('story-soon-scene')}"), await front_box(page, tid("story-action"))
                st = await page.eval_on_selector_all(f"{pg} [data-testid^='story-soon-state-']", "els => els.map(e => e.getAttribute('data-testid'))")
                lab = await page.locator(tid("story-viewer") + " [aria-label]").first.get_attribute("aria-label")
                k = want[name][sid]
                check(f"{name} {sid} {W}x{H}: state {k}", st == [f"story-soon-state-{k}"], st)
                check(f"{name} {sid}: label ends with '{said[k]}'", lab and lab.endswith(said[k]) and " · " in lab, lab)
                check(f"{name} {sid}: whole story-soon bottom <= story-action top", card and act and card["y"] + card["height"] <= act["y"] + 1,
                      card and act and f"soon {card['y']:.0f}-{card['y']+card['height']:.0f}, action top {act['y']:.0f}, scene h {scene and round(scene['height'])}")
                check(f"{name} {sid}: card top below the story name (>= 60)", card and card["y"] >= 60, card)
                if H <= 700: check(f"{name} {sid}: scene gave up height (96..230)", scene and 96 <= scene["height"] <= 230, scene)
                else: check(f"{name} {sid}: scene still large on tall screen (>= 200)", scene and scene["height"] >= 200, scene)
                await page.screenshot(path=f"/tmp/t1_195_soon_{name}_{sid}_{W}x{H}.jpg", quality=40, type="jpeg")
                await page.click(tid("story-close")); await asyncio.sleep(0.6)
        check("no page errors", not errs, errs[:3]); check("no non-GET /api/jl", not blocked, blocked[:3])
        print(f"RESULT {W}x{H} rm={RM}: {len(OK)} passed, {len(BAD)} failed: {BAD}")
        await b.close()
asyncio.run(main())
