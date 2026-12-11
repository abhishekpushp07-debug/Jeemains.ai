"""Witcircle part 4, NEET in the Quiz, in the app (web preview) at 390 x 844 and 340 x 720, as a guest.

    python3 tests/witcircle_p4_check.py

The preview's own server (never production) has NEET turned on for this run only: the switch and four NEET chapters
are set on with "by: qa-preview witcircle_p4_check" written to wc_switch_log / wc_neet_chapter_log, and both are set back
off at the end (set, never deleted). Guests only (Rapid Fire bina sign-in); no student account is used.

C. JEE as always: "Mathematics" on the sign-in screen's Quiz key, "PHY CHEM MATHS", "PCM cards", the PCM and Maths tabs.
A. NEET, no chapter opened yet: the honest card in All India Rapid's place, "PHY CHEM BIO", "Biology", no "PCM" shown.
B. NEET with four chapters opened: All India's "PCB cards", the PCB / Physics / Chemistry / Botany / Zoology tabs (no
   Maths), Botany lists Plant Kingdom (and not Animal Kingdom), and a Solo Sprint on it deals only Plant Kingdom's cards."""
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import dotenv_values
from playwright.sync_api import sync_playwright
from pymongo import MongoClient

sys.path.insert(0, "/app/backend")
import wc_neet  # noqa: E402  (the 84 NEET chapters)

ENV = dict(line.split("=", 1) for line in Path("/app/frontend/.env").read_text().splitlines() if "=" in line and not line.startswith("#"))
URL = ENV["EXPO_PUBLIC_BACKEND_URL"].strip().strip('"').rstrip("/")
BENV = dotenv_values("/app/backend/.env")
DB = MongoClient(BENV["MONGO_URL"])[BENV["DB_NAME"]]
BY = "qa-preview witcircle_p4_check"
OPEN = [("Physics", "Kinematics"), ("Chemistry", "Mole Concept"), ("Biology", "Plant Kingdom"), ("Biology", "Animal Kingdom")]
SHOTS = Path("/app/plan/witcircle/part4")
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""), flush=True)


def tid(page, t):
    return page.locator(f'[data-testid="{t}"]:visible').first


def switch_neet(on):
    DB.wc_settings.update_one({"_id": "switches"}, {"$set": {"neet": on}}, upsert=True)
    DB.wc_switch_log.insert_one({"changes": {"neet": on}, "at": datetime.now(timezone.utc), "by": BY})


def set_open(chapters):
    """Exactly these NEET chapters open, every other one closed; None: every chapter open (the owner's default).
    Set, never deleted, each time logged with this check's name."""
    now = datetime.now(timezone.utc)
    keep = None if chapters is None else set(chapters)
    for s, chs in wc_neet.ORDER.items():
        for c in chs:
            DB.wc_neet_chapters.update_one({"_id": f"{s}|{c}"}, {"$set": {"subject": s, "chapter": c, "on": keep is None or (s, c) in keep, "by": BY, "at": now}}, upsert=True)
    DB.wc_neet_chapter_log.insert_one({"changes": "every chapter open (default)" if keep is None else
                                       [{"subject": s, "chapter": c, "on": True} for s, c in sorted(keep)] + ["every other chapter closed"], "by": BY, "at": now})



def shut(ctx):
    """Close a context whose routes may still be fetching (Playwright: "Route.fetch: Request context disposed")."""
    ctx.unroute_all(behavior="ignoreErrors")
    ctx.close()

def context(browser, w, h, neet):
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="en-IN")

    def wc_switches(route):  # exactly the switches this check asks for: NEET (the server's NEET is on for the run), nothing else
        resp = route.fetch()
        data = resp.json()
        data["witcircle"] = {"safe": False, "neet": bool(neet), "choose": False, "confirm": False, "brand": False}
        route.fulfill(response=resp, json=data)
    ctx.route("**/api/app/switches*", wc_switches)
    if neet:
        kept = json.dumps(json.dumps(json.dumps({"exam": "NEET", "cls": "12", "at": int(time.time() * 1000)})))
        ctx.add_init_script("if (!sessionStorage.getItem('wc_seeded')) { localStorage.setItem('wc.paint.v1', 'NEET'); "
                            f"localStorage.setItem('wc.type.v1', {kept}); sessionStorage.setItem('wc_seeded', '1'); }}")
    return ctx


def lobby(page):
    page.goto(URL + "/entry")
    tid(page, "entry-quiz").wait_for(timeout=90000)
    page.wait_for_timeout(2500)
    line = page.locator('[data-testid="entry-quiz-line"]').first.inner_text()
    page.click('[data-testid="entry-quiz"]')
    page.locator('[data-testid="arena-tab-home"]').first.wait_for(timeout=60000)
    page.wait_for_timeout(2500)
    if page.locator('[data-testid="rf-daily-popup-exit"]:visible').count():
        page.click('[data-testid="rf-daily-popup-exit"]')
        page.wait_for_timeout(1200)
    if not page.locator('[data-testid="rapid-fire-home"]:visible').count():
        page.click('[data-testid="arena-tab-home"]')
    tid(page, "rapid-fire-home").wait_for(timeout=30000)
    page.wait_for_timeout(2500)
    return line


