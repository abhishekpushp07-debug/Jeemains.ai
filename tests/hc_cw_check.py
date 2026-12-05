# High chance chapter-wise (website pack v7 §3, 5 Dec 2026): the JEE Main entry, the chapters, weightage / khud chuno,
# the review and the make (with a 409 fresh review), "Mere High chance mocks" and the coverage line, all on made-up
# website answers in the browser. Signed in as TEST 9000004282; every other non-GET to the real website is stopped
# (418) and listed. Run alone (never beside another browser check): python3 tests/hc_cw_check.py [390|340]
import asyncio, json, math, os, sys, time
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
WIDTH = int(sys.argv[1]) if len(sys.argv) > 1 else 390
OUT = f"/tmp/hc_cw_{WIDTH}"
OK, BAD, blocked, errors = [], [], [], []
tid = lambda t: f'[data-testid="{t}"]'

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not info else f"  [{str(info)[:300]}]"), flush=True)

CH = {"Physics": [("kinematics", "Kinematics", 16, 2), ("gravitation", "Gravitation", 8, 2), ("ray optics", "Ray Optics", 10, 0)],
      "Chemistry": [("mole concept", "Some Basic Concepts in Chemistry", 8, 2), ("oxygen", "Organic Compounds Containing Oxygen", 17, 2)],
      "Mathematics": [("pnc", "Permutations and Combinations", 11, 5), ("trigonometry", "Trigonometry", 15, 2)]}
MPQ = {"Physics": 2.4, "Chemistry": 1.6, "Mathematics": 3.2}
ids = lambda s, k, n: [f"hc-{s[:3].lower()}-{k.replace(' ', '')}-{i}" for i in range(n)]
CHAPTERS = {"exam": "jee-main", "revision": 20, "max_questions": 75, "minutes_per_question": MPQ,
            "subjects": [{"name": s, "short": "Maths" if s == "Mathematics" else s, "without_chapter": 0,
                          "chapters": [{"key": k, "name": n, "mcq": m, "numerical": u, "total": m + u, "ids": ids(s, k, m + u)} for k, n, m, u in rows]} for s, rows in CH.items()]}
SIZE = {(s, k): m + u for s, rows in CH.items() for k, n, m, u in rows}
NAME = {(s, k): n for s, rows in CH.items() for k, n, m, u in rows}
COVER = {"exam": "jee-main", "subjects": {"Physics": {"total": 300, "seen": 30, "percent": 10}, "Chemistry": {"total": 286, "seen": 0, "percent": 0},
                                          "Mathematics": {"total": 286, "seen": 0, "percent": 0}}, "all": {"total": 872, "seen": 30, "percent": 3}}
def mock(n, state, kind="Weightage"):
    return {"number": n, "paper_id": f"fx-hc-paper-{n}", "title": f"High chance · Physics · Chapter-wise · 10 Q · {n} Dec", "kind": kind, "mode": "weightage",
            "questions": 10, "maximum": 40, "minutes": 24, "chapters": 2, "subjects": {"Physics": 10}, "created_at": 1796383229.1 - n * 86400, "state": state,
            "attempt": None if state == "start" else {"id": f"fx-hc-attempt-{n}", "status": "active" if state == "resume" else "completed", "deadline": 0},
            "score": 12 if state == "result" else None, "best": 12 if state == "result" else None, "tries": 0 if state == "start" else 1}
MINE = {1: {"items": [mock(4, "start"), mock(3, "resume"), mock(2, "result", "Random")], "page": 1, "pages": 2},
        2: {"items": [mock(1, "result", "Khud chuno")], "page": 2, "pages": 2}}

class Site:
    def __init__(self): self.open, self.reviews, self.makes, self.make_mode = True, [], [], "409-then-ok"
def env_ok(d): return json.dumps({"data": d, "error": None, "meta": {"api_version": "1", "request_id": "fx"}})
def env_err(status, msg): return json.dumps({"data": None, "error": {"code": f"http_{status}", "message": msg}, "meta": {"api_version": "1", "request_id": "fx"}})

