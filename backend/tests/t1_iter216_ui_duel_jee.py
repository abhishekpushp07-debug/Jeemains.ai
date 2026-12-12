# T1 iteration 216 (from 215): options vs duel-skip bar + picture height. NEET duel vs practice rival (picture-card grid) + JEE solo sprint regression and exam colours. Standalone Playwright.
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
    rows: new Set(opts.map(o => o.top)).size, below: opts.filter(o => o.bot > Math.min(innerHeight, skipTop) + 1).length, skipTop, picH: im ? Math.round(im.getBoundingClientRect().height) : 0, lic: lic ? lic.innerText : null, licBot: lic ? Math.round(lic.getBoundingClientRect().bottom) : null, opts: opts.map(o => o.t), verdict: !!q('duel-verdict'), pad: q('duel-card') ? getComputedStyle(q('duel-card')).paddingTop : null, fs: (() => { const p = q('duel-card-prompt'); const t = p && (p.querySelector('div[dir], span, div') || p); return t ? getComputedStyle(t).fontSize : null; })(), credLines: q('duel-card-diagram-credit') ? Math.round(q('duel-card-diagram-credit').getBoundingClientRect().height) : 0 }; }"""


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        page = await b.new_page(viewport={"width": W, "height": H})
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
            seen, pc = set(), []
            for _ in range(40):
                await page.wait_for_timeout(1200)
                d = await page.evaluate(DUEL)
                if d["verdict"]: print("VERDICT shown"); break
                if not d["c"] or d["c"] in seen:
                    continue
                await page.wait_for_timeout(2300); d = await page.evaluate(DUEL)  # let the card's fade-in and picture settle
                if d["verdict"]: print("VERDICT shown"); break
                seen.add(d["c"]); print(d)
                if d["pic"]: pc.append(d)
                if d["pic"] and len(seen) <= 10: await page.screenshot(path=f"/tmp/duel216_{W}_{len(seen)}.jpg", quality=40)
                await page.click('[data-testid="duel-option-0"]', force=True)
            print("duel cards", len(seen), "picture cards", len(pc), "fit", sum(1 for x in pc if not x["below"]))
            await page.screenshot(path=f"/tmp/duel_{W}_end.jpg", quality=40)
        print("PAGE ERRORS", errs)
        await b.close()


asyncio.run(main())
