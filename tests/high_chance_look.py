"""JEE Main's new page and "High chance questions" in the app's web preview, with the BROWSER answering in place of the
website's part that does not exist yet. TEST account A only (never the owner's).

    python3 /app/tests/high_chance_look.py [width]        # 390 by default

What the browser changes, and nothing else:
  - GET /api/high-chance/bank (our own server's answer to the phone): played as closed, one subject open, all open,
    small, a low top, not answering; `look` = the owner's preview with made-up questions (`look` + `sample`), `look_live` =
    the owner's preview of the website's real bank (`look` only), both played by the browser since the website's doors
    went live (4 Dec 2026): before that `look` was our server's real answer.
  - GET /api/high-chance/questions/<subject>: 100 made-up questions a subject, each with a chapter.
  - POST /api/jl/high-chance/papers (door 3): never reaches the website. The browser keeps what the app asked and
    answers 422 with a sentence, 404, or 200 with the id of a real chapter test (its page opens; nothing is started).
    In the `look` part the browser answers 404, as the website did before its door existed (it now makes real papers,
    so the test never lets an ask through).
Every other write to the website and to /api/rf (but the sign-in and the pass) is stopped in the browser.
Nothing is written anywhere."""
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
W = next((int(a) for a in sys.argv[1:] if a.isdigit()), 390)
SET = "832b6608-0575-545a-b906-cf7beecccbee"  # TEST account A's chapter test "08 Redox Reactions": its page is opened, nothing is started
REFUSAL = "Physics ke high chance sawaal itne nahi hain. Ginti kam karo."
CLOSED = "High chance mock abhi jeelive.ai se jud raha hai."
UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}"
SUBJECTS = (("Physics", "physics"), ("Chemistry", "chemistry"), ("Mathematics", "mathematics"))
CHAPTERS = ["Kinematics", "Laws of Motion", "Current Electricity", "Ray Optics"]
S = {"play": "closed", "asks": [], "answers": [], "bank_calls": 0, "q_calls": []}
RES, ERRORS = [], []
tid = lambda t: f'[data-testid="{t}"]'  # noqa: E731
BOXES = ["pyq", "chapters", "physics", "chemistry", "mathematics", "aits"]


def bank_of(p, c, m, top=75):
    """The bank as our server hands it to a phone (backend/high_chance.py shape_bank)."""
    return {"subjects": [{"name": n, "open": k > 0, "count": k} for n, k in (("Physics", p), ("Chemistry", c), ("Mathematics", m))],
            "max_questions": top, "max_minutes": 180, "minutes": {"Physics": 2.4, "Chemistry": 1.6, "Mathematics": 3.2}, "marks": {"correct": 4, "wrong": -1}}


BANKS = {"closed": bank_of(0, 0, 0), "physics": bank_of(100, 0, 0), "open": bank_of(100, 100, 100), "small": bank_of(25, 10, 25), "three": bank_of(100, 100, 100, 3),
         "look": {**bank_of(12, 12, 12), "look": True, "sample": True}, "look_live": {**bank_of(300, 286, 291), "look": True}}
LISTS = {slug: {"subject": name, "total": 100, "items": [{"id": f"hcq-{slug[:3]}-{i:03d}", "n": i, "type": "integer" if i % 5 == 0 else "mcq",
                                                          "text": f"{name} ka sawaal {i}: agar $x = {i}$ ho to $x^2$ kya hoga?", "stem": [], "chapter": CHAPTERS[(i - 1) % 4]}
                                                         for i in range(1, 101)]} for name, slug in SUBJECTS}


def check(name, ok, info=""):
    RES.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info)[:400] if info != "" and not ok else ""), flush=True)


async def text(page, t):
    loc = page.locator(tid(t))
    return re.sub(r"\s*\n\s*", " | ", (await loc.first.inner_text()).strip()) if await loc.count() else ""


async def shown(page, t, timeout=15000):
    try:
        await page.wait_for_selector(tid(t), state="visible", timeout=timeout); return True
    except Exception:  # noqa: BLE001
        return False


async def gone(page, t, timeout=15000):
    try:
        await page.wait_for_selector(tid(t), state="detached", timeout=timeout); return True
    except Exception:  # noqa: BLE001
        return False


async def off(page, t):
    """A button that rests: it says so to a screen reader (the app's Press)."""
    return await page.locator(tid(t)).first.get_attribute("aria-disabled") == "true"


async def count(page, t):
    return await page.locator(tid(t)).count()


async def fits(page, name):
    wide = await page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
    check(f"{name}: nothing runs off the side at {W}", wide <= 0, wide)


async def cut(page, ids):
    """The testIDs whose words are cut short (an ellipsis on one line, or a line too many)."""
    return await page.evaluate("ids => ids.filter(t => { const e = document.querySelector(`[data-testid=\"${t}\"]`); return e && (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1); })", ids)