def shown_text(page):
    return page.locator('[data-testid="rapid-fire-home"]').first.inner_text()


def phase_one(browser, w, h):
    shot = lambda page, name: page.screenshot(path=str(SHOTS / f"{name}_{w}.jpg"), type="jpeg", quality=55)  # noqa: E731
    # C
    ctx = context(browser, w, h, neet=False)
    page = ctx.new_page()
    line = lobby(page)
    text = shown_text(page)
    tile = page.locator('[data-testid="rf-duel-ai"]').first.get_attribute("aria-label") or ""
    check(f"{w} C: JEE's Quiz key says Mathematics", "Mathematics" in line, line)
    check(f"{w} C: PHY CHEM MATHS and PCM cards", "PHY CHEM MATHS" in tile and "PCM cards" in text, (tile, text[-200:]))
    check(f"{w} C: no NEET card", page.locator('[data-testid="rf-neet-soon"]').count() == 0)
    page.click('[data-testid="rf-chapter-picker"]')
    tid(page, "rf-scope-tabs").wait_for(timeout=20000)
    tabs = page.locator('[data-testid^="rf-scope-tab-"]').evaluate_all("els => els.map(e => e.dataset.testid)")
    check(f"{w} C: JEE tabs as always (PCM, Maths)", "rf-scope-tab-pcm" in tabs and "rf-scope-tab-mathematics" in tabs and "rf-scope-tab-botany" not in tabs, tabs)
    shut(ctx)
    # A
    ctx = context(browser, w, h, neet=True)
    page = ctx.new_page()
    line = lobby(page)
    text = shown_text(page)
    tile = page.locator('[data-testid="rf-duel-ai"]').first.get_attribute("aria-label") or ""
    check(f"{w} A: NEET's Quiz key says Biology", "Biology" in line and "Mathematics" not in line, line)
    check(f"{w} A: the honest card while no chapter is open", tid(page, "rf-neet-soon").count() == 1, text[:200])
    check(f"{w} A: PHY CHEM BIO, no PCM or Maths", "PHY CHEM BIO" in tile and "PCM" not in text and "MATHS" not in text, (tile, text[:300]))
    check(f"{w} A: painted NEET", page.evaluate("localStorage.getItem('wc.paint.v1')") == "NEET")
    tid(page, "rf-neet-soon").scroll_into_view_if_needed()
    shot(page, "lobby_neet_shut")
    shut(ctx)


def phase_two(browser, w, h):
    shot = lambda page, name: page.screenshot(path=str(SHOTS / f"{name}_{w}.jpg"), type="jpeg", quality=55)  # noqa: E731
    ctx = context(browser, w, h, neet=True)
    page = ctx.new_page()
    dealt = []

    def on_response(resp):
        if "/api/rf/sessions" in resp.url and resp.request.method == "POST":
            try:
                dealt.append((json.loads(resp.request.post_data or "{}"), resp.status, resp.json()))
            except Exception:  # noqa: BLE001
                dealt.append(({}, resp.status, {}))
    page.on("response", on_response)
    lobby(page)
    text = shown_text(page)
    check(f"{w} B: no shut card once chapters are open", page.locator('[data-testid="rf-neet-soon"]').count() == 0)
    check(f"{w} B: All India says PCB cards", "PCB cards" in text and "PCM" not in text, text[:300])
    shot(page, "lobby_neet_open")
    page.click('[data-testid="rf-start-button"]')
    tid(page, "rf-scope-tabs").wait_for(timeout=20000)
    tabs = page.locator('[data-testid^="rf-scope-tab-"]').evaluate_all("els => els.map(e => e.dataset.testid)")
    check(f"{w} B: NEET tabs (PCB, Physics, Chemistry, Botany, Zoology; no Maths)",
          all(f"rf-scope-tab-{t}" in tabs for t in ("pcb", "physics", "chemistry", "botany", "zoology")) and "rf-scope-tab-mathematics" not in tabs, tabs)
    page.click('[data-testid="rf-scope-tab-botany"]')
    page.wait_for_timeout(1200)
    rows = page.locator('[data-testid^="rf-scope-chapter-"]:visible').evaluate_all("els => els.map(e => e.dataset.testid)")
    check(f"{w} B: Botany lists Plant Kingdom, not Animal Kingdom", "rf-scope-chapter-plant-kingdom" in rows and "rf-scope-chapter-animal-kingdom" not in rows, rows)
    shot(page, "picker_botany")
    tid(page, "rf-scope-chapter-plant-kingdom").click()
    page.wait_for_timeout(600)
    tid(page, "rf-scope-done").click()  # "START SOLO SPRINT": the round asked for before any chapter was ticked
    try:
        tid(page, "rf-card-prompt").wait_for(timeout=45000)
        page.wait_for_timeout(1200)
        shot(page, "round_botany")
        body, status, reply = dealt[-1] if dealt else ({}, 0, {})
        cards = reply.get("cards") or reply.get("deck") or []
        chapters = {c.get("chapter") for c in cards}
        check(f"{w} B: the round is asked for NEET", body.get("exam") == "NEET" and status == 200, (body, status))
        check(f"{w} B: only Plant Kingdom's cards dealt", bool(cards) and chapters == {"Plant Kingdom"}, chapters or list(reply)[:8])
        head = tid(page, "rf-session-exam").inner_text()
        check(f"{w} B: the round says NEET · Botany · Plant Kingdom (not Biology)", "Botany" in head and "Plant Kingdom" in head and "Biology" not in head, head)
        check(f"{w} B: no held card dealt", not ({c.get("id") for c in cards} & held_now()))
    except Exception as e:  # noqa: BLE001
        check(f"{w} B: a Solo Sprint on Plant Kingdom starts", False, f"{str(e).splitlines()[0][:120]} {dealt[-1][:2] if dealt else ''}")
    shut(ctx)


