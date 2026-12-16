"""Phase 60 figure speed gate (Q-571) + the Phase 59 swipe / memory / a11y numbers on the pilot chapter.
Q-571: ms from release to the new top card's figure fully shown (its <img> complete with pixels), 30 swipes, p95.
On a PRODUCTION web export (npx expo export -p web), served locally; low-end Android profile: 4x CPU, 360x740, touch.
- Q-560: 30 touch swipes on the Wit Card deck (Laws of Motion, JEE): 9 right (next), 9 left (previous), 12 more right/left.
  Per swipe: dropped frames (rAF gaps from touch start to 60 ms after it settled) and ms from release to settled: the
  old card's flight is over (its layer is gone) and the new card is the centred top card. commit_ms: release -> n/N.
- Q-563: JS heap after GC, before and after 100 swipes.
- Q-564: every button in the viewer, the Power sheet and the subject's Important row: >= 44x44 and a label.
    /root/.qa/bin/python /app/memory/product/phase59/proof/perf59.py EXPORT_DIR"""
import asyncio, json, statistics, sys
from pathlib import Path
from playwright.async_api import async_playwright
sys.path.insert(0, "/app/backend")
from features.colleges.qa import CHROME, serve  # noqa: E402

EXPORT = sys.argv[1]
OUT = Path(__file__).parent / "perf60.json"
BASE = serve(EXPORT)
W, H = 360, 740
CH = "jee-phy-11-laws-of-motion"

RECORDER = """() => {
  window.__f = []; const loop = (t) => { window.__f.push(t); requestAnimationFrame(loop); }; requestAnimationFrame(loop);
  window.__chg = [];
  const el = () => document.querySelector('[data-testid=witcard-count]');
  new MutationObserver(() => window.__chg.push([performance.now(), el()?.textContent, !!document.querySelector('[data-testid=witcard-leaving]')])).observe(document.querySelector('[data-testid=witcard-deck]'), { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ['data-testid'] });
}"""

A11Y = """(scope) => {
  const bad = [], seen = [];
  document.querySelectorAll('[role=button], button, [role=switch], [role=togglebutton], [aria-pressed]').forEach((e) => {
    const r = e.getBoundingClientRect(); if (!r.width || !r.height) return;
    if (scope && !e.closest(scope)) return;
    const id = e.getAttribute('data-testid') || e.textContent.slice(0, 20);
    const label = e.getAttribute('aria-label') || e.textContent.trim();
    seen.push(id);
    if (r.width < 44 - 0.5 || r.height < 44 - 0.5) bad.push(`${id} ${Math.round(r.width)}x${Math.round(r.height)}`);
    if (!label) bad.push(`${id} no label`);
  });
  return { seen, bad };
}"""


async def swipe(cdp, page, dx):
    y = H * 0.45
    x0 = W / 2 - dx / 2
    t0 = await page.evaluate("() => performance.now()")
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x0, "y": y}]})
    for s in range(1, 9):
        await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x0 + dx * s / 8, "y": y}]})
        await asyncio.sleep(0.016)
    rel = await page.evaluate("() => performance.now()")
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    return t0, rel