async def setup(ctx):
    async def guard(route):
        req = route.request
        if req.method == "GET" or "/auth" in req.url or req.url.split("?")[0].endswith("/api/rf/access"):
            await route.fallback(); return
        await route.fulfill(status=200, content_type="application/json", body='{"ok":true,"dreams":[]}')
    await ctx.route(re.compile(r".*/api/(jl|rf)/.*"), guard)

    async def bank(route):
        S["bank_calls"] += 1
        if S["play"] == "down":
            await route.fulfill(status=503, content_type="application/json", body='{"detail":"The website is not answering right now. Please try again in a moment."}'); return
        await route.fulfill(status=200, content_type="application/json", body=json.dumps(BANKS[S["play"]]))
    await ctx.route(re.compile(r".*/api/high-chance/bank(\?.*)?$"), bank)

    async def questions(route):
        slug = route.request.url.split("/questions/")[1].split("?")[0]
        S["q_calls"].append(slug)
        await route.fulfill(status=200, content_type="application/json", body=json.dumps(LISTS[slug]))
    await ctx.route(re.compile(r".*/api/high-chance/questions/.*"), questions)

    async def papers(route):  # door 3: the browser is the website here
        S["asks"].append(json.loads(route.request.post_data or "{}"))
        status, body = S["answers"].pop(0) if S["answers"] else (500, {"detail": "no answer planned"})
        await route.fulfill(status=status, content_type="application/json", body=json.dumps(body))
    await ctx.route(re.compile(r".*/api/jl/high-chance/papers(\?.*)?$"), papers)


async def go(page, play, path="/exam/jee-main", wait="jee-high-chance"):
    """Opens a screen afresh with the bank played as `play` (the phone's kept copy of the bank is put away first)."""
    S["play"] = play
    before = S["bank_calls"]
    await page.evaluate("() => localStorage.removeItem('cache.hc.bank')")
    await page.goto(BASE + path, wait_until="domcontentloaded")
    ok = await shown(page, wait, 60000)
    for _ in range(60):
        if S["bank_calls"] > before:
            break
        await page.wait_for_timeout(250)
    await page.wait_for_timeout(900)
    return ok


async def back_to_page(page):
    await page.go_back()
    await shown(page, "jee-high-chance", 30000)
    await page.wait_for_timeout(500)


async def sheet_counts(page, prefix):
    return tuple([(await text(page, f"{prefix}-{s}")).replace(" | ", " ") for s in ("physics", "chemistry", "mathematics")])


BANDS = ["", "", "HIGH CHANCE", "HIGH CHANCE", "HIGH CHANCE", ""]  # owner, 4 Dec 2026: always, open or not


async def bands(page):
    return [await text(page, f"exam-destination-{b}-ribbon") for b in BOXES]


def made(set_id=SET):
    return 200, {"data": {"set_id": set_id}, "error": None, "meta": {"api_version": "1"}}


