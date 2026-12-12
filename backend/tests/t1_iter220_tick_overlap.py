# T1 iteration 220: solo NEET round at WxH: per card grid/rows, option font size, options box width, mid-word breaks before AND after reveal,
# picture credit shown (author + licence, no 'Original:'), answer -> reveal -> next -> summary, exam colours. Guest only.
# + tick-vs-text overlap in 2x2 grid cells after reveal (t1_iter220_tick_overlap).
# Usage: python3 t1_iter220_ui_solo.py 340x720 botany:plant-kingdom 30
import asyncio, os, sys, json
from dotenv import load_dotenv
from playwright.async_api import async_playwright
load_dotenv("/app/frontend/.env"); BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
W, H = (int(x) for x in sys.argv[1].split("x")); TAB, CH = sys.argv[2].split(":"); N = int(sys.argv[3])
M = """() => { const q = s => document.querySelector(`[data-testid="${s}"]`);
  const broken = []; document.querySelectorAll('[data-testid^="rf-option-text-"]').forEach(el => { const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n;
    while ((n = w.nextNode())) { const re = /\\S+/g; let m; while ((m = re.exec(n.data))) { const r = document.createRange(); r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length);
      const tops = new Set([...r.getClientRects()].filter(x => x.width > 0).map(x => Math.round(x.top))); if (tops.size > 1) broken.push(m[0]); } } });
  const opts = [0,1,2,3].map(k => q(`rf-option-${k}`)).filter(Boolean); const t0 = q('rf-option-text-0'); const tt = t0 && (t0.querySelector('div[dir], span') || t0);
  const box = opts[0] ? opts[0].parentElement.getBoundingClientRect().width : 0; const cr = [...document.querySelectorAll('[data-testid^="rf-card-diagram-credit"]')][0];
  return { c: q('rf-card-counter')?.innerText, rows: new Set(opts.map(o => Math.round(o.getBoundingClientRect().top))).size, fs: tt ? getComputedStyle(tt).fontSize : null,
    box: Math.round(box), txtW: t0 ? Math.round(t0.getBoundingClientRect().width) : 0, broken, pic: !!q('rf-card-diagram-image'), fig: !!document.querySelector('[data-testid^="rf-card-diagram"],[data-testid^="rf-scientific-diagram"]'),
    tick: [0,1,2,3].map(k => { const o = q(`rf-option-${k}`); const t = q(`rf-option-text-${k}`); if (!o || !t) return 0; const ic = o.lastElementChild.querySelector('svg,div,span') ; if (!ic) return 0; const ib = ic.getBoundingClientRect(); if (!ib.width) return 0; const w = document.createTreeWalker(t, NodeFilter.SHOW_TEXT); let n, hit = 0; while ((n = w.nextNode())) for (let i = 0; i < n.data.length; i++) { const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + 1); const b = r.getBoundingClientRect(); if (b.width && b.right > ib.left + 1 && b.left < ib.right - 1 && b.bottom > ib.top + 1 && b.top < ib.bottom - 1) hit++; } return hit; }).reduce((a, b) => a + b, 0), credit: cr ? cr.innerText.replace(/\\s+/g, ' ').trim() : null, opts: opts.map(o => o.innerText.trim().slice(0, 24)) }; }"""
