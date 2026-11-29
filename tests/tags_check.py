"""Question tags on the phone (src/tags): the five shapes in one finished result, and that nothing shows without tags.
TEST account A only (never the owner's). Its finished chapter test "08 Redox Reactions" (16 questions) is opened; the
preview's made-up sample tags for that paper come from our own server (backend/tests/tags_sample.py show). Every write to
the website and to /api/rf (but the sign-in and the pass) is stopped in the browser, so opening Solutions sends nothing.
python3 /app/tests/tags_check.py [width]"""
import asyncio, json, re, sys
sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"  # TEST account A
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
AID, SET = "ae9dad9f-db19-4d00-b0c2-8910c7dab382", "832b6608-0575-545a-b906-cf7beecccbee"
WIDTH = int(sys.argv[1]) if len(sys.argv) > 1 else 390
RES, ERRORS = [], []
T = lambda i: f'[data-testid="{i}"]'  # noqa: E731


def check(name, ok, info=""):
    RES.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info)[:400] if info != "" else ""), flush=True)


async def guard(route):
    req = route.request
    if req.method == "GET" or "/auth" in req.url or req.url.split("?")[0].endswith("/api/rf/access"):
        await route.fallback(); return
    await route.fulfill(status=200, content_type="application/json", body='{"ok":true,"dreams":[]}')


async def opened(b, switches=None, tags=None, asked=None):
    """A signed-in page on the result. `switches` = our switches answer changed in the browser; `tags` = (status, body)
    our tags door answers with; `asked` = a list that collects the calls to the tags door."""
    ctx = await b.new_context(viewport={"width": WIDTH, "height": 844})
    await ctx.route(re.compile(r".*/api/(jl|rf)/.*"), guard)
    if switches is not None:
        async def sw(route):
            r = await route.fetch(); j = await r.json(); j.update(switches)
            await route.fulfill(response=r, body=json.dumps(j))
        await ctx.route(re.compile(r".*/api/app/switches.*"), sw)

    async def door(route):
        if asked is not None:
            asked.append(route.request.url)
        if tags is None:
            await route.fallback(); return
        await route.fulfill(status=tags[0], content_type="application/json", body=tags[1] if isinstance(tags[1], str) else json.dumps(tags[1]))
    await ctx.route(re.compile(r".*/api/tags/paper/.*"), door)
    page = await ctx.new_page()
    page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
    await page.goto(BASE + "/", wait_until="domcontentloaded")
    await shine_helpers.sign_in(page, board=False, width=WIDTH)
    await page.goto(f"{BASE}/result/{AID}", wait_until="domcontentloaded")
    await page.wait_for_selector(T("result-score-card"), timeout=60000)
    await page.wait_for_timeout(2500)
    return ctx, page


async def text(page, tid):
    loc = page.locator(T(tid))
    return (await loc.first.inner_text()) if await loc.count() else None


async def shot(page, name, tid=None):
    if tid and await page.locator(T(tid)).count():
        await page.locator(T(tid)).first.scroll_into_view_if_needed()
        await page.wait_for_timeout(400)
    await page.screenshot(path=f"/tmp/tags_{name}_{WIDTH}.jpg", quality=55)


async def section(page, key):
    await page.click(T("a2-nav-" + key))
    await page.wait_for_selector(T("a2-section-" + key), timeout=20000)
    await page.wait_for_timeout(700)


async def plain(page):
    """What every screen showed before tags: counted so 'nothing new' can be told."""
    return {k: await page.locator(f'[data-testid^="{k}"]').count() for k in ("a2-tag-", "tag-", "solution-tags", "a2-qs-tags-")}


