# Pocket 6 (plan.md, Phase 1): the real website, TEST accounts ONLY (9000004281 = A, 9000004282 = B). No app code changes.
#   python3 tests/live_pocket6.py reads        read only: My Tests counts from the website; the students' server's tags switch
#   python3 tests/live_pocket6.py solution     TEST A: ONE real chapter test: start, the Solution button on Q1 from the start
#                                              reply, open/close, the answer kept, the paper clock stopped, a second sheet left
#                                              to run its 10 minutes, manual submit, "Solution dekha" on the result
#   python3 tests/live_pocket6.py chapterwise  TEST B: ONE real chapter-wise mock: made, started, "Mere High chance mocks"
#                                              shows Resume, then submitted and it shows Result
# What it makes on a TEST account stays there; nothing is deleted.
import asyncio, json, os, re, sys, time, uuid
import httpx
from playwright.async_api import async_playwright

STAGE = sys.argv[1] if len(sys.argv) > 1 else "reads"
BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
LOCAL = "http://localhost:8001/api"
STUDENTS = "https://jeelive-mobile.emergent.host/api"  # the server students' phones use (read only here)
OUT = f"/tmp/live_pocket6_{STAGE}"
OK, BAD, errors, notes = [], [], [], []
tid = lambda t: f'[data-testid="{t}"]'


def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:400]}]" if info != "" else ""), flush=True)


def note(*a):
    notes.append(" ".join(str(x) for x in a)); print("NOTE", *a, flush=True)


def api_session(phone, pin):
    c = httpx.Client(timeout=60)
    h = {"X-JL-Sid": "p6-" + uuid.uuid4().hex, "Content-Type": "application/json"}
    st = c.post(f"{LOCAL}/jl/auth/phone", headers=h, json={"phone": phone, "pin": pin}).status_code
    return c, h, st


def reads():
    c, h, st = api_session("9000004281", "4281")
    check("TEST A signs in", st == 200, st)
    r = c.get(f"{LOCAL}/jl/my/tests?tab=completed&page=1&q=&status=all&exam=", headers=h)
    d = (r.json() or {}).get("data") or {}
    kc = d.get("kind_counts")
    check("My Tests: the website sends kind_counts", isinstance(kc, dict) and isinstance(kc.get("all"), int), (r.status_code, kc))
    note("kind_counts (completed, TEST A):", json.dumps(kc))
    for kind in ("chapter", "score200", "choice", "pyq", "mock"):
        r2 = c.get(f"{LOCAL}/jl/my/tests?tab=completed&page=1&q=&status=all&exam=&kind={kind}", headers=h)
        d2 = (r2.json() or {}).get("data") or {}
        items = d2.get("items") or []
        same = all(i.get("test_kind") == kind for i in items)
        want = (kc or {}).get(kind, 0)
        check(f"My Tests: kind={kind} accepted, its rows all {kind}, its total = the chip's number", r2.status_code == 200 and same and d2.get("total") == want,
              (r2.status_code, len(items), d2.get("total"), want))
    r = c.get(f"{LOCAL}/jl/my/tests?tab=progress&page=1&q=&status=all&exam=", headers=h)
    note("kind_counts (in progress, TEST A):", json.dumps(((r.json() or {}).get("data") or {}).get("kind_counts")))
    r = c.get(f"{LOCAL}/jl/my/tests?tab=saved&page=1&q=&status=all&exam=", headers=h)
    note("kind_counts (saved, TEST A):", json.dumps(((r.json() or {}).get("data") or {}).get("kind_counts")))
    # Score 200 tags: the preview server answers them; the students' server only after Publish.
    sw_prev = c.get(f"{LOCAL}/app/switches").json()
    try:
        sw_live = httpx.get(f"{STUDENTS}/app/switches", timeout=30, headers={"User-Agent": "Mozilla/5.0 (Linux; Android 14) Chrome/131 Mobile"}).json()
    except Exception as e:  # noqa: BLE001
        sw_live = {"error": repr(e)}
    note("tags switch: preview", sw_prev.get("tags"), "| students' server", sw_live.get("tags"))
    check("preview server: tags on", sw_prev.get("tags") is True, sw_prev.get("tags"))


async def sign_in(page, phone, pin):
    await page.goto(BASE)
    await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
    await page.fill(tid("entry-phone-input"), phone)
    await page.fill(tid("entry-pin-input"), pin)
    await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
    await page.click(tid("entry-continue-button"))
    await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)


async def txt(page, t):
    loc = page.locator(tid(t))
    return (await loc.first.inner_text()).strip() if await loc.count() else ""