def held_now() -> set:
    """The cards held right now, read as wc_neet.held reads them (the first list, the checks' holds, then
    wc_card_holds, where a repaired card is released): not the first list alone, which still has repaired cards."""
    out = set(wc_neet.HELD) | set(wc_neet.FINDING_HOLDS)
    for h in DB.wc_card_holds.find({}, {"held": 1}):
        (out.add if h.get("held") else out.discard)(h["_id"])
    return out


def main():
    SHOTS.mkdir(parents=True, exist_ok=True)
    before = (DB.wc_settings.find_one({"_id": "switches"}) or {}).get("neet", False)
    switch_neet(True)
    set_open([])  # every NEET chapter closed for phase one
    time.sleep(32)  # the server reads the switches and chapters again within 30 s
    import requests
    # Version 6: every chapter starts open, so the server's catalog copy may still list them a little longer: wait until
    # the very call the app makes lists none (with the Witcircle build mark), at most three minutes.
    for _ in range(36):
        got = requests.get(URL + "/api/rf/catalog?exam=NEET", headers={"X-WC-Build": "1"}, timeout=20)
        if got.status_code == 200 and not got.json().get("subjects"):
            break
        time.sleep(5)
    held = held_now()

    def public_cards():
        got = requests.get(URL + "/api/rf/cards?exam=NEET&limit=200", headers={"X-WC-Build": "1"}, timeout=30)
        return got.status_code, got.json() if got.status_code == 200 else {}
    try:
        status, data = public_cards()
        check("public NEET cards: none while no chapter is open", status == 200 and data.get("total") == 0 and not data.get("items"), (status, data.get("total")))
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for w, h in ((390, 844), (340, 720)):
                try:
                    phase_one(browser, w, h)
                except Exception as e:  # noqa: BLE001
                    check(f"{w}: phase one ran", False, f"{type(e).__name__}: {str(e).splitlines()[0][:160]}")
            set_open(OPEN)
            # The server reads the opened chapters again within 30 s, and its catalog copy may be older: wait until the
            # very call the app makes lists them (with the Witcircle build mark), at most three minutes.
            for _ in range(36):
                got = requests.get(URL + "/api/rf/catalog?exam=NEET", headers={"X-WC-Build": "1"}, timeout=20)
                if got.status_code == 200 and got.json().get("subjects"):
                    break
                time.sleep(5)
            check("the server lists the opened NEET chapters", got.status_code == 200 and bool(got.json().get("subjects")), got.status_code)
            status, data = public_cards()
            items = data.get("items") or []
            check("public NEET cards: only the opened chapters, no held card",
                  status == 200 and items and {c["chapter"] for c in items} <= {c for _, c in OPEN} and not ({c["id"] for c in items} & held)
                  and all("answer" not in c for c in items), (status, data.get("total"), sorted({c["chapter"] for c in items})[:6]))
            for w, h in ((390, 844), (340, 720)):
                try:
                    phase_two(browser, w, h)
                except Exception as e:  # noqa: BLE001
                    check(f"{w}: phase two ran", False, f"{type(e).__name__}: {str(e).splitlines()[0][:160]}")
            browser.close()
    finally:
        set_open(None)  # back to the owner's default: every chapter open
        switch_neet(before)
    bad = [n for n, ok in results if not ok]
    print(f"RESULT {len(results) - len(bad)}/{len(results)} passed; failed: {bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
