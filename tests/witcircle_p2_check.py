"""Witcircle part 2: the first open, "Meri taiyari", Home's exam chip and the existing students' question, in the app
(web preview) at 390 x 844 and 340 x 720.

    python3 tests/witcircle_p2_check.py            (TEST account from memory/test_credentials.md; never the QA learner)

The owner's switches are given to this browser only: /api/app/switches is read from the server and its "witcircle"
block is changed on the way (the preview's own switches stay off). The account's type is answered in the browser too
(GET / PUT /api/rf/wc/type), so nothing about the TEST account changes. Writes other than signing in and the Rapid Fire
pass are answered in the browser and never sent.

A. Switches as the server has them (off): the sign-in screen stays as today; no question.
B. "choose" on, NEET off: the first open asks; NEET reads "Jald aa raha hai" and cannot be chosen; JEE → class →
   "Aage badho" → the sign-in screen, the type kept on the phone.
C. "choose" + "neet" on: NEET can be chosen; its classes read NEET's years.
D. A match link opened first plays first: no question.
E. Signed in, the account has JEE · 12: no question on Home; the chip reads "JEE · 12"; it opens "Meri taiyari" with JEE
   and Class 12 already chosen; Account shows "JEE · Class 12 · <year>"; saving Class 11 sends it to the account.
F. Signed in, no type anywhere, "confirm" on: Home asks the class once; "Baad mein" closes it; choosing sends JEE · 11."""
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
SHOTS = Path("/app/plan/witcircle/part2")
results = []
NOW = time.localtime()
SEASON = NOW.tm_year + (1 if NOW.tm_mon >= 7 else 0)


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""), flush=True)


def tid(page, t):
    return page.locator(f'[data-testid="{t}"]:visible').first


def context(browser, w, h, flags=None, account=None, puts=None):
    """flags: the witcircle switches this browser is given. account: the type the account answers with (a dict, or
    None for no type); not given = the account is not asked here (signed out)."""
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="en-IN")

    def guard(route):
        req = route.request
        if req.method in ("GET", "HEAD", "OPTIONS") or any(p in req.url for p in PASS):
            return route.continue_()
        route.fulfill(status=200, content_type="application/json",
                      body='{"data": {}, "error": null, "meta": {"api_version": "1"}}' if "/api/jl/" in req.url else "{}")
    ctx.route("**/api/**", guard)

    def switches(route):
        resp = route.fetch()
        data = resp.json()
        data["witcircle"] = {"safe": False, "neet": False, "choose": False, "confirm": False, "brand": False, **flags}  # exactly the switches this check asks for
        route.fulfill(response=resp, json=data)
    flags = {} if flags is None else flags  # the same dict: a check may turn switches on later
    ctx.route("**/api/app/switches*", switches)

    def wc_type(route):
        req = route.request
        if req.method == "PUT":
            body = json.loads(req.post_data or "{}")
            puts.append(body)
            return route.fulfill(status=200, json={"type": body, "kept": "this"})
        route.fulfill(status=200, json={"type": account})
    ctx.route("**/api/rf/wc/type*", wc_type)
    return ctx


def kept_type(page):
    raw = page.evaluate("localStorage.getItem('wc.type.v1')")
    return json.loads(json.loads(raw)) if raw else None


def sign_in(page):
    page.goto(URL + "/entry")
    tid(page, "entry-phone-input").wait_for(timeout=90000)
    page.fill('[data-testid="entry-phone-input"]', PHONE)
    page.fill('[data-testid="entry-pin-input"]', PIN)
    page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])')
    page.click('[data-testid="entry-continue-button"]')
    tid(page, "home-screen").wait_for(timeout=90000)


