"""Student Choice's "Random sawaal", chapter by chapter ("Zyada ×2" on a ticked chapter, and a chapter's own count) in the
app's web preview, with the BROWSER answering in place of the website's part that does not exist yet. TEST account A
only (never the owner's).

    python3 /app/tests/choice_marks_look.py [width]        # 390 by default

What the browser changes, and nothing else:
  - GET /api/choice/bank (our own server's answer, the real chapters): "shuffle" is on, and "shuffle_more" and
    "shuffle_exact" are set on or off, as the website would say them.
  - POST /api/jl/choice/papers (door C): never reaches the website. The browser keeps what the app asked and answers.
Every other write to the website and to /api/rf (but the sign-in and the pass) is stopped in the browser.
Nothing is written anywhere; the ticks and the marks live in this browser only."""
import asyncio
import json
import re
import sys

sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"  # TEST account A
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
S = {"more": False, "exact": False, "bank": None, "asks": [], "answers": []}
RES, ERRORS = [], []
tid = lambda t: f'[data-testid="{t}"]'  # noqa: E731


def check(name, ok, info=""):
    RES.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info)[:500] if info != "" and not ok else ""), flush=True)


async def text(page, t):
    loc = page.locator(tid(t))
    return (await loc.first.inner_text()).replace("\n", " | ").strip() if await loc.count() else ""


async def shown(page, t, timeout=15000):
    try:
        await page.wait_for_selector(tid(t), state="visible", timeout=timeout); return True
    except Exception:  # noqa: BLE001
        return False


async def there(page, t):
    return await page.locator(tid(t)).count()


async def on(page, t):
    """A chip's state as a screen reader hears it: "true" / "false"; None = the chip is not there."""
    loc = page.locator(tid(t))
    return await loc.first.get_attribute("aria-checked") if await loc.count() else None


async def setup(ctx):
    async def guard(route):
        req = route.request
        if req.method == "GET" or "/auth" in req.url or req.url.split("?")[0].endswith("/api/rf/access"):
            await route.fallback(); return
        await route.fulfill(status=200, content_type="application/json", body='{"ok":true,"dreams":[]}')
    await ctx.route(re.compile(r".*/api/(jl|rf)/.*"), guard)

    async def bank(route):
        try:
            r = await route.fetch()
        except Exception:  # noqa: BLE001
            return
        if r.status != 200:
            await route.fulfill(response=r); return
        data = await r.json()
        for k in ("shuffle_look", "shuffle_more", "shuffle_exact"):
            data.pop(k, None)
        data["shuffle"] = True
        if S["more"]:
            data["shuffle_more"] = True
        if S["exact"]:
            data["shuffle_exact"] = True
        S["bank"] = data
        await route.fulfill(response=r, body=json.dumps(data))
    await ctx.route(re.compile(r".*/api/choice/bank(\?.*)?$"), bank)

    async def papers(route):  # door C: the browser is the website here
        S["asks"].append(json.loads(route.request.post_data or "{}"))
        status, body = S["answers"].pop(0) if S["answers"] else (422, {"data": None, "error": {"code": "choice_short", "message": "Browser ka jawab."}, "meta": {}})
        await route.fulfill(status=status, content_type="application/json", body=json.dumps(body))
    await ctx.route(re.compile(r".*/api/jl/choice/papers(\?.*)?$"), papers)


async def fresh(browser):
    ctx = await browser.new_context(viewport={"width": W, "height": 844})
    await setup(ctx)
    page = await ctx.new_page()
    page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
    await page.goto(BASE + "/", wait_until="domcontentloaded")
    await shine_helpers.sign_in(page, board=False, width=W)
    return ctx, page


async def find(page, c):
    """Brings a chapter's row onto the screen through the search box (the list holds only the rows near the screen)."""
    await page.fill(tid("choice-search-input"), c["title"][:22])
    await page.wait_for_selector(tid(f"choice-chapter-{c['id']}"), state="visible", timeout=15000)


async def tick(page, c):
    await find(page, c)
    await page.click(tid(f"choice-chapter-{c['id']}-title"))
    await page.click(tid("choice-search-clear"))


async def chip(page, c):
    await find(page, c)
    state = await on(page, f"choice-chapter-{c['id']}-more")
    await page.click(tid("choice-search-clear"))
    return state


async def fits(page, name):
    wide = await page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
    check(f"{name}: nothing runs off the side at {W}", wide <= 0, wide)


