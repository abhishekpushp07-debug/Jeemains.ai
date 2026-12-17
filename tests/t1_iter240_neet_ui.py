"""T1 iteration 240 UI (read-only): home-state sheet keep/clear, College World form order, compare wrap at 340x720,
college search single entries.  python3 tests/t1_iter240_neet_ui.py [state|order|compare|search|all]"""
import re
import sys
sys.path.insert(0, "/app/tests")
import t1_iter239_neet_ui as u  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402
from pathlib import Path  # noqa: E402

u.OUT = Path("/app/test_reports/shots240"); u.OUT.mkdir(parents=True, exist_ok=True)
tid, check, shot = u.tid, u.check, u.shot

CLIP_JS = """(t) => { const e = [...document.querySelectorAll(`[data-testid="${t}"]`)].find(x => x.offsetParent); if (!e) return null;
  const els = [e, ...e.querySelectorAll('div')].filter(d => d.childElementCount === 0 && d.textContent.trim());
  const bad = els.filter(d => { const cs = getComputedStyle(d); return d.scrollHeight > d.clientHeight + 1 || d.scrollWidth > d.clientWidth + 1
     || (cs.webkitLineClamp && cs.webkitLineClamp !== 'none' && d.scrollHeight > d.clientHeight + 1); }).map(d => d.textContent.slice(0, 60));
  return { text: e.innerText.replace(/\\n/g, ' / ').slice(0, 200), bad, w: Math.round(e.getBoundingClientRect().width), right: Math.round(e.getBoundingClientRect().right) }; }"""


def top(page, t):
    return page.evaluate("(t) => { const e = [...document.querySelectorAll(`[data-testid=\"${t}\"]`)].find(x => x.offsetParent); return e ? Math.round(e.getBoundingClientRect().top) : null; }", t)


def sheet_rows(page, sid):
    return page.evaluate("""(s) => [...document.querySelectorAll(`[data-testid^="${s}-"]`)].filter(e => e.offsetParent && e.dataset.testid !== s)
      .map(e => [e.dataset.testid, e.innerText.replace(/\\n/g, ' | ').slice(0, 80)])""", sid)


