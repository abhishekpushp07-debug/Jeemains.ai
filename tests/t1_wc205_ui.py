"""T1 iteration 205 UI retests (browser-only switches; preview server neet stays OFF; PUT /api/rf/wc/type answered in browser).

    python3 tests/t1_wc205_ui.py [lobby410|choose]
"""
import sys

from playwright.sync_api import sync_playwright

sys.path.insert(0, "/app/tests")
import t1_witcircle_iter204 as base  # noqa: E402
from t1_witcircle_iter204 import URL, check, context, tid, lobby, SHOTS, results  # noqa: E402

RAW = "This exam is archived in this app"


def lobby410(browser):
    for w, h in ((390, 844), (340, 720)):
        ctx = context(browser, w, h, flags={"neet": True}, neet_paint=True)
        codes = []
        ctx.on("response", lambda r: codes.append((r.status, r.url.split("/api/")[-1][:60])) if "/api/rf/catalog" in r.url else None)
        page = ctx.new_page()
        try:
            lobby(page)
            page.wait_for_timeout(3000)
            check(f"{w} L: catalog answered 410 (server neet off)", any(c == 410 for c, _ in codes), codes)
            check(f"{w} L: rf-neet-soon card shown", tid(page, "rf-neet-soon").count() == 1)
            body = page.inner_text("body")
            check(f"{w} L: raw 410 text not on screen", RAW not in body, body[:300])
            err = page.locator('[data-testid="rf-catalog-error"]')
            et = " ".join(err.all_inner_texts()) if err.count() else ""
            check(f"{w} L: rf-catalog-error has no raw text", RAW not in et, et)
            o = base.overflow(page)
            check(f"{w} L: no overflow", not o["doc"] and not o["els"], o)
            page.screenshot(path=str(SHOTS / f"wc205_lobby410_{w}.jpg"), type="jpeg", quality=40)
        except Exception as e:  # noqa: BLE001
            check(f"{w} L: run", False, e)
            page.screenshot(path=str(SHOTS / f"wc205_lobby410_{w}_err.jpg"), type="jpeg", quality=40)
        ctx.close()


def choose(browser):
    for w, h in ((390, 844), (340, 720)):
        ctx = context(browser, w, h, flags={"choose": True, "confirm": True})
        page = ctx.new_page()
        try:
            page.goto(URL + "/")
            tid(page, "wc-choose").wait_for(timeout=90000)
            page.wait_for_timeout(1500)
            neet = page.locator('[data-testid="wc-exam-neet"]').first
            check(f"{w} C: wc-exam-neet aria-disabled=true", neet.get_attribute("aria-disabled") == "true", neet.get_attribute("aria-disabled"))
            pill = page.locator('[data-testid="wc-exam-neet-soon"]').first
            info = pill.evaluate("""(e) => { const t = e.querySelector('div[dir], div') || e; const tx = [...e.querySelectorAll('*')].find(n => n.textContent.trim() && !n.children.length) || e;
                const cs = getComputedStyle(tx); let o = 1, p = tx; while (p) { o *= parseFloat(getComputedStyle(p).opacity || 1); p = p.parentElement; }
                const bg = getComputedStyle(e).backgroundColor; const r = e.getBoundingClientRect();
                return {text: tx.textContent, color: cs.color, eff_opacity: o, bg, w: r.width, h: r.height, right: r.right, size: cs.fontSize}; }""")
            print(f"   pill@{w}: {info}")
            check(f"{w} C: pill text 'Jald aa raha hai'", "jald aa raha hai" in info["text"].lower(), info)
            check(f"{w} C: pill text full-strength white", info["color"] in ("rgb(255, 255, 255)", "rgba(255, 255, 255, 1)") and info["eff_opacity"] >= 0.99, info)
            rgb = [float(x) for x in info["bg"].replace("rgba(", "").replace("rgb(", "").rstrip(")").split(",")[:3]]
            check(f"{w} C: pill background dark", sum(rgb) / 3 < 110 or info["bg"].startswith("rgba(0, 0, 0"), info["bg"])
            check(f"{w} C: pill inside screen", info["right"] <= w, info)
            page.click('[data-testid="wc-exam-neet"]', force=True)
            page.wait_for_timeout(900)
            check(f"{w} C: clicking NEET does nothing", page.locator('[data-testid="wc-class-12"]:visible').count() == 0 and "/choose" in page.url)
            page.screenshot(path=str(SHOTS / f"wc205_choose1_{w}.jpg"), type="jpeg", quality=40)
            page.click('[data-testid="wc-exam-jee"]')
            tid(page, "wc-class-12").wait_for(timeout=10000)
            check(f"{w} C: JEE still pressable -> step 2", True)
        except Exception as e:  # noqa: BLE001
            check(f"{w} C: run", False, e)
            page.screenshot(path=str(SHOTS / f"wc205_choose_{w}_err.jpg"), type="jpeg", quality=40)
        ctx.close()


if __name__ == "__main__":
    which = sys.argv[1:] or ["lobby410", "choose"]
    with sync_playwright() as p:
        from pathlib import Path
        b = p.chromium.launch(executable_path="/usr/bin/chromium") if Path("/usr/bin/chromium").exists() else p.chromium.launch()
        for name in which:
            globals()[name](b)
        b.close()
    print(f"{sum(ok for _, ok in results)}/{len(results)} passed")
