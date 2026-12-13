# T1 iteration 227 (from 226): + explanation junk check, 'Context' title check, molecular-model black-block pixel check. Was 226 (from 217): NEET Physics/Chemistry pictures; class via CLS env (11/12); + picture/prompt/options overlap check; + zoom open/close once. Was 217: + grid word-break (mid-word) + option font size check; + licence line (-credit-licence) visible on every picture card; retest of NEET Biology picture cards (2x2 grid for short options, credit line, titles/options case) as a guest.
# Usage: python3 tests/t1_iter214_ui_pictures.py 340x720 botany:plant-kingdom[,zoology:human-reproduction] [cards] [shot-prefix]
import asyncio
import json
import os
import re
import sys

from dotenv import load_dotenv
from playwright.async_api import async_playwright

load_dotenv("/app/frontend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
W, H = (int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else "390x844").split("x"))
SCOPES = [s.split(":") for s in (sys.argv[2] if len(sys.argv) > 2 else "botany:plant-kingdom").split(",")]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 30
SHOT = sys.argv[4] if len(sys.argv) > 4 else ""
ACRO = {"DNA", "RNA", "ATP", "ADP", "NADP", "NADPH", "AV", "SA", "FSH", "LH", "HCG", "GNRH", "ABO", "RBC", "WBC", "II", "III", "IV", "VI", "VII", "XY", "XX", "PSI", "PSII", "MRNA", "TRNA"}

PROBE = """() => {
  const q = s => document.querySelector(`[data-testid="${s}"]`), t = s => q(s)?.innerText || null;
  const ie = q('rf-card-diagram-image'); const im = ie && (ie.tagName === 'IMG' ? ie : ie.querySelector('img'));
  const cr = q('rf-card-diagram-credit'); const li = q('rf-card-diagram-credit-licence');
  const lb = li && li.getBoundingClientRect(); const author = cr && cr.firstElementChild;
  const bar = [q('rf-skip-button'), q('rf-next-button')].filter(Boolean).map(e => e.getBoundingClientRect().top).filter(x => x > 0);
  const barTop = Math.min(window.innerHeight, ...bar);
  const opts = [...document.querySelectorAll('[data-testid^="rf-option-"]')].filter(e => /^rf-option-\\d+$/.test(e.dataset.testid))
    .map(e => { const b = e.getBoundingClientRect(); return { t: (q('rf-option-text-' + e.dataset.testid.slice(10))?.innerText || e.innerText).trim(), top: Math.round(b.top), bot: Math.round(b.bottom), h: Math.round(b.height), w: Math.round(b.width) }; });
  let fs = null, lines = null;
  if (cr) { const cs = getComputedStyle(cr); fs = cs.fontSize; lines = Math.round(cr.getBoundingClientRect().height / parseFloat(cs.lineHeight || (parseFloat(cs.fontSize) * 1.3))); }
  const R = e => e && e.getBoundingClientRect(); const dg = R(q('rf-card-diagram')), pr = R(q('rf-card-prompt'));
  const o0 = R(q('rf-option-0')); const ov = (a, b) => !!(a && b && a.bottom > b.top + 1 && b.bottom > a.top + 1 && a.right > b.left + 1 && b.right > a.left + 1);
  const overlap = dg ? (ov(dg, pr) ? 'diagram/prompt ' : '') + (ov(dg, o0) ? 'diagram/option0' : '') : '';
  return { overlap, ctxOrder: dg && pr ? (dg.top < pr.top ? 'picture-above' : 'picture-below') : null, c: t('rf-card-counter'), p: t('rf-card-prompt') || '', diag: !!q('rf-card-diagram'), title: t('rf-card-diagram-title'),
    target: t('rf-card-diagram-target'), ok: im ? im.complete && im.naturalWidth > 0 : null, retry: !!q('rf-card-diagram-retry'), credit: cr ? cr.innerText : null,
    clip: cr ? cr.scrollHeight > cr.clientHeight + 1 : null, fs, lines, opts, rows: new Set(opts.map(o => o.top)).size,
    below: opts.filter(o => o.bot > barTop + 1).length, barTop: Math.round(barTop), scrollTop: q('rf-card-scroll')?.scrollTop ?? null,
    docW: document.documentElement.scrollWidth, lic: li ? li.innerText : null, licH: lb ? Math.round(lb.height) : 0, licTop: lb ? Math.round(lb.bottom) : null,
    licClip: li ? li.scrollWidth > li.clientWidth + 1 : null, authClip: author && author !== li ? author.scrollHeight > author.clientHeight + 1 : null, vh: window.innerHeight, optFs: (() => { const e = q('rf-option-text-0'); const t = e && (e.querySelector('div[dir], span') || e); return t ? getComputedStyle(t).fontSize : null; })(), broken: (() => { const out = []; document.querySelectorAll('[data-testid^="rf-option-text-"]').forEach(el => { const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { const re = /\\S+/g; let m; while ((m = re.exec(n.data))) { const r = document.createRange(); r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length); const tops = new Set([...r.getClientRects()].filter(x => x.width > 0).map(x => Math.round(x.top))); if (tops.size > 1) out.push(m[0]); } } }); return out; })() };
}"""


