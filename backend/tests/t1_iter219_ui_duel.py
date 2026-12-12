# T1 iteration 219: + glyph-ink overlap (depth vs leading) of the verdict dot, a 3x clip of each covered card.
# T1 iteration 218: + verdict dot clip vs ScrollView viewport, label, post-reveal mid-word check.
# T1 iteration 217 (from 216): duel at 340x720 tight layout: options above duel-skip, floating verdict vs prompt overlap, chapter line hidden, credit 1 line, grid words not broken. NEET duel vs practice rival (picture-card grid) + JEE solo sprint regression and exam colours. Standalone Playwright.
# Usage: python3 tests/t1_iter215_ui_duel_jee.py neet-duel|jee 340x720 [chapter-slug,tab]
import asyncio
import os
import sys

from dotenv import load_dotenv
from playwright.async_api import async_playwright

load_dotenv("/app/frontend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
MODE = sys.argv[1] if len(sys.argv) > 1 else "neet-duel"
W, H = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "340x720").split("x"))
CH, TAB = (sys.argv[3] if len(sys.argv) > 3 else "body-fluids-and-circulation,zoology").split(",")

IDS = "() => [...new Set([...document.querySelectorAll('[data-testid]')].map(e => e.dataset.testid).filter(t => /^(duel|rf)-/.test(t) && !/option-text|letter-/.test(t)))].slice(0, 60)"
COLORS = """() => { const c = new Set(); document.querySelectorAll('*').forEach(e => { const s = getComputedStyle(e); [s.backgroundColor, s.color, s.borderTopColor].forEach(v => v && v !== 'rgba(0, 0, 0, 0)' && c.add(v)); }); return [...c].slice(0, 25); }"""
DUEL = """() => { const q = s => document.querySelector(`[data-testid="${s}"]`);
  const opts = [...document.querySelectorAll('[data-testid^="duel-option-"]')].filter(e => /^duel-option-\\d+$/.test(e.dataset.testid)).map(e => { const b = e.getBoundingClientRect(); return { t: e.innerText.trim().slice(0, 30), top: Math.round(b.top), bot: Math.round(b.bottom) }; });
  const sk = q('duel-skip'); const skipTop = sk ? Math.round(sk.getBoundingClientRect().top) : innerHeight; const im = q('duel-card-diagram-image'); const lic = q('duel-card-diagram-credit-licence');
  return { c: q('duel-card-counter')?.innerText, p: (q('duel-card-prompt')?.innerText || '').slice(0, 60), pic: !!q('duel-card-diagram-image') || !!q('duel-card-diagram'), credit: q('duel-card-diagram-credit')?.innerText?.slice(-40) || null,
    rows: new Set(opts.map(o => o.top)).size, below: opts.filter(o => o.bot > Math.min(innerHeight, skipTop) + 1).length, skipTop, picH: im ? Math.round(im.getBoundingClientRect().height) : 0, lic: lic ? lic.innerText : null, licBot: lic ? Math.round(lic.getBoundingClientRect().bottom) : null, opts: opts.map(o => o.t), verdict: !!q('duel-verdict'), pad: q('duel-card') ? getComputedStyle(q('duel-card')).paddingTop : null, fs: (() => { const p = q('duel-card-prompt'); const t = p && (p.querySelector('div[dir], span, div') || p); return t ? getComputedStyle(t).fontSize : null; })(), chap: (() => { const c = q('duel-card'); if (!c) return null; const ch = [...c.querySelectorAll('div')].find(e => e.children.length === 0 && e.innerText && e.innerText.trim() === (window.__ch || '')); return ch ? ch.innerText : null; })(), broken: (() => { const out = []; document.querySelectorAll('[data-testid^="duel-option-text-"]').forEach(el => { const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { const re = /\\S+/g; let m; while ((m = re.exec(n.data))) { const r = document.createRange(); r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length); const tops = new Set([...r.getClientRects()].filter(x => x.width > 0).map(x => Math.round(x.top))); if (tops.size > 1) out.push(m[0]); } } }); return out; })(), optFs: (() => { const e = document.querySelector('[data-testid="duel-option-text-0"]'); const t = e && (e.querySelector('div[dir], span') || e); return t ? getComputedStyle(t).fontSize : null; })(), credAuthorH: (() => { const c = q('duel-card-diagram-credit'); return c && c.firstElementChild ? Math.round(c.firstElementChild.getBoundingClientRect().height) : 0; })(), credLines: q('duel-card-diagram-credit') ? Math.round(q('duel-card-diagram-credit').getBoundingClientRect().height) : 0 }; }"""