def run(browser, w, h):
    SHOTS.mkdir(parents=True, exist_ok=True)
    shot = lambda page, name: page.screenshot(path=str(SHOTS / f"{name}_{w}.jpg"), type="jpeg", quality=55)  # noqa: E731

    # A. the switches as the server has them
    ctx = context(browser, w, h)
    page = ctx.new_page()
    page.goto(URL + "/entry")
    tid(page, "entry-screen").wait_for(timeout=90000)
    page.wait_for_timeout(4000)
    check(f"{w} A: switches off, the sign-in screen stays (no question)", tid(page, "entry-screen").count() == 1 and page.locator('[data-testid="wc-choose"]').count() == 0)
    ctx.close()

    # B. "choose" on, NEET off
    ctx = context(browser, w, h, {"choose": True})
    page = ctx.new_page()
    page.goto(URL + "/entry")
    tid(page, "wc-choose").wait_for(timeout=90000)
    page.wait_for_timeout(800)
    check(f"{w} B: the first open asks the exam", tid(page, "wc-choose-title").inner_text().startswith("Tum kiski taiyari"))
    check(f"{w} B: NEET reads 'Jald aa raha hai' and cannot be chosen",
          tid(page, "wc-exam-neet-soon").count() == 1 and tid(page, "wc-exam-neet").get_attribute("aria-disabled") == "true")
    shot(page, "first_open_exam_neet_off")
    tid(page, "wc-exam-jee").click()
    tid(page, "wc-class-12").wait_for()
    check(f"{w} B: JEE leads to the class step, the button waits for a class", tid(page, "wc-choose-save").get_attribute("aria-disabled") == "true")
    check(f"{w} B: Class 12 reads JEE {SEASON}", f"JEE {SEASON}" in tid(page, "wc-class-12").inner_text())
    tid(page, "wc-class-12").click()
    page.wait_for_timeout(700)
    shot(page, "first_open_class_jee")
    tid(page, "wc-choose-back").click()
    check(f"{w} B: the back arrow returns to the exams", tid(page, "wc-exam-jee").count() == 1)
    tid(page, "wc-exam-jee").click()
    tid(page, "wc-class-12").click()
    tid(page, "wc-choose-save").click()
    tid(page, "entry-screen").wait_for(timeout=30000)
    t = kept_type(page)
    check(f"{w} B: 'Aage badho' leads to sign-in, JEE · 12 kept on the phone", t and t["exam"] == "JEE" and t["cls"] == "12", str(t))
    page.reload()
    tid(page, "entry-screen").wait_for(timeout=90000)
    page.wait_for_timeout(3000)
    check(f"{w} B: asked once (not again on the next open)", page.locator('[data-testid="wc-choose"]').count() == 0)
    ctx.close()

    # C. "choose" + "neet" on
    ctx = context(browser, w, h, {"choose": True, "neet": True})
    page = ctx.new_page()
    page.goto(URL + "/entry")
    tid(page, "wc-choose").wait_for(timeout=90000)
    check(f"{w} C: NEET can be chosen", tid(page, "wc-exam-neet").get_attribute("aria-disabled") != "true" and tid(page, "wc-exam-neet-soon").count() == 0)
    tid(page, "wc-exam-neet").click()
    tid(page, "wc-class-11").wait_for()
    check(f"{w} C: Class 11 reads NEET {SEASON + 1}", f"NEET {SEASON + 1}" in tid(page, "wc-class-11").inner_text())
    tid(page, "wc-class-11").click()
    page.wait_for_timeout(900)
    shot(page, "first_open_class_neet")
    tid(page, "wc-choose-save").click()
    tid(page, "entry-screen").wait_for(timeout=30000)
    t = kept_type(page)
    check(f"{w} C: NEET · 11 kept on the phone", t and t["exam"] == "NEET" and t["cls"] == "11", str(t))
    ctx.close()

    # D. a match link first
    ctx = context(browser, w, h, {"choose": True})
    page = ctx.new_page()
    page.goto(URL + "/entry?next=%2Frapid%2Froom%2Fabc123")
    tid(page, "entry-screen").wait_for(timeout=90000)
    page.wait_for_timeout(3000)
    check(f"{w} D: a match link plays first (no question)", page.locator('[data-testid="wc-choose"]').count() == 0)
    ctx.close()

    # E. signed in (before Witcircle: the switches off at sign-in), the account has JEE · 12; then the switches come on
    puts, flags = [], {}
    ctx = context(browser, w, h, flags, account={"exam": "JEE", "cls": "12", "at": 1000}, puts=puts)
    page = ctx.new_page()
    sign_in(page)
    flags.update(choose=True, confirm=True)
    page.reload()
    tid(page, "home-exam-chip").wait_for(timeout=60000)
    page.wait_for_timeout(2500)
    check(f"{w} E: no question on Home (the account has a type)", page.locator('[data-testid="wc-confirm-11"]:visible').count() == 0)
    check(f"{w} E: the chip reads JEE · 12", tid(page, "home-exam-chip-label").inner_text() == "JEE · 12", tid(page, "home-exam-chip-label").inner_text())
    shot(page, "home_chip")
    tid(page, "home-exam-chip").click()
    tid(page, "wc-choose").wait_for(timeout=30000)
    check(f"{w} E: 'Meri taiyari' opens with JEE chosen", tid(page, "wc-exam-jee").get_attribute("aria-selected") == "true")
    tid(page, "wc-exam-jee").click()
    check(f"{w} E: … and Class 12 chosen", tid(page, "wc-class-12").get_attribute("aria-checked") == "true")
    tid(page, "wc-class-11").click()
    tid(page, "wc-choose-save").click()
    tid(page, "home-screen").wait_for(timeout=30000)
    page.wait_for_timeout(1500)
    check(f"{w} E: saving Class 11 sends JEE · 11 to the account", puts and puts[-1].get("exam") == "JEE" and puts[-1].get("cls") == "11", str(puts[-1:]))
    check(f"{w} E: the chip reads JEE · 11", tid(page, "home-exam-chip-label").inner_text() == "JEE · 11")
    tid(page, "home-account-button").click()
    tid(page, "account-taiyari").wait_for(timeout=30000)
    words = tid(page, "account-taiyari").inner_text()
    check(f"{w} E: Account shows 'JEE · Class 11 · {SEASON + 1}'", f"JEE · Class 11 · {SEASON + 1}" in words, words)
    shot(page, "account_taiyari")
    ctx.close()

    # F. signed in (switches off at sign-in), no type anywhere; then the switches come on
    puts, flags = [], {}
    ctx = context(browser, w, h, flags, account=None, puts=puts)
    page = ctx.new_page()
    sign_in(page)
    flags.update(choose=True, confirm=True)
    page.reload()
    tid(page, "wc-confirm-11").wait_for(timeout=60000)
    page.wait_for_timeout(800)
    shot(page, "home_confirm")
    tid(page, "wc-confirm-skip").click()
    page.wait_for_timeout(1200)
    check(f"{w} F: 'Baad mein' closes the question, nothing sent", page.locator('[data-testid="wc-confirm-11"]:visible').count() == 0 and not puts)
    page.reload()
    tid(page, "wc-confirm-11").wait_for(timeout=60000)
    tid(page, "wc-confirm-11").click()
    page.wait_for_timeout(1500)
    check(f"{w} F: choosing sends JEE · 11, the question goes", puts and puts[-1].get("exam") == "JEE" and puts[-1].get("cls") == "11"
          and page.locator('[data-testid="wc-confirm-11"]:visible').count() == 0, str(puts[-1:]))
    ctx.close()


def main():
    assert PHONE.startswith("90000042")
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
