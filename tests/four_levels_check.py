"""The four levels (Easy, Medium, Hard, Extremely hard) in a result's Analysis and Solutions.
TEST account A only (never the owner's). Its finished chapter test "08 Redox Reactions" (16 questions) is opened and the
website's REAL analysis answer is changed in the browser on its way to the app; every write to the website and to /api/rf
(but the sign-in and the pass) is stopped in the browser. Nothing is written anywhere.

    python3 four_levels_check.py snap [width]   keeps how today's three levels look (run once BEFORE the phone is changed)
    python3 four_levels_check.py [width]        all the checks

The answers played:
    real        the website's answer as it is today (every question Not rated)
    three       three levels as the website sends them today (easy / moderate / tough / unrated, its own words)
    four        the new field: questions[].level = easy | medium | hard | extreme, old keys folded (extreme -> tough);
                one question carries no `level` (it falls back to its old key), compare.by_level has four rows
    renamed     as `four`, and the website gives its own word for a level in copy.levels
    look        the website's real answer + our own server's sample levels (the owner's preview look)"""
import asyncio
import json
import os
import re
import sys

sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"  # TEST account A
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
AID, SET = "ae9dad9f-db19-4d00-b0c2-8910c7dab382", "832b6608-0575-545a-b906-cf7beecccbee"
ARGS = [a for a in sys.argv[1:] if not a.isdigit()]
W = next((int(a) for a in sys.argv[1:] if a.isdigit()), 390)
SNAP = "snap" in ARGS
KEPT = f"/app/tests/four_levels_baseline_{W}.json"
S = {"mode": "real", "tags": None}
RES, ERRORS = [], []
THREE = ["easy", "moderate", "tough", "unrated"]
FOUR = ["easy", "medium", "hard", "extreme", None]
FOLD = {"easy": "easy", "medium": "moderate", "hard": "tough", "extreme": "tough", None: "moderate"}
NAME4 = {"easy": "Easy", "medium": "Medium", "hard": "Hard", "extreme": "Extremely hard", "unrated": "Not rated"}
INK = {"easy": "rgb(22, 163, 74)", "medium": "rgb(217, 119, 6)", "hard": "rgb(220, 38, 38)", "extreme": "rgb(138, 28, 43)"}  # the app's own green, amber, red; burgundy


def tid(t):
    return f'[data-testid="{t}"]'


def check(name, ok, info=""):
    RES.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info)[:500] if info != "" and not ok else ""), flush=True)


def boxes(questions, key, keys):
    empty = lambda: {"count": 0, "correct": 0, "incorrect": 0, "skipped": 0}  # noqa: E731
    allv, subj = {k: empty() for k in keys}, {}
    for q in questions:
        for box in (allv, subj.setdefault(q["subject"], {k: empty() for k in keys})):
            box[key(q)]["count"] += 1
            if q["outcome"] in ("correct", "incorrect", "skipped"):
                box[key(q)][q["outcome"]] += 1
    return allv, subj