async def closed(page):
    """Today for every student: the website has put nothing up."""
    await go(page, "closed")
    check("closed: the page opens", await count(page, "exam-hub-jee-main") == 1 and await count(page, "exam-hub-heading-jee-main") == 1)
    check("closed: the big button, with its name and its small line", await text(page, "jee-high-chance-label") == "High chance questions"
          and await text(page, "jee-high-chance-line") == "questions based on highly repetitive concepts")
    box = await page.locator(tid("jee-high-chance")).bounding_box()
    check("closed: the button is as tall as Misfire's 'Naya mock banao' (about 106)", box and 100 <= box["height"] <= 124, box)
    check("closed: the button says 'Jald aa raha hai'", await text(page, "jee-high-chance-soon") == "JALD AA RAHA HAI")
    ids = await page.evaluate("() => [...document.querySelectorAll('[data-testid^=\"exam-destination-\"]')].map(e => e.dataset.testid.replace('exam-destination-', '')).filter(t => !/-(title|description|badge|ribbon|chip|badge-label)$/.test(t))")
    check("closed: six boxes in order, then the history line and 'Mere High chance mocks'; nothing else", ids == BOXES + ["history", "high-chance-mine"], ids)
    r = [await page.locator(tid(f"exam-destination-{b}")).bounding_box() for b in BOXES]
    rows = [(r[0], r[1]), (r[2], r[3]), (r[4], r[5])]
    check("closed: two by three: each pair side by side, the same size, the rows one under the other",
          all(abs(a["y"] - b["y"]) <= 1 and a["x"] < b["x"] and abs(a["width"] - b["width"]) <= 1 and abs(a["height"] - b["height"]) <= 1 for a, b in rows)
          and rows[0][0]["y"] < rows[1][0]["y"] < rows[2][0]["y"], [(round(a["x"]), round(a["y"]), round(a["width"]), round(a["height"])) for a in r])
    check("closed: every box is big enough for a thumb", all(a["width"] >= 120 and a["height"] >= 120 for a in r))
    check("closed: the boxes' names", [await text(page, f"exam-destination-{b}-title") for b in BOXES] == ["PYQ", "CHAPTER WISE", "PHY 300", "CHEM 300", "MATHS 300", "AITS"],
          [await text(page, f"exam-destination-{b}-title") for b in BOXES])
    check("closed: the boxes' small lines", [await text(page, f"exam-destination-{b}-description") for b in BOXES]
          == ["pyq papers", "chapter-wise practice"] + ["high chance · high repetitive concepts"] * 3 + ["50 mocks"], [await text(page, f"exam-destination-{b}-description") for b in BOXES])
    check("closed: the baby-pink 'HIGH CHANCE' band on the three subject boxes only", await bands(page) == BANDS, await bands(page))
    pink = await page.evaluate("() => getComputedStyle(document.querySelector('[data-testid=\"exam-destination-physics-ribbon\"]')).backgroundColor")
    check("closed: the band is baby pink", pink == "rgb(255, 217, 227)", pink)
    h = await page.locator(tid("exam-destination-history")).bounding_box()
    check("closed: 'Results & history' is a thin line under the boxes, not a box", await text(page, "exam-history-title") == "Results & history" and h["y"] > r[5]["y"] + r[5]["height"] and 44 <= h["height"] <= 60, h)
    check("closed: the old big card, the old list's rows and the small note are gone",
          sum([await count(page, t) for t in ("exam-hub-title", "exam-hub-description", "exam-hub-rules-note", "exam-hub-theme-jee-main", "exam-pyq-title", "exam-history-description")]) == 0)
    check("closed: no PREVIEW switch", await count(page, "jee-hc-look") == 0 and await count(page, "jee-hc-preview") == 0)
    check("closed: no name or line is cut short", await cut(page, ["jee-high-chance-label", "jee-high-chance-line"] + [f"exam-destination-{b}-title" for b in BOXES] + [f"exam-destination-{b}-description" for b in BOXES]) == [],
          await cut(page, ["jee-high-chance-label", "jee-high-chance-line"] + [f"exam-destination-{b}-title" for b in BOXES] + [f"exam-destination-{b}-description" for b in BOXES]))
    await fits(page, "closed page")
    await page.screenshot(path=f"/tmp/shots/hc_closed_{W}.jpg", type="jpeg", quality=40)

    await page.click(tid("jee-high-chance"))
    check("closed: a tap on the button says so, and opens nothing", await shown(page, "jee-hc-note", 4000) and (await text(page, "jee-hc-note")).startswith("High chance questions: jald aa raha hai.")
          and await count(page, "jee-hc-sheet") == 0, await text(page, "jee-hc-note"))
    await page.click(tid("exam-destination-chemistry"))
    await page.wait_for_timeout(400)
    check("closed: a tap on a subject box says so, and stays on the page", (await text(page, "jee-hc-note")).startswith("CHEM 300: jald aa raha hai.") and page.url.endswith("/exam/jee-main"), (await text(page, "jee-hc-note"), page.url))
    check("closed: the line goes by itself", await gone(page, "jee-hc-note", 6000))

    for box, where, mark in (("pyq", "/pyq", "pyq-screen"), ("chapters", "kind=chapters", "catalogue-list"), ("aits", "/live", ""), ("history", "kind=history", "")):
        await page.click(tid(f"exam-destination-{box}"))
        try:
            await page.wait_for_url(re.compile(".*" + re.escape(where) + ".*"), timeout=20000)
        except Exception:  # noqa: BLE001
            pass
        ok = where in page.url and (not mark or await shown(page, mark, 40000))
        check(f"closed: the {box} box opens its own page as before ({where})", ok, page.url)
        await back_to_page(page)

    await go(page, "closed", "/high-chance/chemistry", "hc-subject-screen")
    check("closed: a subject's own address says 'Jald aa raha hai'", await shown(page, "hc-soon") and "CHEM 300: jald aa raha hai" in await text(page, "hc-soon"), await text(page, "hc-soon"))
    check("closed: no tabs, no count, no bar there", sum([await count(page, t) for t in ("hc-way-random", "hc-random", "hc-bar", "hc-question-list-row")]) == 0)
    await page.click(tid("hc-soon-back"))
    check("closed: 'JEE Main par wapas' goes to the page", await shown(page, "jee-high-chance", 30000) and page.url.endswith("/exam/jee-main"), page.url)
    await page.goto(BASE + "/high-chance/biology", wait_until="domcontentloaded")
    check("an address of no subject goes to the page", await shown(page, "jee-high-chance", 60000) and page.url.endswith("/exam/jee-main"), page.url)
    check("closed: door 3 was never asked, no list was read", S["asks"] == [] and S["q_calls"] == [], (S["asks"], S["q_calls"]))


async def one_subject(page):
    """The website has opened Physics only."""
    await go(page, "physics")
    check("one subject: all three boxes keep the band", await bands(page) == BANDS, await bands(page))
    await page.click(tid("exam-destination-chemistry"))
    await page.wait_for_timeout(400)
    check("one subject: a waiting box says so and stays", (await text(page, "jee-hc-note")).startswith("CHEM 300: jald aa raha hai.") and page.url.endswith("/exam/jee-main"), page.url)
    check("one subject: the big button still waits for all three", await count(page, "jee-high-chance-soon") == 1)
    await page.click(tid("jee-high-chance"))
    check("one subject: a tap on the button opens no sheet", await shown(page, "jee-hc-note", 4000) and await count(page, "jee-hc-sheet") == 0)
    await page.click(tid("exam-destination-physics"))
    check("one subject: its box opens its page", await shown(page, "hc-hero", 30000) and "/high-chance/physics" in page.url, page.url)
    check("subject page: its name and how many questions it has", await text(page, "hc-subject-header-title") == "PHY 300" and await text(page, "hc-hero-title") == "Physics · 100 sawaal", await text(page, "hc-hero-title"))
    check("subject page: two ways, Random first", await text(page, "hc-way-random") == "Random" and await text(page, "hc-way-pick") == "Sawaal khud chuno" and await count(page, "hc-random") == 1)
    check("subject page: not marked PREVIEW", await count(page, "hc-look") == 0)
    check("Random: 75 at most", await text(page, "hc-random-most") == "Max 75")
    check("Random: quick numbers 10, 15, 25, 30, 50, 75", [await count(page, f"hc-count-quick-{n}") for n in (10, 15, 25, 30, 50, 75, 45)] == [1, 1, 1, 1, 1, 1, 0])
    check("Random: 30 Physics = 1 hr 12 min, 120 marks", await text(page, "hc-count-value") == "30" and await text(page, "hc-random-time") == "1 hr 12 min · 120 marks"
          and await text(page, "hc-bar-count") == "30 sawaal · 1 hr 12 min" and await text(page, "hc-bar-note") == "120 marks", (await text(page, "hc-random-time"), await text(page, "hc-bar-count")))
    await page.click(tid("hc-count-quick-75"))
    check("Random: 75 Physics = 3 hr, 300 marks; + rests", await text(page, "hc-random-time") == "3 hr · 300 marks" and await off(page, "hc-count-more1") and await off(page, "hc-count-more5"), await text(page, "hc-random-time"))
    await page.click(tid("hc-count-less1"))
    check("Random: 74 Physics = 2 hr 58 min", await text(page, "hc-count-value") == "74" and await text(page, "hc-random-time") == "2 hr 58 min · 296 marks", await text(page, "hc-random-time"))
    await page.click(tid("hc-count-quick-10"))
    for _ in range(2):  # 10 -> 5 -> 1 (a step never goes under the least)
        await page.click(tid("hc-count-less5"))
    check("Random: never under 1; − rests", await text(page, "hc-count-value") == "1" and await off(page, "hc-count-less1") and await off(page, "hc-count-less5") and await text(page, "hc-random-time") == "3 min · 4 marks",
          (await text(page, "hc-count-value"), await text(page, "hc-random-time")))
    await fits(page, "subject page")
    await go(page, "physics", "/high-chance/mathematics", "hc-subject-screen")
    check("one subject: another subject's address still says 'Jald aa raha hai'", await shown(page, "hc-soon") and "MATHS 300: jald aa raha hai" in await text(page, "hc-soon"))