async def cut(page, scope):
    """The words inside `scope` that do not fit their own box (a name or a number cut short)."""
    return await page.evaluate("""(sel) => [...document.querySelectorAll(sel + ' [dir="auto"]')].filter(e => e.children.length === 0 && e.scrollWidth > e.clientWidth + 1
        && !(e.style.webkitLineClamp || getComputedStyle(e).webkitLineClamp !== 'none')).map(e => e.innerText.slice(0, 40))""", scope)


def chapters(subject, n):
    rows = next(s for s in S["bank"]["subjects"] if s["name"] == subject)["chapters"]
    return rows[:n]


async def open_pick(page):
    await page.goto(BASE + "/choice/pick", wait_until="domcontentloaded")
    await shown(page, "choice-pick-hint", 60000)


async def more_off(browser):
    """The website has opened "Random sawaal" but not "Zyada ×2": nothing of it is seen, and door C is asked as before."""
    S.update(more=False, exact=False, asks=[])
    ctx, page = await fresh(browser)
    await open_pick(page)
    p1, p2 = chapters("Physics", 2)
    await tick(page, p1); await tick(page, p2)
    check("off: no line about Zyada on step 1", await there(page, "choice-pick-more-hint") == 0)
    check("off: two Physics chapters ticked, no chip on either", (await chip(page, p1), await chip(page, p2)) == (None, None))
    await find(page, p1)
    box = await page.locator(tid(f"choice-chapter-{p1['id']}")).bounding_box()
    S["row_h"] = box["height"]
    await page.click(tid("choice-search-clear"))
    await page.click(tid("choice-pick-shuffle"))
    check("off: the counts screen opens", await shown(page, "choice-shuffle-hero", 60000))
    check("off: no chapter list under a subject, no line about Zyada", await there(page, "choice-shuffle-physics-chapters") == 0 and await there(page, "choice-shuffle-more-hint") == 0)
    await page.click(tid("choice-shuffle-quick-10"))
    await page.click(tid("choice-shuffle-bar-go"))
    await shown(page, "choice-shuffle-make")
    check("off: the sheet names no Zyada chapter", await there(page, "choice-shuffle-sheet-more") == 0)
    await page.click(tid("choice-shuffle-make"))
    await shown(page, "choice-shuffle-error")
    ask = S["asks"][0] if S["asks"] else {}
    check("off: door C is asked exactly as before (no `more`)", {k: v for k, v in ask.items() if k != "request_key"} == {"exam": "jee-main", "mode": "shuffle", "counts": {"Physics": 10, "Chemistry": 0, "Mathematics": 0},
                                                                                                         "chapters": {"Physics": [p1["id"], p2["id"]]}}, ask)
    await ctx.unroute_all(behavior="ignoreErrors")
    await ctx.close()