async def until(fn, secs, every=0.5):
    end = time.time() + secs
    while time.time() < end:
        if await fn():
            return True
        await asyncio.sleep(every)
    return False


async def solution(ctx):
    page = await ctx.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    seen = []  # (time, method, path, status, json) of the website's answers through the preview server

    async def on_response(r):
        if "/api/jl/" not in r.url:
            return
        body = None
        try:
            if "json" in (r.headers.get("content-type") or ""):
                body = await r.json()
        except Exception:  # noqa: BLE001
            pass
        seen.append((time.time(), r.request.method, r.url.split("/api/jl/")[1].split("?")[0], r.status, body))
    page.on("response", on_response)
    await sign_in(page, "9000004281", "4281")
    check("TEST A signed in", True)
    await page.goto(BASE + "/catalogue?slug=jee-main&kind=chapters")
    await page.wait_for_selector('[data-testid^="set-row-"]', timeout=60000)
    await asyncio.sleep(2)
    rows, pick = page.locator('[data-testid^="set-row-"]'), None
    for i in range(await rows.count()):
        lab = await rows.nth(i).get_attribute("aria-label") or ""
        if lab.endswith(". Start"):
            pick = rows.nth(i); note("paper:", lab); break
    check("a chapter test with Start", pick is not None)
    await pick.click()
    await page.wait_for_selector(tid("set-start-button"), timeout=30000)
    await asyncio.sleep(2)
    await page.click(tid("set-start-button"))
    await page.wait_for_selector(tid("get-ready-screen"), timeout=40000)
    start = next((s for s in seen if s[1] == "POST" and re.search(r"sets/[^/]+/start$", s[2])), None)
    data = ((start or [None] * 5)[4] or {}).get("data") or {}
    block = data.get("solution")
    check("the start reply carries the Solution block", isinstance(block, dict), (start and start[3], sorted(data)[:40]))
    note("start reply solution block:", json.dumps(block)[:600] if block is not None else None, "| test_kind:", data.get("test_kind"), "| questions:", len(data.get("questions") or []),
         "| minutes:", data.get("duration_minutes") or data.get("minutes"))
    offered = isinstance(block, dict) and block.get("offered") is True
    check("Solution offered for this paper (website's switch)", offered, (block or {}).get("offered"))
    t_start = start[0] if start else time.time()
    check("Get Ready shows the Solution toggle", await until(lambda: page.locator(tid("get-ready-solution-toggle")).is_visible(), 10))
    await page.screenshot(path=f"{OUT}/1_get_ready.jpeg", type="jpeg", quality=45)
    await page.wait_for_selector(tid("get-ready-begin") + ':not([aria-disabled="true"])', timeout=60000)
    await page.click(tid("get-ready-begin"))
    await page.wait_for_selector('[data-testid^="player-option-"], [data-testid="player-integer-input"]', timeout=30000)
    shown = await until(lambda: page.locator(tid("player-solution-button")).is_visible(), 10, 0.25)
    t_button = time.time()
    reads_before = [s for s in seen if s[0] < t_button and s[1] == "GET" and "/solution" in s[2]]
    check("Q1: the Solution button is there right away", shown, round(t_button - t_start, 1))
    check("Q1: no extra Solution read was needed for it", not reads_before, [s[2] for s in reads_before])
    check("Q1: the button opens (not grey)", await page.locator(tid("player-solution-button")).get_attribute("aria-disabled") != "true",
          await txt(page, "player-solution-label"))
    await page.screenshot(path=f"{OUT}/2_q1_button.jpeg", type="jpeg", quality=45)
    if not offered or not shown:
        return
    # Answer Q1, then open its Solution
    if await page.locator(tid("player-option-A")).count():
        await page.click(tid("player-option-A"))
    else:
        await page.fill(tid("player-integer-input"), "1")
    check("Q1 answer saved", await until(lambda: _saved(page), 20))
    timer0 = await txt(page, "player-timer")
    await page.click(tid("player-solution-button"))
    check("sheet opens", await until(lambda: page.locator(tid("solution-sheet")).is_visible(), 20))
    opened = next((s for s in reversed(seen) if s[1] == "POST" and s[2].endswith("solution/open")), None)
    od = ((opened or [None] * 5)[4] or {}).get("data") or {}
    note("open reply:", opened and opened[3], json.dumps({k: od.get(k) for k in ("deadline", "server_now", "duplicate")}), json.dumps((od.get("state") or {}).get("open"))[:300])
    check("the website opened it (200)", opened is not None and opened[3] == 200, opened and opened[3])
    await asyncio.sleep(3)
    cd1, pc1 = await txt(page, "solution-sheet-countdown"), await txt(page, "solution-sheet-paper-clock")
    has_body = any([await page.locator(tid(t)).count() for t in ("solution-sheet-key", "solution-sheet-text", "solution-sheet-key-only")])
    await page.screenshot(path=f"{OUT}/3_sheet.jpeg", type="jpeg", quality=45)
    await asyncio.sleep(6)
    cd2, pc2 = await txt(page, "solution-sheet-countdown"), await txt(page, "solution-sheet-paper-clock")
    check("sheet: its 10-minute countdown runs", cd1 and cd2 and cd1 != cd2, (cd1, cd2))
    check("sheet: the paper's clock stands still", pc1 and pc1 == pc2, (timer0, pc1, pc2))
    check("sheet: the answer key / solution is there", has_body)
    check("sheet: the locked-answer line", await page.locator(tid("solution-sheet-locked")).count() > 0, await txt(page, "solution-sheet-locked"))
    await page.click(tid("solution-sheet-close"))
    check("sheet closes", await until(lambda: _gone(page, "solution-sheet"), 15))
    closed = next((s for s in reversed(seen) if s[1] == "POST" and s[2].endswith("solution/close")), None)
    check("the website closed it (200)", closed is not None and closed[3] == 200, closed and closed[3])
    check("Q1: answer locked", await until(lambda: page.locator(tid("player-solution-locked")).is_visible(), 10), await txt(page, "player-solution-locked"))
    await page.screenshot(path=f"{OUT}/4_q1_locked.jpeg", type="jpeg", quality=45)
    # Q2: open and leave it to run out its 10 minutes
    await page.click(tid("player-next-button"))
    await asyncio.sleep(2)
    await page.click(tid("player-solution-button"))
    check("Q2 sheet opens", await until(lambda: page.locator(tid("solution-sheet")).is_visible(), 20))
    t2 = time.time()
    note("waiting for Q2's 10 minutes to end ...")
    ended = await until(lambda: _gone(page, "solution-sheet"), 11 * 60, 2)
    check("after 10 minutes the sheet ends by itself", ended, round(time.time() - t2))
    check("…in about 10 minutes", ended and 570 <= time.time() - t2 <= 640, round(time.time() - t2))
    check("Q2 locked after its time", await until(lambda: page.locator(tid("player-solution-locked")).is_visible(), 15), await txt(page, "player-solution-locked"))
    await page.screenshot(path=f"{OUT}/5_q2_time_over.jpeg", type="jpeg", quality=45)
    t3 = await txt(page, "player-timer"); await asyncio.sleep(5); t4 = await txt(page, "player-timer")
    check("the paper's clock runs again", t3 != t4, (t3, t4))
    # Submit
    await page.click(tid("player-submit-top"))
    await page.wait_for_selector(tid("player-confirm-submit"), timeout=10000)
    await page.click(tid("player-confirm-submit"))
    check("manual submit -> result", await until(lambda: _url_has(page, "/result/"), 60), page.url)
    note("result:", page.url)
    await page.wait_for_selector(tid("result-tab-solutions"), timeout=60000)
    await page.click(tid("result-tab-solutions"))
    check("result: 'Solution dekha' line", await until(lambda: page.locator(tid("solution-seen-summary")).is_visible(), 30), await txt(page, "solution-seen-summary"))
    if await page.locator(tid("solution-filter-seen")).count():
        await page.click(tid("solution-filter-seen"))
        await asyncio.sleep(2)
        n = await page.locator('[data-testid^="solution-seen-mark"]').count()
        check("result: the seen filter has the two questions marked", n >= 2, n)
    await page.screenshot(path=f"{OUT}/6_result_seen.jpeg", type="jpeg", quality=45)


