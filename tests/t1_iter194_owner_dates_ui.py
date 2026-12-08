# T1 iter194: owner page 'Exam dates' card, every owner answer given IN THE BROWSER (no real sign-in, nothing saved).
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
DATES = {"comedk": {"date": None, "source": None, "by": None, "at": None}, "wb": {"date": None, "source": None, "by": None, "at": None},
         "advanced": {"date": "2027-05-23", "source": "https://jeeadv.ac.in", "by": None, "at": None}}

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for W in (390, 340):
            ctx = await b.new_context(viewport={"width": W, "height": 844})
            dates = json.loads(json.dumps(DATES))
            async def owner(route):
                r = route.request
                if r.url.endswith("/owner/stories/data") and r.method == "GET":
                    await route.fulfill(json={"who": "te***@test", "version": "x", "items": ITEMS, "defaults": ITEMS, "updated_at": None, "updated_by": None, "dates": dates})
                elif r.url.endswith("/owner/stories/dates") and r.method == "PUT":
                    body = json.loads(r.post_data); puts.append(body)
                    if body.get("date") == "2027-02-27":
                        await route.fulfill(status=422, json={"detail": "That date does not exist."})
                    else:
                        dates[body["id"]] = {"date": body["date"], "source": body.get("source"), "by": "te***@test", "at": "2026-12-07T10:00:00+00:00"}
                        await route.fulfill(json={"who": "te***@test", "dates": dates})
                elif r.url.endswith("/owner/stories/taps") and r.method == "GET":
                    await route.fulfill(json={"from": "2026-11-25", "to": "2026-12-08", "stories": [], "days": [], "cards": {}})
                elif r.url.split("?")[0].endswith("/owner/stories"):
                    await route.continue_()
                else:
                    real.append(f"{r.method} {r.url}"); await route.fulfill(status=418, json={})
            await ctx.route("**/api/owner/**", owner)
            page = await ctx.new_page(); page.on("pageerror", lambda e: errs.append(str(e)))
            await page.goto(BASE + "/api/owner/stories"); await page.wait_for_selector(tid("stories-dates"), state="visible", timeout=30000)
            check(f"{W}: notes", [await page.inner_text(tid(f"stories-date-note-{i}")) for i in ("comedk", "wb", "advanced")] == ["Not announced", "Not announced", "Shipped with the app"])
            check(f"{W}: Remove disabled when no date", await page.is_disabled(tid("stories-date-remove-wb")) and not await page.is_disabled(tid("stories-date-remove-advanced")))
            await page.click(tid("stories-date-save-wb"))
            check(f"{W}: Save with no date -> 'Pick the date first.' and no PUT", (await page.inner_text(tid("stories-date-note-wb"))) == "Pick the date first." and not puts)
            await page.fill(tid("stories-date-wb"), "2027-02-27"); await page.click(tid("stories-date-save-wb")); await asyncio.sleep(0.8)
            check(f"{W}: server refusal shown", "does not exist" in await page.inner_text(tid("stories-date-note-wb")) and not await page.is_disabled(tid("stories-date-save-wb")))
            await page.fill(tid("stories-date-wb"), "2027-04-26"); await page.fill(tid("stories-source-wb"), "https://wbjeeb.nic.in")
            await page.click(tid("stories-date-save-wb")); await asyncio.sleep(0.8)
            check(f"{W}: saved note + Remove enabled", "Saved" in await page.inner_text(tid("stories-date-note-wb")) and not await page.is_disabled(tid("stories-date-remove-wb")), puts[-1])
            await page.click(tid("stories-date-remove-advanced")); await asyncio.sleep(0.8)
            check(f"{W}: remove sends date null", puts[-1] == {"id": "advanced", "date": None, "source": None} and "Removed" in await page.inner_text(tid("stories-date-note-advanced")))
            sw = await page.evaluate("() => document.documentElement.scrollWidth")
            check(f"{W}: no sideways scroll", sw <= W, sw)
            await ctx.close(); puts.clear()
        check("no page errors / no real owner calls", not errs and not real, (errs[:2], real[:3]))
        print(f"RESULT: {len(OK)} passed, {len(BAD)} failed: {BAD}")
        await b.close()
asyncio.run(main())