def review_of(b):
    picks = [(c["subject"], c["key"]) for c in b["chapters"]]
    more = {(c["subject"], c["key"]) for c in b.get("more") or []}
    give = {t: 0 for t in picks}
    if b["mode"] == "chapter_pick":
        for q in b["question_ids"]:
            for t in picks:
                if q in ids(t[0], t[1], SIZE[t]): give[t] += 1
    else:
        groups = [("all", b["total"])] if b.get("total") else [(s, n) for s, n in b["counts"].items() if n]
        for g, n in groups:
            ts = [t for t in picks if g == "all" or t[0] == g]
            w = {t: SIZE[t] * (2 if t in more else 1) for t in ts}; W = sum(w.values())
            share = {t: math.floor(n * w[t] / W) for t in ts}
            for t in sorted(ts, key=lambda t: -(n * w[t] / W - share[t]))[: n - sum(share.values())]: share[t] += 1
            give.update(share)
    rows = [{"subject": s, "key": k, "name": NAME[(s, k)], "have": SIZE[(s, k)], "n": give[(s, k)], "more": (s, k) in more, "new": give[(s, k)], "again": 0} for s, k in picks]
    counts = {s: sum(r["n"] for r in rows if r["subject"] == s) for s in MPQ}
    count = sum(counts.values())
    return {"mode": b["mode"], "rows": rows, "count": count, "counts": counts, "maximum": count * 4, "minutes": min(180, math.ceil(sum(counts[s] * MPQ[s] for s in MPQ))), "revision": 20}

async def website(route, S):
    r = route.request
    u = r.url.split("?")[0]
    body = json.loads(r.post_data or "{}") if r.method == "POST" else {}
    ok = lambda d: route.fulfill(status=200, content_type="application/json", body=env_ok(d))
    if u.endswith("/high-chance/chapterwise/open"): return await ok({"open": S.open})
    if not S.open: return await route.fulfill(status=403, content_type="application/json", body=env_err(403, "Chapter-wise abhi shuru nahi hua."))
    if u.endswith("/high-chance/chapters"): return await ok(CHAPTERS)
    if u.endswith("/high-chance/coverage"): return await ok(COVER)
    if u.endswith("/high-chance/my-mocks"):
        page = int((r.url.split("page=")[1].split("&")[0]) if "page=" in r.url else 1)
        d = MINE.get(page, MINE[1])
        return await ok({**d, "exam": "jee-main", "per_page": 12, "total": 4, "counts": {"made": 4, "taken": 2, "best": {"number": 2, "paper_id": "fx-hc-paper-2", "score": 12, "maximum": 40, "percent": 30}}, "server_now": time.time()})
    if u.endswith("/chapterwise/review") and r.method == "POST":
        S.reviews.append(body); return await ok(review_of(body))
    if u.endswith("/chapterwise/papers") and r.method == "POST":
        S.makes.append(body)
        if S.make_mode == "409-then-ok" and len(S.makes) == 1:
            return await route.fulfill(status=409, content_type="application/json", body=env_err(409, "Chune hue chapters ki ginti abhi badli hai. Nayi ginti dekh kar dobara banao."))
        return await ok({"set_id": "fxhccwset1"})
    return await route.continue_()

def our_questions(subject):
    s = {"physics": "Physics", "chemistry": "Chemistry", "mathematics": "Mathematics"}[subject]
    items = [{"id": i, "n": j + 1, "type": "mcq", "text": f"Fixture {NAME[(s, k)]} question {j + 1}", "stem": [], "chapter": NAME[(s, k)]}
             for k, n, m, u in CH[s] for j, i in enumerate(ids(s, k, m + u))]
    return {"subject": s, "total": len(items), "items": items}

async def visible(page, t):
    loc = page.locator(tid(t))
    return await loc.count() > 0 and await loc.first.is_visible()
async def text_of(page, t):
    loc = page.locator(tid(t))
    return (await loc.first.inner_text()).strip() if await loc.count() else ""
async def wait_for(cond, timeout):
    end = time.time() + timeout
    while time.time() < end:
        try:
            if await cond(): return True
        except Exception: pass
        await asyncio.sleep(0.25)
    return False