def state_flow(b, w=390, h=844):
    ctx = u.ctx_for(b, w, h, "NEET"); page = ctx.new_page()
    try:
        u.open_rank(page); u.tool(page, "college")
        u.pick_state(page, "xc", "Uttar Pradesh")
        check("xc chooser shows Uttar Pradesh", tid(page, "xc-state").inner_text().strip() == "Uttar Pradesh")
        # re-tap chosen state
        tid(page, "xc-state").click(); page.wait_for_timeout(700)
        q = page.locator('[data-testid="xc-state-sheet-search"]:visible').first.input_value()
        vis = page.locator('[data-testid="xc-state-sheet--"]:visible').count()
        check("reopened sheet shows 'Home state hatao' (search not stuck on old text)", vis > 0, f"search={q!r}")
        page.locator('[data-testid="xc-state-sheet-search"]:visible').first.fill(""); page.wait_for_timeout(500)
        rows = sheet_rows(page, "xc-state-sheet")
        print("   sheet rows:", rows[:4])
        opt = [r for r in rows if re.match(r"xc-state-sheet-(-$|[A-Z])", r[0])]
        check("first sheet row is 'Home state hatao'", opt and opt[0][0] == "xc-state-sheet--" and "Home state hatao" in opt[0][1], str(opt[:2]))
        shot(page, f"{w}_state_sheet")
        page.locator('[data-testid="xc-state-sheet-Uttar Pradesh"]:visible').first.click(); page.wait_for_timeout(700)
        check("re-tapping chosen state keeps it", tid(page, "xc-state").inner_text().strip() == "Uttar Pradesh", tid(page, "xc-state").inner_text())
        # clear via hatao
        tid(page, "xc-state").click(); page.wait_for_timeout(700)
        page.locator('[data-testid="xc-state-sheet-search"]:visible').first.fill(""); page.wait_for_timeout(400)
        page.locator('[data-testid="xc-state-sheet--"]:visible').first.click(); page.wait_for_timeout(700)
        lbl = tid(page, "xc-state").inner_text().strip()
        check("'Home state hatao' clears state", lbl == "Home state (domicile) chuno", lbl)
        tid(page, "xc-state").click(); page.wait_for_timeout(700)
        page.locator('[data-testid="xc-state-sheet-search"]:visible').first.fill(""); page.wait_for_timeout(400)
        has = page.locator('[data-testid="xc-state-sheet--"]:visible').count()
        check("no 'hatao' row when no state chosen", has == 0)
        if page.locator('[data-testid="xc-state-sheet-close"]:visible').count():
            page.locator('[data-testid="xc-state-sheet-close"]:visible').first.click(); page.wait_for_timeout(500)
        mk = tid(page, "xc-marks")
        (mk.locator("input").first if mk.locator("input").count() else mk).fill("560")
        tid(page, "xc-show").click(); tid(page, "xc-card").wait_for(timeout=30000); page.wait_for_timeout(1500)
        cards = page.evaluate("""() => [...document.querySelectorAll('[data-testid^="xc-seat-"]')].filter(e => e.offsetParent && /^xc-seat-\\d+$/.test(e.dataset.testid)).map(e => e.innerText.replace(/\\n/g,' | ').slice(0,200))""")
        print("   no-state cards:", len(cards)); [print("     ", c) for c in cards[:4]]
        st_q = [c for c in cards if re.search(r"state quota|state-wide|\bstate\b", c, re.I) and not re.search(r"All India|AIIMS|JIPMER|Deemed|MCC", c)]
        check("no home state -> no state quota cards (MCC only)", cards and not st_q, str(st_q[:2]))
        shot(page, f"{w}_nostate_result")
        # restore UP for shared profile
        if tid(page, "xc-input-collapsed").count():
            tid(page, "xc-input-collapsed").click(); page.wait_for_timeout(600)
        u.pick_state(page, "xc", "Uttar Pradesh")
    except Exception as e:
        check("state flow crashed", False, str(e)[:300]); shot(page, f"{w}_state_crash")
    ctx.close()


def order_flow(b, w=390, h=844):
    ctx = u.ctx_for(b, w, h, "NEET"); page = ctx.new_page()
    try:
        u.open_rank(page); u.tool(page, "college")
        if tid(page, "xc-input-collapsed").count():
            tid(page, "xc-input-collapsed").click(); page.wait_for_timeout(600)
        for s in ("Tamil Nadu", "Kerala"):
            u.pick_state(page, "xc", s)
            t = {k: top(page, k) for k in ("xc-cat-GEN", "xc-state", "xc-marks", "xc-rank", "xc-state-rank", "xc-branch")}
            print(f"   {w} {s} tops:", t)
            ok = t["xc-state"] is not None and t["xc-marks"] is not None and t["xc-state-rank"] is not None and t["xc-state"] < t["xc-marks"] < t["xc-state-rank"] < t["xc-branch"]
            check(f"{w} {s}: state chooser above score row, state rank box right below", ok, str(t))
            lbl = page.locator('[data-testid="xc-state-rank"]:visible').first.inner_text()[:60] if t["xc-state-rank"] else ""
            print("   state rank label:", lbl.replace("\n", " | "))
            shot(page, f"{w}_order_{s.replace(' ', '')}")
        u.pick_state(page, "xc", "Uttar Pradesh")
        check(f"{w} UP: no state rank box", top(page, "xc-state-rank") is None)
    except Exception as e:
        check("order flow crashed", False, str(e)[:300]); shot(page, f"{w}_order_crash")
    ctx.close()