async def with_tags(b):
    asked = []
    ctx, page = await opened(b, asked=asked)
    try:
        # -- Overview: highlight cards under the Score
        c0, c1 = await text(page, "a2-tag-card-0"), await text(page, "a2-tag-card-1")
        check("Overview: two highlight cards with their words", c0 and "NCERT se seedhe" in c0 and "6 sawaal dekho" in c0 and c1 and "JEE Main 2027 mein aaya" in c1 and "1 sawaal dekho" in c1, (c0, c1))
        box, score = await page.locator(T("a2-tag-card-0")).bounding_box(), await page.locator(T("result-score-card")).bounding_box()
        check("Overview: the cards sit under the Score card, inside the screen", box["y"] > score["y"] + score["height"] and box["x"] >= 0 and box["x"] + box["width"] <= WIDTH, box)
        await shot(page, "overview", "a2-tag-card-0")
        await page.click(T("a2-tag-card-open-0"))
        await page.wait_for_selector(T("a2-drill"), timeout=15000)
        rows = await page.locator('[data-testid^="a2-drill-q-"]').count()
        check("a card's button opens its 6 questions", rows == 6 and "NCERT se seedhe" in (await page.locator(T("a2-drill")).inner_text()), rows)
        await page.click(T("a2-drill-close"))
        await page.wait_for_timeout(600)
        # -- Performance: tag tables, counted from the student's own answers
        await section(page, "performance")
        t = await text(page, "a2-tag-table-topic")
        row = await text(page, "a2-tag-row-topic-redox-titration")
        check("Performance: Topic-wise table, 5 rows", t and all(w in t for w in ("Redox titration", "Oxidation number", "Balancing redox", "Disproportionation", "Electrode potential")), t)
        # Q1 right, Q2 wrong, Q7 and Q15 left: 4 sawaal, accuracy 1 of 2, marks lost 5 + 4 + 4.
        check("a row's numbers come from this student's own answers", row and "4 sawaal · 1 sahi · 1 galat · 2 chhode" in row and "50%" in row and "−13" in row, row)
        heads = [await text(page, "a2-block-tags-" + k) for k in ("topic", "type", "skill", "ncert_line")]
        check("tables in the server's order, a new tag under its own name", all(heads) and "Topic-wise" in heads[0] and "Sawaal ka type" in heads[1] and "Skill-wise" in heads[2] and "Ncert line-wise" in heads[3]
              and "SAWAALON KE TAGS" in heads[0], [h[:40] if h else h for h in heads])
        ys = [(await page.locator(T("a2-block-tags-" + k)).bounding_box())["y"] for k in ("topic", "type", "skill", "ncert_line")]
        check("tables stand one under the other, after the subjects", ys == sorted(ys) and ys[0] > (await page.locator(T("a2-subject-table")).bounding_box())["y"], ys)
        check("the old line about chapters is still there (this paper has no chapter tag)", await page.locator(T("a2-no-chapters")).count() == 1)
        await shot(page, "performance", "a2-tag-table-topic")
        await page.click(T("a2-tag-row-topic-redox-titration"))
        await page.wait_for_selector(T("a2-drill"), timeout=15000)
        rows = [await page.locator(T(f"a2-drill-q-{n}")).count() for n in (1, 2, 7, 15)]
        check("a row opens its questions (Q1, Q2, Q7, Q15)", rows == [1, 1, 1, 1] and await page.locator('[data-testid^="a2-drill-q-"]').count() == 4, rows)
        await page.click(T("a2-drill-close"))
        await page.wait_for_timeout(600)
        await page.click(T("a2-pill-perf-subject-chemistry"))
        await page.wait_for_timeout(700)
        row = await text(page, "a2-tag-row-topic-redox-titration")
        check("with a subject open the tables count that subject's questions", row and "4 sawaal" in row, row)
        # -- Qs by Qs: chips on each card (3 at most)
        await section(page, "qs")
        chips = await text(page, "a2-qs-tags-1")
        n = await page.locator(T("a2-qs-tags-1") + " > div").count()
        check("Qs by Qs: Q1 carries 3 chips at most", chips and "Redox titration" in chips and "Numerical" in chips and n == 3, (chips, n))
        check("Qs by Qs: all 16 cards drawn, each with chips", await page.locator('[data-testid^="a2-qs-card-"]').count() == 16 and await page.locator('[data-testid^="a2-qs-tags-"]').count() == 16)
        await shot(page, "qs", "a2-qs-tags-1")
        # -- Solutions: chips, a note, the JEE Main question
        await page.click(T("a2-qs-card-2"))
        await page.wait_for_selector(T("solution-card"), timeout=20000)
        await page.wait_for_timeout(1200)
        st, note = await text(page, "solution-tags"), await text(page, "tag-notes")
        check("Solutions Q2: chips (4) and the note", st and all(w in st for w in ("Redox titration", "Numerical", "Calculation", "Mole concept")) and note and "COMMON MISTAKE" in note and "n-factor" in note, (st, note))
        check("Solutions Q2: no JEE question (it matched none)", await page.locator(T("tag-jee-0")).count() == 0)
        key, n1 = await page.locator(T("solution-answer-key")).bounding_box(), await page.locator(T("tag-notes")).bounding_box()
        check("the note is under the answer key", n1["y"] > key["y"], (key["y"], n1["y"]))
        await shot(page, "solution_q2", "tag-notes")
        await page.click(T("solution-question-3"))
        await page.wait_for_timeout(1500)
        jee = await text(page, "tag-jee-0")
        check("Solutions Q3: the JEE Main question, where it was asked, how close, its answer and solution",
              jee and "JEE MAIN 2027 MEIN AAYA" in jee and "22 Jan · Shift 1 · Q4" in jee and "SAME CONCEPT" in jee and "oxidation number of chromium" in jee and "SAHI JAWAB" in jee and "SOLUTION" in jee, jee)
        j, key = await page.locator(T("tag-jee-0")).bounding_box(), await page.locator(T("solution-answer-key")).bounding_box()
        check("it sits above the answer key, inside the card", j["y"] < key["y"] and j["x"] >= 0 and j["x"] + j["width"] <= WIDTH, j)
        check("Q3: no note", await page.locator(T("tag-notes")).count() == 0)
        await shot(page, "solution_q3", "tag-jee-0")
        check("the tags door was asked once for the paper", len(asked) == 1 and asked[0].endswith("/api/tags/paper/" + SET), asked)
    finally:
        await ctx.close()


