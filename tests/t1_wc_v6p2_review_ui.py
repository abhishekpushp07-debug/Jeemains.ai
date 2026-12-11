"""T1 iteration 207: a NEET guest's 30-card Solo Sprint (Plant Kingdom) answered with option A every time; the end-of-sprint
'Review N missed cards' shows for EVERY missed card the NCERT line and 'Galti batao' (>=44 px, inside the screen); the report
sheet keeps the NEET hold wording; the report POST is answered in this browser (nothing written).
    python3 tests/t1_wc_v6p2_review_ui.py
"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, "/app/tests")
from witcircle_v6_p2_check import HELD, context, inside, lobby, tid  # noqa: E402

OUT = Path("/app/test_reports/t1_wc207")
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""), flush=True)


def sprint(browser, w, h):
    sent = []
    ctx = context(browser, w, h, "NEET", sent)
    page = ctx.new_page()
    dealt = []
    page.on("response", lambda r: dealt.append(r) if r.url.rstrip("/").endswith("/api/rf/sessions") and r.request.method == "POST" else None)
    lobby(page)
    page.click('[data-testid="rf-start-button"]')
    tid(page, "rf-scope-tabs").wait_for(timeout=20000)
    page.click('[data-testid="rf-scope-tab-botany"]')
    page.wait_for_timeout(1000)
    tid(page, "rf-scope-chapter-plant-kingdom").click()
    page.wait_for_timeout(500)
    if page.locator('[data-testid="rf-scope-count-30"]:visible').count():
        tid(page, "rf-scope-count-30").click()
        page.wait_for_timeout(400)
    tid(page, "rf-scope-done").click()
    tid(page, "rf-card-prompt").wait_for(timeout=45000)
    page.wait_for_timeout(800)
    cards = (dealt[-1].json().get("cards") if dealt else []) or []
    check(f"{w}: {len(cards)} cards dealt, none held", cards and not ({c['id'] for c in cards} & HELD), len(cards))
    for i in range(len(cards)):
        tid(page, "rf-card-prompt").wait_for(timeout=30000)
        tid(page, "rf-option-0").click()
        tid(page, "rf-feedback").wait_for(timeout=15000)
        tid(page, "rf-next-button").click()
        page.wait_for_timeout(350)
    tid(page, "rf-summary").wait_for(timeout=30000)
    page.wait_for_timeout(1500)
    btn = tid(page, "rf-review-missed")
    label = btn.inner_text() if btn.count() else ""
    check(f"{w}: summary shows 'Review N missed cards'", "Review" in label, label)
    btn.click()
    page.wait_for_timeout(1200)
    ids = page.evaluate("""() => [...document.querySelectorAll('[data-testid^="rf-review-report-"]')].map(e => e.getAttribute('data-testid'))
        .filter(t => !/-(sent|sheet|error|wrong_answer|wrong_explanation|unclear|typo)$/.test(t)).map(t => t.replace('rf-review-report-', ''))""")
    import re
    m = re.search(r"Review (\d+) missed", label)
    n = int(m.group(1)) if m else -1
    print(f"{w}: label={label!r} incorrect={tid(page, 'rf-sum-incorrect').inner_text()!r}")
    check(f"{w}: one 'Galti batao' per missed card ({len(ids)} of {n})", ids and len(ids) == n, (len(ids), n))
    bad_ncert, bad_box = [], []
    for cid in ids:
        nc = page.locator(f'[data-testid="rf-review-ncert-{cid}"]')
        if nc.count() != 1 or nc.inner_text() != "NCERT Class 11 · Biology":
            bad_ncert.append((cid, nc.inner_text() if nc.count() else None))
        link = page.locator(f'[data-testid="rf-review-report-{cid}"]')
        link.scroll_into_view_if_needed()
        b = link.bounding_box()
        if not (b and b["height"] >= 44 and inside(b, w) and "Galti batao" in link.inner_text()):
            bad_box.append((cid, b))
    check(f"{w}: every missed card has 'NCERT Class 11 · Biology'", not bad_ncert, bad_ncert[:3])
    check(f"{w}: every 'Galti batao' >=44px, inside the screen", not bad_box, bad_box[:3])
    check(f"{w}: page not wider than the phone", page.evaluate("document.documentElement.scrollWidth") <= w, page.evaluate("document.documentElement.scrollWidth"))
    OUT.mkdir(parents=True, exist_ok=True)
    first = page.locator(f'[data-testid="rf-review-{ids[0]}"]')
    first.scroll_into_view_if_needed()
    page.screenshot(path=str(OUT / f"review_{w}.jpg"), type="jpeg", quality=40)
    page.locator(f'[data-testid="rf-review-report-{ids[0]}"]').click()
    tid(page, f"rf-review-report-{ids[0]}-sheet").wait_for(timeout=10000)
    page.wait_for_timeout(700)
    sheet = tid(page, f"rf-review-report-{ids[0]}-sheet").inner_text()
    check(f"{w}: NEET sheet keeps the hold wording", "band ho jata hai" in sheet, sheet[:200])
    boxes = [tid(page, f"rf-review-report-{ids[0]}-{k}").bounding_box() for k in ("wrong_answer", "wrong_explanation", "unclear", "typo")]
    check(f"{w}: four reasons >=52px inside the screen", all(b and b["height"] >= 52 and inside(b, w) for b in boxes), boxes)
    page.screenshot(path=str(OUT / f"review_sheet_{w}.jpg"), type="jpeg", quality=40)
    tid(page, f"rf-review-report-{ids[0]}-unclear").click()
    tid(page, f"rf-review-report-{ids[0]}-sent").wait_for(timeout=10000)
    check(f"{w}: report names the missed card + reason, student thanked", len(sent) == 1 and sent[0].get("card_id") == ids[0] and sent[0].get("reason") == "unclear", sent)
    if len(ids) > 1:  # error path: the server fails -> the sheet says so, no endless spinner
        page.route("**/api/rf/cards/report", lambda route: route.fulfill(status=500, json={"detail": "boom"}))
        page.locator(f'[data-testid="rf-review-report-{ids[1]}"]').scroll_into_view_if_needed()
        page.locator(f'[data-testid="rf-review-report-{ids[1]}"]').click()
        tid(page, f"rf-review-report-{ids[1]}-sheet").wait_for(timeout=10000)
        page.wait_for_timeout(600)
        tid(page, f"rf-review-report-{ids[1]}-typo").click()
        err = page.locator(f'[data-testid="rf-review-report-{ids[1]}-error"]:visible')
        err.first.wait_for(timeout=10000)
        check(f"{w}: failed report shows 'Report nahi gaya' in the sheet", "Report nahi gaya" in err.first.inner_text())
        page.screenshot(path=str(OUT / f"review_error_{w}.jpg"), type="jpeg", quality=40)
    ctx.close()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for w, h in ((390, 844), (340, 720)):
            try:
                sprint(browser, w, h)
            except Exception as e:  # noqa: BLE001
                check(f"{w}: sprint ran without exception", False, str(e).splitlines()[0][:200])
        browser.close()
    failed = [n for n, ok in results if not ok]
    print(f"RESULT {len(results) - len(failed)}/{len(results)} passed; failed: {failed}")


if __name__ == "__main__":
    main()