async def all_open(page):
    """The website has opened all three: the big button, its sheet, door 3."""
    S.update(asks=[], q_calls=[])
    await go(page, "open")
    check("open: no 'Jald aa raha hai' anywhere, the bands stay", await count(page, "jee-high-chance-soon") == 0 and await bands(page) == BANDS)
    check("open: not marked PREVIEW (the website opened it)", await count(page, "jee-hc-look") == 0)
    await page.screenshot(path=f"/tmp/shots/hc_open_{W}.jpg", type="jpeg", quality=40)
    await page.click(tid("jee-high-chance"))
    check("button: the sheet opens", await shown(page, "jee-hc-make", 5000))
    await page.wait_for_timeout(600)
    check("sheet: quick numbers 10, 15, 30, 45, 60, 75", [await count(page, f"jee-hc-count-quick-{n}") for n in (10, 15, 30, 45, 60, 75, 25)] == [1, 1, 1, 1, 1, 1, 0])
    check("sheet: 30 = 10 + 10 + 10", await text(page, "jee-hc-count-value") == "30" and await sheet_counts(page, "jee-hc-makeup") == ("Physics 10 sawaal", "Chemistry 10 sawaal", "Maths 10 sawaal"), await sheet_counts(page, "jee-hc-makeup"))
    check("sheet: 30 = 1 hr 12 min, 120 marks", await text(page, "jee-hc-makeup-total") == "30 sawaal" and await text(page, "jee-hc-makeup-time") == "1 hr 12 min · 120 marks", await text(page, "jee-hc-makeup-time"))
    rule = await text(page, "jee-hc-rule")
    check("sheet: the rule: marks, +4 / -1 / 0, new questions first", rule.startswith("Poore 120 marks. Sahi jawab +4, galat -1, chhoda hua 0.") and "Pehle woh sawaal aate hain jo aapne kisi High chance mock mein abhi tak nahi kiye" in rule, rule)
    check("sheet: no PREVIEW line (real questions)", await count(page, "jee-hc-sheet-look") == 0)
    await fits(page, "sheet")
    await page.screenshot(path=f"/tmp/shots/hc_sheet_{W}.jpg", type="jpeg", quality=40)
    await page.click(tid("jee-hc-count-quick-75"))
    check("sheet: 75 = 25 + 25 + 25, 3 hr, 300 marks; + rests; the time is not said to be held back", await sheet_counts(page, "jee-hc-makeup") == ("Physics 25 sawaal", "Chemistry 25 sawaal", "Maths 25 sawaal")
          and await text(page, "jee-hc-makeup-time") == "3 hr · 300 marks" and await off(page, "jee-hc-count-more1") and await count(page, "jee-hc-makeup-capped") == 0, await text(page, "jee-hc-makeup-time"))
    await page.click(tid("jee-hc-count-quick-10"))
    check("sheet: 10 = 4 + 3 + 3 (the one left over to Physics)", await sheet_counts(page, "jee-hc-makeup") == ("Physics 4 sawaal", "Chemistry 3 sawaal", "Maths 3 sawaal") and await text(page, "jee-hc-makeup-time") == "24 min · 40 marks",
          (await sheet_counts(page, "jee-hc-makeup"), await text(page, "jee-hc-makeup-time")))
    await page.click(tid("jee-hc-count-more1"))
    check("sheet: 11 = 4 + 4 + 3 (the second one to Chemistry)", await sheet_counts(page, "jee-hc-makeup") == ("Physics 4 sawaal", "Chemistry 4 sawaal", "Maths 3 sawaal"), await sheet_counts(page, "jee-hc-makeup"))
    await page.click(tid("jee-hc-count-less5"))
    await page.click(tid("jee-hc-count-less5"))
    check("sheet: never under 3 (one of each); − rests", await text(page, "jee-hc-count-value") == "3" and await sheet_counts(page, "jee-hc-makeup") == ("Physics 1 sawaal", "Chemistry 1 sawaal", "Maths 1 sawaal")
          and await off(page, "jee-hc-count-less1") and await off(page, "jee-hc-count-less5") and await text(page, "jee-hc-makeup-time") == "8 min · 12 marks", (await text(page, "jee-hc-count-value"), await text(page, "jee-hc-makeup-time")))
    check("sheet: nothing asked before 'Mock banao'", S["asks"] == [])

    await page.click(tid("jee-hc-count-quick-10"))
    S["answers"] = [(422, {"data": None, "error": {"code": "hc_short", "message": REFUSAL}, "meta": {"api_version": "1"}}), (404, {"detail": "Not Found"}), made()]
    await page.click(tid("jee-hc-make"))
    check("door 3 says no (422): the website's own sentence is shown", await shown(page, "jee-hc-error") and await text(page, "jee-hc-error") == REFUSAL, await text(page, "jee-hc-error"))
    ask = S["asks"][0] if S["asks"] else {}
    check("door 3 was asked exactly this", {k: v for k, v in ask.items() if k != "request_key"} == {"exam": "jee-main", "mode": "random", "counts": {"Physics": 4, "Chemistry": 3, "Mathematics": 3}}, ask)
    check("door 3: a fresh key, a UUID", bool(re.fullmatch(UUID, ask.get("request_key", ""))), ask.get("request_key"))
    check("after a no: the sheet and the count stay", await count(page, "jee-hc-make") == 1 and await text(page, "jee-hc-count-value") == "10")
    await page.click(tid("jee-hc-make"))
    await page.wait_for_function("() => (document.querySelector('[data-testid=\"jee-hc-error\"]')?.innerText || '').includes('jud raha hai')", timeout=15000)
    check("door 3 not there (404): said plainly", (await text(page, "jee-hc-error")).startswith(CLOSED), await text(page, "jee-hc-error"))
    check("the same ask again carries the same key", len(S["asks"]) == 2 and S["asks"][1] == S["asks"][0], S["asks"][1:])
    await page.click(tid("jee-hc-count-more1"))
    await page.click(tid("jee-hc-make"))
    try:
        await page.wait_for_url(re.compile(r".*/set/" + SET), timeout=30000)
    except Exception:  # noqa: BLE001
        pass
    check("door 3 makes the mock (200): its page opens", f"/set/{SET}" in page.url and await shown(page, "set-detail-screen", 40000), page.url)
    check("a changed count is a new ask with a new key", len(S["asks"]) == 3 and S["asks"][2]["counts"] == {"Physics": 4, "Chemistry": 4, "Mathematics": 3} and S["asks"][2]["request_key"] != S["asks"][0]["request_key"], S["asks"][2:])
    check("the paper is not started by the app", await count(page, "set-start-button") == 1)
    await back_to_page(page)
    check("back on the page: the sheet is closed", await count(page, "jee-hc-make") == 0)


