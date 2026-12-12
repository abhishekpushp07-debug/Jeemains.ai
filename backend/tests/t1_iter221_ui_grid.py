# T1 iteration 221: grid letter slot / tick-cross check, solo (rf-) or duel (duel-) at WxH. Guest only.
# Per grid card: slot width + text rect before and after reveal (no reflow), tick/cross replaces the letter, no slot/icon over text chars,
# mid-word breaks pre/post, accessibility labels, correct/wrong border colours. Solo ends with summary.
# Usage: python3 t1_iter221_ui_grid.py solo 340x720 botany:plant-kingdom 30   |  python3 t1_iter221_ui_grid.py duel 340x720 botany:plant-kingdom
import asyncio, os, sys, json
from dotenv import load_dotenv
from playwright.async_api import async_playwright
load_dotenv("/app/frontend/.env"); BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
MODE = sys.argv[1]; W, H = (int(x) for x in sys.argv[2].split("x")); TAB, CH = sys.argv[3].split(":"); N = int(sys.argv[4]) if len(sys.argv) > 4 else 30
P = "rf" if MODE == "solo" else "duel"
M = """(P) => { const q = s => document.querySelector(`[data-testid="${s}"]`);
  const opts = [0,1,2,3].map(k => q(`${P}-option-${k}`)).filter(Boolean); if (!opts.length) return null;
  const R = b => [Math.round(b.left*10)/10, Math.round(b.top*10)/10, Math.round(b.width*10)/10, Math.round(b.height*10)/10];
  const broken = []; const per = opts.map((o, k) => { const t = q(`${P}-option-text-${k}`); const slot = o.firstElementChild; const sb = slot.getBoundingClientRect();
    let hit = 0; const w = document.createTreeWalker(t, NodeFilter.SHOW_TEXT); let n; const icons = [...slot.querySelectorAll('*')].map(e => e.getBoundingClientRect()).filter(b => b.width);
    const iconBoxes = icons.length ? icons : [sb];
    while ((n = w.nextNode())) { for (let i = 0; i < n.data.length; i++) { if (/\\s/.test(n.data[i])) continue; const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + 1); const b = r.getBoundingClientRect();
        if (b.width && iconBoxes.some(ib => b.right > ib.left + 0.5 && b.left < ib.right - 0.5 && b.bottom > ib.top + 0.5 && b.top < ib.bottom - 0.5)) hit++; }
      const re = /\\S+/g; let m; while ((m = re.exec(n.data))) { const r = document.createRange(); r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length); const tops = new Set([...r.getClientRects()].filter(x => x.width > 0).map(x => Math.round(x.top))); if (tops.size > 1) broken.push(m[0]); } }
    const tb0 = t.getBoundingClientRect(); const ob = o.getBoundingClientRect(); const tb = { left: tb0.left - ob.left, top: tb0.top - ob.top, width: tb0.width, height: tb0.height }; const sb2 = { left: sb.left - ob.left, top: 0, width: sb.width, height: 0 }; const optH = Math.round(ob.height); const glyph = (slot.innerText || '').trim();
    return { slotW: Math.round(sb.width*10)/10, slot: R(sb2), optH, text: R(tb), glyph, isLetter: /^[ABCD]$/.test(glyph), hit, label: o.getAttribute('aria-label') || '', border: getComputedStyle(o).borderTopColor, tail: o.lastElementChild === slot ? 'slot-last' : (o.children.length) }; });
  const credit = [...document.querySelectorAll(`[data-testid^="${P}-card-diagram-credit"]`)][0];
  return { c: q(`${P}-card-counter`)?.innerText, rows: new Set(opts.map(o => Math.round(o.getBoundingClientRect().top))).size, box: Math.round(opts[0].parentElement.getBoundingClientRect().width), per, broken,
    fs: (() => { const t = q(`${P}-option-text-0`); const e = t && (t.querySelector('div[dir], span') || t); return e ? getComputedStyle(e).fontSize : null; })(),
    fig: !!document.querySelector(`[data-testid^="${P}-card-diagram"],[data-testid^="rf-scientific-diagram"]`), credit: credit ? credit.innerText.replace(/\\s+/g, ' ').trim() : null, verdict: !!q('duel-verdict') }; }"""