async def more_on(browser):
    S.update(more=True, exact=False, asks=[])
    ctx, page = await fresh(browser)
    await open_pick(page)
    p1, p2, p3 = chapters("Physics", 3)
    c1 = chapters("Chemistry", 1)[0]
    check("on: step 1 says what Zyada is, and that it is for Random sawaal only", "Zyada ×2" in await text(page, "choice-pick-more-hint") and "sirf Random sawaal par" in await text(page, "choice-pick-more-hint"), await text(page, "choice-pick-more-hint"))
    await tick(page, p1)
    check("on: one Physics chapter ticked: no chip (nothing to be weighed against)", await chip(page, p1) is None)
    await tick(page, p2); await tick(page, c1)
    check("on: a second Physics chapter: the chip stands on both, off", (await chip(page, p1), await chip(page, p2)) == ("false", "false"))
    check("on: the one Chemistry chapter has no chip; an unticked chapter has none", (await chip(page, c1), await chip(page, p3)) == (None, None))
    await find(page, p1)
    await page.click(tid(f"choice-chapter-{p1['id']}-more"))
    check("on: a tap on the chip puts it on", await on(page, f"choice-chapter-{p1['id']}-more") == "true")
    check("on: the tap did not untick the chapter", await page.locator(tid(f"choice-chapter-{p1['id']}")).get_attribute("aria-checked") == "true" and "3 chapters chune" in await text(page, "choice-pick-bar-count"), await text(page, "choice-pick-bar-count"))
    box = await page.locator(tid(f"choice-chapter-{p1['id']}-more")).bounding_box()
    check("on: the chip is a finger's size across and 32 high (44 with its slop on a phone)", box["width"] >= 70 and round(box["height"]) == 32, box)
    check("on: the chip's words are not cut", await cut(page, tid(f"choice-chapter-{p1['id']}")) == [], await cut(page, tid(f"choice-chapter-{p1['id']}")))
    await fits(page, "step 1 with chips")
    await page.screenshot(path=f"/tmp/shots/marks_pick_{W}.jpg", type="jpeg", quality=30)
    await page.click(tid("choice-search-clear"))
    check("on: the bar and the way on are as before", "Sawaal chuno" in await text(page, "choice-pick-bar-go") and await shown(page, "choice-pick-shuffle"))

    await page.click(tid("choice-pick-shuffle"))
    check("screen: opens", await shown(page, "choice-shuffle-hero", 60000))
    check("screen: the line about Zyada says the count is not promised", "Ginti pakki nahi hoti" in await text(page, "choice-shuffle-more-hint"), await text(page, "choice-shuffle-more-hint"))
    check("screen: Physics' list bar counts its chapters and its Zyada", await text(page, "choice-shuffle-physics-chapters-count") == "Chapters · 2 · 1 Zyada ×2", await text(page, "choice-shuffle-physics-chapters-count"))
    check("screen: Chemistry's bar: one chapter, no Zyada", await text(page, "choice-shuffle-chemistry-chapters-count") == "Chapters · 1", await text(page, "choice-shuffle-chemistry-chapters-count"))
    check("screen: the lists are shut until tapped", await there(page, f"choice-shuffle-chapter-{p1['id']}") == 0 and await page.locator(tid("choice-shuffle-physics-chapters-toggle")).get_attribute("aria-expanded") == "false")
    bar = await page.locator(tid("choice-shuffle-physics-chapters-toggle")).bounding_box()
    check("screen: the bar is a finger high", bar["height"] >= 44, bar)
    await page.click(tid("choice-shuffle-physics-chapters-toggle"))
    check("screen: Physics' list opens: its two chapters, in the bank's order", await shown(page, f"choice-shuffle-chapter-{p1['id']}") and await there(page, f"choice-shuffle-chapter-{p2['id']}") == 1
          and await page.locator(tid("choice-shuffle-physics-chapters-toggle")).get_attribute("aria-expanded") == "true")
    check("screen: the same mark as on step 1: the first on, the second off", (await on(page, f"choice-shuffle-chapter-{p1['id']}-more"), await on(page, f"choice-shuffle-chapter-{p2['id']}-more")) == ("true", "false"))
    check("screen: no − / + on a chapter (the website does not take a chapter's own count), no line about it", await there(page, f"choice-shuffle-chapter-{p1['id']}-plus") == 0 and await there(page, "choice-shuffle-exact-hint") == 0)
    check("screen: a row says the chapter's name and size", p1["title"] in await text(page, f"choice-shuffle-chapter-{p1['id']}") and f"{p1['count']} sawaal" in await text(page, f"choice-shuffle-chapter-{p1['id']}"), await text(page, f"choice-shuffle-chapter-{p1['id']}"))
    await page.click(tid("choice-shuffle-chemistry-chapters-toggle"))
    check("screen: Chemistry's one chapter says Random, no chip", await text(page, f"choice-shuffle-chapter-{c1['id']}-state") == "Random" and await there(page, f"choice-shuffle-chapter-{c1['id']}-more") == 0)
    await page.click(tid(f"choice-shuffle-chapter-{p2['id']}-more"))
    check("screen: the second chapter's chip goes on here too", await on(page, f"choice-shuffle-chapter-{p2['id']}-more") == "true" and await text(page, "choice-shuffle-physics-chapters-count") == "Chapters · 2 · 2 Zyada ×2")
    check("screen: every chapter of the subject on Zyada: it says the chance stays equal", "sabka chance barabar" in await text(page, "choice-shuffle-physics-chapters-equal") and await there(page, "choice-shuffle-chemistry-chapters-equal") == 0, await text(page, "choice-shuffle-physics-chapters-equal"))
    check("screen: no word of a row is cut", await cut(page, tid("choice-shuffle-subjects")) == [], await cut(page, tid("choice-shuffle-subjects")))
    await fits(page, "the counts with the lists open")
    await page.locator(tid("choice-shuffle-physics-chapters")).scroll_into_view_if_needed()
    await page.screenshot(path=f"/tmp/shots/marks_lists_{W}.jpg", type="jpeg", quality=30)
    await page.click(tid("choice-shuffle-physics-chapters-toggle"))
    check("screen: the list shuts again", await there(page, f"choice-shuffle-chapter-{p1['id']}") == 0)

    await page.click(tid("choice-shuffle-quick-10"))
    check("counts: Zyada does not move a count (10 = 5 + 5)", (await text(page, "choice-shuffle-physics-value"), await text(page, "choice-shuffle-chemistry-value")) == ("5", "5"))
    await page.click(tid("choice-shuffle-bar-go"))
    await shown(page, "choice-shuffle-make")
    said = await text(page, "choice-shuffle-sheet-more")
    check("sheet: names the Zyada chapters", said.startswith("Zyada ×2 (dugna chance):") and p1["title"] in said and p2["title"] in said, said)
    await page.wait_for_timeout(600)
    await page.screenshot(path=f"/tmp/shots/marks_sheet_{W}.jpg", type="jpeg", quality=30)
    await page.click(tid("choice-shuffle-make"))
    await shown(page, "choice-shuffle-error")
    ask = S["asks"][0] if S["asks"] else {}
    check("door C is asked with `more`: the Zyada chapters by subject", {k: v for k, v in ask.items() if k != "request_key"} == {
        "exam": "jee-main", "mode": "shuffle", "counts": {"Physics": 5, "Chemistry": 5, "Mathematics": 0},
        "chapters": {"Physics": [p1["id"], p2["id"]], "Chemistry": [c1["id"]]}, "more": {"Physics": [p1["id"], p2["id"]]}}, ask)
    await page.click(tid("choice-shuffle-make"))
    await page.wait_for_timeout(800)
    check("the same ask again carries the same key", len(S["asks"]) == 2 and S["asks"][1] == S["asks"][0], S["asks"][1:])
    await page.click(tid("choice-shuffle-edit"))
    await page.click(tid("choice-shuffle-physics-chapters-toggle"))
    await page.click(tid(f"choice-shuffle-chapter-{p2['id']}-more"))
    await page.click(tid("choice-shuffle-bar-go"))
    await shown(page, "choice-shuffle-make")
    await page.click(tid("choice-shuffle-make"))
    await page.wait_for_timeout(800)
    check("a changed mark is a new ask with a new key", len(S["asks"]) == 3 and S["asks"][2].get("more") == {"Physics": [p1["id"]]} and S["asks"][2]["request_key"] != S["asks"][0]["request_key"], S["asks"][2:])
    await page.click(tid("choice-shuffle-edit"))
    await page.click(tid("choice-shuffle-physics-less5"))
    await page.click(tid("choice-shuffle-bar-go"))
    await shown(page, "choice-shuffle-make")
    check("Physics gives no question: the sheet names no Zyada chapter", await text(page, "choice-shuffle-physics-value") == "0" and await there(page, "choice-shuffle-sheet-more") == 0)
    await page.click(tid("choice-shuffle-make"))
    await page.wait_for_timeout(800)
    check("Physics gives no question: neither its chapters nor `more` are sent", len(S["asks"]) == 4 and "more" not in S["asks"][3] and S["asks"][3]["chapters"] == {"Chemistry": [c1["id"]]}, S["asks"][3:])

    # --- back on step 1: the same marks; unticking takes the mark away; the marks are kept on the phone
    await open_pick(page)
    check("step 1 again: the marks made on the counts screen are here", (await chip(page, p1), await chip(page, p2)) == ("true", "false"))
    await tick(page, p1)  # untick
    check("unticked: its chip is gone, and the other Physics chapter (alone now) has none", (await chip(page, p1), await chip(page, p2)) == (None, None))
    await tick(page, p1)  # tick again
    check("ticked again: it comes back without the mark", (await chip(page, p1), await chip(page, p2)) == ("false", "false"))
    await find(page, p2)
    await page.click(tid(f"choice-chapter-{p2['id']}-more"))
    await page.click(tid("choice-search-clear"))
    await page.reload(wait_until="domcontentloaded")
    await shown(page, "choice-pick-hint", 60000)
    await page.wait_for_function("() => (document.querySelector('[data-testid=\"choice-pick-bar-count\"]')?.innerText || '').includes('3 chapters')", timeout=20000)
    check("the page opened again: ticks and marks are still there", (await chip(page, p1), await chip(page, p2)) == ("false", "true"))
    await find(page, p2)
    box = await page.locator(tid(f"choice-chapter-{p2['id']}")).bounding_box()
    check("a row with a chip is at most 40 taller than without", S.get("row_h") and box["height"] - S["row_h"] <= 40, (S.get("row_h"), box["height"]))
    await page.click(tid("choice-search-clear"))
    # "Sawaal khud chuno" is not touched by a mark
    await page.click(tid("choice-pick-bar-go"))
    check("the way to choose questions by hand opens as before", await shown(page, "choice-questions-screen", 30000) or "/choice/questions" in page.url, page.url)
    await ctx.unroute_all(behavior="ignoreErrors")
    await ctx.close()