async def one_subject_random(page):
    """Maths and Chemistry by count: the three hours."""
    S.update(asks=[])
    await go(page, "open", "/high-chance/mathematics", "hc-hero")
    await page.click(tid("hc-count-quick-75"))
    check("Maths 75: 3 hr (the rule gives 4), 300 marks", await text(page, "hc-random-time") == "3 hr · 300 marks" and await text(page, "hc-bar-count") == "75 sawaal · 3 hr", await text(page, "hc-random-time"))
    await page.click(tid("hc-bar-go"))
    await shown(page, "hc-make", 5000)
    await page.wait_for_timeout(600)
    check("Maths 75: the sheet says the time stops at 3 hours and the questions stay", "3 ghante" in await text(page, "hc-makeup-capped") and "sawaal utne hi rehte hain" in await text(page, "hc-makeup-capped")
          and "75 sawaal" in await text(page, "hc-makeup-mathematics") and await text(page, "hc-makeup-time") == "3 hr · 300 marks", await text(page, "hc-makeup-capped"))
    check("Maths 75: only Maths in the make-up", await count(page, "hc-makeup-physics") == 0 and await count(page, "hc-makeup-chemistry") == 0)
    check("one subject: the rule names new questions first", (await text(page, "hc-rule")).startswith("Poore 300 marks. Sahi jawab +4, galat -1, chhoda hua 0.") and (await text(page, "hc-rule")).endswith("Pehle naye sawaal aate hain."), await text(page, "hc-rule"))
    await page.screenshot(path=f"/tmp/shots/hc_maths75_{W}.jpg", type="jpeg", quality=40)
    await page.click(tid("hc-sheet-back"))
    await gone(page, "hc-make", 5000)
    for _ in range(3):
        await page.click(tid("hc-count-less5"))
    for _ in range(4):
        await page.click(tid("hc-count-less1"))
    check("Maths 56: 3 hr by the rule itself (179.2 rounded up)", await text(page, "hc-count-value") == "56" and await text(page, "hc-random-time") == "3 hr · 224 marks", (await text(page, "hc-count-value"), await text(page, "hc-random-time")))
    await page.click(tid("hc-bar-go"))
    await shown(page, "hc-make", 5000)
    await page.wait_for_timeout(600)
    check("Maths 56: nothing is said about holding the time", await count(page, "hc-makeup-capped") == 0)
    S["answers"] = [made()]
    await page.click(tid("hc-make"))
    try:
        await page.wait_for_url(re.compile(r".*/set/" + SET), timeout=30000)
    except Exception:  # noqa: BLE001
        pass
    ask = S["asks"][0] if S["asks"] else {}
    check("one subject by count: door 3 is asked for that subject only", {k: v for k, v in ask.items() if k != "request_key"} == {"exam": "jee-main", "mode": "random", "counts": {"Physics": 0, "Chemistry": 0, "Mathematics": 56}}
          and bool(re.fullmatch(UUID, ask.get("request_key", ""))) and f"/set/{SET}" in page.url, ask)
    await go(page, "open", "/high-chance/chemistry", "hc-hero")
    await page.click(tid("hc-count-quick-75"))
    check("Chemistry 75: 2 hr", await text(page, "hc-random-time") == "2 hr · 300 marks", await text(page, "hc-random-time"))