def caps(s):
    return [w for w in re.findall(r"[A-Za-z]{3,}", s or "") if w.isupper() and w.upper() not in ACRO]


async def main():
    issues, pics, stats = [], 0, {"grid_short": 0, "grid_fail": 0, "long_rows": 0}
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        page = await b.new_page(viewport={"width": W, "height": H})
        bad_pics = []
        page.on("response", lambda r: bad_pics.append((r.status, r.url[-60:])) if "/rf/pictures/" in r.url and r.status >= 400 else None)
        await page.goto(BASE)
        await page.wait_for_timeout(5000)
        await page.click('[data-testid="wc-exam-neet"]', force=True); await page.wait_for_timeout(1200)
        await page.click(f'[data-testid="wc-class-{os.environ.get("CLS", "12")}"]', force=True)
        await page.click('[data-testid="wc-choose-save"]', force=True); await page.wait_for_timeout(3000)
        await page.click('[data-testid="entry-quiz-card"]', force=True); await page.wait_for_timeout(5000)
        if await page.is_visible('[data-testid="rf-daily-popup-exit"]'):
            await page.click('[data-testid="rf-daily-popup-exit"]', force=True); await page.wait_for_timeout(600)
        await page.click('[data-testid="rf-start-button"]', force=True); await page.wait_for_timeout(2000)
        for tab, ch in SCOPES:
            await page.click(f'[data-testid="rf-scope-tab-{tab}"]', force=True); await page.wait_for_timeout(800)
            sel = f'[data-testid="rf-scope-chapter-{ch}"]'
            for _ in range(12):
                if await page.query_selector(sel): break
                await page.mouse.move(W // 2, H // 2); await page.mouse.wheel(0, 500); await page.wait_for_timeout(400)
            if await page.query_selector(sel): await page.locator(sel).scroll_into_view_if_needed()
            if not await page.query_selector(sel):
                ids = await page.evaluate("() => [...document.querySelectorAll('[data-testid^=\"rf-scope-chapter-\"]')].map(e => e.dataset.testid)")
                print("NO CHAPTER", ch, ids); await b.close(); return
            await page.click(sel, force=True); await page.wait_for_timeout(300)
        await page.click('[data-testid="rf-scope-done"]', force=True)
        await page.wait_for_selector('[data-testid="rf-card"]', timeout=25000)
        for n in range(N):
            await page.wait_for_timeout(2200)
            i = await page.evaluate(PROBE)
            o = [x["t"] for x in i["opts"]]
            short = bool(o) and all(len(x) <= 20 for x in o)
            if i["diag"]:
                pics += 1
                if short:
                    stats["grid_short"] += 1
                    if i["rows"] > 2 or i["below"]:
                        stats["grid_fail"] += 1; issues.append(f"{i['c']} short options not 2x2/visible rows={i['rows']} below={i['below']} {o}")
                else:
                    stats["long_rows"] += 1
                    if i["below"]:
                        issues.append(f"{i['c']} long options; {i['below']} option(s) below the bar {[len(x) for x in o]}")
                if not i["ok"]: issues.append(f"{i['c']} image not loaded")
                if i["retry"]: issues.append(f"{i['c']} RETRY shown")
                if not i["credit"] or "Wikimedia Commons" not in i["credit"] and "OpenStax" not in i["credit"]: issues.append(f"{i['c']} credit missing/odd: {i['credit']}")
                stats.setdefault("lic_ok", 0); stats.setdefault("lic_missing", 0); stats.setdefault("auth_cut", 0); stats.setdefault("lic_offscreen", 0)
                if i["lic"] and i["licH"] > 0 and not i["licClip"]: stats["lic_ok"] += 1
                else: stats["lic_missing"] += 1; issues.append(f"{i['c']} licence line missing/clipped: lic={i['lic']} h={i['licH']} clip={i['licClip']} credit={(i['credit'] or '')[:90]}")
                if i["lic"] and i["licTop"] and i["licTop"] > i["vh"]: stats["lic_offscreen"] += 1
                if i["authClip"]: stats["auth_cut"] += 1
                if re.search(r"No machine-readable|Derivative:", i["credit"] or ""): issues.append(f"{i['c']} raw credit: {i['credit'][:90]}")
                if re.search(r"menstrua|seagrass|transcription|skeletal muscle", i["title"] or "", re.I): print("   CONTEXT-TITLE", i["title"], "|", i["p"][:80])
                if re.search(r"\(\d{6,}\)|edit1|svg diagram|\d\d-20\d\d|\.(svg|jpg|png)", (i["title"] or ""), re.I): issues.append(f"{i['c']} raw title: {i['title']}")
            if i["overlap"]: issues.append(f"{i['c']} OVERLAP {i['overlap']}")
            if i["diag"] and not getattr(main, "zoomed", False):
                main.zoomed = True
                await page.click('[data-testid="rf-card-diagram-open"]', force=True); await page.wait_for_timeout(1200)
                zo = await page.is_visible('[data-testid="rf-card-diagram-big-close"]')
                if SHOT: await page.screenshot(path=f"/tmp/{SHOT}_zoom.jpg", quality=40, full_page=False)
                if zo: await page.click('[data-testid="rf-card-diagram-big-close"]', force=True); await page.wait_for_timeout(800)
                zc = not await page.is_visible('[data-testid="rf-card-diagram-big-close"]')
                print("ZOOM open", zo, "closed", zc)
                if not (zo and zc): issues.append(f"{i['c']} zoom open={zo} closed={zc}")
            if i["broken"]: issues.append(f"{i['c']} MID-WORD BREAK {i['broken']} fs={i['optFs']}")
            if caps(" ".join(o)) or caps(i["p"]): issues.append(f"{i['c']} ALL CAPS: {caps(' '.join(o) + ' ' + i['p'])}")
            if any("fig." in x.lower() for x in o) or "fig." in i["p"].lower(): issues.append(f"{i['c']} 'fig.' in card")
            if i["docW"] > W: issues.append(f"{i['c']} horizontal overflow {i['docW']}")
            if SHOT and i["diag"] and n < 40:
                await page.screenshot(path=f"/tmp/{SHOT}_{n}.jpg", quality=40, full_page=False)
            await page.click('[data-testid="rf-option-0"]', force=True); await page.wait_for_timeout(700)
            ex = await page.inner_text('[data-testid="rf-feedback-explanation"]') if await page.query_selector('[data-testid="rf-feedback-explanation"]') else ""
            if re.search(r"(?i:reprint|https?://|www\.)|FIGURE", ex): issues.append(f"{i['c']} JUNK explanation: {ex[:120]}")
            if (i["title"] or "").strip().lower() == "context" or re.search(r"\(PSF\)|CRUK|Pituiary", i["title"] or ""): issues.append(f"{i['c']} bad title {i['title']}")
            if i["diag"]:
                blk = await page.evaluate("""() => { const ie = document.querySelector('[data-testid="rf-card-diagram-image"]'); const im = ie && (ie.tagName === 'IMG' ? ie : ie.querySelector('img'));
                  if (!im || !im.naturalWidth) return null; const c = document.createElement('canvas'); c.width = 60; c.height = 60; const g = c.getContext('2d'); g.drawImage(im, 0, 0, 60, 60);
                  try { const d = g.getImageData(0, 0, 60, 60).data; let k = 0; for (let j = 0; j < d.length; j += 4) if (d[j] + d[j+1] + d[j+2] < 45) k++; return k / 3600; } catch (e) { return 'tainted'; } }""")
                if isinstance(blk, float) and blk > 0.25: issues.append(f"{i['c']} BLACK share {blk:.2f} title={i['title']}")
            if ex.strip().endswith("?"): issues.append(f"{i['c']} explanation is a question: {ex[:90]}")
            print(json.dumps({"c": i["c"], "pic": i["diag"], "p": i["p"][:70], "title": i["title"], "tgt": i["target"], "ok": i["ok"], "cr": i["credit"],
                              "fs": i["fs"], "ln": i["lines"], "opts": o, "rows": i["rows"], "below": i["below"], "ex": ex[:60], "lic": i["lic"], "authCut": i["authClip"], "optFs": i["optFs"], "broken": i["broken"], "order": i["ctxOrder"]}, ensure_ascii=False))
            label = await page.inner_text('[data-testid="rf-next-button"]')
            await page.click('[data-testid="rf-next-button"]', force=True)
            if "Finish" in label:
                break
        try:
            await page.wait_for_selector('[data-testid="rf-summary"]', timeout=20000)
            print("SUMMARY", (await page.inner_text('[data-testid="rf-summary-score"]')).replace("\n", " "))
        except Exception as e:
            print("NO SUMMARY (ok if round longer than N)", str(e)[:80])
        print("PICS", pics, "STATS", stats, "BAD_PIC_RESPONSES", bad_pics)
        print("ISSUES", len(issues)); [print(" -", x) for x in issues]
        await b.close()


asyncio.run(main())
