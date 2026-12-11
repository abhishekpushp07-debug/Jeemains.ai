"""Witcircle Version 6, Part 1 in the app (web preview) at 390 x 844 and 340 x 720: everything on by default, a control
room the owner can reach, the Witcircle name; the jeelive.ai website's arena stays JEELIVE.

    env -u WC_OFF python3 tests/witcircle_v6_p1_check.py      (TEST account from memory/test_credentials.md)

A. A new phone with the server's own switches (the owner's defaults): the first open asks the exam (NEET open, not
   "jald aa raha hai"), then the class; NEET paints NEET Blue; the sign-in screen shows the Witcircle logo.
B. A JEE student (TEST account, signed in on the real website): Home shows the Witcircle logo and the exam chip inside
   the screen; Account has no control-room row (the website's admin check says no for a student).
C. The same Account when the admin check says yes (answered in this browser only): the control-room row, inside the
   screen, opening /api/owner/witcircle.
D. The control room signs in by itself: email, password and a 48-point button inside the screen; a wrong password
   (answered in this browser only, so no failed try is recorded on the server) shows the website's words; no switch.
E. The browser arena (/api/arena): no exam question, JEELIVE's own logo, no Witcircle mark on any server call.
F. The signed-in control room on a phone (the owner's answers made up in this browser): every section, nothing wider
   than the phone, safe mode as the emergency button, "See the app as", students by exam and class, the change
   history, a matched Rank table, the company name.
G. The privacy page says Witcircle (the account words stay jeelive.ai) and who runs it.
H. "See the app as NEET · 12" opens the class step with 12 picked.
Writes: none on the server except the TEST account's website sign-in; the type is answered in this browser."""
import json
import re
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ENV = dict(line.split("=", 1) for line in Path("/app/frontend/.env").read_text().splitlines() if "=" in line and not line.startswith("#"))
URL = ENV["EXPO_PUBLIC_BACKEND_URL"].strip().strip('"').rstrip("/")
CREDS = Path("/app/memory/test_credentials.md").read_text()
PHONE, PIN = next((p, n) for p, n in re.findall(r"phone `?(90000042\d\d)`?[^\n]*?PIN `?(\d{4})`?", CREDS)
                  if "review" not in re.findall(r"^## (.+)$", CREDS[: CREDS.index(p)], re.M)[-1].lower())
PASS = ("/api/jl/auth/", "/api/rf/access")
SHOTS = Path("/app/plan/witcircle/v6/part1/shots")
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""), flush=True)


def tid(page, t):
    return page.locator(f'[data-testid="{t}"]:visible').first


def inside(box, w):
    return bool(box) and box["x"] >= -0.5 and box["x"] + box["width"] <= w + 0.5


def context(browser, w, h, owner=None):
    """The server's own switches; writes answered here (sign-in passes); the type kept on this phone only."""
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="en-IN")

    def guard(route):
        req = route.request
        if req.method in ("GET", "HEAD", "OPTIONS") or any(p in req.url for p in PASS):
            return route.continue_()
        route.fulfill(status=200, content_type="application/json",
                      body='{"data": {}, "error": null, "meta": {"api_version": "1"}}' if "/api/jl/" in req.url else "{}")
    ctx.route("**/api/**", guard)

    def wc_type(route):
        req = route.request
        if req.method == "PUT":
            return route.fulfill(status=200, json={"type": json.loads(req.post_data or "{}"), "kept": "this"})
        route.fulfill(status=200, json={"type": None})
    ctx.route("**/api/rf/wc/type*", wc_type)
    if owner is not None:
        ctx.route("**/api/owner/witcircle/me", lambda route: route.fulfill(status=200, json={"owner": owner}))
    return ctx


def choose(page, exam, cls="12"):
    tid(page, "wc-choose").wait_for(timeout=90000)
    page.wait_for_timeout(1500)
    tid(page, f"wc-exam-{exam.lower()}").click()
    tid(page, f"wc-class-{cls}").wait_for(timeout=20000)
    tid(page, f"wc-class-{cls}").click()
    tid(page, "wc-choose-save").click()