S = {"cards": 0, "grid": 0, "rows": 0, "fs": {}, "box": set(), "txtW": set(), "slotW": set(), "reflow": [], "iconHit": [], "brokenPre": [], "brokenPost": [], "tickNotInSlot": [], "labelBad": [], "colourBad": [], "noCredit": 0, "rowsTickHit": []}
def check(pre, post, pick):
    g = pre["rows"] == 2 and len(pre["per"]) == 4
    S["grid" if g else "rows"] += 1; S["fs"][("grid" if g else "row") + "@" + str(pre["fs"])] = S["fs"].get(("grid" if g else "row") + "@" + str(pre["fs"]), 0) + 1
    if pre["broken"]: S["brokenPre"].append((pre["c"], pre["broken"]))
    if post["broken"]: S["brokenPost"].append((post["c"], post["broken"]))
    if pre["fig"] and pre["credit"] is not None and "·" not in pre["credit"]: S["noCredit"] += 1
    if any(x["hit"] for x in post["per"]): (S["iconHit"] if g else S["rowsTickHit"]).append((post["c"], [x["hit"] for x in post["per"]]))
    if not g: return
    S["box"].add(pre["box"]); S["txtW"].add(pre["per"][0]["text"][2])
    for k in range(4):
        a, b = pre["per"][k], post["per"][k]; S["slotW"].add((a["slotW"], b["slotW"]))
        if a["slot"] != b["slot"] or a["text"] != b["text"] or a["optH"] != b["optH"]: S["reflow"].append((pre["c"], k, a["slot"], b["slot"], a["text"], b["text"]))
        if not a["isLetter"]: S["tickNotInSlot"].append((pre["c"], k, "pre-not-letter", a["glyph"]))
    correct = [k for k in range(4) if "correct answer" in post["per"][k]["label"]]
    wrong = [k for k in range(4) if "your choice, incorrect" in post["per"][k]["label"]]
    icon_k = [k for k in range(4) if not post["per"][k]["isLetter"]]
    exp = sorted(set(correct + wrong))
    if len(correct) != 1 or (wrong and wrong != [pick]) or (not wrong and correct != [pick] and MODE == "solo"): S["labelBad"].append((post["c"], correct, wrong, pick))
    if icon_k != exp: S["tickNotInSlot"].append((post["c"], "icons", icon_k, "labels", exp))
    for k in correct:
        if post["per"][k]["border"] == pre["per"][k]["border"]: S["colourBad"].append((post["c"], k, "correct border unchanged", post["per"][k]["border"]))
    for k in wrong:
        if post["per"][k]["border"] == pre["per"][k]["border"] or post["per"][k]["border"] == post["per"][correct[0]]["border"] if correct else False: S["colourBad"].append((post["c"], k, "wrong border", post["per"][k]["border"]))
    S.setdefault("borders", set()).update({("ok", post["per"][k]["border"]) for k in correct} | {("bad", post["per"][k]["border"]) for k in wrong})
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); page = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        errs = []; page.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await page.goto(BASE); await page.wait_for_timeout(5000)
        await page.click('[data-testid="wc-exam-neet"]', force=True); await page.wait_for_timeout(1200)
        await page.click('[data-testid="wc-class-11"]', force=True); await page.click('[data-testid="wc-choose-save"]', force=True); await page.wait_for_timeout(3000)
        await page.click('[data-testid="entry-quiz-card"]', force=True); await page.wait_for_timeout(5000)
        if await page.is_visible('[data-testid="rf-daily-popup-exit"]'): await page.click('[data-testid="rf-daily-popup-exit"]', force=True); await page.wait_for_timeout(600)
        shots = 0
        if MODE == "solo":
            await page.click('[data-testid="rf-start-button"]', force=True); await page.wait_for_timeout(2000)
            await page.click(f'[data-testid="rf-scope-tab-{TAB}"]', force=True); await page.wait_for_timeout(800)
            await page.click(f'[data-testid="rf-scope-chapter-{CH}"]', force=True); await page.wait_for_timeout(300)
            await page.click('[data-testid="rf-scope-done"]', force=True); await page.wait_for_selector('[data-testid="rf-card"]', timeout=25000)
            for n in range(N):
                await page.wait_for_timeout(1500); pre = await page.evaluate(M, P); pick = n % 4
                await page.click(f'[data-testid="rf-option-{pick}"]', force=True); await page.wait_for_timeout(700); post = await page.evaluate(M, P)
                S["cards"] += 1; check(pre, post, pick)
                if pre["rows"] == 2 and shots < 3 and any(len(w) >= 9 for x in post["per"] for w in x["label"].split(",")[0].split()):
                    await page.locator('[data-testid="rf-option-0"]').locator('..').screenshot(path=f"/tmp/g221_{MODE}_{W}_{CH[:6]}_{shots}.png"); shots += 1
                lab = await page.inner_text('[data-testid="rf-next-button"]'); await page.click('[data-testid="rf-next-button"]', force=True)
                if "Finish" in lab: break
            await page.wait_for_timeout(2500)
            print("SUMMARY shown", await page.is_visible('[data-testid="rf-summary"]'), page.url)
        else:
            await page.click('[data-testid="rf-chapter-picker"]', force=True); await page.wait_for_timeout(1500)
            await page.click(f'[data-testid="rf-scope-tab-{TAB}"]', force=True); await page.wait_for_timeout(800)
            await page.click(f'[data-testid="rf-scope-chapter-{CH}"]', force=True); await page.wait_for_timeout(300)
            await page.click('[data-testid="rf-scope-play"]', force=True); await page.wait_for_timeout(4000)
            for tid in ("duel-quick-match", "duel-play"):
                if await page.is_visible(f'[data-testid="{tid}"]'): await page.click(f'[data-testid="{tid}"]', force=True); await page.wait_for_timeout(3000)
            await page.wait_for_selector('[data-testid="duel-card"]', timeout=40000); seen = set()
            for _ in range(90):
                await page.wait_for_timeout(800); d = await page.evaluate(M, P)
                if not d or not d["c"] or d["c"] in seen or d["verdict"]:
                    if d is None and await page.query_selector('[data-testid="duel-card"]') is None and seen: break
                    continue
                await page.wait_for_timeout(1200); pre = await page.evaluate(M, P)
                if not pre or pre["verdict"]: continue
                seen.add(pre["c"]); pick = len(seen) % 4
                await page.click(f'[data-testid="duel-option-{pick}"]', force=True)
                post = None
                for _ in range(12):
                    await page.wait_for_timeout(250); x = await page.evaluate(M, P)
                    if x and x["verdict"]: await page.wait_for_timeout(300); post = await page.evaluate(M, P); break
                if post and post["c"] == pre["c"]:
                    S["cards"] += 1; check(pre, post, pick)
                    if pre["rows"] == 2 and shots < 2: await page.locator('[data-testid="duel-option-0"]').locator('..').screenshot(path=f"/tmp/g221_duel_{W}_{shots}.png"); shots += 1
            print("duel cards seen", len(seen))
        for k in ("box", "txtW", "slotW"): S[k] = sorted(S[k])
        if "borders" in S: S["borders"] = sorted(S["borders"])
        print("STATS", json.dumps({k: ({"n": len(v), "first": v[:4]} if isinstance(v, list) and k not in ("box", "txtW", "slotW", "borders") else v) for k, v in S.items()})); print("PAGE ERRORS", errs)
        await b.close()
asyncio.run(main())