async def pick(page):
    """'Sawaal khud chuno': the list without options, the ticks, door 3."""
    S.update(asks=[], q_calls=[])
    await go(page, "open", "/high-chance/physics", "hc-hero")
    check("pick: the list is not read before its tab is opened", S["q_calls"] == [])
    await page.click(tid("hc-way-pick"))
    check("pick: the list comes", await shown(page, "choice-q-hcq-phy-001", 30000) and S["q_calls"] == ["physics"], S["q_calls"])
    check("pick: the hint says options come in the mock", (await text(page, "hc-pick-hint")).startswith("Yahan sirf sawaal hain, options mock mein milenge.") and "1 se 75" in await text(page, "hc-pick-hint"), await text(page, "hc-pick-hint"))
    check("pick: each question under its chapter's name, with its number and kind", await text(page, "hc-q-hcq-phy-001-chapter") == "KINEMATICS" and await text(page, "hc-q-hcq-phy-002-chapter") == "LAWS OF MOTION"
          and await text(page, "choice-q-hcq-phy-001-number") == "Q 1" and "MCQ" in await text(page, "choice-q-hcq-phy-001") and "NUMERICAL" in await text(page, "choice-q-hcq-phy-005"), await text(page, "choice-q-hcq-phy-001"))
    check("pick: nothing ticked: the bar rests", await text(page, "hc-bar-count") == "0 / 75 sawaal" and await text(page, "hc-bar-note") == "Tap karke chuno" and await off(page, "hc-bar-go") and await cut(page, ["hc-bar-note", "hc-bar-count"]) == [], await text(page, "hc-bar-count"))
    for q in ("003", "001", "002"):
        await page.click(tid(f"choice-q-hcq-phy-{q}"))
    await page.click(tid("choice-q-hcq-phy-002"))  # taken off again
    check("pick: ticks are shown on the cards", [await page.locator(tid(f"choice-q-hcq-phy-{q}")).get_attribute("aria-checked") for q in ("001", "002", "003")] == ["true", "false", "true"])
    check("pick: 2 ticked = 5 min, 8 marks", await text(page, "hc-bar-count") == "2 / 75 sawaal" and await text(page, "hc-bar-note") == "5 min · 8 marks" and not await off(page, "hc-bar-go"), (await text(page, "hc-bar-count"), await text(page, "hc-bar-note")))
    await fits(page, "the list")
    await page.screenshot(path=f"/tmp/shots/hc_pick_{W}.jpg", type="jpeg", quality=40)
    await page.click(tid("hc-bar-go"))
    await shown(page, "hc-make", 5000)
    await page.wait_for_timeout(600)
    check("pick: the sheet: 2 Physics, 5 min, 8 marks; no line about new questions", "2 sawaal" in await text(page, "hc-makeup-physics") and await text(page, "hc-makeup-time") == "5 min · 8 marks"
          and (await text(page, "hc-rule")).startswith("Poore 8 marks.") and "naye sawaal" not in await text(page, "hc-rule") and await text(page, "hc-sheet-back") == "Aur sawaal chuno", await text(page, "hc-rule"))
    check("pick: nothing asked before 'Haan'", S["asks"] == [])
    S["answers"] = [(422, {"data": None, "error": {"code": "hc_gone", "message": "Chune hue sawaalon mein se kuch ab is list mein nahi hain. List dobara kholo."}, "meta": {"api_version": "1"}}), made()]
    await page.click(tid("hc-make"))
    check("pick: a no keeps the sheet and shows the website's sentence", await shown(page, "hc-error") and (await text(page, "hc-error")).startswith("Chune hue sawaalon mein se kuch"), await text(page, "hc-error"))
    await page.click(tid("hc-sheet-back"))
    await gone(page, "hc-make", 5000)
    check("pick: after a no the ticks are still there", await text(page, "hc-bar-count") == "2 / 75 sawaal")
    await page.click(tid("hc-bar-go"))
    await shown(page, "hc-make", 5000)
    await page.wait_for_timeout(600)
    check("pick: the sheet again: the old error is gone", await count(page, "hc-error") == 0)
    await page.click(tid("hc-make"))
    try:
        await page.wait_for_url(re.compile(r".*/set/" + SET), timeout=30000)
    except Exception:  # noqa: BLE001
        pass
    ask = S["asks"][-1] if S["asks"] else {}
    check("pick: door 3 is asked for exactly the ticked questions, in the list's order", {k: v for k, v in ask.items() if k != "request_key"} == {"exam": "jee-main", "mode": "pick", "subject": "Physics", "question_ids": ["hcq-phy-001", "hcq-phy-003"]}, ask)
    check("pick: the retry carried the same key; the mock's page opens", len(S["asks"]) == 2 and S["asks"][0] == S["asks"][1] and f"/set/{SET}" in page.url, (len(S["asks"]), page.url))
    await page.go_back()
    await shown(page, "hc-bar-count", 30000)
    await page.wait_for_timeout(500)
    check("pick: after the mock its ticks are gone", await text(page, "hc-bar-count") == "0 / 75 sawaal", await text(page, "hc-bar-count"))

    await go(page, "three", "/high-chance/physics", "hc-hero")  # the website's own lower top for a mock
    check("a lower top from the website (3): Random obeys it", await text(page, "hc-random-most") == "Max 3" and await text(page, "hc-count-value") == "3" and await off(page, "hc-count-more1"))
    await page.click(tid("hc-way-pick"))
    await shown(page, "choice-q-hcq-phy-001", 30000)
    for q in ("001", "002", "003", "004"):
        await page.click(tid(f"choice-q-hcq-phy-{q}"))
    check("a lower top: the fourth tick is refused and said so", await text(page, "hc-bar-count") == "3 / 3 sawaal" and (await text(page, "hc-full")).startswith("3 sawaal ho gaye")
          and await page.locator(tid("choice-q-hcq-phy-004")).get_attribute("aria-checked") == "false", (await text(page, "hc-bar-count"), await text(page, "hc-full")))
    await go(page, "three")
    await page.click(tid("jee-high-chance"))
    await shown(page, "jee-hc-make", 5000)
    await page.wait_for_timeout(500)
    check("a lower top: the big button's sheet stops at 3, no quick numbers", await text(page, "jee-hc-count-value") == "3" and await off(page, "jee-hc-count-more1") and await count(page, "jee-hc-count-quick-10") == 0)


