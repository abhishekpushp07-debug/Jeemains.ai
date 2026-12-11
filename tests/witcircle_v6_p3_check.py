"""Witcircle Version 6, Part 3 in the app (web preview) at 390 x 844 and 340 x 720, NEET (navy) and JEE (crimson).

    env -u WC_OFF python3 tests/witcircle_v6_p3_check.py      (the server's own switches: everything on but safe mode)

A. The chapter picker: NEET chapters by class (Class 11, then Class 12), the order choice "Class 11 pehle / Class 12 pehle /
   Sab ek saath" (44 points tall, inside the screen) reorders the list; NEET's all-subjects tab says PCB, never PCM; JEE has
   the same choice.
B. NEET's Cup Night screen asks for NEET's own night (exam=NEET) and says PCB Mixed.
C. The Trophy tab's league calls carry the arena's exam.
Writes: none beyond a guest's own reads."""
import json
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ENV = dict(line.split("=", 1) for line in Path("/app/frontend/.env").read_text().splitlines() if "=" in line and not line.startswith("#"))
URL = ENV["EXPO_PUBLIC_BACKEND_URL"].strip().strip('"').rstrip("/")
SHOTS = Path("/app/plan/witcircle/v6/part3/shots")
SHOTS.mkdir(parents=True, exist_ok=True)
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""), flush=True)


def tid(page, t):
    return page.locator(f'[data-testid="{t}"]:visible').first


def context(browser, w, h, exam):
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="en-IN")
    kept = json.dumps(json.dumps(json.dumps({"exam": exam, "cls": "12", "at": int(time.time() * 1000)})))
    ctx.add_init_script("if (!sessionStorage.getItem('wc_seeded')) { localStorage.setItem('wc.paint.v1', '" + exam + "'); "
                        f"localStorage.setItem('wc.type.v1', {kept}); sessionStorage.setItem('wc_seeded', '1'); }}")
    ctx.route("**/api/rf/wc/type*", lambda route: route.fulfill(status=200, json={"type": {"exam": exam, "cls": "12"}, "kept": "this"}))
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


def heads(page):
    return page.eval_on_selector_all('[data-testid^="rf-scope-head-"]', "els => els.filter(e => e.offsetParent !== null).map(e => e.getAttribute('data-testid'))")


def picker(page, w, exam, tab):
    page.click('[data-testid="rf-start-button"]')
    tid(page, "rf-scope-tabs").wait_for(timeout=20000)
    page.click(f'[data-testid="rf-scope-tab-{tab}"]')
    page.wait_for_timeout(1200)
    order = tid(page, "rf-scope-order")
    check(f"{w} {exam}: the class order choice shows", order.count() and order.is_visible())
    for k in ("11", "12", "all"):
        b = tid(page, f"rf-scope-order-{k}").bounding_box()
        check(f"{w} {exam}: order '{k}' fits (44 tall, inside)", b and b["height"] >= 43.5 and b["x"] >= 0 and b["x"] + b["width"] <= w + 0.5, str(b))
    first = heads(page)
    check(f"{w} {exam}: Class 11 first by default", first[:1] == ["rf-scope-head-class-11"] and "rf-scope-head-class-12" in first, str(first[:3]))
    page.screenshot(path=str(SHOTS / f"{exam.lower()}-{w}-order11.png"))
    tid(page, "rf-scope-order-12").click()
    page.wait_for_timeout(700)
    twelve = heads(page)
    check(f"{w} {exam}: 'Class 12 pehle' puts Class 12 first", twelve[:1] == ["rf-scope-head-class-12"], str(twelve[:3]))
    tid(page, "rf-scope-order-all").click()
    page.wait_for_timeout(700)
    flat = heads(page)
    check(f"{w} {exam}: 'Sab ek saath' is one list", flat == ["rf-scope-head-class-all"], str(flat[:3]))
    page.screenshot(path=str(SHOTS / f"{exam.lower()}-{w}-all.png"))
    tid(page, "rf-scope-order-11").click()  # back to the usual order for the next test
    page.wait_for_timeout(500)
    if exam == "NEET":
        mix = tid(page, "rf-scope-tab-pcb")
        check(f"{w} NEET: the all-subjects tab says PCB", mix.count() and mix.inner_text().strip().endswith("PCB"), mix.inner_text() if mix.count() else "missing")  # after its icon
        check(f"{w} NEET: no PCM anywhere in the picker", "PCM" not in tid(page, "rf-scope-sheet").inner_text())
    tid(page, "rf-scope-sheet-close").click()
    page.wait_for_timeout(800)


def neet(browser, w, h):
    ctx = context(browser, w, h, "NEET")
    page = ctx.new_page()
    calls = []
    page.on("request", lambda r: calls.append(r.url) if "/api/rf/league/" in r.url or "/api/rf/cups/" in r.url else None)
    lobby(page)
    picker(page, w, "NEET", "botany")
    page.click('[data-testid="arena-tab-trophy"]')
    page.wait_for_timeout(4000)
    if page.get_by_text("Friends", exact=True).count():
        page.get_by_text("Friends", exact=True).first.click()
        page.wait_for_timeout(3000)
    league = [u for u in calls if "/api/rf/league/" in u]
    check(f"{w} NEET: Trophy tab's league calls carry exam=NEET", all("exam=NEET" in u for u in league), str(league[:3]))
    page.click('[data-testid="arena-tab-arena"]')  # back to the lobby: its Cup Night banner opens NEET's night
    tid(page, "rf-cup-night").wait_for(timeout=30000)
    tid(page, "rf-cup-night").scroll_into_view_if_needed()
    tid(page, "rf-cup-night").click()
    tid(page, "night-screen").wait_for(timeout=60000)
    page.wait_for_timeout(2500)
    night = [u for u in calls if "/api/rf/cups/night" in u]
    check(f"{w} NEET: Cup Night asks for NEET's night", night and all("exam=NEET" in u for u in night), str(night[:3]))
    check(f"{w} NEET: Cup Night says PCB Mixed", page.get_by_text("PCB Mixed").count() > 0 and page.get_by_text("PCM Mixed").count() == 0)
    page.screenshot(path=str(SHOTS / f"neet-{w}-night.png"))
    ctx.close()


def jee(browser, w, h):
    ctx = context(browser, w, h, "JEE")
    page = ctx.new_page()
    lobby(page)
    picker(page, w, "JEE", "physics")
    ctx.close()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for w, h in ((390, 844), (340, 720)):
            for part in (neet, jee):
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
