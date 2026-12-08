# Stories 2.0 Phase 2: owner page 'Your own story cards', every owner answer given IN THE BROWSER (no real sign-in, nothing saved).
# Checks: add a card, fill it, Save sends exactly what was written; a refusal is shown and Save comes back; the saved
# cards come back with their ids; Remove takes a card out of the list; Add stops at 8; no sideways scroll at 390/340.
import asyncio, json
from playwright.async_api import async_playwright
BASE = [l.split("=", 1)[1].strip().rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, puts, errs, real = [], [], [], [], []
def check(n, c, info=""):
    (OK if c else BAD).append(n); print(("PASS " if c else "FAIL ") + n + (f"  [{str(info)[:240]}]" if info else ""), flush=True)
ITEMS = [{"id": i, "name": n, "state": s} for i, n, s in (("friends", "Friends", "live"), ("pyq", "JEE PYQs", "live"), ("bitsat", "BITSAT", "live"),
         ("bloodline", "Bloodline", "live"), ("wingfire", "Wing Fire", "live"), ("chapters", "Chapter-wise", "live"),
         ("comedk", "COMEDK Mocks", "soon"), ("wb", "WB Mocks", "soon"), ("advanced", "JEE Advanced Mock", "soon"))]
TAPS = {"from": "2026-11-25", "to": "2026-12-08", "cards": {"ab12cd34": 7}, "days": [],
        "stories": [{"id": i["id"], "open": 3, "main": 2, "second": 1, "card": 7 if i["id"] == "pyq" else 0} for i in ITEMS]}
D = {"date": None, "source": None, "by": None, "at": None}
DATES = {"comedk": D, "wb": D, "advanced": D}

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for W in (390, 340):
            ctx = await b.new_context(viewport={"width": W, "height": 844})
            saved = [{"id": "ab12cd34", "story": "pyq", "title": "Pehla card", "line": "", "label": "Kholo", "to": "rank", "when": "all", "start": None, "end": None, "on": True}]
            async def owner(route):
                r = route.request
                if r.url.endswith("/owner/stories/data") and r.method == "GET":
                    await route.fulfill(json={"who": "te***@test", "version": "x", "items": ITEMS, "defaults": ITEMS, "updated_at": None, "updated_by": None, "dates": DATES, "cards": saved})
                elif r.url.endswith("/owner/stories/cards") and r.method == "PUT":
                    body = json.loads(r.post_data); puts.append(body)
                    if any(c["title"] == "bad" for c in body["items"]):
                        await route.fulfill(status=422, json={"detail": "Write the card's title."})
                    else:
                        back = [{**c, "id": c["id"] or f"new{k:05d}"} for k, c in enumerate(body["items"])]
                        await route.fulfill(json={"who": "te***@test", "dates": DATES, "cards": back})
                elif r.url.endswith("/owner/stories/taps") and r.method == "GET":
                    await route.fulfill(json=TAPS)
                elif r.url.split("?")[0].endswith("/owner/stories"):
                    await route.continue_()
                else:
                    real.append(f"{r.method} {r.url}"); await route.fulfill(status=418, json={})
            await ctx.route("**/api/owner/**", owner)
            page = await ctx.new_page(); page.on("pageerror", lambda e: errs.append(str(e)))
            await page.goto(BASE + "/api/owner/stories"); await page.wait_for_selector(tid("stories-cards"), state="visible", timeout=30000)
            await page.wait_for_selector(tid("stories-cardrow-0"), timeout=15000)
            await page.wait_for_selector(tid("stories-taps-row-pyq"), timeout=15000)
            cells = await page.locator(tid("stories-taps-row-pyq") + " td").all_inner_texts()
            check(f"{W}: taps table: a row per story with its counts", await page.locator('[data-testid^="stories-taps-row-"]').count() == 9 and cells == ["JEE PYQs", "3", "2", "1", "7"], cells)
            check(f"{W}: a saved card shows how often its button was tapped", "tapped 7 times" in await page.inner_text(tid("stories-card-taps-0")))
            check(f"{W}: the saved card is shown", await page.input_value(tid("stories-card-title-0")) == "Pehla card" and await page.input_value(tid("stories-card-to-0")) == "rank")
            await page.click(tid("stories-card-add"))
            await page.select_option(tid("stories-card-story-1"), "wb")
            await page.fill(tid("stories-card-title-1"), "bad")
            await page.fill(tid("stories-card-label-1"), "Dekho")
            await page.click(tid("stories-cards-save")); await asyncio.sleep(0.8)
            check(f"{W}: a refusal is shown and Save comes back", "title" in await page.inner_text(tid("stories-cards-note")) and not await page.is_disabled(tid("stories-cards-save")))
            await page.fill(tid("stories-card-title-1"), "  Naya card ")
            await page.fill(tid("stories-card-line-1"), "Ek line")
            await page.select_option(tid("stories-card-to-1"), "gang")
            await page.select_option(tid("stories-card-when-1"), "evening")
            await page.fill(tid("stories-card-start-1"), "2027-01-01")
            await page.click(tid("stories-card-on-0"))
            await page.click(tid("stories-cards-save")); await asyncio.sleep(0.8)
            want = [{"id": "ab12cd34", "story": "pyq", "title": "Pehla card", "line": "", "label": "Kholo", "to": "rank", "when": "all", "start": None, "end": None, "on": False},
                    {"id": None, "story": "wb", "title": "Naya card", "line": "Ek line", "label": "Dekho", "to": "gang", "when": "evening", "start": "2027-01-01", "end": None, "on": True}]
            check(f"{W}: Save sends exactly what was written", puts[-1] == {"items": want}, puts[-1])
            check(f"{W}: saved note", "Saved" in await page.inner_text(tid("stories-cards-note")))
            await page.click(tid("stories-card-remove-0"))
            check(f"{W}: Remove takes the card out of the list", await page.locator('[data-testid^="stories-cardrow-"]').count() == 1
                  and await page.input_value(tid("stories-card-title-0")) == "Naya card")
            for _ in range(7):
                await page.click(tid("stories-card-add"))
            check(f"{W}: Add stops at 8", await page.locator('[data-testid^="stories-cardrow-"]').count() == 8 and await page.is_disabled(tid("stories-card-add")))
            sw = await page.evaluate("() => document.documentElement.scrollWidth")
            check(f"{W}: no sideways scroll", sw <= W, sw)
            await page.screenshot(path=f"/tmp/owner_cards_{W}.jpeg", quality=40)
            await ctx.close(); puts.clear()
        check("no page errors / no real owner calls", not errs and not real, (errs[:2], real[:3]))
        print(f"RESULT: {len(OK)} passed, {len(BAD)} failed: {BAD}")
        await b.close()
asyncio.run(main())
