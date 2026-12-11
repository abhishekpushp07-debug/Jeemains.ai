"""Witcircle Version 6, Part 2 in the app (web preview) at 390 x 844 and 340 x 720: NEET cards a student can trust.

    env -u WC_OFF python3 tests/witcircle_v6_p2_check.py      (the server's own switches: everything on but safe mode)

A. A NEET guest's Solo Sprint on Plant Kingdom: no held card dealt (wc_neet_held.json and wc_card_findings.json); once a
   card is answered its explanation is followed by "NCERT Class 11 · Biology" and "Galti batao" (44 points, inside the
   screen), which opens the four reasons; the report sent says the card and the reason and the student is thanked.
B. A JEE guest's round: "Galti batao" too, no NCERT line.
C. The control room's NEET cards (the owner's answers made up in this browser): the held list with its reasons and the
   key marked, Release (after a confirm), Keep held and Fix (the letter, the explanation, the reason) each calling the
   server with the right words; Chapter health fits the phone; Sample shows a chapter's cards.
Writes: none on the server (the report and the owner's changes are answered in this browser)."""
import json
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright
from pymongo import MongoClient

ENV = dict(line.split("=", 1) for line in Path("/app/frontend/.env").read_text().splitlines() if "=" in line and not line.startswith("#"))
URL = ENV["EXPO_PUBLIC_BACKEND_URL"].strip().strip('"').rstrip("/")
B = Path("/app/backend")
FINDINGS = json.loads((B / "wc_card_findings.json").read_text())["cards"]
HELD = {c["id"] for c in json.loads((B / "wc_neet_held.json").read_text())["cards"]} | {k for k, fs in FINDINGS.items() if any(f["check"] != "formula" for f in fs)}
# Less the cards released since (wc_card_holds: the owner, or the one-time repair of 11 Dec 2026), as the server does.
_env = dict(line.split("=", 1) for line in (B / ".env").read_text().splitlines() if "=" in line and not line.startswith("#"))
for _h in MongoClient(_env["MONGO_URL"].strip().strip('"'))[_env["DB_NAME"].strip().strip('"')].wc_card_holds.find({}, {"held": 1}):
    (HELD.add if _h.get("held") else HELD.discard)(_h["_id"])
SHOTS = Path("/app/plan/witcircle/v6/part2/shots")
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""), flush=True)


def tid(page, t):
    return page.locator(f'[data-testid="{t}"]:visible').first


def inside(box, w):
    return bool(box) and box["x"] >= -0.5 and box["x"] + box["width"] <= w + 0.5


def context(browser, w, h, exam, sent):
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="en-IN")
    kept = json.dumps(json.dumps(json.dumps({"exam": exam, "cls": "12", "at": int(time.time() * 1000)})))
    ctx.add_init_script("if (!sessionStorage.getItem('wc_seeded')) { localStorage.setItem('wc.paint.v1', '" + exam + "'); "
                        f"localStorage.setItem('wc.type.v1', {kept}); sessionStorage.setItem('wc_seeded', '1'); }}")
    ctx.route("**/api/rf/wc/type*", lambda route: route.fulfill(status=200, json={"type": {"exam": exam, "cls": "12"}, "kept": "this"}))

    def report(route):
        sent.append(json.loads(route.request.post_data or "{}"))
        route.fulfill(status=200, json={"ok": True})
    ctx.route("**/api/rf/cards/report", report)
    return ctx


def lobby(page):
    page.goto(URL + "/entry")
    tid(page, "entry-quiz").wait_for(timeout=90000)
    page.wait_for_timeout(2500)
    page.click('[data-testid="entry-quiz"]')
    page.locator('[data-testid="arena-tab-home"]').first.wait_for(timeout=60000)
    page.wait_for_timeout(2500)
    if page.locator('[data-testid="rf-daily-popup-exit"]:visible').count():
        page.click('[data-testid="rf-daily-popup-exit"]')
        page.wait_for_timeout(1200)
    if not page.locator('[data-testid="rapid-fire-home"]:visible').count():
        page.click('[data-testid="arena-tab-home"]')
    tid(page, "rapid-fire-home").wait_for(timeout=30000)
    page.wait_for_timeout(2000)


def answer_first(page):
    tid(page, "rf-card-prompt").wait_for(timeout=45000)
    page.wait_for_timeout(1200)
    tid(page, "rf-option-0").click()
    tid(page, "rf-feedback").wait_for(timeout=15000)
    page.wait_for_timeout(800)


