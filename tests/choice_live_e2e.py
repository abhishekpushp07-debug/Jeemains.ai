"""Student Choice END TO END on LIVE jeelive.ai, in the app (web preview), with TEST account B only (plan/plan.md Phase 2;
the owner keeps pick and random On on live). Never the owner's QA learner.
  python3 /app/tests/choice_live_e2e.py [random|pick|all]
Real writes go to the website for the TEST account: ONE random mock of 3 questions (made, started, one answer, handed in)
and ONE picked paper of 2 questions (made, not started). Only the Dream meter's writes are answered by the browser.
The server side is read back through the app's server (tests/misfire_live_e2e_api.py, its own session of the account)."""
import asyncio, json, os, re, sys

os.environ.update(MF_PHONE="9000004282", MF_PIN="4282", MF_STATE="/tmp/mf_live_b.json", BACKEND="http://localhost:8001")
PART = sys.argv[1] if len(sys.argv) > 1 else "all"
sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402
import misfire_live_e2e_api as m  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = m.PHONE, m.PIN
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
CHAPTER = "f6ad0ca5-b3c8-59dc-a814-e358c197dd7a"  # Mathematics 1, Sets and Relations (38 questions)
RES, ERRORS, MADE = [], [], []
tid = lambda t: f'[data-testid="{t}"]'  # noqa: E731
inner = lambda j: j["data"] if isinstance(j, dict) and isinstance(j.get("data"), dict) else j  # noqa: E731


def check(name, ok, info=""):
    RES.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info)[:500] if info != "" else ""), flush=True)


async def visible(page, t, timeout=20000):
    try:
        await page.wait_for_selector(tid(t), state="visible", timeout=timeout); return True
    except Exception:  # noqa: BLE001
        return False


async def txt(page, t):
    loc = page.locator(tid(t))
    return (await loc.first.inner_text()).strip() if await loc.count() else ""


async def setup(ctx):
    async def papers(route):  # what the app asks door C, and what the website says
        r = await route.fetch()
        try:
            said = await r.json()
        except Exception:  # noqa: BLE001
            said = None
        MADE.append((json.loads(route.request.post_data or "{}"), r.status, said))
        await route.fulfill(response=r)
    await ctx.route(re.compile(r".*/api/jl/choice/papers.*"), papers)
    await ctx.route(re.compile(r".*/api/rf/dream.*"), lambda route: route.fallback() if route.request.method == "GET"
                    else route.fulfill(status=200, content_type="application/json", body='{"ok":true,"dreams":[]}'))


async def to_set(page):
    for _ in range(90):
        if "/set/" in page.url:
            return page.url.split("/set/")[1].split("?")[0]
        await page.wait_for_timeout(1000)
    return ""


def minutes_of(d):
    r = d.get("rules") if isinstance(d.get("rules"), dict) else {}
    return d.get("minutes") or r.get("minutes") or (r.get("duration") or d.get("duration") or 0) / 60