VER = """() => { const q = s => document.querySelector(`[data-testid="${s}"]`); const v = q('duel-verdict'), p = q('duel-card-prompt'); if (!v || !p) return null;
  const vb = v.getBoundingClientRect(); let hit = 0, tot = 0, depth = 0; const pcs = getComputedStyle(p.querySelector('div,span') || p); const fsz = parseFloat(pcs.fontSize), lh = parseFloat(pcs.lineHeight) || fsz * 1.2; const w = document.createTreeWalker(p, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) { for (let i = 0; i < n.data.length; i++) { if (/\\s/.test(n.data[i])) continue; const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + 1); const b = r.getBoundingClientRect(); tot++; if (b.right > vb.left && b.left < vb.right && b.bottom > vb.top && b.top < vb.bottom) { hit++; depth = Math.max(depth, vb.bottom - b.top); }  } }
  const card = q('duel-card').getBoundingClientRect(); let sc = v.parentElement; while (sc && !(sc.scrollHeight > sc.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(sc).overflowY))) sc = sc.parentElement; const sb = sc ? sc.getBoundingClientRect() : { top: 0 }; const els = document.elementsFromPoint(vb.left + vb.width / 2, vb.top + 3); return { vb: [Math.round(vb.left), Math.round(vb.top), Math.round(vb.width), Math.round(vb.height)], txt: v.innerText, label: v.getAttribute('aria-label'), covered: hit, depth: Math.round(depth), fsz, lh, inkTopGap: Math.round(((lh - fsz) / 2 + fsz * 0.22) - depth), chars: tot, cardTop: Math.round(card.top), scrollTop: Math.round(sb.top), clipped: Math.round(Math.max(0, sb.top - vb.top)), topVisible: els.some(e => v.contains(e)) }; }"""


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        page = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=float(os.environ.get("DSF", "1")))
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)[:120]))
        await page.goto(BASE); await page.wait_for_timeout(5000)
        await page.click(f'[data-testid="wc-exam-{"jee" if MODE == "jee" else "neet"}"]', force=True); await page.wait_for_timeout(1200)
        await page.click('[data-testid="wc-class-11"]', force=True)
        await page.click('[data-testid="wc-choose-save"]', force=True); await page.wait_for_timeout(3000)
        await page.click('[data-testid="entry-quiz-card"]', force=True); await page.wait_for_timeout(5000)
        if await page.is_visible('[data-testid="rf-daily-popup-exit"]'):
            await page.click('[data-testid="rf-daily-popup-exit"]', force=True); await page.wait_for_timeout(600)
        await page.screenshot(path=f"/tmp/{MODE}_{W}_lobby.jpg", quality=40)
        print("LOBBY colours", await page.evaluate(COLORS))
        if MODE == "jee":
            await page.click('[data-testid="rf-start-button"]', force=True); await page.wait_for_timeout(2000)
            await page.click('[data-testid="rf-scope-tab-physics"]', force=True); await page.wait_for_timeout(800)
            await page.click('[data-testid="rf-scope-chapter-kinematics"]', force=True)
            await page.click('[data-testid="rf-scope-done"]', force=True)
            await page.wait_for_selector('[data-testid="rf-card"]', timeout=25000)
            pics = 0
            for n in range(8):
                await page.wait_for_timeout(1500)
                pics += await page.locator('[data-testid="rf-card-diagram-image"]').count()
                print(await page.inner_text('[data-testid="rf-card-counter"]'), (await page.inner_text('[data-testid="rf-card-prompt"]'))[:60])
                if n == 0: await page.screenshot(path=f"/tmp/jee_{W}_card.jpg", quality=40)
                await page.click('[data-testid="rf-option-0"]', force=True); await page.wait_for_timeout(600)
                await page.click('[data-testid="rf-next-button"]', force=True)
            print("JEE picture images seen", pics, "session exam", await page.inner_text('[data-testid="rf-session-exam"]') if await page.query_selector('[data-testid="rf-session-exam"]') else None)
        else:
            await page.click('[data-testid="rf-chapter-picker"]', force=True); await page.wait_for_timeout(1500)  # Quick Play sheet
            await page.click(f'[data-testid="rf-scope-tab-{TAB}"]', force=True); await page.wait_for_timeout(800)
            await page.click(f'[data-testid="rf-scope-chapter-{CH}"]', force=True); await page.wait_for_timeout(300)
            await page.click('[data-testid="rf-scope-play"]', force=True); await page.wait_for_timeout(4000)
            print("AFTER PLAY", page.url, await page.evaluate(IDS))
            for tid in ("duel-quick-match", "duel-play"):
                if await page.is_visible(f'[data-testid="{tid}"]'):
                    await page.click(f'[data-testid="{tid}"]', force=True); await page.wait_for_timeout(3000); print("clicked", tid)
            try:
                await page.wait_for_selector('[data-testid="duel-card"]', timeout=40000)
            except Exception:
                print("NO DUEL CARD", await page.evaluate(IDS)); await page.screenshot(path=f"/tmp/duel_{W}_nocard.jpg", quality=40)
            seen, pc, vers = set(), [], []
            for _ in range(60):
                await page.wait_for_timeout(1000)
                d = await page.evaluate(DUEL)
                if d["c"] and not d["c"].startswith("Card"): print("END", d["c"]); break
                if not d["c"] or d["c"] in seen or d["verdict"]:
                    continue
                await page.wait_for_timeout(2000); d = await page.evaluate(DUEL)
                if d["verdict"] or d["c"] in seen: continue
                seen.add(d["c"]); print({k: d[k] for k in ("c", "p", "pic", "rows", "below", "picH", "pad", "fs", "optFs", "credLines", "credAuthorH", "lic", "broken", "opts")})
                if d["pic"]: pc.append(d)
                if d["pic"] and len(pc) <= 3: await page.screenshot(path=f"/tmp/duel217_{W}_{len(pc)}.jpg", quality=40)
                await page.click('[data-testid="duel-option-0"]', force=True)
                for _ in range(6):
                    await page.wait_for_timeout(150)
                    v = await page.evaluate(VER)
                    if v:
                        await page.wait_for_timeout(350); v = await page.evaluate(VER) or v
                        if v["covered"] and sum(1 for x in vers if x["covered"]) < 4:
                            await page.screenshot(path=f"/tmp/duel219_{W}_cover{len(vers)}.png", clip={"x": max(0, v["vb"][0] - 150), "y": max(0, v["vb"][1] - 10), "width": 190, "height": 80})
                        v["pic"] = d["pic"]; d2 = await page.evaluate(DUEL); v["brokenAfter"] = d2["broken"]; vers.append(v); print("   VERDICT", v)
                        if d["pic"] and len([x for x in vers if x["pic"]]) == 1: await page.screenshot(path=f"/tmp/duel217_{W}_verdict.jpg", quality=40)
                        break
            print("verdict covering prompt chars on picture cards:", [(x["covered"], x["chars"]) for x in vers if x["pic"]]); print("verdict sizes:", sorted({tuple(x["vb"][2:]) for x in vers}))
            print("verdict clipped/topHidden:", [(x["clipped"], x["topVisible"]) for x in vers if x["pic"] and (x["clipped"] or not x["topVisible"])], "labels", sorted({x["label"] for x in vers}))
            print("broken after reveal:", [x["brokenAfter"] for x in vers if x["brokenAfter"]])
            print("broken words:", [(x["c"], x["broken"]) for x in pc if x["broken"]])
            print("cred author heights:", sorted({x["credAuthorH"] for x in pc}), "lic shown", sum(1 for x in pc if x["lic"]), "/", len(pc))
            print("grid cards", sum(1 for x in pc if x["rows"] == 2), "grid fit", sum(1 for x in pc if x["rows"] == 2 and not x["below"]))
            print("duel cards", len(seen), "picture cards", len(pc), "fit", sum(1 for x in pc if not x["below"]))
            await page.screenshot(path=f"/tmp/duel_{W}_end.jpg", quality=40)
        print("PAGE ERRORS", errs)
        await b.close()


asyncio.run(main())
