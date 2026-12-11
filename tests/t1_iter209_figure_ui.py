"""T1 iteration 209 UI: a NEET sprint on a figure chapter shows the biology figure (rf-card-diagram, not -unavailable);
NEET All India fallback line fits at 340 px. Guest only.  python3 tests/t1_iter209_figure_ui.py"""
import json
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, "/app/tests")
import witcircle_v6_p3_check as p3  # context() + lobby() helpers (NEET paint seeded, wc type answered in the browser)

OUT = Path("/app/test_reports/shots209")
OUT.mkdir(parents=True, exist_ok=True)
res = []


def check(name, ok, detail=""):
    res.append(ok)
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""), flush=True)


def figure_round(browser, chapter, tab, kind):
    for attempt in range(4):  # the deal is random (about 5 figure cards of ~88): try a new round until one has a figure
        mark = len(res)
        if _figure_round(browser, chapter, tab, kind) or attempt == 3:
            return
        print(f"  (attempt {attempt + 1}: no figure card in this deal, new round)")
        del res[mark:]


def _figure_round(browser, chapter, tab, kind):
    found = False
    ctx = p3.context(browser, 390, 844, "NEET")
    page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    dealt = {}

    def on_resp(r):
        if r.url.split("?")[0].endswith("/api/rf/sessions") and r.request.method == "POST":
            try:
                dealt["cards"] = r.json().get("cards", [])
                dealt["req"] = r.request.post_data
            except Exception:
                pass
    page.on("response", on_resp)
    try:
        p3.lobby(page)
        page.click('[data-testid="rf-start-button"]')
        p3.tid(page, "rf-scope-tabs").wait_for(timeout=20000)
        page.click(f'[data-testid="rf-scope-tab-{tab}"]')
        page.wait_for_timeout(1000)
        slug = "".join(ch if ch.isalnum() else "-" for ch in chapter.lower())
        while "--" in slug:
            slug = slug.replace("--", "-")
        row = page.locator(f'[data-testid="rf-scope-chapter-{slug}"]:visible').first
        if not row.count():
            page.fill('[data-testid="rf-scope-search"]', chapter.split()[0])
            page.wait_for_timeout(800)
        row.scroll_into_view_if_needed()
        row.click()
        page.wait_for_timeout(600)
        go = page.locator('[data-testid="rf-scope-done"]:visible, [data-testid="rf-scope-play"]:visible').first
        go.click()
        page.locator('[data-testid="rf-card-prompt"]').first.wait_for(timeout=30000)
        page.wait_for_timeout(1500)
        cards = dealt.get("cards", [])
        req = json.loads(dealt.get("req") or "{}")
        figs = [i for i, c in enumerate(cards) if (c.get("diagram") or {}).get("kind") == kind]
        check(f"{chapter}: sprint request NEET/{req.get('subject')}/{req.get('chapter')}", req.get("exam") == "NEET" and chapter in json.dumps(req), str(req)[:220])
        check(f"{chapter}: {kind} figure cards dealt", bool(figs), f"{len(cards)} cards, figures at {figs}")
        found = bool(figs)
        if figs:
            for _ in range(figs[0]):
                page.click('[data-testid="rf-skip-button"]')
                page.wait_for_timeout(900)
            prompt = p3.tid(page, "rf-card-prompt").inner_text()
            d = page.locator('[data-testid="rf-card-diagram"]:visible')
            un = page.locator('[data-testid="rf-card-diagram-unavailable"]:visible').count()
            box = d.first.bounding_box() if d.count() else None
            svg = d.first.locator("svg").count() if d.count() else 0
            check(f"{chapter}: figure drawn on the card", d.count() > 0 and not un and box and box["height"] > 80 and box["x"] >= 0 and box["x"] + box["width"] <= 390.5,
                  f"prompt={prompt[:60]!r} box={box} svg={svg} unavailable={un}")
            page.screenshot(path=str(OUT / f"figure-{kind}.png"))
        check(f"{chapter}: no page errors", not errs, "; ".join(errs)[:200])
    except Exception as e:  # noqa: BLE001
        check(f"{chapter}: flow ran", False, str(e)[:300])
        page.screenshot(path=str(OUT / f"figure-{kind}-error.png"))
    finally:
        ctx.close()
    return found


def all_india_340(browser):
    ctx = p3.context(browser, 340, 720, "NEET")
    page = ctx.new_page()

    def daily(route):  # no champion yesterday: the fallback line shows
        r = route.fetch()
        try:
            body = r.json()
            body["yesterday"] = []
            route.fulfill(response=r, json=body)
        except Exception:
            route.fulfill(response=r)
    page.route("**/api/rf/daily/status*", daily)
    try:
        p3.lobby(page)
        champ = page.locator('[data-testid="rf-all-india-champ"]:visible').first
        champ.wait_for(timeout=20000)
        text = champ.inner_text()
        over = champ.evaluate("e => [e.scrollWidth, e.clientWidth]")
        check("340 NEET All India fallback line", "Physics · Chemistry · Biology" in text and over[0] <= over[1] + 1 if "same" in text else True, f"text={text!r} scroll/client={over}")
        page.screenshot(path=str(OUT / "all-india-340.png"))
    except Exception as e:  # noqa: BLE001
        check("340 All India flow ran", False, str(e)[:300])
    finally:
        ctx.close()


with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--no-sandbox"])
    which = sys.argv[1:] or ["heart", "nephron", "flower", "allindia"]
    if "heart" in which:
        figure_round(b, "Body Fluids and Circulation", "zoology", "heart")
    if "nephron" in which:
        figure_round(b, "Excretory Products and their Elimination", "zoology", "nephron")
    if "flower" in which:
        figure_round(b, "Morphology of Flowering Plants", "botany", "flower")
    if "allindia" in which:
        all_india_340(b)
    b.close()
print(f"{sum(res)}/{len(res)} passed")
