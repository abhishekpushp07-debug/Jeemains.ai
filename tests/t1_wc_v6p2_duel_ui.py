"""T1 iteration 207: a JEE guest's practice match vs the practice rival (rf-duel-ai, 30 cards, option A each time); the
result's 'Review N missed cards' shows 'Galti batao' (duel-review-report-<k>) for every missed card, >=44 px inside the
screen, the JEE sheet text has no hold promise; report POST answered in this browser (nothing written).
    python3 tests/t1_wc_v6p2_duel_ui.py
"""
import re
import sys
import time

from playwright.sync_api import sync_playwright

sys.path.insert(0, "/app/tests")
from t1_wc_v6p2_review_ui import OUT, check, results  # noqa: E402
from witcircle_v6_p2_check import context, inside, lobby, tid  # noqa: E402


def duel(browser, w, h):
    sent = []
    ctx = context(browser, w, h, "JEE", sent)
    page = ctx.new_page()
    lobby(page)
    page.click('[data-testid="rf-duel-ai"]')
    page.wait_for_timeout(1500)
    if page.locator('[data-testid="rf-scope-done"]:visible').count():
        tid(page, "rf-scope-tab-physics").click()
        page.wait_for_timeout(800)
        tid(page, "rf-scope-chapter-kinematics").click()
        page.wait_for_timeout(500)
        if page.locator('[data-testid="rf-scope-count-30"]:visible').count():
            tid(page, "rf-scope-count-30").click()
        tid(page, "rf-scope-done").click()
    t0, clicks = time.time(), 0
    while time.time() - t0 < 600 and not page.locator('[data-testid="duel-result"]:visible').count():
        opt = page.locator('[data-testid="duel-option-0"]:visible')
        if opt.count() and opt.first.is_enabled():
            try:
                opt.first.click(timeout=1500)
                clicks += 1
            except Exception:  # noqa: BLE001
                pass
        page.wait_for_timeout(600)
    check(f"{w}: practice match finished ({clicks} answers)", page.locator('[data-testid="duel-result"]:visible').count(), clicks)
    tog = tid(page, "duel-toggle-misses")
    tog.scroll_into_view_if_needed()
    label = tog.inner_text()
    m = re.search(r"Review (\d+) missed", label)
    n = int(m.group(1)) if m else 0
    check(f"{w}: result offers 'Review N missed cards'", n > 0, label)
    tog.click()
    page.wait_for_timeout(1200)
    ks = page.evaluate("""() => [...document.querySelectorAll('[data-testid^="duel-review-report-"]')].map(e => e.getAttribute('data-testid'))
        .filter(t => /^duel-review-report-\\d+$/.test(t))""")
    check(f"{w}: one 'Galti batao' per missed match card ({len(ks)} of {n})", len(ks) == n, (len(ks), n))
    bad = []
    for t in ks:
        link = page.locator(f'[data-testid="{t}"]')
        link.scroll_into_view_if_needed()
        b = link.bounding_box()
        if not (b and b["height"] >= 44 and inside(b, w) and "Galti batao" in link.inner_text()):
            bad.append((t, b))
    check(f"{w}: every duel 'Galti batao' >=44px inside the screen", not bad, bad[:3])
    check(f"{w}: no NCERT line on JEE", page.locator('[data-testid*="ncert"]').count() == 0)
    check(f"{w}: page not wider than the phone", page.evaluate("document.documentElement.scrollWidth") <= w, page.evaluate("document.documentElement.scrollWidth"))
    if ks:
        page.locator(f'[data-testid="{ks[0]}"]').scroll_into_view_if_needed()
        page.screenshot(path=str(OUT / f"duel_review_{w}.jpg"), type="jpeg", quality=40)
        page.locator(f'[data-testid="{ks[0]}"]').click()
        tid(page, f"{ks[0]}-sheet").wait_for(timeout=10000)
        page.wait_for_timeout(700)
        sheet = tid(page, f"{ks[0]}-sheet").inner_text()
        check(f"{w}: JEE sheet: 'galti mile to card theek karte hain', no hold promise",
              "galti mile to card theek karte hain" in sheet and "band ho jata" not in sheet, sheet[:200])
        page.screenshot(path=str(OUT / f"duel_sheet_{w}.jpg"), type="jpeg", quality=40)
        tid(page, f"{ks[0]}-typo").click()
        tid(page, f"{ks[0]}-sent").wait_for(timeout=10000)
        check(f"{w}: duel report sent with a card id + reason, thanked", len(sent) == 1 and sent[0].get("card_id") and sent[0].get("reason") == "typo", sent)
    ctx.close()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for w, h in ((390, 844), (340, 720)):
            try:
                duel(browser, w, h)
            except Exception as e:  # noqa: BLE001
                check(f"{w}: duel ran without exception", False, str(e).splitlines()[0][:200])
        browser.close()
    failed = [n for n, ok in results if not ok]
    print(f"RESULT {len(results) - len(failed)}/{len(results)} passed; failed: {failed}")


if __name__ == "__main__":
    main()