def compare_flow(b, w=340, h=720):
    ctx = u.ctx_for(b, w, h, "NEET"); page = ctx.new_page()
    try:
        u.open_rank(page); u.tool(page, "compare")
        u.pick_state(page, "xcmp", "Uttar Pradesh")
        if tid(page, "xcmp-cat-GEN").count():
            tid(page, "xcmp-cat-GEN").click(); page.wait_for_timeout(300)
        for q, ttl in (("S N Medical", "S N Medical College, Agra"), ("King George", "King George Medical University, Lucknow"), ("AIIMS, New", "AIIMS, New Delhi")):
            tid(page, "xcmp-add").click(); page.wait_for_timeout(600)
            u.pick_college(page, "xcmp-sheet", q, ttl)
            if page.locator('[data-testid="xcmp-sheet"]:visible').count():
                page.keyboard.press("Escape"); page.wait_for_timeout(500)
        tid(page, "xcmp-table").wait_for(timeout=30000); page.wait_for_timeout(1500)
        form = page.evaluate(CLIP_JS, "xcmp-form")
        print("   form:", form)
        check(f"{w} compare form: picked college names not truncated", form and not form["bad"], str(form and form["bad"]))
        for i in range(3):
            p = page.evaluate(CLIP_JS, f"xcmp-path-{i}")
            print(f"   path {i}:", p)
            check(f"{w} compare path-{i} wraps fully", p and not p["bad"], str(p))
        hd = page.evaluate(CLIP_JS, "xcmp-row-head")
        print("   head:", hd)
        check(f"{w} compare head names wrap fully", hd and not hd["bad"], str(hd and hd["bad"]))
        tb = page.evaluate(CLIP_JS, "xcmp-table")
        check(f"{w} compare table fits width", tb and tb["right"] <= w + 1, str(tb and (tb["w"], tb["right"])))
        tid(page, "xcmp-table").scroll_into_view_if_needed(); shot(page, f"{w}_compare_table")
        page.mouse.wheel(0, 400); page.wait_for_timeout(400); shot(page, f"{w}_compare_table2")
    except Exception as e:
        check("compare flow crashed", False, str(e)[:300]); shot(page, f"{w}_compare_crash")
    ctx.close()


def search_flow(b, w=390, h=844):
    ctx = u.ctx_for(b, w, h, "NEET"); page = ctx.new_page()
    try:
        u.open_rank(page); u.tool(page, "cutoff")
        tid(page, "xcut-pick").click(); page.wait_for_timeout(700)
        sheet = tid(page, "xcut-pick-sheet")
        for q, n in (("F.H.", 1), ("Era's", 1), ("Integral", 1), ("Lakhi Ram", 1), ("R. Ahmed", 1), ("Kheri", 1), ("Bijnor", 1), ("Bulandshahr", 1), ("Minority", 0), ("Dhanalakshmi Srinivasan", None)):
            sheet.locator("input").first.fill(q); page.wait_for_timeout(500)
            rows = [r for r in sheet_rows(page, "xcut-pick-sheet") if re.match(r"xcut-pick-sheet-\d+$", r[0])]
            print(f"   search '{q}':", [r[1] for r in rows])
            if n is not None:
                check(f"cutoff search '{q}' -> {n} result(s)", len(rows) == n, str(len(rows)))
        sheet.locator("input").first.fill("Bijnor"); page.wait_for_timeout(500)
        page.locator('[data-testid^="xcut-pick-sheet-"]:visible').filter(has_text="Vidur").first.click(); page.wait_for_timeout(500)
        u.pick_state(page, "xcut", "Uttar Pradesh")
        tid(page, "xcut-list").wait_for(timeout=30000); page.wait_for_timeout(1200)
        t = tid(page, "xcut-list").inner_text().replace("\n", " | ")[:300]
        print("   Mahatma Vidur UP cut off:", t)
        check("Mahatma Vidur cut off shows UP state quota row", "UP state quota" in t, t[:150])
        shot(page, "search_vidur")
    except Exception as e:
        check("search flow crashed", False, str(e)[:300]); shot(page, "search_crash")
    ctx.close()


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        if what in ("state", "all"): state_flow(b)
        if what in ("order", "all"): order_flow(b, 390, 844); order_flow(b, 340, 720)
        if what in ("compare", "all"): compare_flow(b, 340, 720)
        if what in ("search", "all"): search_flow(b)
        b.close()
    print(f"RESULT {sum(u.res)}/{len(u.res)} passed")