def change(an: dict, mode: str, comparative: bool) -> None:
    four = mode in ("four", "renamed")
    for i, q in enumerate(an["questions"]):
        q["difficulty_source"] = "paper"
        if four:
            level = FOUR[i % 5]
            q["difficulty"] = FOLD[level]
            if level:
                q["level"] = level
        else:
            q["difficulty"] = THREE[i % 4]
    allv, subj = boxes(an["questions"], lambda q: q["difficulty"], THREE)
    for x in allv.values():
        x["attempted"] = x["correct"] + x["incorrect"]
        x["accuracy"] = round(100 * x["correct"] / x["attempted"], 1) if x["attempted"] else None
    d = an["difficulty"]
    d["all"], d["by_subject"], d["sources"] = allv, [{"name": s, "levels": v} for s, v in subj.items()], {"paper": len(an["questions"])}
    easy = [q for q in an["questions"] if q["difficulty"] == "easy"]
    d["leak"] = {"wrong": [q["id"] for q in easy if q["outcome"] == "incorrect"], "skipped": [q["id"] for q in easy if q["outcome"] == "skipped"], "marks": 12}
    d["tough_solved"] = [q["id"] for q in an["questions"] if q["difficulty"] == "tough"][:2]
    d["unlock"] = None if four else {"have": 1, "need": 10, "unrated": allv["unrated"]["count"]}
    an["copy"]["levels"] = ({"easy": "Easy", "moderate": "Medium", "tough": "Hard", "unrated": "Not rated"} if four else an["copy"]["levels"])
    if mode == "renamed":
        an["copy"]["levels"]["extreme"] = "Very hard"
    if comparative:
        an["compare"] = {
            "available": True, "kind": "topper", "label": "Topper", "gap": 20, "rank": 1, "percentile": 99.0, "times": {},
            "profile": {"score": 19, "accuracy": 80.0, "time": 600, "tags": None, "pace": None,
                        "subjects": [{"name": "Chemistry", "score": 19, "attempted": 10, "accuracy": 80.0, "time": 600}]},
            "by_subject": [{"name": "Chemistry", "you": -1, "them": 19, "gap": 20}], "split_total": {"volume": 12, "quality": 8}, "split": [],
            "by_difficulty": [{"level": "easy", "you": 50.0, "them": 90.0}, {"level": "moderate", "you": 20.0, "them": 70.0}, {"level": "tough", "you": 0.0, "them": 61.0}]}
        if four:
            an["compare"]["by_level"] = [{"level": "easy", "you": 50.0, "them": 90.0}, {"level": "medium", "you": 20.0, "them": 70.0},
                                         {"level": "hard", "you": 0.0, "them": 55.0}, {"level": "extreme", "you": None, "them": 12.5}]


async def guards(ctx):
    async def guard(route):
        req = route.request
        if req.method == "GET" or "/auth" in req.url or req.url.split("?")[0].endswith("/api/rf/access"):
            await route.fallback(); return
        await route.fulfill(status=200, content_type="application/json", body='{"ok":true,"dreams":[]}')
    await ctx.route(re.compile(r".*/api/(jl|rf)/.*"), guard)

    async def analysis(route):
        if route.request.method != "GET":
            await route.fallback(); return
        r = await route.fetch()
        if r.status != 200:
            await route.fulfill(response=r); return
        doc = await r.json()
        an = doc["data"] if isinstance(doc.get("data"), dict) and "questions" in doc["data"] else doc
        S["an"] = an
        if S["mode"] not in ("real", "look"):
            change(an, S["mode"], "mode=comparative" in route.request.url)
        await route.fulfill(response=r, body=json.dumps(doc))
    await ctx.route(re.compile(r".*/api/jl/attempts/" + AID + r"/analysis(\?.*)?$"), analysis)

    async def door(route):
        if S["tags"] is None:
            await route.fallback(); return
        await route.fulfill(status=200, content_type="application/json", body=json.dumps(S["tags"]))
    await ctx.route(re.compile(r".*/api/tags/paper/.*"), door)


async def nav(page, k):
    await page.evaluate("() => document.querySelectorAll('#error-toast').forEach(e => e.style.pointerEvents = 'none')")
    await page.wait_for_timeout(300)
    try:
        await page.click(tid("a2-nav-" + k), timeout=3000)
    except Exception:  # noqa: BLE001
        await page.click(tid("a2-nav-" + k), force=True)
    await page.wait_for_selector(tid("a2-section-" + k), state="visible", timeout=8000)
    await page.wait_for_timeout(450)


async def words(page, t):
    loc = page.locator(tid(t))
    return re.sub(r"\s*\n\s*", " | ", (await loc.first.inner_text()).strip()) if await loc.count() else None


async def open_result(page, mode, tags=None):
    S["mode"], S["tags"] = mode, tags
    await page.goto(f"{BASE}/result/{AID}", wait_until="domcontentloaded")
    await page.wait_for_selector(tid("a2-bottom-bar"), state="visible", timeout=60000)
    await page.wait_for_timeout(1200)


async def picture(page, name):
    await page.screenshot(path=f"/tmp/shots/four_{name}_{W}.jpg", type="jpeg", quality=45)