async def part_random(page):
    await page.goto(BASE + "/choice", wait_until="domcontentloaded")
    ok = await visible(page, "choice-way-random", 60000)
    check("R1 /choice on live: 'Sawaal khud chuno' and 'Random mock' are open, nothing says 'Jald aa raha hai'",
          ok and await page.locator(tid("choice-way-pick")).count() == 1 and await page.locator(tid("choice-soon")).count() == 0)
    await page.click(tid("choice-way-random"))
    await visible(page, "choice-random-input")
    await page.fill(tid("choice-random-input"), "3")
    await page.wait_for_timeout(600)
    makeup, rule = await txt(page, "choice-random-makeup"), await txt(page, "choice-random-rule")
    check("R2 sheet: 3 sawaal = 1 + 1 + 1, 12 marks, +4 / -1, time 8 min (2.4 + 1.6 + 3.2 rounded up)", "12 marks" in rule and "8 min" in rule and "+4" in rule and "-1" in rule, (makeup.replace("\n", " "), rule))
    await page.click(tid("choice-random-make"))
    set_id = await to_set(page)
    ask, status, said = MADE[-1] if MADE else ({}, 0, None)
    check("R3 door C asked once: exam jee-main, mode random, count 3, a request_key", len(MADE) == 1 and ask.get("exam") == "jee-main" and ask.get("mode") == "random" and ask.get("count") == 3
          and re.fullmatch(r"[0-9a-f-]{36}", ask.get("request_key", "")) and set(ask) == {"exam", "request_key", "mode", "count"}, ask)
    check("R4 the website made the paper and the app opened its page", status in (200, 201) and bool(set_id) and inner(said).get("set_id") == set_id, (status, said, page.url))
    if not set_id:
        return
    st, s = m.jl("GET", f"my/sets/{set_id}")
    d = inner(s)
    print("   the paper:", {k: d.get(k) for k in ("title", "exam", "test_kind", "count", "maximum", "minutes", "rules", "subjects")}, flush=True)
    check("R5 the paper: test_kind 'choice', JEE Main, 3 questions, 12 marks, 8 minutes", st == 200 and d.get("test_kind") == "choice" and d.get("exam") == "JEE Main" and d.get("count") == 3
          and float(d.get("maximum") or 0) == 12 and round(minutes_of(d)) == 8, (st, d.get("test_kind"), d.get("count"), d.get("maximum"), minutes_of(d)))
    await visible(page, "set-start-button", 45000)
    page_text = await page.locator(tid("set-detail-screen")).inner_text()
    check("R6 its page says STUDENT CHOICE", "STUDENT CHOICE" in page_text.upper(), page_text[:160].replace("\n", " | "))
    st, again = m.jl("POST", "choice/papers", ask)
    check("R7 the same request_key again gives the SAME paper (never a second one)", st in (200, 201) and inner(again).get("set_id") == set_id, (st, again))
    st, bad = m.jl("POST", "choice/papers", {"exam": "jee-main", "request_key": ask["request_key"][:-4] + "0000", "mode": "random", "count": 500})
    check("R8 a count the website cannot make is refused with a sentence (422)", st == 422 and isinstance((bad.get("error") or {}).get("message"), str), (st, bad))
    await page.click(tid("set-start-button"))
    if await visible(page, "get-ready-begin", 30000):
        await page.click(tid("get-ready-begin"))
    ok = await visible(page, "player-screen", 40000)
    aid = page.url.split("/attempt/")[1].split("?")[0] if "/attempt/" in page.url else ""
    check("R9 Start opens the player", ok and bool(aid), page.url)
    if not aid:
        return
    st, a = m.jl("GET", f"attempts/{aid}")
    qs = inner(a).get("questions") or []
    subjects = [q.get("section") or q.get("subject") for q in qs]
    check("R10 the attempt: 3 questions, one each of Physics, Chemistry, Mathematics, in that order", subjects == ["Physics", "Chemistry", "Mathematics"], subjects)
    q1 = qs[0] if qs else {}
    value = "7" if q1.get("type") == "integer" else "A"
    if q1.get("type") == "integer":
        await page.fill(tid("player-integer-input"), value)
    else:
        await page.click(tid("player-option-" + value))
    saved = False
    for _ in range(30):
        await page.wait_for_timeout(500)
        st, now = m.jl("GET", f"attempts/{aid}")
        if ((inner(now).get("answers") or {}).get(q1.get("id")) or {}).get("value") == value:
            saved = True; break
    check("R11 an answer given in the app reaches the website", saved, (q1.get("number"), q1.get("type"), value))
    await page.click(tid("player-submit-top"))
    await visible(page, "player-submit-sheet", 15000)
    await page.click(tid("player-confirm-submit"))
    for _ in range(60):
        await page.wait_for_timeout(1000)
        if "/result/" in page.url:
            break
    check("R12 handing in opens the result", f"/result/{aid}" in page.url, page.url)
    r = {}
    for _ in range(15):
        st, got = m.jl("GET", f"attempts/{aid}/results?score_version=original")
        r = inner(got)
        if st == 200 and r.get("summary"):
            break
        await asyncio.sleep(2)
    s = r.get("summary") or {}
    check("R13 the result on the website: test_kind 'choice', 3 questions, out of 12, score +4 or -1", r.get("test_kind") == "choice" and (r.get("count") or len(r.get("questions") or [])) == 3
          and float(s.get("maximum") or 0) == 12 and s.get("score") in (4, -1, 4.0, -1.0), (r.get("test_kind"), s.get("score"), s.get("maximum"), s.get("correct"), s.get("incorrect"), s.get("skipped")))
    await page.evaluate("id => { for (const k of Object.keys(localStorage)) if (k.includes('share_gate.' + id)) localStorage.removeItem(k); }", aid)
    await page.goto(BASE + f"/result/{aid}", wait_until="domcontentloaded")
    ok = await visible(page, "result-score-card", 60000)
    card = await txt(page, "result-score-card")
    score = s.get("score")
    shown = str(int(score)) if isinstance(score, (int, float)) and float(score).is_integer() else str(score)
    check("R14 the app's result: Analysis with the website's score, the Report card, no Dream College meter", ok and shown.replace("-", "−") in card.replace("-", "−") and "12" in card
          and await page.locator(tid("a2-download-report")).count() == 1 and await page.locator(tid("result-dream")).count() == 0, card.replace("\n", " | ")[:200])
    await page.screenshot(path="/tmp/choice_live_result.jpg", quality=50)
    await page.goto(BASE + "/tests", wait_until="domcontentloaded")
    ok = await visible(page, f"attempt-title-{aid}", 45000)
    check("R15 My Tests lists it under Completed", ok, await txt(page, f"attempt-title-{aid}"))


