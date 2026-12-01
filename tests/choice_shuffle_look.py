"""Student Choice's "Random sawaal" (tick chapters, then only say how many) in the app's web preview, with the BROWSER
answering in place of the website's part that does not exist yet. TEST account A only (never the owner's).

    python3 /app/tests/choice_shuffle_look.py [width]        # 390 by default
    python3 /app/tests/choice_shuffle_look.py [width] look   # the owner's preview look only (after backend/tests/choice_shuffle_look.py show):
                                                             # nothing is changed in the browser, and "Haan, paper banao" really asks the
                                                             # website, which does not know the way yet and makes nothing (409 on 29 Nov 2026)

What the browser changes, and nothing else:
  - GET /api/choice/bank (our own server's answer, the real chapters): "shuffle" is set on or off, as the website would.
  - POST /api/jl/choice/papers (door C): never reaches the website. The browser keeps what the app asked and answers
    422 with a sentence, then 404, then 200 with the id of a real chapter test (its page opens; nothing is started).
Every other write to the website and to /api/rf (but the sign-in and the pass) is stopped in the browser.
Nothing is written anywhere; the ticked chapters live in this browser only."""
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
OLD_BODY = "Subject, phir chapters, phir sawaal. Sirf sawaal dikhte hain, options paper mein milte hain."
NOTE = "Sawaal aapke chune chapters se random aate hain. (browser ka note)"
REFUSAL = "Chune hue chapters mein itne sawaal nahi hain. Ginti kam karo."
LOOK = len(sys.argv) > 2 and sys.argv[2] == "look"
S = {"on": False, "per": None, "bank": None, "asks": [], "answers": []}
RES, ERRORS = [], []
tid = lambda t: f'[data-testid="{t}"]'  # noqa: E731


def check(name, ok, info=""):
    RES.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info)[:400] if info != "" and not ok else ""), flush=True)


async def text(page, t):
    loc = page.locator(tid(t))
    return (await loc.first.inner_text()).replace("\n", " | ").strip() if await loc.count() else ""


async def shown(page, t, timeout=15000):
    try:
        await page.wait_for_selector(tid(t), state="visible", timeout=timeout); return True
    except Exception:  # noqa: BLE001
        return False


async def off(page, t):
    """A button that rests: it says so to a screen reader (the app's Press) and a tap changes nothing."""
    return await page.locator(tid(t)).first.get_attribute("aria-disabled") == "true"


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
        except Exception:  # noqa: BLE001  (the page moved on, or this browser was closed, while our server was answering)
            return
        if r.status != 200:
            await route.fulfill(response=r); return
        data = await r.json()
        if LOOK:  # our server's answer as it is
            S["bank"] = data
            await route.fulfill(response=r); return
        data.pop("shuffle_look", None)
        data.pop("shuffle_more", None)  # "Zyada ×2" and a chapter's own count have their own run (choice_marks_look.py)
        data.pop("shuffle_exact", None)
        data["shuffle"] = S["on"]
        data.pop("shuffle_note", None)
        if S["on"]:
            data["shuffle_note"] = NOTE
        if S["per"]:
            data["max_per_subject"] = S["per"]
        S["bank"] = data
        await route.fulfill(response=r, body=json.dumps(data))
    await ctx.route(re.compile(r".*/api/choice/bank(\?.*)?$"), bank)

    async def papers(route):  # door C: the browser is the website here
        S["asks"].append(json.loads(route.request.post_data or "{}"))
        if LOOK:  # the real website answers
            await route.continue_(); return
        status, body = S["answers"].pop(0) if S["answers"] else (500, {"detail": "no answer planned"})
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


async def tick(page, title):
    """Ticks a chapter by its name, through the search box (the list holds only the rows near the screen)."""
    c = next(c for s in S["bank"]["subjects"] for c in s["chapters"] if c["title"] == title)
    await page.fill(tid("choice-search-input"), title[:18])
    await page.click(tid(f"choice-chapter-{c['id']}"))
    await page.click(tid("choice-search-clear"))
    return c


async def fits(page, name):
    wide = await page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
    check(f"{name}: nothing runs off the side at {W}", wide <= 0, wide)


