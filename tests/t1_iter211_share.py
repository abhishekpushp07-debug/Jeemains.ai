"""T1 iteration 210 UI: All India share card in NEET Blue vs JEE (daily result answered in the browser: /daily/start says done).
python3 tests/t1_iter210_share.py"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, "/app/tests")
import t1_iter211_ui as ui  # noqa: E402
import witcircle_v6_p3_check as p3  # noqa: E402

OUT = Path("/app/test_reports/shots211")
RESULT = {"correct": 38, "total": 45, "ms": 512000, "rank": 1234, "players": 20500, "day": "2026-12-12"}


def run(browser, w, h, paint):
    ctx = ui.ctx_for(browser, w, h, paint)
    ctx.route("**/api/rf/daily/start", lambda route: route.fulfill(status=200, json={"status": "done", "result": RESULT}))
    page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    tag = f"share@{w}/{paint}"
    try:
        p3.lobby(page)
        page.locator('[data-testid="rf-all-india"]').first.click()
        page.locator('[data-testid="rf-daily-share-open"]').first.wait_for(timeout=40000)
        page.wait_for_timeout(1500)
        body = page.locator('[data-testid="rf-daily-result"]').first.inner_text()
        ui.check(f"{tag}: result footer names the right mix", ("PCB" in body) if paint == "NEET" else ("PCM" in body),
                 [line for line in body.split("\n") if "midnight" in line][:1])
        page.click('[data-testid="rf-daily-share-open"]')
        card = page.locator('[data-testid="rf-daily-share-card"]').first
        card.wait_for(timeout=15000)
        page.wait_for_timeout(1500)
        neet = page.locator('[data-testid="rf-daily-share-neet"]').count()
        txt = card.inner_text()
        ui.check(f"{tag}: NEET blue branch {'on' if paint == 'NEET' else 'off'}", bool(neet) == (paint == "NEET"), f"neet={neet}")
        ui.check(f"{tag}: card text", "ALL INDIA RAPID FIRE" in txt and "#1,234 IN INDIA" in txt and paint in txt, txt.replace("\n", " | ")[:200])
        grad = page.evaluate("""() => { const c = document.querySelector('[data-testid="rf-daily-share-card"]'); if (!c) return null;
            const g = c.querySelector('radialGradient'); const stops = g ? [...g.querySelectorAll('stop')].map(s => s.getAttribute('stop-opacity') || s.getAttribute('stopOpacity')) : [];
            return {radial: !!g, stops, fills: [...c.querySelectorAll('ellipse')].map(e => e.getAttribute('fill'))}; }""")
        ui.check(f"{tag}: glow {'radial gradient' if paint == 'NEET' else 'absent (JEE unchanged)'}", (grad and grad["radial"] and len(grad["stops"]) == 3) if paint == "NEET" else not (grad and grad["radial"]), str(grad))
        bb = card.bounding_box()
        ui.check(f"{tag}: card inside screen", bb["x"] >= 0 and bb["x"] + bb["width"] <= w + 0.5, str(bb))
        card.screenshot(path=str(OUT / f"share-{w}-{paint}.jpg"), quality=50)
        ui.check(f"{tag}: no page errors", not errs, "; ".join(errs)[:200])
    except Exception as e:  # noqa: BLE001
        ui.check(f"{tag}: flow ran", False, str(e)[:300])
        page.screenshot(path=str(OUT / f"share-{w}-{paint}-error.jpg"), quality=40)
    finally:
        ctx.close()


with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--no-sandbox"])
    run(b, 390, 844, "NEET")
    run(b, 340, 720, "NEET")
    run(b, 390, 844, "JEE")
    b.close()
print(f"{sum(ui.res)}/{len(ui.res)} passed")