async def values(page, *keys):
    return tuple([int(await text(page, f"choice-shuffle-{k}-value")) for k in keys])


async def own(page, c):
    """A chapter's row in the open list: its own count, what it says of itself, and whether its − and + rest."""
    i = f"choice-shuffle-chapter-{c['id']}"
    state = await text(page, f"{i}-state") or ("Zyada:" + str(await on(page, f"{i}-more")))
    rests = lambda t: page.locator(tid(t)).first.get_attribute("aria-disabled")  # noqa: E731
    return int(await text(page, f"{i}-count")), state, await rests(f"{i}-less") == "true", await rests(f"{i}-plus") == "true"


async def label(page, c):
    """Step 1: what stands on a chapter's row for Random sawaal: its own count, its chip's state, or nothing."""
    await find(page, c)
    said = await text(page, f"choice-chapter-{c['id']}-fixed") or await on(page, f"choice-chapter-{c['id']}-more")
    await page.click(tid("choice-search-clear"))
    return said


async def exact_on(browser):
    """The website takes both: "Zyada ×2" and a chapter's own count."""
    S.update(more=True, exact=True, asks=[])
    ctx, page = await fresh(browser)
    await open_pick(page)
    p1, p2, p3 = chapters("Physics", 3)
    c1 = chapters("Chemistry", 1)[0]
    for c in (p1, p2, c1):
        await tick(page, c)
    check("step 1: nothing fixed yet: chips on the two Physics chapters, nothing on Chemistry's one", (await label(page, p1), await label(page, p2), await label(page, c1)) == ("false", "false", None))
    await page.click(tid("choice-pick-shuffle"))
    await shown(page, "choice-shuffle-hero", 60000)
    check("screen: the line about a chapter's own count", (await text(page, "choice-shuffle-exact-hint")).startswith("Pakki ginti:") and "Theek utne sawaal usi chapter se" in await text(page, "choice-shuffle-exact-hint"), await text(page, "choice-shuffle-exact-hint"))
    check("screen: nothing fixed: the counts start at 0 and every total is offered", await values(page, "all", "physics", "chemistry") == (0, 0, 0) and await there(page, "choice-shuffle-quick-10") == 1)
    await page.click(tid("choice-shuffle-physics-chapters-toggle"))
    check("list: a chapter starts random: 0, its − rests, its + is open, the chip stands", await own(page, p1) == (0, "Zyada:false", True, False), await own(page, p1))
    plus = await page.locator(tid(f"choice-shuffle-chapter-{p1['id']}-plus")).bounding_box()
    check("list: − and + are 36 across (44 with their slop on a phone)", round(plus["width"]) == 36 and round(plus["height"]) == 36, plus)
    for _ in range(3):
        await page.click(tid(f"choice-shuffle-chapter-{p1['id']}-plus"))
    check("list: + three times: the chapter says 'Pakki ginti' 3, and has no chip", await own(page, p1) == (3, "Pakki ginti", False, False), await own(page, p1))
    check("list: the other Physics chapter is the only random one now: no chip, it says Random", await own(page, p2) == (0, "Random", True, False), await own(page, p2))
    check("list: the bar counts the fixed chapters", await text(page, "choice-shuffle-physics-chapters-count") == "Chapters · 2 · 1 pakke", await text(page, "choice-shuffle-physics-chapters-count"))
    check("counts: Physics came up to its fixed 3; nothing else moved", await values(page, "all", "physics", "chemistry") == (3, 3, 0), await values(page, "all", "physics", "chemistry"))
    check("counts: Physics and the total cannot go below the fixed 3", all([await page.locator(tid(t)).first.get_attribute("aria-disabled") == "true" for t in ("choice-shuffle-physics-less1", "choice-shuffle-physics-less5", "choice-shuffle-all-less1", "choice-shuffle-all-less5")]))
    check("counts: Physics can give its fixed 3 + what the random chapter holds", await text(page, "choice-shuffle-physics-most") == f"Max {min(75, 3 + p2['count'])}" and await text(page, "choice-shuffle-room-physics") == str(3 + p2["count"]), (await text(page, "choice-shuffle-physics-most"), await text(page, "choice-shuffle-room-physics")))
    await page.click(tid("choice-shuffle-quick-10"))
    check("total 10: shared equally, the fixed 3 inside Physics' share (5 + 5)", await values(page, "all", "physics", "chemistry") == (10, 5, 5), await values(page, "all", "physics", "chemistry"))
    check("total: the line says no subject gets less than its fixed count", "pakki ginti se kam nahi milta" in await text(page, "choice-shuffle-total-hint"), await text(page, "choice-shuffle-total-hint"))
    await page.click(tid("choice-shuffle-physics-less5"))
    check("Physics −5 stops at its fixed 3", await values(page, "all", "physics", "chemistry") == (8, 3, 5), await values(page, "all", "physics", "chemistry"))
    await page.click(tid(f"choice-shuffle-chapter-{p1['id']}-plus"))
    check("chapter + with no random question left in Physics: Physics grows with it (4)", await own(page, p1) == (4, "Pakki ginti", False, False) and await values(page, "all", "physics", "chemistry") == (9, 4, 5), (await own(page, p1), await values(page, "all", "physics", "chemistry")))
    await page.click(tid("choice-shuffle-physics-more5"))
    await page.click(tid(f"choice-shuffle-chapter-{p1['id']}-plus"))
    check("chapter + while Physics has random questions: one of them becomes the chapter's, Physics stays 9", await own(page, p1) == (5, "Pakki ginti", False, False) and await values(page, "all", "physics", "chemistry") == (14, 9, 5), (await own(page, p1), await values(page, "all", "physics", "chemistry")))
    await page.click(tid(f"choice-shuffle-chapter-{p1['id']}-less"))
    check("chapter −: the question goes back to random, Physics stays 9", await own(page, p1) == (4, "Pakki ginti", False, False) and await values(page, "all", "physics", "chemistry") == (14, 9, 5), (await own(page, p1), await values(page, "all", "physics", "chemistry")))
    check("no word of a row is cut, nothing runs off the side", await cut(page, tid("choice-shuffle-subjects")) == [], await cut(page, tid("choice-shuffle-subjects")))
    await fits(page, "the lists with counts")
    await page.locator(tid("choice-shuffle-physics-chapters")).scroll_into_view_if_needed()
    await page.screenshot(path=f"/tmp/shots/marks_exact_{W}.jpg", type="jpeg", quality=30)

    # --- the sheet and door C
    await page.click(tid("choice-shuffle-bar-go"))
    await shown(page, "choice-shuffle-make")
    check("sheet: names the fixed chapter and its count; no Zyada (none is on)", await text(page, "choice-shuffle-sheet-exact") == f"Pakki ginti: {p1['title']} (4)" and await there(page, "choice-shuffle-sheet-more") == 0, await text(page, "choice-shuffle-sheet-exact"))
    await page.wait_for_timeout(600)
    await page.screenshot(path=f"/tmp/shots/marks_exact_sheet_{W}.jpg", type="jpeg", quality=30)
    await page.click(tid("choice-shuffle-make"))
    await shown(page, "choice-shuffle-error")
    ask = S["asks"][0] if S["asks"] else {}
    check("door C is asked with `exact`: the chapter's count by subject", {k: v for k, v in ask.items() if k != "request_key"} == {
        "exam": "jee-main", "mode": "shuffle", "counts": {"Physics": 9, "Chemistry": 5, "Mathematics": 0},
        "chapters": {"Physics": [p1["id"], p2["id"]], "Chemistry": [c1["id"]]}, "exact": {"Physics": {p1["id"]: 4}}}, ask)
    await page.click(tid("choice-shuffle-edit"))

    # --- a third Physics chapter: two random ones again, so their chips come back; step 1 shows the count
    await open_pick(page)
    check("step 1: the fixed chapter says its count; the other Physics chapter has no chip (it is the only random one)", (await label(page, p1), await label(page, p2)) == ("Pakki ginti · 4", None), (await label(page, p1), await label(page, p2)))
    await tick(page, p3)
    check("step 1: a third Physics chapter: the two random ones get their chips", (await label(page, p1), await label(page, p2), await label(page, p3)) == ("Pakki ginti · 4", "false", "false"))
    await find(page, p2)
    await page.click(tid(f"choice-chapter-{p2['id']}-more"))
    await fits(page, "step 1 with a count and a chip")
    await page.screenshot(path=f"/tmp/shots/marks_exact_pick_{W}.jpg", type="jpeg", quality=30)
    await page.click(tid("choice-search-clear"))
    await page.click(tid("choice-pick-shuffle"))
    await shown(page, "choice-shuffle-hero", 60000)
    check("screen opened again: the counts start from the fixed 4 (kept on the phone)", await values(page, "all", "physics", "chemistry") == (4, 4, 0), await values(page, "all", "physics", "chemistry"))
    check("a quick total below the fixed counts is not offered... 10 and up are", await there(page, "choice-shuffle-quick-10") == 1)
    await page.click(tid("choice-shuffle-physics-chapters-toggle"))
    check("list: fixed 4, Zyada on, Zyada off", (await own(page, p1), await own(page, p2), await own(page, p3)) == ((4, "Pakki ginti", False, False), (0, "Zyada:true", True, False), (0, "Zyada:false", True, False)),
          (await own(page, p1), await own(page, p2), await own(page, p3)))
    check("list: the bar counts both", await text(page, "choice-shuffle-physics-chapters-count") == "Chapters · 3 · 1 pakke · 1 Zyada ×2", await text(page, "choice-shuffle-physics-chapters-count"))
    await page.click(tid("choice-shuffle-quick-20"))
    await page.click(tid("choice-shuffle-bar-go"))
    await shown(page, "choice-shuffle-make")
    check("sheet: the fixed chapter and the Zyada chapter", await text(page, "choice-shuffle-sheet-exact") == f"Pakki ginti: {p1['title']} (4)" and await text(page, "choice-shuffle-sheet-more") == f"Zyada ×2 (dugna chance): {p2['title']}",
          (await text(page, "choice-shuffle-sheet-exact"), await text(page, "choice-shuffle-sheet-more")))
    await page.click(tid("choice-shuffle-make"))
    await page.wait_for_timeout(800)
    ask = S["asks"][-1]
    check("door C: `exact` and `more` together, each chapter in one only", ask.get("counts") == {"Physics": 10, "Chemistry": 10, "Mathematics": 0} and ask.get("exact") == {"Physics": {p1["id"]: 4}} and ask.get("more") == {"Physics": [p2["id"]]}
          and ask.get("chapters") == {"Physics": [p1["id"], p2["id"], p3["id"]], "Chemistry": [c1["id"]]}, ask)
    await page.click(tid("choice-shuffle-edit"))
    # a count on the Zyada chapter: its Zyada goes; the last random chapter loses its chip
    await page.click(tid(f"choice-shuffle-chapter-{p2['id']}-plus"))
    check("a count given to a Zyada chapter: it is fixed now, not Zyada; the one random chapter left has no chip", (await own(page, p2), await own(page, p3)) == ((1, "Pakki ginti", False, False), (0, "Random", True, False)), (await own(page, p2), await own(page, p3)))
    await page.click(tid(f"choice-shuffle-chapter-{p2['id']}-less"))
    check("its count taken away again: random, and not Zyada", await own(page, p2) == (0, "Zyada:false", True, False), await own(page, p2))
    # every Physics chapter fixed
    await page.click(tid(f"choice-shuffle-chapter-{p2['id']}-plus"))
    await page.click(tid(f"choice-shuffle-chapter-{p3['id']}-plus"))
    await page.click(tid(f"choice-shuffle-chapter-{p3['id']}-plus"))
    check("every Physics chapter fixed (4 + 1 + 2): Physics is exactly 7 and says why", await values(page, "physics") == (7,) and await text(page, "choice-shuffle-physics-most") == "Max 7"
          and "subject ki ginti inhi ka jod hai" in await text(page, "choice-shuffle-physics-chapters-all-fixed"), (await values(page, "physics"), await text(page, "choice-shuffle-physics-most")))
    check("every Physics chapter fixed: Physics' own − and + rest", all([await page.locator(tid(f"choice-shuffle-physics-{k}")).first.get_attribute("aria-disabled") == "true" for k in ("less1", "less5", "more1", "more5")]))
    await page.click(tid(f"choice-shuffle-chapter-{p3['id']}-plus"))
    check("a chapter's + still works there: Physics follows (8)", await values(page, "physics") == (8,) and await own(page, p3) == (3, "Pakki ginti", False, False), await values(page, "physics"))
    await page.locator(tid("choice-shuffle-physics-chapters")).scroll_into_view_if_needed()
    await page.screenshot(path=f"/tmp/shots/marks_exact_all_{W}.jpg", type="jpeg", quality=30)
    await page.click(tid("choice-shuffle-bar-go"))
    await shown(page, "choice-shuffle-make")
    await page.click(tid("choice-shuffle-make"))
    await page.wait_for_timeout(800)
    ask = S["asks"][-1]
    check("door C: three fixed chapters in the bank's order, no `more`", ask.get("exact") == {"Physics": {p1["id"]: 4, p2["id"]: 1, p3["id"]: 3}} and list(ask["exact"]["Physics"]) == [p1["id"], p2["id"], p3["id"]] and "more" not in ask and ask["counts"]["Physics"] == 8, ask)
    check("door C: a subject's fixed counts never pass its count", all(sum(m.values()) <= a["counts"][s] for a in S["asks"] for s, m in (a.get("exact") or {}).items()))
    await page.click(tid("choice-shuffle-edit"))

    # --- unticking takes the count away; the phone keeps the rest
    await open_pick(page)
    await tick(page, p1)  # untick
    check("step 1: the unticked chapter has nothing; the others keep their counts", (await label(page, p1), await label(page, p2), await label(page, p3)) == (None, "Pakki ginti · 1", "Pakki ginti · 3"), (await label(page, p1), await label(page, p2), await label(page, p3)))
    await tick(page, p1)  # tick again
    check("step 1: ticked again it is random (the only random Physics chapter: no chip)", await label(page, p1) is None)
    await page.reload(wait_until="domcontentloaded")
    await shown(page, "choice-pick-hint", 60000)
    await page.wait_for_function("() => (document.querySelector('[data-testid=\"choice-pick-bar-count\"]')?.innerText || '').includes('4 chapters')", timeout=20000)
    check("the page opened again: the counts are still on their chapters", (await label(page, p2), await label(page, p3)) == ("Pakki ginti · 1", "Pakki ginti · 3"), (await label(page, p2), await label(page, p3)))
    await page.click(tid("choice-pick-bar-go"))
    check("the way to choose questions by hand opens as before", await shown(page, "choice-questions-screen", 30000) or "/choice/questions" in page.url, page.url)
    await ctx.unroute_all(behavior="ignoreErrors")
    await ctx.close()