def quiz(browser, w, h):
    sent = []
    ctx = context(browser, w, h, "NEET", sent)
    page = ctx.new_page()
    dealt = []
    page.on("response", lambda r: dealt.append(r) if "/api/rf/sessions" in r.url and r.request.method == "POST" else None)
    lobby(page)
    page.click('[data-testid="rf-start-button"]')
    tid(page, "rf-scope-tabs").wait_for(timeout=20000)
    page.click('[data-testid="rf-scope-tab-botany"]')
    page.wait_for_timeout(1200)
    tid(page, "rf-scope-chapter-plant-kingdom").click()
    page.wait_for_timeout(600)
    tid(page, "rf-scope-done").click()
    try:
        answer_first(page)
        reply = dealt[-1].json() if dealt else {}
        cards = reply.get("cards") or reply.get("deck") or []
        check(f"{w} A: a NEET round on Plant Kingdom, no held card dealt", bool(cards) and {c.get("chapter") for c in cards} == {"Plant Kingdom"}
              and not ({c.get("id") for c in cards} & HELD), (len(cards), {c.get("chapter") for c in cards}))
        ncert = tid(page, "rf-feedback-ncert")
        check(f"{w} A: the explanation says its NCERT book", ncert.count() == 1 and ncert.inner_text() == "NCERT Class 11 · Biology", ncert.inner_text() if ncert.count() else "none")
        link = tid(page, "rf-report")
        link.scroll_into_view_if_needed()
        box = link.bounding_box()
        check(f"{w} A: 'Galti batao' under the explanation, 44 points, inside the screen", box and box["height"] >= 44 and inside(box, w) and "Galti batao" in link.inner_text(), box)
        SHOTS.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(SHOTS / f"a_feedback_{w}.jpg"), type="jpeg", quality=55)
        prompt_before = tid(page, "rf-card-prompt").inner_text()
        link.click()
        tid(page, "rf-report-sheet").wait_for(timeout=10000)
        page.wait_for_timeout(3500)  # longer than the 1 s / 2.4 s move to the next card: the round waits while the sheet is open
        check(f"{w} A: the sheet stays open and the round waits on this card", tid(page, "rf-report-sheet").count() == 1
              and tid(page, "rf-card-prompt").inner_text() == prompt_before)
        reasons = [tid(page, f"rf-report-{k}") for k in ("wrong_answer", "wrong_explanation", "unclear", "typo")]
        boxes = [r.bounding_box() for r in reasons]
        check(f"{w} A: four reasons, each 52 points and inside the screen", all(b and b["height"] >= 52 and inside(b, w) for b in boxes), boxes)
        page.screenshot(path=str(SHOTS / f"a_report_sheet_{w}.jpg"), type="jpeg", quality=55)
        reasons[0].click()
        tid(page, "rf-report-sent").wait_for(timeout=10000)
        card_id = page.evaluate("() => null")
        check(f"{w} A: the report names the card and the reason; the student is thanked",
              len(sent) == 1 and sent[0].get("reason") == "wrong_answer" and sent[0].get("card_id") in {c.get("id") for c in cards[:1]}
              and "Shukriya" in tid(page, "rf-report-sent").inner_text(), (sent, card_id))
    except Exception as e:  # noqa: BLE001
        check(f"{w} A: the NEET round and its report", False, str(e).splitlines()[0][:160])
    ctx.close()

    sent = []
    ctx = context(browser, w, h, "JEE", sent)
    page = ctx.new_page()
    lobby(page)
    page.click('[data-testid="rf-start-button"]')
    tid(page, "rf-scope-tabs").wait_for(timeout=20000)
    page.click('[data-testid="rf-scope-tab-physics"]')  # JEE asks for a chapter first ("Tick chapters, or tap Select all")
    page.wait_for_timeout(1200)
    page.locator('[data-testid^="rf-scope-chapter-"]:visible').first.click()
    page.wait_for_timeout(600)
    tid(page, "rf-scope-done").click()
    try:
        answer_first(page)
        check(f"{w} B: JEE has 'Galti batao' and no NCERT line", tid(page, "rf-report").count() == 1 and page.locator('[data-testid="rf-feedback-ncert"]').count() == 0)
    except Exception as e:  # noqa: BLE001
        check(f"{w} B: a JEE round", False, str(e).splitlines()[0][:160])
    ctx.close()


CARD = {"id": "t-card-held-1", "exam": "NEET", "subject": "Biology", "part": "Botany", "chapter": "Plant Kingdom", "prompt": "Which group has no vascular tissue?",
        "options": ["Pteridophytes", "Gymnosperms", "Bryophytes", "Angiosperms"], "answer": 0, "explain": "Bryophytes lack xylem and phloem.", "held": True,
        "reasons": [{"why": "AI check: the marked answer looks wrong (it says C). The explanation names bryophytes."}], "reports": 2,
        "report_reasons": {"wrong_answer": 2}, "notes": [], "versions": 0}