async def main():
    res = {}
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H}, has_touch=True, is_mobile=True)
        page = await ctx.new_page()
        await page.goto(BASE + "/choose")
        await page.wait_for_function("document.querySelector('#root') && document.querySelector('#root').innerText.trim().length > 20", timeout=120000)
        await page.evaluate("() => localStorage.setItem('witcards.exam', JSON.stringify('JEE'))")
        await page.goto(BASE + f"/cards/{CH}")
        await page.get_by_test_id("witcard-deck").wait_for(timeout=120000)
        await page.wait_for_timeout(1500)
        for _ in range(11):
            await page.keyboard.press("ArrowLeft"); await page.wait_for_timeout(250)
        cdp = await ctx.new_cdp_session(page)
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
        await page.wait_for_timeout(800)
        # Q-560
        await page.evaluate(RECORDER)
        plan = [1] * 9 + [-1] * 9 + [1] * 6 + [-1] * 6
        rows = []
        for d in plan:
            before = await page.get_by_test_id("witcard-count").inner_text()
            n0 = await page.evaluate("() => window.__chg.length")
            t0, rel = await swipe(cdp, page, 200 * d)
            for _ in range(60):
                await page.wait_for_timeout(25)
                chg = await page.evaluate("(n0) => window.__chg.slice(n0)", n0)
                done = [c for c in chg if c[1] and c[1] != before]
                if done: break
            shown = None
            for _ in range(80):  # Q-571: the new top card's figure is fully shown
                ok_img = await page.evaluate("() => { const t = document.querySelector('[data-testid=witcard-top] [data-testid=witcard-figure-image] img'); return !!(t && t.complete && t.naturalWidth > 0); }")
                if ok_img:
                    shown = await page.evaluate("() => performance.now()"); break
                await page.wait_for_timeout(10)
            for _ in range(40):  # settled: the old card's flight is over (its layer gone) and the new card is centred
                chg = await page.evaluate("(n0) => window.__chg.slice(n0)", n0)
                if done and [c for c in chg if c[0] > done[0][0] and not c[2]]: break
                await page.wait_for_timeout(25)
            await page.wait_for_timeout(150)
            if not done:
                rows.append({"dir": d, "changed": False}); continue
            t_set = done[0][0]
            flown = [c for c in chg if c[0] > t_set and not c[2]]
            t_full = flown[0][0] if flown else None
            fr = await page.evaluate("([a, b]) => window.__f.filter((t) => t >= a && t <= b)", [t0, (t_full or t_set) + 60])
            gaps = [y - x for x, y in zip(fr, fr[1:])]
            rows.append({"dir": d, "changed": True, "commit_ms": round(t_set - rel), "figure_ms": round(shown - rel) if shown else None, "settle_ms": round((t_full or 1e9) - rel), "over_16_7": sum(1 for g in gaps if g > 16.7 * 1.5),
                         "dropped": sum(max(0, round(g / 16.67) - 1) for g in gaps), "max_gap": round(max(gaps or [0]), 1)})
        ok = [r for r in rows if r["changed"]]
        st = sorted(r["settle_ms"] for r in ok)
        res["commit_p50"] = statistics.median(r["commit_ms"] for r in ok)
        fg = sorted(r["figure_ms"] for r in ok if r["figure_ms"] is not None)
        res["Q-571"] = {"swipes": len(ok), "with_figure": len(fg), "p50": statistics.median(fg) if fg else None, "p95": fg[max(0, int(len(fg) * 0.95) - 1)] if fg else None, "max": fg[-1] if fg else None}
        dr = sorted(r["dropped"] for r in ok)
        res["Q-560"] = {"swipes": len(rows), "changed": len(ok), "settle_p50": statistics.median(st), "settle_p95": st[int(len(st) * 0.95) - 1],
                        "settle_max": st[-1], "dropped_p95": dr[int(len(dr) * 0.95) - 1], "dropped_max": dr[-1], "rows": rows}
        # Q-563
        await cdp.send("HeapProfiler.enable")
        await cdp.send("HeapProfiler.collectGarbage")
        h0 = (await cdp.send("Runtime.getHeapUsage"))["usedSize"]
        for i in range(100):
            d = 1 if (i // 9) % 2 == 0 else -1
            await swipe(cdp, page, 200 * d)
            await page.wait_for_timeout(330)
        await page.wait_for_timeout(1000)
        await cdp.send("HeapProfiler.collectGarbage")
        h1 = (await cdp.send("Runtime.getHeapUsage"))["usedSize"]
        mounted = await page.evaluate("() => document.querySelectorAll('[data-testid=witcard-face], [data-testid=witcard-face-behind]').length")
        res["Q-563"] = {"heap_before_mb": round(h0 / 2**20, 2), "heap_after_mb": round(h1 / 2**20, 2), "growth_mb": round((h1 - h0) / 2**20, 2), "cards_mounted": mounted}
        # Q-564
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 1})
        viewer = await page.evaluate(A11Y, "[data-testid=cards-page]")
        await page.get_by_test_id("witcard-power").click()
        await page.get_by_test_id("power-sheet").wait_for()
        await page.wait_for_timeout(600)
        sheet = await page.evaluate(A11Y, "[data-testid=power-sheet]")
        await page.get_by_test_id("power-sheet-close").click()
        await page.goto(BASE + "/subject/physics")
        await page.get_by_test_id("subject-important-open").wait_for(timeout=60000)
        await page.wait_for_timeout(800)
        imp = await page.evaluate(A11Y, "[data-testid=subject-important-open]")
        imp_self = await page.evaluate("() => { const e = document.querySelector('[data-testid=subject-important-open]'); const r = e.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height), e.getAttribute('aria-label')]; }")
        res["Q-564"] = {"viewer": viewer, "sheet": sheet, "important_row": imp_self, "bad": viewer["bad"] + sheet["bad"] + ([] if imp_self[1] >= 44 and imp_self[2] else ["important row"])}
        await b.close()
    OUT.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: ({kk: vv for kk, vv in v.items() if kk != "rows"} if isinstance(v, dict) else v) for k, v in res.items()}, indent=1)[:3000])

asyncio.run(main())