async def _saved(page):
    loc = page.locator(tid("player-save-label"))
    return await loc.count() and (await loc.inner_text()).strip().lower().startswith("saved")


async def _gone(page, t):
    return not await page.locator(tid(t)).count() or not await page.locator(tid(t)).first.is_visible()


async def _url_has(page, s):
    return s in page.url


async def chapterwise(ctx):
    c, h, st = api_session("9000004282", "4282")
    check("TEST B signs in (API)", st == 200, st)
    j = c.get(f"{LOCAL}/jl/high-chance/chapters?exam=jee-main", headers=h).json()
    phy = next(s for s in j["data"]["subjects"] if s["name"] == "Physics")
    ask = {"exam": "jee-main", "mode": "weightage", "chapters": [{"subject": "Physics", "key": ch["key"]} for ch in phy["chapters"][:2]], "total": 3}
    rv = c.post(f"{LOCAL}/jl/high-chance/chapterwise/review", headers=h, json=ask).json()["data"]
    expected = [{"subject": r["subject"], "key": r["key"], "n": r["n"]} for r in rv["rows"] if r["n"] > 0]
    made = c.post(f"{LOCAL}/jl/high-chance/chapterwise/papers", headers=h, json={**ask, "request_key": "app-p6-" + uuid.uuid4().hex[:16], "expected": expected})
    sid = ((made.json() or {}).get("data") or {}).get("set_id")
    check("a chapter-wise mock is made", made.status_code in (200, 201) and sid, (made.status_code, sid))
    mine = c.get(f"{LOCAL}/jl/high-chance/my-mocks?exam=jee-main&page=1&per_page=12", headers=h).json()["data"]
    top = mine["items"][0]
    num = top["number"]
    check("it is the newest in Mere mocks, not started", top.get("paper_id") == sid and top.get("state") in ("new", "start", "not_started", None), (top.get("number"), top.get("state")))
    page = await ctx.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    await sign_in(page, "9000004282", "4282")
    await page.goto(BASE + "/high-chance/mine")
    await page.wait_for_selector(tid(f"hc-mine-{num}-go"), timeout=60000)
    lab = (await txt(page, f"hc-mine-{num}-go")).split("\n")[-1].strip()
    check("Mere mocks: the new one says Start", lab == "Start", lab)
    await page.screenshot(path=f"{OUT}/1_mine_start.jpeg", type="jpeg", quality=45)
    await page.click(tid(f"hc-mine-{num}-go"))
    await page.wait_for_selector(tid("set-start-button"), timeout=40000)
    await asyncio.sleep(2)
    await page.click(tid("set-start-button"))
    await page.wait_for_selector(tid("get-ready-begin") + ':not([aria-disabled="true"])', timeout=60000)
    await page.click(tid("get-ready-begin"))
    await page.wait_for_selector('[data-testid^="player-option-"], [data-testid="player-integer-input"]', timeout=30000)
    if await page.locator(tid("player-option-A")).count():
        await page.click(tid("player-option-A"))
    else:
        await page.fill(tid("player-integer-input"), "1")
    check("answer saved", await until(lambda: _saved(page), 20))
    await page.click(tid("player-exit-button"))
    await page.wait_for_selector(tid("player-exit-confirm"), timeout=10000)
    await page.click(tid("player-exit-confirm"))
    await asyncio.sleep(3)
    await page.goto(BASE + "/high-chance/mine")
    await page.wait_for_selector(tid(f"hc-mine-{num}-go"), timeout=60000)
    ok = await until(lambda: _label_is(page, f"hc-mine-{num}-go", "Resume"), 30, 2)
    check("Mere mocks: it now says Resume", ok, await txt(page, f"hc-mine-{num}-go"))
    await page.screenshot(path=f"{OUT}/2_mine_resume.jpeg", type="jpeg", quality=45)
    await page.click(tid(f"hc-mine-{num}-go"))
    await page.wait_for_selector(tid("player-timer"), timeout=60000)
    await page.click(tid("player-submit-top"))
    await page.wait_for_selector(tid("player-confirm-submit"), timeout=10000)
    await page.click(tid("player-confirm-submit"))
    check("submit -> result", await until(lambda: _url_has(page, "/result/"), 60), page.url)
    await page.goto(BASE + "/high-chance/mine")
    await page.wait_for_selector(tid(f"hc-mine-{num}-go"), timeout=60000)
    ok = await until(lambda: _label_is(page, f"hc-mine-{num}-go", "Result"), 30, 2)
    check("Mere mocks: it now says Result", ok, await txt(page, f"hc-mine-{num}-go"))
    note("coverage line:", await txt(page, "hc-mine-coverage"))
    await page.screenshot(path=f"{OUT}/3_mine_result.jpeg", type="jpeg", quality=45)


async def _label_is(page, t, want):
    for _ in range(1):
        await page.reload()
        await page.wait_for_selector(tid(t), timeout=60000)
        await asyncio.sleep(2)
    return (await txt(page, t)).split("\n")[-1].strip() == want


async def main():
    os.makedirs(OUT, exist_ok=True)
    if STAGE == "reads":
        reads()
    else:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
            ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
            try:
                await (solution(ctx) if STAGE == "solution" else chapterwise(ctx))
            except Exception as e:  # noqa: BLE001
                check(f"{STAGE} ran to the end", False, repr(e)[:300])
                for pg in ctx.pages:
                    await pg.screenshot(path=f"{OUT}/err.jpeg", type="jpeg", quality=45)
            await b.close()
        check("no page errors", not errors, errors[:3])
    print("\nNOTES:\n" + "\n".join(notes))
    print(f"\n{len(OK)} passed, {len(BAD)} failed  ({STAGE})", flush=True)

asyncio.run(main())