async def main():
    os.makedirs(OUT, exist_ok=True)
    S = Site()
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": WIDTH, "height": 844}, device_scale_factor=2)
        async def guard(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url}"); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", guard)
        await ctx.route("**/api/jl/high-chance/**", lambda route: website(route, S))
        await ctx.route("**/api/high-chance/questions/**", lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps(our_questions(route.request.url.split("?")[0].rsplit("/", 1)[1]))))
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004282")
        await page.fill(tid("entry-pin-input"), "4282")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)

        # 1. JEE Main page, chapter-wise open: the button under the big High chance button, the coverage line, the new "Mere" line.
        await page.goto(BASE + "/exam/jee-main")
        check("entry: the Chapter-wise button shows", await wait_for(lambda: visible(page, "jee-hc-cw-button"), 30))
        check("entry: the big Random button is still there", await visible(page, "jee-high-chance"))
        big = await page.locator(tid("jee-high-chance")).bounding_box(); cw = await page.locator(tid("jee-hc-cw-button")).bounding_box()
        check("entry: right under the big button, inside the screen", big and cw and cw["y"] > big["y"] and cw["x"] + cw["width"] <= WIDTH + 0.5 and cw["height"] >= 48, (big, cw))
        check("entry: coverage line says 3%", await wait_for(lambda: visible(page, "jee-hc-coverage"), 10) and "3% High chance list dekh li" in await text_of(page, "jee-hc-coverage-text"))
        await page.screenshot(path=f"{OUT}/1_jee.png")
        await page.locator(tid("exam-destination-high-chance-mine")).scroll_into_view_if_needed()
        await page.click(tid("exam-destination-high-chance-mine"))
        check("entry: Mere High chance mocks opens the new list", await wait_for(lambda: visible(page, "hc-mine-screen"), 15), page.url)

        # 2. Mere High chance mocks: counts, coverage, every state with its button, page 2.
        check("mine: made 4, taken 2", await wait_for(lambda: visible(page, "hc-mine-made"), 15) and await text_of(page, "hc-mine-made") == "4" and await text_of(page, "hc-mine-taken") == "2")
        check("mine: best 12 / 40", await text_of(page, "hc-mine-best") == "12 / 40", await text_of(page, "hc-mine-best"))
        check("mine: coverage card 3% and Physics 30 / 300", await text_of(page, "hc-mine-coverage-percent") == "3%" and "30 / 300" in await text_of(page, "hc-mine-coverage-physics"))
        check("mine: newest first (#4, #3, #2)", [await text_of(page, f"hc-mine-{n}-number") for n in (4, 3, 2)] == ["#4", "#3", "#2"])
        labels = [(await text_of(page, f"hc-mine-{n}-go")).split("\n")[-1].strip() for n in (4, 3, 2)]
        check("mine: Start / Resume / Result", labels == ["Start", "Resume", "Result"], labels)
        check("mine: the way shows (Weightage, Random)", await text_of(page, "hc-mine-4-kind") == "WEIGHTAGE" and await text_of(page, "hc-mine-2-kind") == "RANDOM")
        await page.screenshot(path=f"{OUT}/2_mine.png")
        await page.locator(tid("hc-mine-more")).scroll_into_view_if_needed()
        await page.click(tid("hc-mine-more"))
        check("mine: Aur mocks dikhao brings #1", await wait_for(lambda: visible(page, "hc-mine-1"), 10))
        check("mine: no more button after the last page", await wait_for(lambda: _gone(page, "hc-mine-more"), 5))
        await page.locator(tid("hc-mine-3-go")).scroll_into_view_if_needed()
        await page.click(tid("hc-mine-3-go"))
        check("mine: Resume opens that attempt", await wait_for(lambda: _url(page, "/attempt/fx-hc-attempt-3"), 10), page.url)
        await page.go_back(); await page.wait_for_selector(tid("hc-mine-2-go"), timeout=20000)
        await page.click(tid("hc-mine-2-go"))
        check("mine: Result opens its result", await wait_for(lambda: _url(page, "/result/fx-hc-attempt-2"), 10), page.url)
        await page.go_back(); await page.wait_for_selector(tid("hc-mine-4-go"), timeout=20000)
        await page.click(tid("hc-mine-4-go"))
        check("mine: Start opens the paper's page", await wait_for(lambda: _url(page, "/set/fx-hc-paper-4"), 10), page.url)

        # 3. Chapters: tabs, counts, ticks, search, Sab chuno, kept after a reload.
        await page.goto(BASE + "/high-chance/chapterwise")
        check("chapters: the list opens", await wait_for(lambda: visible(page, "hc-cw-chapter-physics-kinematics"), 30))
        check("chapters: MCQ and numerical counts", await text_of(page, "hc-cw-chapter-physics-kinematics-kinds") == "16 MCQ · 2 numerical")
        check("chapters: Aage rests with nothing ticked", await page.locator(tid("hc-cw-bar-go")).get_attribute("aria-disabled") == "true")
        await page.click(tid("hc-cw-chapter-physics-kinematics")); await page.click(tid("hc-cw-chapter-physics-gravitation"))
        check("chapters: two ticked: 2 chapters · 28 sawaal", await wait_for(lambda: _has(page, "hc-cw-bar-count", "2 chapters · 28 sawaal"), 5), await text_of(page, "hc-cw-bar-count"))
        check("chapters: the tab counts its ticks", "Physics · 2" in await text_of(page, "hc-cw-subject-Physics"), await text_of(page, "hc-cw-subject-Physics"))
        await page.click(tid("hc-cw-subject-Chemistry"))
        check("chapters: Chemistry tab", await wait_for(lambda: visible(page, "hc-cw-chapter-chemistry-oxygen"), 5))
        await page.fill(tid("hc-cw-search"), "organic")
        check("chapters: search finds one", await wait_for(lambda: _gone(page, "hc-cw-chapter-chemistry-mole-concept"), 4) and await visible(page, "hc-cw-chapter-chemistry-oxygen"))
        await page.fill(tid("hc-cw-search"), "")
        await page.click(tid("hc-cw-all"))
        check("chapters: Sab chuno ticks the subject", await wait_for(lambda: _has(page, "hc-cw-bar-count", "4 chapters · 57 sawaal"), 5), await text_of(page, "hc-cw-bar-count"))
        check("chapters: then it says Sab hatao", await text_of(page, "hc-cw-all") == "Sab hatao")
        await page.screenshot(path=f"{OUT}/3_chapters.png")
        await page.reload()
        check("chapters: ticks kept after the app opens again", await wait_for(lambda: _has(page, "hc-cw-bar-count", "4 chapters · 57 sawaal"), 30), await text_of(page, "hc-cw-bar-count"))
        await page.click(tid("hc-cw-bar-go"))

        # 4. Weightage: one count; Zyada ×2; review (no paper); make → 409 → fresh review → make → the paper's page.
        check("make: opens", await wait_for(lambda: visible(page, "hc-cwm-count"), 20))
        check("make: the chosen line", "Physics 2 · Chemistry 2 · 57 sawaal" in await text_of(page, "hc-cwm-chosen-line"), await text_of(page, "hc-cwm-chosen-line"))
        check("make: most is the ticked chapters' 57 (never more than 75)", await text_of(page, "hc-cwm-most") == "Max 57", await text_of(page, "hc-cwm-most"))
        await page.click(tid("hc-cwm-total-quick-10"))
        await page.locator(tid("hc-cwm-more-physics-kinematics-chip")).scroll_into_view_if_needed()
        await page.click(tid("hc-cwm-more-physics-kinematics-chip"))
        check("make: the bar says 10 sawaal · 40 marks · 1 Zyada", await wait_for(lambda: _has(page, "hc-cwm-bar-count", "10 sawaal · 40 marks"), 5) and "1 Zyada ×2" in await text_of(page, "hc-cwm-bar-note"))
        await page.screenshot(path=f"{OUT}/4_make.png")
        await page.click(tid("hc-cwm-bar-go"))
        check("review: the website's rows show", await wait_for(lambda: visible(page, "hc-cwm-review"), 10))
        rb = S.reviews[-1] if S.reviews else {}
        check("review: asked weightage, total 10, Zyada on kinematics, no question ids",
              rb.get("mode") == "weightage" and rb.get("total") == 10 and rb.get("more") == [{"subject": "Physics", "key": "kinematics"}] and "question_ids" not in rb and "counts" not in rb and len(rb.get("chapters", [])) == 4, rb)
        check("review: count 10 and its time and marks", await text_of(page, "hc-cwm-review-count") == "10 sawaal" and "40 marks" in await text_of(page, "hc-cwm-review-time"), await text_of(page, "hc-cwm-review-time"))
        await page.screenshot(path=f"{OUT}/4_review.png")
        await page.click(tid("hc-cwm-make"))
        check("make: 409 brings the website's sentence and a fresh review", await wait_for(lambda: visible(page, "hc-cwm-fresh"), 10) and "ginti abhi badli" in await text_of(page, "hc-cwm-fresh") and len(S.reviews) == 2, len(S.reviews))
        m1 = S.makes[0] if S.makes else {}
        rows = review_of(rb)["rows"]
        check("make: sent the key and the rows he saw", bool(m1.get("request_key")) and sorted((e["subject"], e["key"], e["n"]) for e in m1.get("expected", [])) == sorted((r["subject"], r["key"], r["n"]) for r in rows if r["n"]), m1)
        await page.wait_for_selector(tid("hc-cwm-review"), timeout=10000)
        await page.click(tid("hc-cwm-make"))
        check("make: the paper's page opens", await wait_for(lambda: _url(page, "/set/fxhccwset1"), 10), page.url)
        check("make: two make calls in all", len(S.makes) == 2, len(S.makes))

        # 5. Har subject alag: counts per subject, no total.
        await page.goto(BASE + "/high-chance/chapterwise-make")
        await page.wait_for_selector(tid("hc-cwm-split-subjects"), timeout=30000)
        await page.click(tid("hc-cwm-split-subjects"))
        check("split: a count for each ticked subject", await wait_for(lambda: visible(page, "hc-cwm-subject-chemistry"), 5) and not await visible(page, "hc-cwm-subject-mathematics"))
        await page.click(tid("hc-cwm-count-chemistry-less5"))
        check("split: bar says 15 sawaal", await wait_for(lambda: _has(page, "hc-cwm-bar-count", "15 sawaal"), 5), await text_of(page, "hc-cwm-bar-count"))
        await page.click(tid("hc-cwm-bar-go"))
        await page.wait_for_selector(tid("hc-cwm-review"), timeout=10000)
        rb = S.reviews[-1]
        check("split: asked counts {10, 5, 0}, no total", rb.get("counts") == {"Physics": 10, "Chemistry": 5, "Mathematics": 0} and "total" not in rb, rb)
        await page.click(tid("hc-cwm-sheet-back"))

        # 6. Sawaal khud chuno: the ticked chapters' questions under their chapter; picks in list order; no count, no Zyada.
        await page.click(tid("hc-cwm-way-pick"))
        check("pick: questions under their chapters", await wait_for(lambda: visible(page, "hc-cwm-head-physics-kinematics"), 15))
        first = "hc-phy-kinematics-0"; second = "hc-phy-kinematics-1"
        await page.click(tid(f"choice-q-{second}")); await page.click(tid(f"choice-q-{first}"))
        check("pick: the bar says 2 / 57", await wait_for(lambda: _has(page, "hc-cwm-bar-count", "2 / 57 sawaal"), 5), await text_of(page, "hc-cwm-bar-count"))
        await page.screenshot(path=f"{OUT}/6_pick.png")
        await page.click(tid("hc-cwm-bar-go"))
        await page.wait_for_selector(tid("hc-cwm-review"), timeout=10000)
        rb = S.reviews[-1]
        check("pick: asked chapter_pick with both ids in list order, no total / counts / more",
              rb.get("mode") == "chapter_pick" and rb.get("question_ids") == [first, second] and not any(k in rb for k in ("total", "counts", "more")), rb)
        await page.click(tid("hc-cwm-sheet-back"))

        # 7. Chapter-wise closed for the student: no button, the old "Mere" line, the screens say closed.
        S.open = False
        await page.goto(BASE + "/exam/jee-main")
        await page.wait_for_selector(tid("jee-high-chance"), timeout=30000)
        await asyncio.sleep(3)
        check("closed: no Chapter-wise button", not await visible(page, "jee-hc-cw-button"))
        await page.locator(tid("exam-destination-high-chance-mine")).scroll_into_view_if_needed()
        await page.click(tid("exam-destination-high-chance-mine"))
        check("closed: Mere High chance mocks opens My Tests as before", await wait_for(lambda: _url(page, "/tests"), 10), page.url)
        await page.goto(BASE + "/high-chance/chapterwise")
        check("closed: the chapters page says it has not started", await wait_for(lambda: visible(page, "hc-cw-closed"), 20))

        check("no page errors", not errors, errors[:3])
        check("nothing written to the real website", not blocked, blocked[:5])
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed  (width {WIDTH})")
    for x in BAD: print("  FAILED:", x)

async def _gone(page, t): return not await visible(page, t)
async def _url(page, part): return part in page.url
async def _has(page, t, want): return want in await text_of(page, t)

asyncio.run(main())