async def small(page):
    """Fewer questions than a mock can hold: no subject is asked for more than it has."""
    await go(page, "small")
    await page.click(tid("jee-high-chance"))
    await shown(page, "jee-hc-make", 5000)
    await page.wait_for_timeout(500)
    check("small bank (25, 10, 25): quick numbers only up to what fits", [await count(page, f"jee-hc-count-quick-{n}") for n in (10, 15, 30, 45, 60, 75)] == [1, 1, 1, 0, 0, 0])
    await page.click(tid("jee-hc-count-more1"))
    check("small bank: the top is 31 = 11 + 10 + 10; + rests", await text(page, "jee-hc-count-value") == "31" and await sheet_counts(page, "jee-hc-makeup") == ("Physics 11 sawaal", "Chemistry 10 sawaal", "Maths 10 sawaal")
          and await off(page, "jee-hc-count-more1") and await off(page, "jee-hc-count-more5"), (await text(page, "jee-hc-count-value"), await sheet_counts(page, "jee-hc-makeup")))
    await go(page, "small", "/high-chance/chemistry", "hc-hero")
    check("small bank: Chemistry's page says 10 and stops at 10", await text(page, "hc-hero-title") == "Chemistry · 10 sawaal" and await text(page, "hc-random-most") == "Max 10" and await text(page, "hc-count-value") == "10"
          and [await count(page, f"hc-count-quick-{n}") for n in (10, 15)] == [1, 0], await text(page, "hc-hero-title"))


async def unlock(page):
    """The day the website says yes: the page opens by itself, the app is not loaded again."""
    await go(page, "closed")
    await page.evaluate("() => { window.__same = 1; }")
    check("unlock: closed at first", await count(page, "jee-high-chance-soon") == 1 and await bands(page) == BANDS)
    await page.click(tid("exam-destination-history"))
    await page.wait_for_url(re.compile(r".*kind=history.*"), timeout=20000)
    S["play"] = "open"  # the website says yes
    await page.go_back()
    await shown(page, "jee-high-chance", 30000)
    check("unlock: back on the page, the boxes open by themselves", await gone(page, "jee-high-chance-soon", 15000) and await bands(page) == BANDS)
    check("unlock: the app was not loaded again", await page.evaluate("() => window.__same") == 1)
    await page.click(tid("jee-high-chance"))
    check("unlock: the button now opens its sheet", await shown(page, "jee-hc-make", 5000))


async def down(page):
    """Our server (or the website) does not answer: nothing is called 'Jald aa raha hai', the rest of the page works."""
    await go(page, "down")
    check("no answer: the page is there, nothing says 'Jald aa raha hai'", await count(page, "jee-high-chance") == 1 and await count(page, "jee-high-chance-soon") == 0
          and await bands(page) == BANDS and await count(page, "exam-destination-pyq") == 1)
    before = S["bank_calls"]
    S["play"] = "open"  # it answers again
    await page.click(tid("jee-high-chance"))
    check("no answer: a tap says so and opens nothing", await shown(page, "jee-hc-note", 4000) and (await text(page, "jee-hc-note")).startswith("High chance abhi load nahi ho paaya.") and await count(page, "jee-hc-make") == 0, await text(page, "jee-hc-note"))
    for _ in range(40):
        if S["bank_calls"] > before:
            break
        await page.wait_for_timeout(250)
    await page.wait_for_timeout(1200)
    await gone(page, "jee-hc-note", 6000)
    await page.click(tid("jee-high-chance"))
    check("no answer: it was asked again by itself, and the button opens", S["bank_calls"] > before and await shown(page, "jee-hc-make", 5000), S["bank_calls"] - before)


