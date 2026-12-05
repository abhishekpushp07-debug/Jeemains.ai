# T1 (iteration after 5 Dec 2026): independent edge checks for High chance chapter-wise, all on made-up website answers
# in the browser (fixture data from tests/hc_cw_check.py). Signed in as TEST 9000004282; every other non-GET to the real
# website is stopped (418) and listed. Nothing real is made. Run alone: python3 tests/t1_hc_cw_edge_check.py [390|340]
import asyncio, copy, json, os, sys, time
from playwright.async_api import async_playwright

_src = open("/app/tests/hc_cw_check.py").read()
exec(_src[:_src.index("async def main():")] + _src[_src.index("async def _gone(page, t)"):_src.index("asyncio.run(main())")], globals())
OUT = f"/tmp/t1_hc_cw_edge_{WIDTH}"

class Edge:
    def __init__(self):
        self.open, self.reviews, self.makes = True, [], []
        self.chapters = copy.deepcopy(CHAPTERS)
        self.chapters_mode = "ok"      # ok | malformed | 403
        self.review_mode = "ok"        # ok | 422 | abort
        self.make_mode = "ok"          # ok | slow | abort-once | 409
        self.mine = None

async def site(route, S):
    r = route.request
    u = r.url.split("?")[0]
    body = json.loads(r.post_data or "{}") if r.method == "POST" else {}
    ok = lambda d: route.fulfill(status=200, content_type="application/json", body=env_ok(d))
    err = lambda st, m: route.fulfill(status=st, content_type="application/json", body=env_err(st, m))
    if u.endswith("/high-chance/chapterwise/open"): return await ok({"open": S.open})
    if not S.open: return await err(403, "Chapter-wise abhi shuru nahi hua.")
    if u.endswith("/high-chance/chapters"):
        if S.chapters_mode == "403": return await err(403, "Chapter-wise abhi shuru nahi hua.")
        if S.chapters_mode == "malformed": return await ok({"exam": "jee-main", "revision": "x", "subjects": [{"name": "Biology", "chapters": "none"}]})
        return await ok(S.chapters)
    if u.endswith("/high-chance/coverage"): return await ok(COVER)
    if u.endswith("/high-chance/my-mocks"):
        if S.mine: return await ok(S.mine)
        return await ok({**MINE[1], "pages": 1, "exam": "jee-main", "per_page": 12, "total": 3, "counts": {"made": 3, "taken": 2, "best": None}})
    if u.endswith("/chapterwise/review") and r.method == "POST":
        S.reviews.append(body)
        if S.review_mode == "422": return await err(422, "Ek mock mein 75 se zyada sawaal nahi ho sakte.")
        if S.review_mode == "abort": return await route.abort()
        return await ok(review_of(body))
    if u.endswith("/chapterwise/papers") and r.method == "POST":
        S.makes.append(body)
        if S.make_mode == "slow": await asyncio.sleep(2.5)
        if S.make_mode == "abort-once" and len(S.makes) == 1: return await route.abort()
        if S.make_mode == "409": return await err(409, "Chune hue chapters ki ginti abhi badli hai. Nayi ginti dekh kar dobara banao.")
        return await ok({"set_id": "fxhccwedge1"})
    return await route.continue_()