async def snapshot(page, mode, shots=False):
    """Everything a level is written on, as plain text."""
    out = {}
    await nav(page, "difficulty")
    out["about"] = await words(page, "a2-top-bar")
    out["difficulty"] = await words(page, "a2-section-difficulty")
    out["cells"] = sorted(await page.eval_on_selector_all('[data-testid^="a2-difficulty-"]', "els => els.map(e => e.getAttribute('data-testid'))"))
    out["chart"] = await page.eval_on_selector_all(tid("a2-difficulty-chart") + " svg text", "els => els.map(e => e.textContent).filter(t => /[A-Za-z]/.test(t))")
    out["dots"] = await page.evaluate("""() => [...document.querySelectorAll('[data-testid="a2-difficulty-table"] > div')].map(row => {
        const dot = row.firstElementChild.firstElementChild, fill = row.querySelector('[role="progressbar"]')?.firstElementChild;
        return [getComputedStyle(dot).backgroundColor, fill ? getComputedStyle(fill).backgroundColor : null]; })""")
    out["wide"] = await page.evaluate("() => document.documentElement.scrollWidth > innerWidth + 1")
    if shots:
        await picture(page, mode + "_difficulty")
        await page.locator(tid("a2-difficulty-chart")).scroll_into_view_if_needed()
        await picture(page, mode + "_difficulty_chart")
    await nav(page, "qs")
    out["qs"] = []
    for n in range(1, 17):
        card = page.locator(tid(f"a2-qs-card-{n}"))
        out["qs"].append((await card.inner_text()).split("\n")[1] if await card.count() else None)
    if shots:
        await picture(page, mode + "_qs")
    if mode != "real" and mode != "look":
        await page.click(tid("a2-mode-compare"))
        await page.wait_for_selector(tid("a2-compare"), timeout=20000)
        await nav(page, "difficulty")
        out["compare_table"] = await words(page, "a2-compare-difficulty-table")
        out["compare_cut"] = await page.eval_on_selector_all(tid("a2-compare-difficulty-table") + " [dir]", "els => els.filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent)")
        if shots:
            await page.locator(tid("a2-compare-difficulty-table")).scroll_into_view_if_needed()
            await picture(page, mode + "_compare")
        await nav(page, "overview")
        out["compare_gap"] = await words(page, "a2-compare-biggest")
        await page.click(tid("a2-mode-personal"))
        await page.wait_for_timeout(500)
    # Solutions: the line over a question (opened from Qs by Qs, so nothing but a tap is needed).
    out["solutions"] = []
    for n in (1, 4, 5):
        await nav(page, "qs")
        await page.click(tid(f"a2-qs-card-{n}"))
        await page.wait_for_selector(tid("solution-insight-line"), timeout=20000)
        await page.wait_for_timeout(400)
        out["solutions"].append((await page.locator(tid("solution-insight-line")).first.inner_text()).split("\n")[0])
        if shots and n == 4:
            await page.locator(tid("solution-insight-line")).first.scroll_into_view_if_needed()
            await picture(page, mode + "_solution")
        await page.click(tid("result-tab-analysis"))
        await page.wait_for_selector(tid("a2-bottom-bar"), state="visible", timeout=20000)
    return out


def mine(an, key):
    """What the phone should count for each level: the student's own right, wrong and left answers."""
    allv, _ = boxes(an["questions"], key, list(NAME4))
    return {k: v for k, v in allv.items() if v["count"]}