def run(browser, w, h):
    shot = lambda page, name: page.screenshot(path=str(SHOTS / f"{name}_{w}.jpg"), type="jpeg", quality=60)  # noqa: E731
    sw = json.loads(__import__("urllib.request").request.urlopen(__import__("urllib.request").request.Request(
        URL + "/api/app/switches", headers={"User-Agent": "Mozilla/5.0 witcircle-check"}), timeout=30).read())["witcircle"]
    check(f"{w} the server's own switches: everything on, safe mode off", sw == {"safe": False, "neet": True, "choose": True, "confirm": True, "brand": True}, sw)

    # A. a new phone, NEET
    ctx = context(browser, w, h)
    page = ctx.new_page()
    page.goto(URL + "/")
    tid(page, "wc-choose").wait_for(timeout=90000)
    check(f"{w} A: a new phone is asked the exam first", "/choose" in page.url, page.url)
    check(f"{w} A: NEET is open (no 'jald aa raha hai')", page.locator('[data-testid="wc-exam-neet-soon"]').count() == 0)
    shot(page, "a_choose")
    choose(page, "NEET")
    tid(page, "entry-screen").wait_for(timeout=90000)
    page.wait_for_timeout(2500)
    check(f"{w} A: then the sign-in screen", "/entry" in page.url, page.url)
    check(f"{w} A: NEET kept on this phone and painted NEET Blue",
          page.evaluate("localStorage.getItem('wc.paint.v1')") == "NEET" and "NEET" in (page.evaluate("localStorage.getItem('wc.type.v1')") or ""))
    logo = tid(page, "entry-brand-witcircle")
    check(f"{w} A: the Witcircle logo on the sign-in screen, inside the screen", logo.count() == 1 and inside(logo.bounding_box(), w))
    shot(page, "a_entry_neet")
    ctx.close()

    # B. a JEE student
    ctx = context(browser, w, h, owner=None)
    page = ctx.new_page()
    page.goto(URL + "/")
    choose(page, "JEE")
    tid(page, "entry-phone-input").wait_for(timeout=90000)
    page.fill('[data-testid="entry-phone-input"]', PHONE)
    page.fill('[data-testid="entry-pin-input"]', PIN)
    page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])')
    page.click('[data-testid="entry-continue-button"]')
    tid(page, "home-screen").wait_for(timeout=90000)
    page.wait_for_timeout(3000)
    brand, chip = tid(page, "home-brand-witcircle"), tid(page, "home-exam-chip")
    check(f"{w} B: JEE Home shows the Witcircle logo inside the screen", brand.count() == 1 and inside(brand.bounding_box(), w))
    check(f"{w} B: the exam chip says JEE, inside the screen", chip.count() == 1 and inside(chip.bounding_box(), w)
          and "JEE" in (tid(page, "home-exam-chip-label").inner_text() or ""))
    shot(page, "b_home_jee")
    page.goto(URL + "/account")
    tid(page, "account-group-account").wait_for(timeout=60000)
    page.wait_for_timeout(4000)  # the admin check has answered
    check(f"{w} B: a student's Account has no control-room row", page.locator('[data-testid="account-control-room"]').count() == 0)
    ctx.close()

    # C. the owner's Account (the admin check answers yes in this browser)
    ctx = context(browser, w, h, owner=True)
    page = ctx.new_page()
    page.goto(URL + "/")
    choose(page, "JEE")
    tid(page, "entry-phone-input").wait_for(timeout=90000)
    page.fill('[data-testid="entry-phone-input"]', PHONE)
    page.fill('[data-testid="entry-pin-input"]', PIN)
    page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])')
    page.click('[data-testid="entry-continue-button"]')
    tid(page, "home-screen").wait_for(timeout=90000)
    page.goto(URL + "/account")
    row = tid(page, "account-control-room")
    row.wait_for(timeout=60000)
    row.scroll_into_view_if_needed()
    box = row.bounding_box()
    check(f"{w} C: the owner's Account shows the control-room row, inside the screen, 44+ tall", inside(box, w) and box["height"] >= 44, box)
    shot(page, "c_account_owner")
    with ctx.expect_page(timeout=20000) as opened:
        row.click()
    room = opened.value
    room.wait_for_load_state()
    check(f"{w} C: the row opens the control room", room.url.startswith(URL + "/api/owner/witcircle"), room.url)
    ctx.close()

    # D. the control room signs in by itself
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="en-IN")
    ctx.route("**/api/owner/session", lambda route: route.fulfill(status=401, json={"detail": "Email or password is wrong."}))
    page = ctx.new_page()
    page.goto(URL + "/api/owner/witcircle")
    tid(page, "wc-control-signin").wait_for(timeout=30000)
    boxes = [tid(page, t).bounding_box() for t in ("wc-control-email", "wc-control-password", "wc-control-signin-button")]
    check(f"{w} D: email, password and the sign-in button, inside the screen", all(inside(b, w) for b in boxes) and boxes[2]["height"] >= 48, boxes)
    check(f"{w} D: no switch before sign-in", page.locator('[data-testid^="wc-switch-"]').count() == 0)
    page.fill('[data-testid="wc-control-email"]', "nobody@example.invalid")
    page.fill('[data-testid="wc-control-password"]', "not-the-password")
    page.click('[data-testid="wc-control-signin-button"]')
    page.wait_for_function("() => document.querySelector('[data-testid=\"wc-control-error\"]').textContent.length > 0", timeout=15000)
    check(f"{w} D: a wrong password shows the website's words", tid(page, "wc-control-error").inner_text() == "Email or password is wrong.")
    check(f"{w} D: the password box is not emptied on a wrong try (fix and retry)", page.input_value('[data-testid="wc-control-password"]') == "not-the-password")
    shot(page, "d_control_signin")
    ctx.close()

    # F. the signed-in control room on a phone (the owner's answers made up in this browser only: nothing is written)
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="en-IN")
    fake = {
        "witcircle/switches": {"switches": {"safe": False, "neet": True, "choose": True, "confirm": True, "brand": True}},
        "witcircle/students": {"counts": {"JEE.11": 3, "JEE.12": 5, "JEE.dropper": 1, "NEET.11": 2, "NEET.12": 4, "NEET.dropper": 0}, "total": 15},
        "witcircle/neet/chapters": {"on": 84, "total": 84, "chapters": [{"subject": "Biology", "part": "Botany", "chapter": "Plant Kingdom", "cards": 120, "on": True}]},
        "witcircle/rank": {"tables": [{"id": "nta_result_2026", "title": "NEET (UG) 2026: the result", "rows": [["Qualified", "11.21 lakh"]],
                                        "source": {"name": "NTA press note", "url": "https://example.invalid/a.pdf", "pages": "1–2"}, "on": False, "shown": True,
                                        "match": {"ok": True, "at": "2026-12-11T08:00:00+00:00", "pages": "1–2", "note": ""}, "checks": [], "can_turn_on": True}]},
        "witcircle/history": {"history": [{"what": "switches", "by": "ow***@x", "at": "2026-12-11T08:00:00+00:00", "change": {"changes": {"brand": True}}},
                                          {"what": "chapters", "by": "ow***@x", "at": "2026-12-11T07:00:00+00:00", "change": {"changes": [{"subject": "Biology", "chapter": "Ecosystem", "on": False}]}}]},
    }
    ctx.route("**/api/owner/witcircle/**", lambda route: route.fulfill(status=200, json=next((v for k, v in fake.items() if route.request.url.split("/api/owner/")[1].split("?")[0] == k), {})))
    ctx.route("**/api/app/company*", lambda route: route.fulfill(status=200, json={"name": "Acme Learning Pvt Ltd"}))
    page = ctx.new_page()
    page.goto(URL + "/api/owner/witcircle")
    tid(page, "wc-control-history").wait_for(timeout=30000)
    page.wait_for_timeout(1500)
    sections = ("switches", "seeas", "students", "chapters", "rank", "company", "history")
    check(f"{w} F: signed in: every section of the room shows", all(tid(page, f"wc-control-{s}").count() == 1 for s in sections))
    check(f"{w} F: nothing wider than the phone", page.evaluate("document.documentElement.scrollWidth") <= w, page.evaluate("document.documentElement.scrollWidth"))
    check(f"{w} F: safe mode is called the emergency button", "Emergency button" in tid(page, "wc-control-switches").inner_text())
    links = page.locator('[data-testid^="wc-see-"]')
    check(f"{w} F: 'See the app as': six choices, each opening the app with that exam and class", links.count() == 6
          and links.nth(4).get_attribute("href") == "/choose?edit=1&as=neet.12")
    check(f"{w} F: students by exam and class", tid(page, "wc-count-NEET-12").inner_text() == "4" and "15 students" in tid(page, "wc-control-students").inner_text())
    check(f"{w} F: the change history says what, who and when", "Witcircle name on" in tid(page, "wc-control-history").inner_text()
          and "Ecosystem closed" in tid(page, "wc-control-history").inner_text() and "ow***@x" in tid(page, "wc-control-history").inner_text())
    check(f"{w} F: a matched table says so, with its pages", "Every number found in the source (pages 1–2)" in tid(page, "wc-rank-match-nta_result_2026").inner_text()
          and tid(page, "wc-rank-switch-nta_result_2026").inner_text() == "Shown")
    check(f"{w} F: the company name box holds the saved name", page.input_value('[data-testid="wc-control-company-input"]') == "Acme Learning Pvt Ltd")
    shot(page, "f_control_room")
    ctx.close()

    # G. the privacy page with the Witcircle name (the server's own switches; nothing written)
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="en-IN")
    page = ctx.new_page()
    page.goto(URL + "/privacy")
    tid(page, "privacy-intro").wait_for(timeout=90000)
    page.wait_for_timeout(2500)
    intro = tid(page, "privacy-intro").inner_text()
    check(f"{w} G: privacy says Witcircle and keeps the jeelive.ai account words", "Witcircle mobile app" in intro and "JEELIVE.AI" not in intro and "JEELIVE website account" in intro, intro[:120])
    company = tid(page, "privacy-company")
    check(f"{w} G: the company line, inside the screen", company.count() == 1 and "Witcircle is run by" in company.inner_text() and inside(company.bounding_box(), w))
    shot(page, "g_privacy")
    ctx.close()

    # H. "See the app as" arrives with the exam and class picked
    ctx = context(browser, w, h)
    page = ctx.new_page()
    page.goto(URL + "/choose?edit=1&as=neet.12")
    tid(page, "wc-class-12").wait_for(timeout=90000)
    page.wait_for_timeout(1500)
    check(f"{w} H: 'see as NEET · 12' opens on the class step with 12 picked",
          tid(page, "wc-class-12").get_attribute("aria-checked") == "true" and tid(page, "wc-choose-save").count() == 1)
    ctx.close()

    # E. the jeelive.ai website's arena
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="en-IN")
    marked = []
    ctx.on("request", lambda r: marked.append(r.url) if "/api/" in r.url and "x-wc-build" in {k.lower() for k in r.headers} else None)
    page = ctx.new_page()
    page.goto(URL + "/api/arena")
    page.wait_for_function("() => { const r = document.querySelector('#root'); return r && r.innerText.trim().length > 0; }", timeout=90000)
    page.wait_for_timeout(6000)
    check(f"{w} E: the arena asks no exam question", page.locator('[data-testid="wc-choose"]').count() == 0 and "/choose" not in page.url, page.url)
    check(f"{w} E: the arena shows no Witcircle logo", page.locator('[data-testid$="-witcircle"]').count() == 0)
    check(f"{w} E: the arena's server calls carry no Witcircle mark", not marked, marked[:3])
    check(f"{w} E: the arena paints JEE", page.evaluate("localStorage.getItem('wc.paint.v1')") in (None, "JEE"))
    shot(page, "e_arena")
    ctx.close()


def main():
    SHOTS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for w, h in ((390, 844), (340, 720)):
            try:
                run(browser, w, h)
            except Exception as e:  # noqa: BLE001
                check(f"{w}: ran without exception", False, f"{type(e).__name__}: {str(e).splitlines()[0][:160]}")
        browser.close()
    bad = [n for n, ok in results if not ok]
    print(f"RESULT {len(results) - len(bad)}/{len(results)} passed; failed: {bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
