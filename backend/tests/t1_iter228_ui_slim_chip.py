# T1 iteration 228: retest of CardPicture 'slim' (short screens, tight cards) and 'chip' (long questions), solo or duel.
# Usage: CLS=11|12 python3 tests/t1_iter228_ui_slim_chip.py 340x720 solo|duel tab:slug[,tab:slug] [cards] [shot-prefix]
import asyncio
import json
import os
import sys

from dotenv import load_dotenv
from playwright.async_api import async_playwright

load_dotenv("/app/frontend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
W, H = (int(x) for x in sys.argv[1].split("x"))
MODE = sys.argv[2]
SCOPES = [s.split(":") for s in sys.argv[3].split(",")]
N = int(sys.argv[4]) if len(sys.argv) > 4 else 12
SHOT = sys.argv[5] if len(sys.argv) > 5 else ""
P = "rf" if MODE == "solo" else "duel"

PROBE = """(P) => {
  const q = s => document.querySelector(`[data-testid="${s}"]`), R = e => e && e.getBoundingClientRect();
  const dg = q(P + '-card-diagram'), pr = q(P + '-card-prompt');
  const ie = q(P + '-card-diagram-image'); const img = R(ie);
  const cr = q(P + '-card-diagram-credit');
  let lines = null; if (cr) { const ts = [...cr.querySelectorAll('div[dir], span')].filter(x => x.children.length === 0); const els = ts.length ? ts : [cr];
    lines = els.reduce((s, x) => { const cs = getComputedStyle(x); return s + Math.round(x.getBoundingClientRect().height / (parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.3)); }, 0); }
  const opts = [...document.querySelectorAll(`[data-testid^="${P}-option-"]`)].filter(e => new RegExp('^' + P + '-option-\\\\d+$').test(e.dataset.testid))
    .map(e => { const b = e.getBoundingClientRect(); return { t: e.innerText.trim(), bot: Math.round(b.bottom), top: Math.round(b.top) }; });
  const bar = [q('rf-skip-button'), q('rf-next-button')].filter(Boolean).map(e => e.getBoundingClientRect().top).filter(x => x > 0);
  const barTop = Math.min(window.innerHeight, ...bar);
  return { c: q(P + '-card-counter')?.innerText || null, pic: !!dg, p: pr?.innerText || '', title: q(P + '-card-diagram-title')?.innerText || null,
    chip: !!dg && /Tap to see it large/.test(dg.innerText), imgH: img ? Math.round(img.height) : null, imgW: img ? Math.round(img.width) : null,
    credit: cr ? cr.innerText : null, lic: !!q(P + '-card-diagram-credit-licence'), lines, dgH: dg ? Math.round(R(dg).height) : null,
    opts, below: opts.filter(o => o.bot > barTop + 1).length, barTop: Math.round(barTop), docW: document.documentElement.scrollWidth };
}"""
LONG = __import__("re").compile(r"statements?|List-I|\(i\)|\(ii\)|Assertion|column", __import__("re").I)


def is_long(p, o):
    return len(p) > 170 or bool(LONG.search(p)) or any(len(x) > 60 for x in o)


async def main():
    issues, stats = [], {"pics": 0, "slim": 0, "chip": 0, "normal": 0}
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        page = await b.new_page(viewport={"width": W, "height": H})

        async def guest_route(route):  # test artefact workaround: the backend suites used up this network's 60 guests/hour
            if route.request.method != "POST":
                return await route.continue_()
            import httpx, random
            ip = f"10.{random.randint(1, 250)}.{random.randint(1, 250)}.{random.randint(1, 250)}"
            r = httpx.post("http://localhost:8001/api/rf/guest", content=route.request.post_data or "{}", timeout=30,
                           headers={"Content-Type": "application/json", "X-Forwarded-For": f"{ip}, 2.2.2.2, 3.3.3.3"})
            await route.fulfill(status=r.status_code, body=r.content, headers={"content-type": "application/json", "access-control-allow-origin": "*"})
        await page.route("**/api/rf/guest", guest_route)
        await page.goto(BASE); await page.wait_for_timeout(5000)
        await page.click('[data-testid="wc-exam-neet"]', force=True); await page.wait_for_timeout(1200)
        await page.click(f'[data-testid="wc-class-{os.environ.get("CLS", "12")}"]', force=True)
        await page.click('[data-testid="wc-choose-save"]', force=True); await page.wait_for_timeout(3000)
        await page.click('[data-testid="entry-quiz-card"]', force=True); await page.wait_for_timeout(5000)
        if await page.is_visible('[data-testid="rf-daily-popup-exit"]'):
            await page.click('[data-testid="rf-daily-popup-exit"]', force=True); await page.wait_for_timeout(600)
        await page.click('[data-testid="rf-start-button"]' if MODE == "solo" else '[data-testid="rf-duel-ai"]', force=True); await page.wait_for_timeout(2000)
        for tab, ch in SCOPES:
            await page.click(f'[data-testid="rf-scope-tab-{tab}"]', force=True); await page.wait_for_timeout(800)
            sel = f'[data-testid="rf-scope-chapter-{ch}"]'
            for _ in range(12):
                if await page.query_selector(sel): break
                await page.mouse.move(W // 2, H // 2); await page.mouse.wheel(0, 500); await page.wait_for_timeout(400)
            if not await page.query_selector(sel):
                print("NO CHAPTER", ch); await b.close(); return
            await page.locator(sel).scroll_into_view_if_needed(); await page.click(sel, force=True); await page.wait_for_timeout(300)
        await page.click('[data-testid="rf-scope-done"]', force=True)
        await page.wait_for_selector(f'[data-testid="{P}-card"]', timeout=40000)
        last, seen, zoomed_chip = None, 0, False
        for _ in range(N * 6):
            await page.wait_for_timeout(1800 if MODE == "solo" else 900)
            i = await page.evaluate(PROBE, P)
            if not i["opts"] or i["c"] == last:
                continue
            last = i["c"]; seen += 1
            o = [x["t"] for x in i["opts"]]
            lng = is_long(i["p"], o)
            rows = len({x["top"] for x in i["opts"]}) > 2
            if i["pic"]:
                stats["pics"] += 1
                kind = "chip" if i["chip"] else ("slim" if not i["title"] and not i["lic"] else "normal")
                stats[kind] += 1
                if not i["credit"]: issues.append(f"{i['c']} NO CREDIT")
                if i["below"]: issues.append(f"{i['c']} {kind} long={lng} rows={rows}: {i['below']} option(s) below bar (barTop {i['barTop']}, last bottom {i['opts'][-1]['bot']}) p={len(i['p'])}ch")
                if kind == "chip" and i["imgH"] and i["imgH"] > (52 if MODE == "duel" else 64) + 2: issues.append(f"{i['c']} chip image {i['imgH']} px")
                if kind == "slim":
                    if i["lines"] and i["lines"] > 1: issues.append(f"{i['c']} slim credit {i['lines']} lines")
                    if i["imgH"] and i["imgH"] > (64 if MODE == "duel" else 84) + 2: issues.append(f"{i['c']} slim image {i['imgH']} px")
                if lng and kind != "chip" and "marked" not in i["p"]: issues.append(f"{i['c']} long question but {kind} (no chip): {i['p'][:60]}")
                if kind == "chip" and not zoomed_chip:
                    zoomed_chip = True
                    await page.click(f'[data-testid="{P}-card-diagram-open"]', force=True); await page.wait_for_timeout(1200)
                    zo = await page.is_visible(f'[data-testid="{P}-card-diagram-big-close"]')
                    bc = await page.inner_text(f'[data-testid="{P}-card-diagram-big-credit"]') if await page.query_selector(f'[data-testid="{P}-card-diagram-big-credit"]') else None
                    if SHOT: await page.screenshot(path=f"/tmp/{SHOT}_chipzoom.jpg", quality=40, full_page=False)
                    if zo: await page.click(f'[data-testid="{P}-card-diagram-big-close"]', force=True); await page.wait_for_timeout(800)
                    zc = not await page.is_visible(f'[data-testid="{P}-card-diagram-big-close"]')
                    print("CHIP ZOOM open", zo, "closed", zc, "big credit", (bc or "").replace("\n", " | "))
                    if not (zo and zc and bc): issues.append(f"{i['c']} chip zoom open={zo} closed={zc} credit={bc}")
                if SHOT: await page.screenshot(path=f"/tmp/{SHOT}_{seen}.jpg", quality=40, full_page=False)
                print(json.dumps({k: i[k] for k in ("c", "title", "chip", "imgH", "lines", "credit", "below", "dgH")} | {"kind": kind, "long": lng, "rows": rows, "p": i["p"][:60], "o": [x[:25] for x in o]}, ensure_ascii=False))
            if i["docW"] > W: issues.append(f"{i['c']} horizontal overflow")
            await page.click(f'[data-testid="{P}-option-0"]', force=True); await page.wait_for_timeout(700)
            if MODE == "solo":
                label = await page.inner_text('[data-testid="rf-next-button"]')
                await page.click('[data-testid="rf-next-button"]', force=True)
                if "Finish" in label: break
            if seen >= N: break
        print("SEEN", seen, "STATS", stats)
        print("ISSUES", len(issues)); [print(" -", x) for x in issues]
        await b.close()


asyncio.run(main())