async def four_checks(page, mode, snap, level_of, names):
    an, rows = S["an"], None
    rows = mine(an, level_of)
    d = snap["difficulty"]
    check(f"{mode}: one row for each level the paper has, in order", [r for r in re.findall(r"(Easy|Medium|Hard|Extremely hard|Very hard|Not rated) \((\d+) sawaal\)", d)]
          == [(names[k], str(v["count"])) for k, v in rows.items()], d[:400])
    cells = {}
    for k, v in rows.items():
        for o in ("correct", "incorrect", "skipped"):
            cells[f"{k}-{o}"] = (await page.locator(tid(f"a2-difficulty-{k}-{o}")).count(), v[o])
    await nav(page, "difficulty")
    drawn = {}
    for k, v in rows.items():
        for o in ("correct", "incorrect", "skipped"):
            loc = page.locator(tid(f"a2-difficulty-{k}-{o}"))
            drawn[f"{k}-{o}"] = (await loc.inner_text()).split("\n")[0].replace(" ", "") if await loc.count() else None
    check(f"{mode}: every cell shows the student's own count out of the level's questions",
          drawn == {f"{k}-{o}": f"{v[o]}/{v['count']}" for k, v in rows.items() for o in ("correct", "incorrect", "skipped")}, drawn)
    check(f"{mode}: no row of the old keys (moderate, tough)", not any("-moderate-" in c or "-tough-" in c for c in snap["cells"]), snap["cells"])
    check(f"{mode}: colours: Easy green, Medium amber, Hard red, Extremely hard deep maroon (dot and bar)",
          [x for x in snap["dots"][:4]] == [[INK[k], INK[k]] for k in ("easy", "medium", "hard", "extreme")], snap["dots"])
    check(f"{mode}: chart has the same levels, with a short word for the long one", snap["chart"][:4] == ["Easy", "Medium", "Hard", "Ext. hard" if names["extreme"] == "Extremely hard" else names["extreme"]], snap["chart"])
    check(f"{mode}: the small heading names the four levels", ("EASY · MEDIUM · HARD · " + names["extreme"].upper()) in d, d[:200])
    check(f"{mode}: the words Moderate and Tough are nowhere", not re.search(r"Moderate|Tough|MODERATE|TOUGH", json.dumps(snap)), re.findall(r".{30}(?:Moderate|Tough|MODERATE|TOUGH).{20}", json.dumps(snap))[:3])
    check(f"{mode}: no line about levels coming from students' results", "students ke result se pakka" not in d and "Jaise-jaise" not in d, d[-300:])
    want = [f"Chemistry · {names[level_of(q)]}" for q in an["questions"]]
    check(f"{mode}: Qs by Qs writes each question's level", snap["qs"] == want, snap["qs"])
    check(f"{mode}: Solutions writes the level over the question", snap["solutions"] == [want[0], want[3], want[4]], snap["solutions"])
    # A cell opens exactly its questions.
    first = next(k for k, v in rows.items() if v["skipped"])
    await page.click(tid(f"a2-difficulty-{first}-skipped"))
    await page.wait_for_selector(tid("a2-drill-title"), timeout=10000)
    await page.wait_for_timeout(400)
    listed = await page.locator('[data-testid^="a2-drill-q-"]').count()
    title = await page.locator(tid("a2-drill")).inner_text()
    check(f"{mode}: a cell opens its own questions, under the level's name", listed == rows[first]["skipped"] and f"{names[first]} · Chhode" in title, (listed, title[:80]))
    await page.keyboard.press("Escape")
    await page.wait_for_timeout(500)
    check(f"{mode}: nothing is wider than the screen", not snap["wide"])
    check(f"{mode}: no section failed to draw", await page.locator(tid("a2-section-error")).count() == 0)