async def look(page):
    """The owner's look on the preview: the page opens with made-up questions, and says so."""
    S.update(asks=[], q_calls=[], answers=[(404, {"detail": "Not Found"})])
    await go(page, "look")
    check("look: marked PREVIEW, with its switch", await shown(page, "jee-hc-look", 15000) and (await text(page, "jee-hc-look")).startswith("PREVIEW: namoone ke sawaal.") and "Khula" in await text(page, "jee-hc-preview"), await text(page, "jee-hc-look"))
    check("look: the page is open", await count(page, "jee-high-chance-soon") == 0 and await bands(page) == BANDS, (await count(page, "jee-high-chance-soon"), await bands(page)))
    await fits(page, "look page")
    await page.click(tid("jee-hc-preview"))
    await page.wait_for_timeout(500)
    check("look: the switch shows the 'Jald aa raha hai' page", "Jald aa raha" in await text(page, "jee-hc-preview") and await count(page, "jee-high-chance-soon") == 1
          and await bands(page) == BANDS)
    await page.screenshot(path=f"/tmp/shots/hc_look_soon_{W}.jpg", type="jpeg", quality=40)
    await page.click(tid("jee-high-chance"))
    check("look: on that page a tap opens nothing", await shown(page, "jee-hc-note", 4000) and await count(page, "jee-hc-make") == 0)
    await page.click(tid("jee-hc-preview"))
    await page.wait_for_timeout(500)
    await gone(page, "jee-hc-note", 6000)
    await page.click(tid("jee-high-chance"))
    await shown(page, "jee-hc-make", 5000)
    await page.wait_for_timeout(600)
    check("look: the sheet says a real ask goes to jeelive.ai and no paper is made yet", (await text(page, "jee-hc-sheet-look")).startswith("PREVIEW:") and "paper nahi banega" in await text(page, "jee-hc-sheet-look"), await text(page, "jee-hc-sheet-look"))
    check("look: the made-up bank has 12 a subject: the sheet stops at 36", await text(page, "jee-hc-count-value") == "30" and [await count(page, f"jee-hc-count-quick-{n}") for n in (30, 45)] == [1, 0])
    await page.click(tid("jee-hc-make"))
    check("look: a missing door is said plainly", await shown(page, "jee-hc-error", 40000) and (await text(page, "jee-hc-error")).startswith(CLOSED), await text(page, "jee-hc-error"))
    check("look: one ask (answered by the browser), and no paper's page opened", len(S["asks"]) == 1 and S["asks"][0].get("mode") == "random" and "/set/" not in page.url, (len(S["asks"]), page.url))
    await page.screenshot(path=f"/tmp/shots/hc_look_sheet_{W}.jpg", type="jpeg", quality=40)
    await go(page, "look", "/high-chance/physics", "hc-hero")
    check("look: a subject's page is marked PREVIEW, 12 made-up questions", (await text(page, "hc-look")).startswith("PREVIEW: namoone ke sawaal.") and await text(page, "hc-hero-title") == "Physics · 12 sawaal", await text(page, "hc-hero-title"))
    await page.click(tid("hc-way-pick"))
    check("look: the list comes, each question with its chapter", await shown(page, "hc-q-hcq-phy-001-chapter", 30000) and await text(page, "hc-q-hcq-phy-001-chapter") == "KINEMATICS", await text(page, "hc-q-hcq-phy-001-chapter"))
    await go(page, "look_live")
    check("look live: the website's real bank, PREVIEW switch without 'namoone'", (await text(page, "jee-hc-look")).startswith("PREVIEW: yeh switch sirf aapko dikhta hai.") and "Khula" in await text(page, "jee-hc-preview"), await text(page, "jee-hc-look"))
    check("look live: the page is open, the bands stay", await count(page, "jee-high-chance-soon") == 0 and await bands(page) == BANDS)
    await page.click(tid("jee-high-chance"))
    check("look live: the sheet opens with no PREVIEW note", await shown(page, "jee-hc-make", 5000) and await count(page, "jee-hc-sheet-look") == 0)
    await page.screenshot(path=f"/tmp/shots/hc_look_pick_{W}.jpg", type="jpeg", quality=40)


async def others(page):
    await page.goto(BASE + "/exam/bitsat", wait_until="domcontentloaded")
    check("BITSAT keeps its own page", await shown(page, "exam-hub-title", 60000) and await count(page, "jee-high-chance") == 0 and await count(page, "exam-hub-rules-note") == 1)
    await page.goto(BASE + "/", wait_until="domcontentloaded")
    check("Home's boxes are as before", await shown(page, "home-exam-grid", 60000) and await count(page, "home-tile-choice") == 1 and await count(page, "home-tile-choice-title") == 1)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": 844})
        await setup(ctx)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
        await page.goto(BASE + "/", wait_until="domcontentloaded")
        await shine_helpers.sign_in(page, board=False, width=W)
        for part in (closed, one_subject, all_open, one_subject_random, pick, small, unlock, down, look, others):
            try:
                await part(page)
            except Exception as e:  # noqa: BLE001
                check(f"{part.__name__}: ran to its end", False, repr(e)[:300])
        check("nothing threw on any screen", not ERRORS, ERRORS[:3])
        await ctx.unroute_all(behavior="ignoreErrors")
        await b.close()
    print(f"\n{sum(RES)} / {len(RES)} passed at {W}")
    sys.exit(0 if all(RES) else 1)


asyncio.run(main())