async def exact_only(browser):
    """The website takes a chapter's own count but not "Zyada ×2": the − / + is there, no chip anywhere."""
    S.update(more=False, exact=True, asks=[])
    ctx, page = await fresh(browser)
    await open_pick(page)
    p1, p2 = chapters("Physics", 2)
    await tick(page, p1); await tick(page, p2)
    check("counts only: step 1 has no chip and no line about Zyada", (await label(page, p1), await label(page, p2)) == (None, None) and await there(page, "choice-pick-more-hint") == 0)
    await page.click(tid("choice-pick-shuffle"))
    await shown(page, "choice-shuffle-hero", 60000)
    check("counts only: the line about counts, none about Zyada", await there(page, "choice-shuffle-exact-hint") == 1 and await there(page, "choice-shuffle-more-hint") == 0)
    await page.click(tid("choice-shuffle-physics-chapters-toggle"))
    check("counts only: a chapter says Random and has its − / +", await own(page, p1) == (0, "Random", True, False), await own(page, p1))
    await page.click(tid(f"choice-shuffle-chapter-{p2['id']}-plus"))
    await page.click(tid("choice-shuffle-bar-go"))
    await shown(page, "choice-shuffle-make")
    await page.click(tid("choice-shuffle-make"))
    await shown(page, "choice-shuffle-error")
    ask = S["asks"][0] if S["asks"] else {}
    check("counts only: door C gets `exact`, never `more`", ask.get("exact") == {"Physics": {p2["id"]: 1}} and "more" not in ask and ask.get("counts") == {"Physics": 1, "Chemistry": 0, "Mathematics": 0}, ask)
    await ctx.unroute_all(behavior="ignoreErrors")
    await ctx.close()


async def main():
    import os
    os.makedirs("/tmp/shots", exist_ok=True)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for part in (more_off, more_on, exact_on, exact_only):
            try:
                await part(b)
            except Exception as e:  # noqa: BLE001
                check(f"{part.__name__} ran to its end", False, repr(e)[:500])
        await b.close()
    check("no page error", ERRORS == [], ERRORS[:4])
    print(f"\n{sum(RES)} / {len(RES)} passed at {W}")
    sys.exit(0 if all(RES) else 1)


if __name__ == "__main__":
    asyncio.run(main())