async def main():
    os.makedirs("/tmp/shots", exist_ok=True)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": 844})
        await guards(ctx)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
        await page.goto(BASE + "/", wait_until="domcontentloaded")
        await shine_helpers.sign_in(page, board=False, width=W)
        off = {"on": True, "set_id": SET, "updated_at": 0, "questions": {}, "tables": [], "cards": []}  # our tags door: nothing for this paper

        today = {}
        for mode in ("real", "three"):
            await open_result(page, mode, off)
            today[mode] = await snapshot(page, mode)
        if SNAP:
            json.dump(today, open(KEPT, "w"), indent=1)
            print("kept", KEPT, "| three:", today["three"]["difficulty"][:300], "|", today["three"]["qs"][:4], today["three"]["solutions"], today["three"].get("compare_table"))
            await b.close(); return
        kept = json.load(open(KEPT))
        for mode in ("real", "three"):
            same = {k: (kept[mode].get(k) == today[mode].get(k)) for k in kept[mode] if k not in ("about", "compare_cut")}
            check(f"{mode}: today's three levels are drawn exactly as before the change (rows, cells, chart, Qs by Qs, Compare, Solutions)", all(same.values()),
                  [(k, kept[mode][k], today[mode][k]) for k, ok in same.items() if not ok][:2])
        check("three: the section's one-line description no longer says Moderate / Tough", "Moderate" not in today["three"]["about"] and "Tough" not in today["three"]["about"], today["three"]["about"])

        # ---- the new field ---------------------------------------------------------------------------------------------
        for mode, names in (("four", NAME4), ("renamed", {**NAME4, "extreme": "Very hard"})):
            await open_result(page, mode, off)
            snap = await snapshot(page, mode, shots=mode == "four")
            level_of = lambda q: q.get("level") or {"easy": "easy", "moderate": "medium", "tough": "hard", "unrated": "unrated"}[q["difficulty"]]  # noqa: E731
            await four_checks(page, mode, snap, level_of, names)
            if mode == "four":
                check("four: a question sent without `level` takes its old key's level (moderate -> Medium), never Not rated", snap["qs"][4] == "Chemistry · Medium", snap["qs"][4])
                check("four: Compare has four rows with the website's numbers", snap["compare_table"] is not None and
                      re.sub(r"\s", "", snap["compare_table"]).upper() == "LEVEL|AAP|TOPPER|EASY|50%|90%|MEDIUM|20%|70%|HARD|0%|55%|EXTREMELYHARD|—|12.5%", snap["compare_table"])
                check("four: no word of the Compare table is cut", snap["compare_cut"] == [], snap["compare_cut"])
                check("four: the biggest gap is told with the level's new name", "Hard" in (snap["compare_gap"] or "") and "55%" in (snap["compare_gap"] or ""), snap["compare_gap"])
                check("four: 'Leak: Easy sawaal' stays", "Leak: Easy sawaal" in snap["difficulty"])
                check("four: the solved hard questions keep their place, under a title without 'Tough'", "Hard aur Extremely hard sawaal jo aapne nikale" in snap["difficulty"], snap["difficulty"][-260:])
                check("four: no PREVIEW mark (the levels are the website's)", "PREVIEW" not in snap["difficulty"])

        # ---- the owner's preview look: our own server's sample ------------------------------------------------------------
        await open_result(page, "look", None)
        tags = await page.evaluate(f"() => fetch('{BASE}/api/tags/paper/{SET}').then(r => r.json())")
        look = tags.get("levels") or {}
        if not look:
            print("note: our server has no sample levels for this paper now (python3 backend/tests/tags_sample.py show, then restart backend): the look is not checked")
        else:
            snap = await snapshot(page, "look", shots=True)
            await four_checks(page, "look", snap, lambda q: look.get(q["id"]) or "unrated", NAME4)
            check("look: marked PREVIEW on the screen", "PREVIEW" in snap["difficulty"], snap["difficulty"][:300])
            check("look: our server says it is a look", tags.get("levels_look") is True, {k: tags.get(k) for k in ("on", "levels_look")})
            # The website's own level wins over the look.
            await open_result(page, "four", None)
            snap = await snapshot(page, "four")
            check("look: a level the website itself sends wins over the sample", snap["qs"][:4] == ["Chemistry · Easy", "Chemistry · Medium", "Chemistry · Hard", "Chemistry · Extremely hard"]
                  and "PREVIEW" not in snap["difficulty"], (snap["qs"][:4], snap["difficulty"][:200]))
        # A levels answer of the wrong kind from our own door draws nothing new.
        await open_result(page, "real", {**off, "levels": {"x": "hard", S["an"]["questions"][0]["id"]: "impossible", S["an"]["questions"][1]["id"]: 7}, "levels_look": "yes"})
        snap = await snapshot(page, "real")
        check("odd levels from our door: the result is drawn as today", snap["difficulty"] == kept["real"]["difficulty"] and snap["qs"] == kept["real"]["qs"], snap["difficulty"][:200])
        await b.close()
    check("no page error", not ERRORS, ERRORS[:3])
    print(f"\n{sum(RES)} / {len(RES)} passed at {W}")
    sys.exit(0 if all(RES) else 1)


if __name__ == "__main__":
    asyncio.run(main())