async def without(b, label, **how):
    asked = []
    ctx, page = await opened(b, asked=asked, **how)
    try:
        seen = await plain(page)
        await section(page, "performance")
        perf = await plain(page)
        still = await page.locator(T("a2-no-chapters")).count() == 1 and await page.locator(T("a2-subject-table")).count() == 1
        await section(page, "qs")
        qs = await plain(page)
        cards = await page.locator('[data-testid^="a2-qs-card-"]').count()
        await page.click(T("a2-qs-card-2"))
        await page.wait_for_selector(T("solution-card"), timeout=20000)
        await page.wait_for_timeout(1000)
        sol = await plain(page)
        whole = await page.locator(T("solution-answer-key")).count() == 1 and await page.locator(T("reflection-panel")).count() == 1
        nothing = all(v == 0 for d in (seen, perf, qs, sol) for v in d.values())
        check(f"{label}: nothing new on Overview, Performance, Qs by Qs or Solutions; all of them drawn", nothing and still and cards == 16 and whole, (seen, perf, qs, sol, still, cards, whole))
        return asked
    finally:
        await ctx.close()


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        try:
            await with_tags(b)
            asked = await without(b, "switch off", switches={"tags": False})
            check("switch off: the tags door is never asked", asked == [], asked)
            await without(b, "our server says off", tags=(200, {"on": False}))
            await without(b, "a paper without tags", tags=(200, {"on": True, "set_id": SET, "updated_at": 0, "questions": {}, "tables": [], "cards": []}))
            await without(b, "the door fails (500)", tags=(500, {"detail": "x"}))
            await without(b, "the door answers a web page", tags=(200, "<html>busy</html>"))
            await without(b, "an answer of the wrong kinds", tags=(200, {"on": True, "questions": [1, 2], "tables": "x", "cards": {"a": 1}}))
            # Wrong kinds inside the right outer shape: what can be drawn is drawn, the rest is left out.
            odd = {"on": True, "questions": {"396d0ee5-5633-55ff-8336-59730fa525ec": {"chips": [{"text": 5}, None, {"key": "k", "name": "N", "text": "Sirf yeh", "tone": "nope"}], "notes": "x", "jee": [{"head": "H", "jee": None}, 7]},
                                             "bad": None}, "tables": [{"key": "k", "title": "T", "rows": [{"name": "r", "ids": ["no such question id"]}, None]}, 5], "cards": [None, {"title": 9}, {"title": "Theek card", "ids": "x"}]}
            ctx, page = await opened(b, tags=(200, odd))
            try:
                card = await text(page, "a2-tag-card-0")
                await section(page, "performance")
                tables = await page.locator('[data-testid^="a2-tag-table-"]').count()
                await section(page, "qs")
                chip = await text(page, "a2-qs-tags-2")
                check("odd pieces: the drawable chip and card show, the rest is left out", card and "Theek card" in card and "sawaal dekho" not in card and tables == 0 and chip and chip.strip() == "Sirf yeh"
                      and await page.locator('[data-testid^="a2-qs-tags-"]').count() == 1, (card, tables, chip))
            finally:
                await ctx.close()
        except Exception as e:  # noqa: BLE001
            check("run finished", False, repr(e)[:300])
        await b.close()
    check("no page errors", not ERRORS, ERRORS[:3])
    print(f"\n{sum(RES)}/{len(RES)} passed")


if __name__ == "__main__":
    asyncio.run(main())