COLORS = """() => { const c = {}; document.querySelectorAll('*').forEach(e => { const s = getComputedStyle(e); [s.backgroundColor, s.color].forEach(v => { if (v && v !== 'rgba(0, 0, 0, 0)') c[v] = (c[v] || 0) + 1; }); }); return Object.entries(c).sort((a, b) => b[1] - a[1]).slice(0, 12); }"""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); page = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=3)
        errs = []; page.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await page.goto(BASE); await page.wait_for_timeout(5000)
        await page.click('[data-testid="wc-exam-neet"]', force=True); await page.wait_for_timeout(1200)
        await page.click('[data-testid="wc-class-11"]', force=True); await page.click('[data-testid="wc-choose-save"]', force=True); await page.wait_for_timeout(3000)
        await page.click('[data-testid="entry-quiz-card"]', force=True); await page.wait_for_timeout(5000)
        if await page.is_visible('[data-testid="rf-daily-popup-exit"]'): await page.click('[data-testid="rf-daily-popup-exit"]', force=True); await page.wait_for_timeout(600)
        print("LOBBY colours", await page.evaluate(COLORS))
        await page.click('[data-testid="rf-start-button"]', force=True); await page.wait_for_timeout(2000)
        await page.click(f'[data-testid="rf-scope-tab-{TAB}"]', force=True); await page.wait_for_timeout(800)
        await page.click(f'[data-testid="rf-scope-chapter-{CH}"]', force=True); await page.wait_for_timeout(300)
        await page.click('[data-testid="rf-scope-done"]', force=True); await page.wait_for_selector('[data-testid="rf-card"]', timeout=25000)
        stats = {"cards": 0, "fig": 0, "grid": 0, "rows": 0, "brokenPre": [], "brokenPost": [], "fs": {}, "box": set(), "txtW": set(), "noCredit": 0, "original": 0}
        shot = 0
        for n in range(N):
            await page.wait_for_timeout(1600); pre = await page.evaluate(M)
            await page.click('[data-testid="rf-option-1"]', force=True); await page.wait_for_timeout(700); post = await page.evaluate(M)
            stats["cards"] += 1
            if pre["fig"]:
                stats["fig"] += 1; g = pre["rows"] == 2; stats["grid" if g else "rows"] += 1
                key = ("grid" if g else "row") + "@" + str(pre["fs"]); stats["fs"][key] = stats["fs"].get(key, 0) + 1
                if g: stats["box"].add(pre["box"]); stats["txtW"].add(pre["txtW"])
                if pre["pic"] and not (pre["credit"] and "·" in pre["credit"]): stats["noCredit"] += 1; print("NO/ODD CREDIT", pre["c"], pre["credit"])
                if pre["credit"] and "Original:" in pre["credit"]: stats["original"] += 1
                if pre["broken"]: stats["brokenPre"].append((pre["c"], pre["broken"], pre["fs"]))
                if g and post["tick"]:
                    stats.setdefault("tickHits", []).append((post["c"], post["tick"], post["opts"]))
                    for k in range(4):
                        el = page.locator(f'[data-testid="rf-option-{k}"]')
                        await el.screenshot(path=f"/tmp/tick220_{os.getpid()}_{len(stats['tickHits'])}_{k}.png")
                if post["broken"]: stats["brokenPost"].append((post["c"], post["broken"], post["fs"]))
                long = [o for o in pre["opts"] if any(len(w) >= 11 for w in o.split())]
                if long: print(pre["c"], "grid" if g else "rows", pre["fs"], pre["opts"])
                if (pre["broken"] or long) and shot < 2: await page.screenshot(path=f"/tmp/s220_{W}_{CH[:6]}_{shot}.jpg", quality=40); shot += 1
            lab = await page.inner_text('[data-testid="rf-next-button"]'); await page.click('[data-testid="rf-next-button"]', force=True)
            if "Finish" in lab: break
        await page.wait_for_timeout(2500)
        ids = await page.evaluate("() => [...new Set([...document.querySelectorAll('[data-testid]')].map(e => e.dataset.testid).filter(t => /summary|result|score/.test(t)))].slice(0, 12)")
        print("END url", page.url, "summary ids", ids)
        await page.screenshot(path=f"/tmp/s220_{W}_{CH[:6]}_end.jpg", quality=40)
        stats["box"] = sorted(stats["box"]); stats["txtW"] = sorted(stats["txtW"])
        print("STATS", json.dumps(stats)); print("PAGE ERRORS", errs)
        await b.close()
asyncio.run(main())