def control(browser, w, h):
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="en-IN")
    calls = []
    fake = {
        "witcircle/switches": {"switches": {"safe": False, "neet": True, "choose": True, "confirm": True, "brand": True}},
        "witcircle/students": {"counts": {}, "total": 0},
        "witcircle/neet/chapters": {"on": 84, "total": 84, "chapters": []},
        "witcircle/rank": {"tables": []},
        "witcircle/history": {"history": [{"what": "cards", "by": "ow***@x", "at": "2026-12-11T08:00:00+00:00", "change": {"card": "t-card-held-1", "did": "held", "why": "AI check"}}]},
        "witcircle/cards/review": {"cards": [CARD], "total": 396},
        "witcircle/cards/health": {"held": 396, "chapters": [{"subject": "Biology", "part": "Botany", "chapter": "Plant Kingdom", "class": "11", "cards": 120, "held": 4, "reported_cards": 1, "reports": 2},
                                                             {"subject": "Physics", "part": None, "chapter": "Electromagnetic Induction", "class": "12", "cards": 98, "held": 2, "reported_cards": 0, "reports": 0}]},
        "witcircle/cards/sample": {"cards": [{**CARD, "id": "t-card-live-1", "held": False, "reasons": [], "reports": 0, "answer": 2}]},
    }

    def owner(route):
        path = route.request.url.split("/api/owner/")[1].split("?")[0]
        if route.request.method == "POST":
            calls.append((path, json.loads(route.request.post_data or "{}")))
            return route.fulfill(status=200, json={**CARD, "held": path.endswith("/hold")})
        route.fulfill(status=200, json=fake.get(path, {}))
    ctx.route("**/api/owner/witcircle/**", owner)
    ctx.route("**/api/app/company*", lambda route: route.fulfill(status=200, json={"name": "Acme Learning Pvt Ltd"}))
    page = ctx.new_page()
    answers = iter(["C", "", "checked against NCERT"])
    page.on("dialog", lambda d: d.accept() if d.type == "confirm" else d.accept(next(answers, "")))
    page.goto(URL + "/api/owner/witcircle")
    tid(page, "wc-control-cards").wait_for(timeout=30000)
    page.wait_for_selector('[data-testid="wc-card-t-card-held-1"]', timeout=20000)
    room = tid(page, "wc-control-cards")
    card = tid(page, "wc-card-t-card-held-1")
    text = card.inner_text()
    check(f"{w} C: the held list with its reason and count", "AI check: the marked answer looks wrong" in text and "2 reports" in text and "396 cards" in room.inner_text(), text[:200])
    key = card.locator("li.key")
    check(f"{w} C: the key is marked", key.count() == 1 and key.inner_text() == "Pteridophytes")
    check(f"{w} C: nothing wider than the phone", page.evaluate("document.documentElement.scrollWidth") <= w, page.evaluate("document.documentElement.scrollWidth"))
    tid(room, "wc-card-release-t-card-held-1").scroll_into_view_if_needed()
    SHOTS.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(SHOTS / f"c_held_{w}.jpg"), type="jpeg", quality=55)
    tid(page, "wc-card-release-t-card-held-1").click()
    page.wait_for_timeout(1200)
    page.wait_for_selector('[data-testid="wc-card-t-card-held-1"]', timeout=20000)
    tid(page, "wc-card-hold-t-card-held-1").click()
    page.wait_for_timeout(1200)
    page.wait_for_selector('[data-testid="wc-card-t-card-held-1"]', timeout=20000)
    tid(page, "wc-card-fix-t-card-held-1").click()
    page.wait_for_timeout(1500)
    check(f"{w} C: Release, Keep held and Fix call the server with the right words",
          calls == [("witcircle/cards/t-card-held-1/release", {"why": "checked in the control room"}), ("witcircle/cards/t-card-held-1/hold", {"why": "kept held in the control room"}),
                    ("witcircle/cards/t-card-held-1/fix", {"why": "checked against NCERT", "answer": 2})], calls)
    tid(page, "wc-cards-health").click()
    page.wait_for_selector('[data-testid="wc-health-Biology-Plant Kingdom"]', timeout=20000)
    row = tid(page, "wc-health-Biology-Plant Kingdom").inner_text()
    check(f"{w} C: chapter health: class, cards, held and reports", all(x in row for x in ("Botany · Plant Kingdom", "11", "120", "4", "2")) and "396 NEET cards held" in tid(page, "wc-control-cards").inner_text(), row)
    check(f"{w} C: the health table fits the phone (it scrolls inside its box)", page.evaluate("document.documentElement.scrollWidth") <= w, page.evaluate("document.documentElement.scrollWidth"))
    page.screenshot(path=str(SHOTS / f"c_health_{w}.jpg"), type="jpeg", quality=55)
    tid(page, "wc-sample-Biology-Plant Kingdom").click()
    page.wait_for_selector('[data-testid="wc-card-t-card-live-1"]', timeout=20000)
    check(f"{w} C: Sample shows the chapter's cards", "Five cards of Plant Kingdom" in tid(page, "wc-cards-head").inner_text())
    ctx.close()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for w, h in ((390, 844), (340, 720)):
            for part in (quiz, control):
                try:
                    part(browser, w, h)
                except Exception as e:  # noqa: BLE001
                    check(f"{w}: {part.__name__} ran without exception", False, str(e).splitlines()[0][:160])
        browser.close()
    failed = [n for n, ok in results if not ok]
    print(f"RESULT {len(results) - len(failed)}/{len(results)} passed; failed: {failed}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