async def switch_off(browser):
    S.update(on=False, per=None)
    ctx, page = await fresh(browser)
    await page.goto(BASE + "/choice", wait_until="domcontentloaded")
    check("off: the first screen opens", await shown(page, "choice-way-pick", 60000))
    check("off: 'Sawaal khud chuno' says what it always said", OLD_BODY in await text(page, "choice-way-pick"), await text(page, "choice-way-pick"))
    check("off: 'Random mock' is still there", await page.locator(tid("choice-way-random")).count() == 1)
    await page.goto(BASE + "/choice/pick", wait_until="domcontentloaded")
    await shown(page, "choice-pick-hint", 60000)
    hint = await text(page, "choice-pick-hint")
    check("off: step 1's hint is the old one", hint.endswith("Sawaal agle step mein chunoge.") and "random" not in hint.lower(), hint)
    await tick(page, "Units, Dimensions and Errors")
    check("off: a chapter is ticked", "1 chapter chune" in await text(page, "choice-pick-bar-count"), await text(page, "choice-pick-bar-count"))
    check("off: no 'random sawaal' button", await page.locator(tid("choice-pick-shuffle")).count() == 0)
    check("off: the bar still leads to 'Sawaal chuno'", "Sawaal chuno" in await text(page, "choice-pick-bar-go"))
    await page.goto(BASE + "/choice/shuffle", wait_until="domcontentloaded")
    check("off: the new screen's address goes back to step 1", await shown(page, "choice-pick-screen", 60000) and "/choice/pick" in page.url, page.url)
    check("off: nothing was asked of door C", S["asks"] == [])
    await page.screenshot(path=f"/tmp/shots/shuffle_off_pick_{W}.jpg", type="jpeg", quality=30)
    await ctx.unroute_all(behavior="ignoreErrors")
    await ctx.close()


