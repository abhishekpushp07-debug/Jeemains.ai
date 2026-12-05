# Solution pocket 17 (4 Dec 2026): the result marks the questions whose solution was opened during the paper. Read-only:
# a real submitted High Chance result of TEST 9000004282 (46fc90a3…) is read from the website; inside this check only,
# its reply gets the website's new fields (pack v7 §2.9, sample 19) on question 1. A second look without them: nothing new.
import asyncio, json, os, sys, time
from playwright.async_api import async_playwright
WIDTH = int(sys.argv[1]) if len(sys.argv) > 1 else 390  # python3 tests/solution_result_check.py [390|340]

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
RID = "46fc90a3-7424-4dde-92ff-0c23cfce2515"
OUT = "/tmp/solution_result"
OK, BAD, blocked, errors = [], [], [], []
tid = lambda t: f'[data-testid="{t}"]'

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:260]}]" if info else ""), flush=True)

async def visible(page, t):
    return await page.locator(tid(t)).count() > 0 and await page.locator(tid(t)).first.is_visible()

async def open_solutions(ctx, flags):
    page = await ctx.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    async def results(route):
        resp = await route.fetch()
        body = await resp.json()
        if flags and isinstance(body.get("data"), dict):
            d = body["data"]
            d["solution_seen"] = {"count": 1, "seconds": 75.0, "solution_time_over": False}
            for i, q in enumerate(d.get("questions") or []):
                q["solution_seen_in_test"] = i == 0
                q["solution_seen_seconds"] = 75.0 if i == 0 else 0
        await route.fulfill(response=resp, body=json.dumps(body))
    await page.route(f"**/attempts/{RID}/results**", results)
    await page.goto(f"{BASE}/result/{RID}")
    await page.wait_for_selector(tid("result-tab-solutions"), timeout=90000)
    await page.click(tid("result-tab-solutions"))
    await page.wait_for_selector(tid("solution-card"), timeout=30000)
    await asyncio.sleep(1)
    return page

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": WIDTH, "height": 844})
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url and "/solution-open" not in r.url:
                blocked.append(f"{r.method} {r.url}"); await route.fulfill(status=418, body="{}")
            elif r.method != "GET" and "/solution-open" in r.url:
                await route.fulfill(status=200, content_type="application/json", body="{}")  # not sent: a look only
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page()
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004282")
        await page.fill(tid("entry-pin-input"), "4282")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
        await page.close()

        page = await open_solutions(ctx, True)
        line = await page.locator(tid("solution-seen-summary")).inner_text() if await visible(page, "solution-seen-summary") else ""
        check("seen: the line above the solutions", "Paper ke dauraan 1 sawaal ka solution dekha (1 min)" in line, line)
        check("seen: it says the answer counted is the one before", "jawab wahi gina gaya" in line, line)
        check("seen: question 1 carries the mark", await visible(page, "solution-seen-mark"))
        check("seen: the filter is there", await visible(page, "solution-filter-seen"))
        await page.screenshot(path=f"{OUT}/seen.png")
        await page.click(tid("solution-filter-seen"))
        await asyncio.sleep(0.8)
        rail = await page.locator('[data-testid^="solution-question-"]:not([data-testid="solution-question-rail"])').count()
        check("seen: the filter keeps only that question", rail == 1, rail)
        check("seen: its card shows the mark", await visible(page, "solution-seen-mark"))
        await page.click(tid("solution-filter-all"))
        await asyncio.sleep(0.8)
        check("seen: All shows every question again", await page.locator('[data-testid^="solution-question-"]:not([data-testid="solution-question-rail"])').count() > 1, await page.locator('[data-testid^="solution-question-"]:not([data-testid="solution-question-rail"])').count())
        await page.close()

        page = await open_solutions(ctx, False)
        check("plain: no line", not await visible(page, "solution-seen-summary"))
        check("plain: no mark", not await visible(page, "solution-seen-mark"))
        check("plain: no filter", not await visible(page, "solution-filter-seen"))
        check("plain: the old filters stay", await visible(page, "solution-filter-incorrect") and await visible(page, "solution-filter-marked"))
        await page.close()
        await b.close()
    check("no page errors", not errors, errors[:3])
    check("nothing written to the website", not blocked, blocked[:5])
    print(f"\n{len(OK)} passed, {len(BAD)} failed", flush=True)

asyncio.run(main())