async def main():
    os.makedirs(OUT, exist_ok=True)
    S = Edge()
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
        await ctx.route("**/api/jl/high-chance/**", lambda route: site(route, S))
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

        async def fresh_ticks(keys):
            """Clear ticks: Sab hatao on every tab, then tick the given (subject, slug) rows."""
            await page.goto(BASE + "/high-chance/chapterwise")
            await page.wait_for_selector(tid("hc-cw-chapter-physics-kinematics"), timeout=30000)
            for s in ("Physics", "Chemistry", "Mathematics"):
                await page.click(tid(f"hc-cw-subject-{s}")); await asyncio.sleep(0.3)
                if await text_of(page, "hc-cw-all") == "Sab chuno":
                    await page.click(tid("hc-cw-all")); await asyncio.sleep(0.2)
                await page.click(tid("hc-cw-all")); await asyncio.sleep(0.2)  # now Sab hatao -> none
            for s, k in keys:
                await page.click(tid(f"hc-cw-subject-{s}")); await asyncio.sleep(0.3)
                await page.click(tid(f"hc-cw-chapter-{s.lower()}-{k}")); await asyncio.sleep(0.15)

        # A. Ticks persist across reload; revision change drops a chapter that left the list and it does not come back ticked.
        try:
            await fresh_ticks([("Physics", "kinematics"), ("Physics", "ray-optics")])
            check("A: two ticked: 2 chapters · 28 sawaal", await wait_for(lambda: _has(page, "hc-cw-bar-count", "2 chapters · 28 sawaal"), 5), await text_of(page, "hc-cw-bar-count"))
            await page.reload()
            check("A: kept after reload", await wait_for(lambda: _has(page, "hc-cw-bar-count", "2 chapters · 28 sawaal"), 30), await text_of(page, "hc-cw-bar-count"))
            S.chapters["revision"] = 21
            S.chapters["subjects"][0]["chapters"] = [c for c in S.chapters["subjects"][0]["chapters"] if c["key"] != "ray optics"]
            await page.reload()
            check("A: revision 21 without Ray Optics drops it (1 chapter · 18)", await wait_for(lambda: _has(page, "hc-cw-bar-count", "1 chapter · 18 sawaal"), 30), await text_of(page, "hc-cw-bar-count"))
            S.chapters = copy.deepcopy(CHAPTERS); S.chapters["revision"] = 22
            await page.reload()
            check("A: Ray Optics back in revision 22 is NOT ticked again", await wait_for(lambda: _has(page, "hc-cw-bar-count", "1 chapter · 18 sawaal"), 30), await text_of(page, "hc-cw-bar-count"))
        except Exception as e: check("A: ran", False, e)

        # B. Rapid double tap on "Haan, mock banao" (slow website): one make only.
        try:
            await page.click(tid("hc-cw-bar-go"))
            await page.wait_for_selector(tid("hc-cwm-total-quick-10"), timeout=20000)
            await page.click(tid("hc-cwm-total-quick-10"))
            await page.click(tid("hc-cwm-bar-go"))
            await page.wait_for_selector(tid("hc-cwm-review"), timeout=10000)
            S.make_mode = "slow"; n0 = len(S.makes)
            await page.locator(tid("hc-cwm-make")).dblclick()
            await page.evaluate("""() => { const e = document.querySelector('[data-testid="hc-cwm-make"]'); if (e) { e.click(); e.click(); } }""")
            check("B: paper page opens", await wait_for(lambda: _url(page, "/set/fxhccwedge1"), 12), page.url)
            check("B: double/triple tap sent ONE make", len(S.makes) - n0 == 1, len(S.makes) - n0)
        except Exception as e: check("B: ran", False, e)

        # C. Network abort on make, retry: the same request_key.
        try:
            await page.goto(BASE + "/high-chance/chapterwise-make")
            await page.wait_for_selector(tid("hc-cwm-total-quick-10"), timeout=30000)
            await page.click(tid("hc-cwm-total-quick-10")); await page.click(tid("hc-cwm-bar-go"))
            await page.wait_for_selector(tid("hc-cwm-review"), timeout=10000)
            S.make_mode = "abort-once"; S.makes.clear()
            await page.click(tid("hc-cwm-make"))
            check("C: network failure shows a plain sentence", await wait_for(lambda: visible(page, "hc-cwm-sheet-error"), 10), await text_of(page, "hc-cwm-sheet-error"))
            print("   C sentence:", await text_of(page, "hc-cwm-sheet-error"))
            await page.screenshot(path=f"{OUT}/C_abort.png")
            await page.click(tid("hc-cwm-make"))
            check("C: retry opens the paper", await wait_for(lambda: _url(page, "/set/fxhccwedge1"), 10), page.url)
            keys = [m.get("request_key") for m in S.makes]
            check("C: the retry reused the same request_key", len(keys) == 2 and keys[0] and keys[0] == keys[1], keys)
        except Exception as e: check("C: ran", False, e)

        # D. 409 on chapter_pick: the website sentence, no fresh review loop; E. 75 cap in khud chuno.
        try:
            await fresh_ticks([("Physics", "kinematics"), ("Physics", "gravitation"), ("Physics", "ray-optics"), ("Chemistry", "mole-concept"),
                               ("Chemistry", "oxygen"), ("Mathematics", "pnc"), ("Mathematics", "trigonometry")])
            check("E: all 7 ticked = 100 sawaal", await wait_for(lambda: _has(page, "hc-cw-bar-count", "7 chapters · 100 sawaal"), 5), await text_of(page, "hc-cw-bar-count"))
            await page.click(tid("hc-cw-bar-go"))
            await page.wait_for_selector(tid("hc-cwm-most"), timeout=20000)
            check("E: weightage Max is 75 (not 100)", await text_of(page, "hc-cwm-most") == "Max 75", await text_of(page, "hc-cwm-most"))
            # per-subject split never above 75
            await page.click(tid("hc-cwm-split-subjects")); await asyncio.sleep(0.4)
            for s in ("physics", "chemistry", "mathematics"):
                for _ in range(12):
                    loc = page.locator(tid(f"hc-cwm-count-{s}-more5"))
                    if not await loc.count() or await loc.get_attribute("aria-disabled") == "true": break
                    await loc.click(); await asyncio.sleep(0.05)
            vals = [int(await text_of(page, f"hc-cwm-count-{s}-value") or 0) for s in ("physics", "chemistry", "mathematics")]
            check("E: split counts maxed never sum above 75", sum(vals) <= 75 and sum(vals) > 0, vals)
            await page.click(tid("hc-cwm-bar-go")); await page.wait_for_selector(tid("hc-cwm-review"), timeout=10000)
            c = S.reviews[-1].get("counts") or {}
            check("E: review asked counts summing ≤ 75", 0 < sum(c.values()) <= 75 and "total" not in S.reviews[-1], c)
            await page.screenshot(path=f"{OUT}/E_split_review.png")
            await page.click(tid("hc-cwm-sheet-back"))
            await page.click(tid("hc-cwm-way-pick"))
            await page.wait_for_selector(tid("hc-cwm-head-physics-kinematics"), timeout=15000)
            order = [i for s, rows_ in CH.items() for k, n, m, u in rows_ for i in ids(s, k, m + u)]
            tapped = 0
            for qid in order[:76]:
                loc = page.locator(tid(f"choice-q-{qid}"))
                for _ in range(20):
                    if await loc.count(): break
                    await page.mouse.move(WIDTH / 2, 400); await page.mouse.wheel(0, 500); await asyncio.sleep(0.15)
                await loc.scroll_into_view_if_needed(); await loc.click(); tapped += 1
                if tapped == 75:
                    check("E: 75 picked: bar says 75 / 75", await wait_for(lambda: _has(page, "hc-cwm-bar-count", "75 / 75 sawaal"), 5), await text_of(page, "hc-cwm-bar-count"))
            check("E: 76th tap shows the 75 note", await wait_for(lambda: visible(page, "hc-cwm-full"), 3), await text_of(page, "hc-cwm-bar-count"))
            check("E: still 75 after the 76th", "75 / 75" in await text_of(page, "hc-cwm-bar-count"), await text_of(page, "hc-cwm-bar-count"))
            await page.screenshot(path=f"{OUT}/E_cap.png")
            S.make_mode = "409"; S.makes.clear()
            await page.click(tid("hc-cwm-bar-go")); await page.wait_for_selector(tid("hc-cwm-review"), timeout=10000)
            check("D: chapter_pick review sent 75 ids", len(S.reviews[-1].get("question_ids", [])) == 75, len(S.reviews[-1].get("question_ids", [])))
            r0 = len(S.reviews)
            await page.click(tid("hc-cwm-make"))
            check("D: 409 on chapter_pick shows the website sentence", await wait_for(lambda: _has(page, "hc-cwm-sheet-error", "ginti abhi badli"), 10), await text_of(page, "hc-cwm-sheet-error"))
            await asyncio.sleep(4)
            check("D: no loop (1 make, no extra review)", len(S.makes) == 1 and len(S.reviews) == r0, (len(S.makes), len(S.reviews) - r0))
            await page.screenshot(path=f"{OUT}/D_409_pick.png")
            await page.click(tid("hc-cwm-sheet-back"))
            S.make_mode = "ok"
        except Exception as e: check("D/E: ran", False, e); await page.screenshot(path=f"{OUT}/DE_fail.png")

        # F. Review errors: 422 sentence, network failure sentence + retry.
        try:
            await page.goto(BASE + "/high-chance/chapterwise-make")
            await page.wait_for_selector(tid("hc-cwm-total-quick-10"), timeout=30000)
            await page.click(tid("hc-cwm-total-quick-10"))
            S.review_mode = "422"
            await page.click(tid("hc-cwm-bar-go"))
            check("F: 422 shows the website sentence", await wait_for(lambda: _has(page, "hc-cwm-sheet-error", "75 se zyada"), 10), await text_of(page, "hc-cwm-sheet-error"))
            check("F: make disabled without a review", await page.locator(tid("hc-cwm-make")).get_attribute("aria-disabled") == "true")
            S.review_mode = "abort"
            await page.click(tid("hc-cwm-retry"))
            check("F: network failure shows a sentence + retry", await wait_for(lambda: visible(page, "hc-cwm-retry"), 10) and bool(await text_of(page, "hc-cwm-sheet-error")), await text_of(page, "hc-cwm-sheet-error"))
            print("   F network sentence:", await text_of(page, "hc-cwm-sheet-error"))
            S.review_mode = "ok"
            await page.click(tid("hc-cwm-retry"))
            check("F: retry then shows the review", await wait_for(lambda: visible(page, "hc-cwm-review"), 10))
            await page.screenshot(path=f"{OUT}/F_review.png")
        except Exception as e: check("F: ran", False, e)

        # G. open:true but chapters 403; H. malformed chapters answer (fail closed).
        try:
            S.chapters_mode = "403"
            await page.goto(BASE + "/high-chance/chapterwise")
            check("G: chapters 403 shows the website sentence", await wait_for(lambda: _has(page, "hc-cw-error", "abhi shuru nahi hua"), 30), await text_of(page, "hc-cw-error"))
            await page.screenshot(path=f"{OUT}/G_403.png")
            S.chapters_mode = "malformed"
            await page.goto(BASE + "/exam/jee-main")
            await page.wait_for_selector(tid("jee-high-chance"), timeout=30000); await asyncio.sleep(3)
            has_btn = await visible(page, "jee-hc-cw-button")
            print("   H: Chapter-wise button with malformed chapters:", has_btn)
            await page.goto(BASE + "/high-chance/chapterwise")
            await asyncio.sleep(8)
            loading = await visible(page, "hc-cw-loading"); err = await visible(page, "hc-cw-error")
            check("H: malformed chapters: no crash", not errors, errors[:2])
            check("H: malformed chapters: a plain sentence, not an endless skeleton", err and not loading, {"loading": loading, "error": err, "text": await text_of(page, "hc-cw-error")})
            await page.screenshot(path=f"{OUT}/H_malformed.png")
            await page.goto(BASE + "/high-chance/chapterwise-make"); await asyncio.sleep(6)
            check("H: make page with malformed chapters: not an endless skeleton", await visible(page, "hc-cwm-error") or await visible(page, "hc-cwm-none"), "skeleton only")
            S.chapters_mode = "ok"
        except Exception as e: check("G/H: ran", False, e)

        # I. Malformed my-mocks rows are skipped.
        try:
            good = mock(9, "start")
            S.mine = {"items": [good, {"number": 8, "state": "start"}, {**mock(7, "resume"), "attempt": None}, {**mock(6, "result"), "state": "weird"},
                                 "junk", None, {**mock(5, "result"), "number": "five"}, mock(4, "result")],
                      "page": 1, "pages": 1, "exam": "jee-main", "total": 8, "counts": {"made": "x", "taken": None, "best": {"number": 4}}}
            await page.goto(BASE + "/high-chance/mine")
            check("I: valid rows show (#9, #4)", await wait_for(lambda: visible(page, "hc-mine-9"), 20) and await visible(page, "hc-mine-4"))
            bad = [n for n in (8, 7, 6, 5) if await visible(page, f"hc-mine-{n}")]
            check("I: malformed rows skipped", not bad, bad)
            check("I: no crash, best shows —", not errors and await text_of(page, "hc-mine-best") == "—", (errors[:2], await text_of(page, "hc-mine-best")))
            await page.screenshot(path=f"{OUT}/I_mine.png")
        except Exception as e: check("I: ran", False, e)

        check("no page errors", not errors, errors[:3])
        check("nothing written to the real website", not blocked, blocked[:5])
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed  (width {WIDTH})")
    for x in BAD: print("  FAILED:", x)

asyncio.run(main())
