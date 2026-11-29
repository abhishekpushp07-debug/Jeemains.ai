# What the app's Analysis draws when the website sends SEVEN level bands instead of easy / moderate / tough.
# TEST account A only (never the owner's): its finished chapter test "08 Redox Reactions" (16 questions) is opened and
# the website's REAL analysis answer is changed in the browser on its way to the app. Every write to the website and to
# /api/rf (but the sign-in and the pass) is stopped in the browser. Nothing is written anywhere.
#   real          the website's answer as it is today (printed, not changed)
#   seven_raw     the 7 bands sent as they are (7 keys in questions[].difficulty, difficulty.all, by_subject, copy.levels)
#   three_renamed the 7 bands folded into the app's 3 keys, with the website's own words in copy.levels
# usage: python3 seven_levels_look.py [width]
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
AID = "ae9dad9f-db19-4d00-b0c2-8910c7dab382"
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
BANDS = [("easy", "Easy"), ("easy_to_medium", "Easy to medium"), ("medium", "Medium"), ("medium_to_hard", "Medium to hard"),
         ("hard", "Hard"), ("hard_to_extremely_hard", "Hard to extremely hard"), ("extremely_hard", "Extremely hard")]
FOLD = {"easy": "easy", "easy_to_medium": "easy", "medium": "moderate", "medium_to_hard": "moderate",
        "hard": "tough", "hard_to_extremely_hard": "tough", "extremely_hard": "tough"}
S = {"mode": "real"}
ERRORS = []


def tid(t):
    return f'[data-testid="{t}"]'


def change(an: dict, fold: bool) -> None:
    keys = ["easy", "moderate", "tough"] if fold else [k for k, _ in BANDS]
    for i, q in enumerate(an["questions"]):
        band = BANDS[i % 7][0]
        q["difficulty"], q["difficulty_source"] = (FOLD[band] if fold else band), "paper"
    empty = lambda: {"count": 0, "correct": 0, "incorrect": 0, "skipped": 0}  # noqa: E731
    allv, subj = {k: empty() for k in keys + ["unrated"]}, {}
    for q in an["questions"]:
        for box in (allv, subj.setdefault(q["subject"], {k: empty() for k in keys + ["unrated"]})):
            box[q["difficulty"]]["count"] += 1
            if q["outcome"] in ("correct", "incorrect", "skipped"):
                box[q["difficulty"]][q["outcome"]] += 1
    for x in allv.values():
        x["attempted"] = x["correct"] + x["incorrect"]
        x["accuracy"] = round(100 * x["correct"] / x["attempted"], 1) if x["attempted"] else None
    d = an["difficulty"]
    d["all"], d["by_subject"], d["sources"] = allv, [{"name": s, "levels": v} for s, v in subj.items()], {"paper": len(an["questions"])}
    easy = [q for q in an["questions"] if q["difficulty"] == "easy"]
    d["leak"] = {"wrong": [q["id"] for q in easy if q["outcome"] == "incorrect"], "skipped": [q["id"] for q in easy if q["outcome"] == "skipped"], "marks": 0}
    d["tough_solved"], d["unlock"] = [], None
    an["copy"]["levels"] = ({"easy": "Easy", "moderate": "Medium", "tough": "Hard", "unrated": "Not rated"} if fold
                            else {**dict(BANDS), "unrated": "Not rated"})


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
        if S["mode"] == "real":
            q = an["questions"][0]
            print("[real] title:", an.get("title"), "| questions:", len(an["questions"]), "| copy.levels:", an["copy"].get("levels"))
            print("[real] difficulty.all counts:", {k: v.get("count") for k, v in an["difficulty"]["all"].items()}, "| sources:", an["difficulty"].get("sources"))
            print("[real] Q1:", {k: q.get(k) for k in ("subject", "topic", "difficulty", "difficulty_source", "par", "par_source")},
                  "| has_chapters:", an["performance"].get("has_chapters"), "| topics:", sorted({str(x.get("topic")) for x in an["questions"]}))
        else:
            change(an, S["mode"] == "three_renamed")
        await route.fulfill(response=r, body=json.dumps(doc))
    await ctx.route(re.compile(r".*/api/jl/attempts/" + AID + r"/analysis(\?.*)?$"), analysis)


async def nav(page, k):
    await page.evaluate("() => document.querySelectorAll('#error-toast').forEach(e => e.style.pointerEvents = 'none')")
    await page.wait_for_timeout(350)
    try:
        await page.click(tid("a2-nav-" + k), timeout=3000)
    except Exception:
        await page.click(tid("a2-nav-" + k), force=True)
    await page.wait_for_selector(tid("a2-section-" + k), state="visible", timeout=8000)
    await page.wait_for_timeout(500)


async def look(page, name):
    S["mode"] = name
    await page.goto(f"{BASE}/result/{AID}", wait_until="domcontentloaded")
    await page.wait_for_selector(tid("a2-bottom-bar"), state="visible", timeout=60000)
    await nav(page, "difficulty")
    table = (await page.inner_text(tid("a2-difficulty-table"))).replace("\n", " | ")
    rows = re.findall(r"([A-Za-z][A-Za-z ]*?) \((\d+) sawaal\)", table)
    print(f"[{name}] difficulty rows:", rows or "NONE (the table is empty)")
    print(f"[{name}] leak card:", await page.locator(tid("a2-leak")).count(), "| chart:", await page.locator(tid("a2-difficulty-chart")).count(),
          "| section error:", await page.locator(tid("a2-section-error")).count())
    block = (await page.inner_text(tid("a2-section-difficulty"))).replace("\n", " | ")
    print(f"[{name}] section text:", block[:380])
    await page.screenshot(path=f"/tmp/shots/seven_{name}_difficulty_{W}.jpg", type="jpeg", quality=30)
    await nav(page, "qs")
    labels = []
    for n in range(1, 9):
        card = page.locator(tid(f"a2-qs-card-{n}"))
        if await card.count():
            labels.append((await card.inner_text()).split("\n")[1])
    print(f"[{name}] Qs by Qs, first cards:", labels)
    print(f"[{name}] section error on Qs by Qs:", await page.locator(tid("a2-section-error")).count())
    await page.screenshot(path=f"/tmp/shots/seven_{name}_qs_{W}.jpg", type="jpeg", quality=30)


async def main():
    import os
    os.makedirs("/tmp/shots", exist_ok=True)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": 844})
        await guards(ctx)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
        await page.goto(BASE + "/", wait_until="domcontentloaded")
        await shine_helpers.sign_in(page, board=False, width=W)
        for name in ("real", "seven_raw", "three_renamed"):
            try:
                await look(page, name)
            except Exception as e:  # noqa: BLE001
                print(f"[{name}] FAILED:", repr(e)[:300])
                await page.screenshot(path=f"/tmp/shots/seven_{name}_err_{W}.jpg", type="jpeg", quality=30)
        await b.close()
    print("PAGEERRORS", ERRORS[:6])


if __name__ == "__main__":
    asyncio.run(main())