async def switch_on(browser):
    S.update(on=True, per=None, asks=[])
    ctx, page = await fresh(browser)
    await page.goto(BASE + "/choice", wait_until="domcontentloaded")
    await shown(page, "choice-way-pick", 60000)
    body = await text(page, "choice-way-pick")
    check("on: 'Sawaal khud chuno' also names the quick way", "bas ginti batao" in body and OLD_BODY not in body, body)
    await fits(page, "first screen")
    await page.click(tid("choice-way-pick"))
    await shown(page, "choice-pick-hint", 60000)
    check("on: step 1's hint names it", (await text(page, "choice-pick-hint")).endswith("Ya bas ginti batao: inhi chapters se random sawaal aa jayenge."), await text(page, "choice-pick-hint"))
    check("on: the button stands beside 'Sawaal chuno', off before a chapter is ticked (2 Dec)", await page.locator(tid("choice-pick-shuffle")).count() == 1 and await off(page, "choice-pick-shuffle"))
    p = await tick(page, "Units, Dimensions and Errors")
    c = await tick(page, "Redox Reactions")
    check("on: the chapters are as the test expects (68 and 16 questions)", (p["count"], c["count"]) == (68, 16), (p["count"], c["count"]))
    check("on: the button shows once a chapter is ticked", await shown(page, "choice-pick-shuffle"))
    check("on: the bar is as before", "2 chapters chune" in await text(page, "choice-pick-bar-count") and "Sawaal chuno" in await text(page, "choice-pick-bar-go"))
    await fits(page, "step 1")
    await page.screenshot(path=f"/tmp/shots/shuffle_pick_{W}.jpg", type="jpeg", quality=30)
    await page.click(tid("choice-pick-shuffle"))

    check("screen: opens", await shown(page, "choice-shuffle-hero", 60000))
    check("screen: what each subject can give", (await text(page, "choice-shuffle-room-physics"), await text(page, "choice-shuffle-room-chemistry")) == ("68", "16")
          and await page.locator(tid("choice-shuffle-room-mathematics")).count() == 0)
    check("screen: 2 chapters said", "chune 2 chapters" in await text(page, "choice-shuffle-intro"), await text(page, "choice-shuffle-intro"))
    check("screen: a paper has 75 at most", await text(page, "choice-shuffle-most") == "Max 75")
    check("screen: Maths has no row, and it is said", await page.locator(tid("choice-shuffle-mathematics")).count() == 0 and (await text(page, "choice-shuffle-missing")).startswith("Maths ka koi chapter nahi chuna"))
    check("screen: our server's line is shown", await text(page, "choice-shuffle-note") == NOTE)
    check("screen: not marked PREVIEW (the website opened it)", await page.locator(tid("choice-shuffle-look")).count() == 0)
    check("screen: nothing chosen yet: the bar rests, no time is shown", await text(page, "choice-shuffle-bar-count") == "Ginti chuno" and await off(page, "choice-shuffle-bar-go") and await page.locator(tid("choice-shuffle-time")).count() == 0)
    check("screen: two subjects: quick totals 10 to 50", [await page.locator(tid(f"choice-shuffle-quick-{n}")).count() for n in (10, 20, 30, 40, 50, 15, 75)] == [1, 1, 1, 1, 1, 0, 0])

    async def counts():
        return tuple([int(await text(page, f"choice-shuffle-{k}-value")) for k in ("all", "physics", "chemistry")])
    await page.click(tid("choice-shuffle-quick-30"))
    check("total 30: shared equally, 15 + 15", await counts() == (30, 15, 15), await counts())
    check("total 30: time and marks", await text(page, "choice-shuffle-time") == "1 hr · 120 marks" and await text(page, "choice-shuffle-bar-count") == "30 sawaal · 1 hr", await text(page, "choice-shuffle-time"))
    check("total 30: each subject's time adds up", (await text(page, "choice-shuffle-physics-note"), await text(page, "choice-shuffle-chemistry-note")) == ("36 min", "24 min"))
    check("total 30: the bar names the subjects", await text(page, "choice-shuffle-bar-note") == "Phy 15 · Chem 15", await text(page, "choice-shuffle-bar-note"))
    await page.click(tid("choice-shuffle-all-more1"))
    check("total +1: the odd one goes to Physics", await counts() == (31, 16, 15), await counts())
    await page.click(tid("choice-shuffle-quick-50"))
    check("total 50: Chemistry gives its 16, Physics makes up the rest", await counts() == (50, 34, 16), await counts())
    check("Chemistry is full: its + buttons rest", await off(page, "choice-shuffle-chemistry-more1") and await off(page, "choice-shuffle-chemistry-more5"))
    await page.click(tid("choice-shuffle-chemistry-less5"))
    await page.click(tid("choice-shuffle-physics-less5"))
    await page.click(tid("choice-shuffle-physics-less1"))
    check("a subject's own − and + move only that subject", await counts() == (39, 28, 11), await counts())
    for _ in range(12):
        if await off(page, "choice-shuffle-physics-more5"):
            break
        await page.click(tid("choice-shuffle-physics-more5"))
    check("Physics +5 until it rests: stops at what the paper can hold (64 + 11 = 75)", await counts() == (75, 64, 11), await counts())
    check("the paper is full: every + rests", all([await off(page, f"choice-shuffle-{k}") for k in ("all-more1", "all-more5", "physics-more1", "chemistry-more1")]))
    await page.click(tid("choice-shuffle-all-less5"))
    check("total −5 from a full paper: shared equally again (70 = 54 + 16)", await counts() == (70, 54, 16), await counts())
    await page.click(tid("choice-shuffle-quick-10"))
    await page.click(tid("choice-shuffle-chemistry-less5"))
    check("Chemistry down to 0: no time under it", await counts() == (5, 5, 0) and await text(page, "choice-shuffle-chemistry-note") == "sawaal", await counts())
    await page.click(tid("choice-shuffle-chemistry-more1"))
    await page.click(tid("choice-shuffle-chemistry-more1"))
    check("the paper to make: 5 Physics + 2 Chemistry, 16 min", await counts() == (7, 5, 2) and await text(page, "choice-shuffle-bar-count") == "7 sawaal · 16 min", await text(page, "choice-shuffle-bar-count"))
    await fits(page, "the counts")
    await page.screenshot(path=f"/tmp/shots/shuffle_counts_{W}.jpg", type="jpeg", quality=30)
    await page.locator(tid("choice-shuffle-add")).scroll_into_view_if_needed()  # the end of the screen (2 Dec: "Chapters badlo" gave way to adding here)
    await page.screenshot(path=f"/tmp/shots/shuffle_counts_end_{W}.jpg", type="jpeg", quality=30)

    # --- "Paper banao": the sheet, then door C answered by the browser
    await page.click(tid("choice-shuffle-bar-go"))
    check("sheet: opens with the make-up", await shown(page, "choice-shuffle-makeup") and "5 sawaal" in await text(page, "choice-shuffle-makeup-physics") and "2 sawaal" in await text(page, "choice-shuffle-makeup-chemistry"))
    check("sheet: the whole paper, 7 questions and 16 min", "7 sawaal" in await text(page, "choice-shuffle-makeup-total") and await text(page, "choice-shuffle-makeup-time") == "16 min")
    check("sheet: the rule", (await text(page, "choice-shuffle-rule")).startswith("Poore 28 marks. Sahi jawab +4, galat -1, chhoda hua 0. Sawaal aapke chune chapters se random aayenge"), await text(page, "choice-shuffle-rule"))
    check("sheet: nothing asked before 'Haan'", S["asks"] == [])
    await page.wait_for_timeout(600)  # the sheet slides in
    await page.screenshot(path=f"/tmp/shots/shuffle_sheet_{W}.jpg", type="jpeg", quality=30)
    S["answers"] = [(422, {"data": None, "error": {"code": "choice_short", "message": REFUSAL}, "meta": {"api_version": "1"}}), (404, {"detail": "Not Found"}),
                    (200, {"data": {"set_id": c["id"]}, "error": None, "meta": {"api_version": "1"}})]
    await page.click(tid("choice-shuffle-make"))
    check("door C says no (422): the website's own sentence is shown", await shown(page, "choice-shuffle-error") and await text(page, "choice-shuffle-error") == REFUSAL, await text(page, "choice-shuffle-error"))
    ask = S["asks"][0] if S["asks"] else {}
    check("door C was asked exactly this", {k: v for k, v in ask.items() if k != "request_key"} == {"exam": "jee-main", "mode": "shuffle", "counts": {"Physics": 5, "Chemistry": 2, "Mathematics": 0},
                                                                                           "chapters": {"Physics": [p["id"]], "Chemistry": [c["id"]]}}, ask)
    check("door C: a fresh key, a UUID", bool(re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}", ask.get("request_key", ""))), ask.get("request_key"))
    await page.click(tid("choice-shuffle-make"))
    await page.wait_for_function("() => (document.querySelector('[data-testid=\"choice-shuffle-error\"]')?.innerText || '').includes('jud raha hai')", timeout=15000)
    check("door C not there (404): said plainly, the counts stay", (await text(page, "choice-shuffle-error")).startswith("Random sawaal abhi jeelive.ai se jud raha hai."), await text(page, "choice-shuffle-error"))
    check("the same ask again carries the same key", len(S["asks"]) == 2 and S["asks"][1] == S["asks"][0], S["asks"][1:])
    await page.click(tid("choice-shuffle-edit"))
    await page.click(tid("choice-shuffle-physics-more1"))
    await page.click(tid("choice-shuffle-bar-go"))
    check("sheet again: the old error is gone", await shown(page, "choice-shuffle-make") and await page.locator(tid("choice-shuffle-error")).count() == 0)
    await page.click(tid("choice-shuffle-make"))
    try:
        await page.wait_for_url(re.compile(r".*/set/" + c["id"]), timeout=30000)
    except Exception:  # noqa: BLE001
        pass
    check("door C makes the paper (200): its page opens", f"/set/{c['id']}" in page.url, page.url)
    check("a changed count is a new ask with a new key", len(S["asks"]) == 3 and S["asks"][2]["counts"] == {"Physics": 6, "Chemistry": 2, "Mathematics": 0} and S["asks"][2]["request_key"] != S["asks"][0]["request_key"], S["asks"][2:])
    await page.goto(BASE + "/choice/pick", wait_until="domcontentloaded")
    await shown(page, "choice-pick-bar-count", 60000)
    await page.wait_for_function("() => (document.querySelector('[data-testid=\"choice-pick-bar-count\"]')?.innerText || '').includes('chapter')", timeout=15000)
    check("after the paper: the chapters are still ticked", "2 chapters chune" in await text(page, "choice-pick-bar-count"), await text(page, "choice-pick-bar-count"))
    await ctx.unroute_all(behavior="ignoreErrors")
    await ctx.close()


async def top_per_subject(browser):
    """The website's own top for a subject (25) is obeyed here too; one subject ticked."""
    S.update(on=True, per=25, asks=[])
    ctx, page = await fresh(browser)
    await page.goto(BASE + "/choice/pick", wait_until="domcontentloaded")
    await shown(page, "choice-pick-hint", 60000)
    await tick(page, "Units, Dimensions and Errors")
    await page.click(tid("choice-pick-shuffle"))
    await shown(page, "choice-shuffle-hero", 60000)
    check("top 25 a subject: one subject, 25 at most", await text(page, "choice-shuffle-most") == "Max 25" and await text(page, "choice-shuffle-physics-most") == "Max 25")
    check("one subject: quick totals 5 to 25, no line about sharing", [await page.locator(tid(f"choice-shuffle-quick-{n}")).count() for n in (5, 10, 15, 20, 25, 30)] == [1, 1, 1, 1, 1, 0]
          and await page.locator(tid("choice-shuffle-total-hint")).count() == 0)
    await page.click(tid("choice-shuffle-quick-25"))
    check("25 Physics: 1 hr", await text(page, "choice-shuffle-bar-count") == "25 sawaal · 1 hr" and await off(page, "choice-shuffle-physics-more1"), await text(page, "choice-shuffle-bar-count"))
    await page.click(tid("choice-shuffle-back"))
    check("back goes to step 1", await shown(page, "choice-pick-screen", 30000))
    await ctx.unroute_all(behavior="ignoreErrors")
    await ctx.close()


async def preview_look(browser):
    """The owner's look on the preview: our own server opens the screen (the website has not), and says so."""
    ctx, page = await fresh(browser)
    await page.goto(BASE + "/choice/pick", wait_until="domcontentloaded")
    await shown(page, "choice-pick-hint", 60000)
    check("look: our server says the screen is open, as a look only", S["bank"].get("shuffle") is True and S["bank"].get("shuffle_look") is True, {k: S["bank"].get(k) for k in ("shuffle", "shuffle_look")})
    await tick(page, "Redox Reactions")
    await page.click(tid("choice-pick-shuffle"))
    check("look: the screen opens and is marked PREVIEW", await shown(page, "choice-shuffle-look", 60000) and (await text(page, "choice-shuffle-look")).startswith("PREVIEW:"), await text(page, "choice-shuffle-look"))
    check("look: 'Zyada ×2' and a chapter's own count are opened with it (the lists and both lines are there)", S["bank"].get("shuffle_more") is True and S["bank"].get("shuffle_exact") is True
          and await page.locator(tid("choice-shuffle-chemistry-chapters-toggle")).count() == 1 and await page.locator(tid("choice-shuffle-more-hint")).count() == 1 and await page.locator(tid("choice-shuffle-exact-hint")).count() == 1,
          {k: S["bank"].get(k) for k in ("shuffle_more", "shuffle_exact")})
    check("look: the line under the counts is our server's", await text(page, "choice-shuffle-note") == S["bank"].get("shuffle_note") and len(S["bank"].get("shuffle_note") or "") > 20, await text(page, "choice-shuffle-note"))
    await page.click(tid("choice-shuffle-quick-5"))
    await page.screenshot(path=f"/tmp/shots/shuffle_look_{W}.jpg", type="jpeg", quality=30)
    await page.click(tid("choice-shuffle-bar-go"))
    await shown(page, "choice-shuffle-make")
    await page.click(tid("choice-shuffle-make"))
    check("look: the website is really asked and says it does not make these yet", await shown(page, "choice-shuffle-error", 40000), "no answer shown")
    print("      the website's answer today:", await text(page, "choice-shuffle-error"), "| asked:", json.dumps(S["asks"][-1] if S["asks"] else None))
    check("look: no paper's page opened", "/choice/shuffle" in page.url, page.url)
    await page.wait_for_timeout(600)
    await page.screenshot(path=f"/tmp/shots/shuffle_look_sheet_{W}.jpg", type="jpeg", quality=30)
    await ctx.unroute_all(behavior="ignoreErrors")
    await ctx.close()


async def main():
    import os
    os.makedirs("/tmp/shots", exist_ok=True)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for part in ((preview_look,) if LOOK else (switch_off, switch_on, top_per_subject)):
            try:
                await part(b)
            except Exception as e:  # noqa: BLE001
                check(f"{part.__name__} ran to its end", False, repr(e)[:400])
        await b.close()
    check("no page error", ERRORS == [], ERRORS[:4])
    print(f"\n{sum(RES)} / {len(RES)} passed at {W}")
    sys.exit(0 if all(RES) else 1)


if __name__ == "__main__":
    asyncio.run(main())