async def part_pick(page):
    before = len(MADE)
    await page.goto(BASE + "/choice/pick", wait_until="domcontentloaded")
    await visible(page, "choice-pick-bar", 60000)
    await page.click(tid("choice-subject-mathematics"))
    row = page.locator(f'[role="checkbox"][data-testid="choice-chapter-{CHAPTER}"]')
    await row.wait_for(timeout=30000)
    if await row.get_attribute("aria-checked") != "true":
        await row.click()
    await page.wait_for_timeout(500)
    await page.click(tid("choice-pick-bar-go"))
    ok = await visible(page, "choice-question-list", 45000)
    await page.wait_for_timeout(2500)
    ids = await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="choice-q-"]')].map(e => e.dataset.testid.slice(9)).filter(x => /^[0-9a-f-]{36}$/.test(x))""")
    check("P1 step 2 lists the chapter's questions (pictures from the website, no options)", ok and len(ids) >= 2, len(ids))
    if len(ids) < 2:
        return
    picked = ids[:2]
    for q in picked:
        await page.click(tid("choice-q-" + q)); await page.wait_for_timeout(400)
    bar, note = await txt(page, "choice-questions-bar-count"), await txt(page, "choice-questions-bar-note")
    check("P2 two ticked: '2 / 75 sawaal', 7 min (2 x 3.2 rounded up), 8 marks", bar.startswith("2 / 75") and "7 min" in note and "8 marks" in note, (bar, note))
    await page.click(tid("choice-questions-bar-go"))
    await visible(page, "choice-make", 15000)
    await page.screenshot(path="/tmp/choice_live_review.jpg", quality=50)
    await page.click(tid("choice-make"))
    set_id = await to_set(page)
    ask, status, said = MADE[-1] if len(MADE) > before else ({}, 0, None)
    check("P3 door C asked once: mode pick with exactly the two ticked questions", len(MADE) == before + 1 and ask.get("mode") == "pick" and ask.get("question_ids") == picked and ask.get("exam") == "jee-main", ask)
    check("P4 the website made the paper and the app opened its page", status in (200, 201) and bool(set_id), (status, said, page.url))
    if not set_id:
        return
    st, s = m.jl("GET", f"my/sets/{set_id}")
    d = inner(s)
    print("   the paper:", {k: d.get(k) for k in ("title", "exam", "test_kind", "count", "maximum", "minutes", "rules")}, flush=True)
    check("P5 the paper: test_kind 'choice', 2 questions, 8 marks, 7 minutes", st == 200 and d.get("test_kind") == "choice" and d.get("count") == 2 and float(d.get("maximum") or 0) == 8 and round(minutes_of(d)) == 7,
          (st, d.get("test_kind"), d.get("count"), d.get("maximum"), minutes_of(d)))
    ok = await visible(page, "set-start-button", 45000)
    check("P6 its page is ready to start (not started by this check)", ok and "STUDENT CHOICE" in (await page.locator(tid("set-detail-screen")).inner_text()).upper())
    await page.goto(BASE + "/choice", wait_until="domcontentloaded")
    await visible(page, "choice-way-pick", 45000)
    left = await page.locator(tid("choice-way-pick-note")).count()
    check("P7 after the paper is made the ticks are cleared", left == 0, await txt(page, "choice-way-pick-note"))


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})
        await setup(ctx)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
        await page.goto(BASE + "/", wait_until="domcontentloaded")
        await shine_helpers.sign_in(page, board=False, aits=None)
        try:
            if PART in ("all", "random"):
                await part_random(page)
            if PART in ("all", "pick"):
                await part_pick(page)
        except Exception as e:  # noqa: BLE001
            check("run finished", False, repr(e)[:300])
        await b.close()
    check("no page errors", not ERRORS, ERRORS[:3])
    print("door C calls from the app:", [(a.get("mode"), s) for a, s, _ in MADE])
    print(f"\n{sum(RES)}/{len(RES)} passed")


asyncio.run(main())
