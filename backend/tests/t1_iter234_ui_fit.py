# T1 iteration 234 (copy of iter233): + context pictures show no letters (card + zoom), banned label text
# T1 iteration 233 (copy of iter232): retest of keyed CardPicture variants (fresh onLayout per card) + 13 px letter spacing / 0.48 gap circle cap.
# chip/link, lettered floor (124/140) without LABEL heading in slim, photo floor (112/130), option D vs bar, zoom, credit.
# Usage: CLS=11|12 python3 tests/t1_iter232_ui_fit.py 340x720 solo|duel tab:slug[,tab:slug] [cards] [shot-prefix]
import asyncio
import json
import os
import re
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
P = "duel" if MODE == "duel" else "rf"

PROBE = """(P) => {
  const q = s => document.querySelector(`[data-testid="${s}"]`), R = e => e && e.getBoundingClientRect();
  const dg = q(P + '-card-diagram'), pr = q(P + '-card-prompt'), ie = q(P + '-card-diagram-image'), cr = q(P + '-card-diagram-credit');
  const img = R(ie);
  let lines = null; if (cr) { const ts = [...cr.querySelectorAll('div[dir], span')].filter(x => x.children.length === 0); const els = ts.length ? ts : [cr];
    lines = els.reduce((s, x) => { const cs = getComputedStyle(x); return s + Math.round(x.getBoundingClientRect().height / (parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.3)); }, 0); }
  const opts = [...document.querySelectorAll(`[data-testid^="${P}-option-"]`)].filter(e => new RegExp('^' + P + '-option-\\\\d+$').test(e.dataset.testid))
    .map(e => { const b = e.getBoundingClientRect(); return { t: e.innerText.trim(), bot: Math.round(b.bottom), top: Math.round(b.top) }; });
  const bar = [q('rf-skip-button'), q('rf-next-button'), q('duel-skip')].filter(Boolean).map(e => e.getBoundingClientRect().top).filter(x => x > 0);
  const barTop = Math.min(window.innerHeight, ...bar);
  const crd = R(q(P + '-card'));
  const txt = dg ? dg.innerText : '';
  const kind = !dg ? null : /See the picture/.test(txt) && !ie ? 'link' : /Tap to see it large/.test(txt) ? 'chip'
    : (!q(P + '-card-diagram-title') && !q(P + '-card-diagram-credit-licence')) ? 'slim' : 'normal';
  let fit = 'nofiber', dtarget = null, dctx = null; if (dg) { const k = Object.keys(dg).find(x => x.startsWith('__reactFiber$')); let f = k && dg[k];
    while (f) { const mp = f.memoizedProps; if (mp && mp.diagram && 'fit' in mp) { const am = f.alternate && f.alternate.memoizedProps; fit = mp.fit === undefined ? (am && am.fit !== undefined ? am.fit : 'undef') : mp.fit; dtarget = mp.diagram.target || null; dctx = !!mp.diagram.context; break; } f = f.return; } }
  let cps = null; if (dg) { const k = Object.keys(dg).find(x => x.startsWith('__reactFiber$')); let f = k && dg[k];
    while (f) { const mp = f.memoizedProps; if (mp && 'minPic' in mp || (mp && 'room' in mp && mp.picture)) { const st = []; let h = f.memoizedState; while (h && st.length < 4) { st.push(h.memoizedState); h = h.next; }
      cps = { pid: mp.picture && mp.picture.id, room: mp.room, maxH: mp.maxH, minPic: mp.minPic, slim: !!mp.slim, w: st[0], panelH: st[2], paperH: st[3] }; break; } f = f.return; } }
  const drawn = [...document.querySelectorAll(`[data-testid^="${P}-card-diagram-letter-"]`)].map(e => e.dataset.testid.split('-').pop().toUpperCase());
  const im = ie && (ie.tagName === 'IMG' ? ie : ie.querySelector('img')); const src = im ? decodeURIComponent((im.currentSrc || im.src || '').split('/pictures/').pop().split('?')[0]) : null;
  return { src, cps, drawn, fit, dtarget, dctx, heading: q(P + '-card-diagram-target')?.innerText || null, c: q(P + '-card-counter')?.innerText || null, kind, p: pr?.innerText || '', target: dtarget,
    imgH: img ? Math.round(img.height) : null, imgW: img ? Math.round(img.width) : null, credit: cr ? cr.innerText : null, lines, dgH: dg ? Math.round(R(dg).height) : null,
    prH: pr ? Math.round(R(pr).height) : 0, cardTop: crd ? Math.round(crd.top) : 0, opts, below: opts.filter(o => o.bot > barTop + 1).length,
    barTop: Math.round(barTop), docW: document.documentElement.scrollWidth,
    ovl: (() => { const cs = [...document.querySelectorAll(`[data-testid="${P}-card-diagram-letters"] circle`)].map(c => { const b = c.getBoundingClientRect(); return { x: b.x + b.width / 2, y: b.y + b.height / 2, r: b.width / 2 }; });
      let n = 0, worst = 0; for (let a = 0; a < cs.length; a++) for (let z = a + 1; z < cs.length; z++) { const d = Math.hypot(cs[a].x - cs[z].x, cs[a].y - cs[z].y), o = cs[a].r + cs[z].r - d; if (o > 1) { n++; worst = Math.max(worst, o); } }
      return { circles: cs.length, r: cs.length ? Math.round(cs[0].r) : null, n, worst: Math.round(worst) }; })() };
}"""
BANNED = re.compile(r"Red Blood Cell with antigen|ATP Synthase subunits|Cytochrome Oxidase subunits|Cloacal Aperture|Unaffected Carrier|\bCO, enters|\bthe his bundle|^(AV valves close|semilunar valves (open|close)|direction of blood flow|affected 1 in 4 chance|2nd cycle|2 pyruvic acid|spongy|palisade|right bundle)$", re.M | re.I)
LONG = re.compile(r"\bList[- ]?(I|1)\b|\bstatements?\b|\(i\)|\(ii\)|\bAssertion\b|\bcolumn\b", re.I)


def is_long(p, o):
    return len(p) > 170 or bool(LONG.search(p)) or any(len(x) > 60 for x in o)


async def zoom_check(page, issues, c, kind, ctx=False):
    await page.click(f'[data-testid="{P}-card-diagram-open"]', force=True); await page.wait_for_timeout(1200)
    zo = await page.is_visible(f'[data-testid="{P}-card-diagram-big-close"]')
    bc = await page.inner_text(f'[data-testid="{P}-card-diagram-big-credit"]') if await page.query_selector(f'[data-testid="{P}-card-diagram-big-credit"]') else None
    bi = await page.is_visible(f'[data-testid="{P}-card-diagram-big-image"]')
    await page.wait_for_timeout(800)
    zov = await page.evaluate("""(P) => { const cs = [...document.querySelectorAll(`[data-testid="${P}-card-diagram-big-letters"] circle`)].map(c => { const b = c.getBoundingClientRect(); return { x: b.x + b.width / 2, y: b.y + b.height / 2, r: b.width / 2 }; });
      let n = 0, worst = 0; for (let a = 0; a < cs.length; a++) for (let z = a + 1; z < cs.length; z++) { const d = Math.hypot(cs[a].x - cs[z].x, cs[a].y - cs[z].y), o = cs[a].r + cs[z].r - d; if (o > 1) { n++; worst = Math.max(worst, o); } }
      return { circles: cs.length, n, worst: Math.round(worst) }; }""", P)
    if zov["n"]: issues.append(f"{c} ZOOM letters overlap {zov}")
    if ctx and zov["circles"]: issues.append(f"{c} CONTEXT picture ZOOM shows {zov['circles']} letter circles")
    if SHOT: await page.screenshot(path=f"/tmp/{SHOT}_{kind}zoom.jpg", quality=40, full_page=False)
    if zo: await page.click(f'[data-testid="{P}-card-diagram-big-close"]', force=True); await page.wait_for_timeout(800)
    zc = not await page.is_visible(f'[data-testid="{P}-card-diagram-big-close"]')
    print(f"{kind.upper()} ZOOM open", zo, "image", bi, "closed", zc, "letters", zov, "big credit", (bc or "").replace("\n", " | ")[:80])
    if not (zo and zc and bc and bi): issues.append(f"{c} {kind} zoom open={zo} img={bi} closed={zc} credit={bc}")


async def main():
    issues, notes, stats = [], [], {"pics": 0, "slim": 0, "chip": 0, "normal": 0, "link": 0}
    zoomed = set(); sizes = {}
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        page = await b.new_page(viewport={"width": W, "height": H})

        async def guest_route(route):  # test artefact workaround: the per-network 60 guests/hour limit
            if route.request.method != "POST":
                return await route.continue_()
            import httpx, random
            ip = f"10.{random.randint(1, 250)}.{random.randint(1, 250)}.{random.randint(1, 250)}"
            r = httpx.post("http://localhost:8001/api/rf/guest", content=route.request.post_data or "{}", timeout=30,
                           headers={"Content-Type": "application/json", "X-Forwarded-For": f"{ip}, 2.2.2.2, 3.3.3.3"})
            await route.fulfill(status=r.status_code, body=r.content, headers={"content-type": "application/json", "access-control-allow-origin": "*"})
        await page.route("**/api/rf/guest", guest_route)
        injected = [0]

        async def inject_marks(route):  # INJECT=1: give context pictures old-style letters, to test the phone strips them
            if route.request.method != "POST" or not route.request.url.split("?")[0].rstrip("/").endswith("/api/rf/sessions"):
                return await route.continue_()
            r = await route.fetch(); body = await r.json()
            def walk(x):
                if isinstance(x, dict):
                    if x.get("kind") == "picture" and x.get("context") and isinstance(x.get("picture"), dict):
                        pw_, ph_ = x["picture"].get("w", 900), x["picture"].get("h", 600)
                        x["picture"]["marks"] = [{"letter": L, "x": int(pw_ * fx), "y": int(ph_ * fy)} for L, fx, fy in (("A", .2, .2), ("B", .8, .2), ("C", .2, .8), ("D", .8, .8))]; injected[0] += 1
                    for v in x.values(): walk(v)
                elif isinstance(x, list):
                    for v in x: walk(v)
            walk(body); print("INJECTED marks into", injected[0], "context diagrams")
            await route.fulfill(response=r, json=body)
        if os.environ.get("INJECT"): await page.route("**/api/rf/sessions*", inject_marks)
        await page.goto(BASE); await page.wait_for_timeout(5000)
        await page.click(f'[data-testid="wc-exam-{os.environ.get("EXAM", "neet")}"]', force=True); await page.wait_for_timeout(1200)
        await page.click(f'[data-testid="wc-class-{os.environ.get("CLS", "12")}"]', force=True)
        await page.click('[data-testid="wc-choose-save"]', force=True); await page.wait_for_timeout(3000)
        await page.click('[data-testid="entry-quiz-card"]', force=True); await page.wait_for_timeout(5000)
        if await page.is_visible('[data-testid="rf-daily-popup-exit"]'):
            await page.click('[data-testid="rf-daily-popup-exit"]', force=True); await page.wait_for_timeout(600)
        if MODE == "fallback":  # the arena's own fallback: the server cannot deal the sprint, so the phone's cards are played
            await page.wait_for_timeout(25000)
            async def no_sessions(route):
                if route.request.method == "POST" and route.request.url.rstrip("/").endswith("/api/rf/sessions"): return await route.abort()
                return await route.continue_()
            await page.route("**/api/rf/sessions*", no_sessions)
        if MODE == "offline":  # the phone's own cards: wait for the bank, then /offline
            await page.wait_for_timeout(25000)
            await page.goto(BASE + "/offline"); await page.wait_for_timeout(6000)
            tids = await page.evaluate("() => [...document.querySelectorAll('[data-testid^=offline-]')].map(e => e.dataset.testid)")
            print("OFFLINE testIDs", tids)
            if SHOT: await page.screenshot(path=f"/tmp/{SHOT}_offline.jpg", quality=40, full_page=False)
            if not await page.query_selector('[data-testid="offline-start"]'):
                print("OFFLINE START NOT AVAILABLE"); await b.close(); return
            await page.click('[data-testid="offline-start"]', force=True); await page.wait_for_timeout(2000)
        else:
            await page.click('[data-testid="rf-start-button"]' if MODE in ("solo", "fallback") else '[data-testid="rf-duel-ai"]', force=True); await page.wait_for_timeout(2000)
        print("TABS", await page.evaluate("() => [...document.querySelectorAll('[data-testid^=rf-scope-tab-]')].map(e => e.dataset.testid)"))
        for tab, ch in SCOPES:
            await page.click(f'[data-testid="rf-scope-tab-{tab}"]', force=True); await page.wait_for_timeout(800)
            sel = f'[data-testid="rf-scope-chapter-{ch}"]'
            for _ in range(14):
                if await page.query_selector(sel): break
                await page.mouse.move(W // 2, H // 2); await page.mouse.wheel(0, 500); await page.wait_for_timeout(400)
            if not await page.query_selector(sel):
                print("NO CHAPTER", ch, await page.evaluate("() => [...document.querySelectorAll('[data-testid^=rf-scope-chapter-]')].map(e => e.dataset.testid)")); await b.close(); return
            await page.locator(sel).scroll_into_view_if_needed(); await page.click(sel, force=True); await page.wait_for_timeout(300)
        await page.click('[data-testid="rf-scope-done"]', force=True)
        if MODE == "fallback":
            await page.wait_for_timeout(12000)
            print("PLAIN SCREEN", await page.is_visible('[data-testid="rf-plain-screen"]'), "CLOSED", await page.is_visible('[data-testid="rf-plain-closed"]'), page.url)
            if SHOT: await page.screenshot(path=f"/tmp/{SHOT}_fb.jpg", quality=40, full_page=False)
        await page.wait_for_selector(f'[data-testid="{P}-card"]', timeout=40000)
        last, seen = None, 0
        for _ in range(N * 6):
            await page.wait_for_timeout(900 if MODE == "duel" else 1800)
            i = await page.evaluate(PROBE, P)
            if not i["opts"] or i["c"] == last:
                continue
            last = i["c"]; seen += 1
            o = [x["t"] for x in i["opts"]]
            lng = is_long(i["p"], o)
            avail = i["barTop"] - max(i["cardTop"], 0)
            if i["prH"] + 4 * 44 > avail: notes.append(f"{i['c']} question alone {i['prH']} px (+options) > screen room {avail}: {i['p'][:50]}")
            if i["kind"]:
                k = i["kind"]; stats["pics"] += 1; stats[k] += 1
                if not i["credit"]: issues.append(f"{i['c']} {k} NO CREDIT")
                elif "·" not in i["credit"]: issues.append(f"{i['c']} {k} credit lacks licence part: {i['credit']}")
                if i["below"] and k == "link":
                    notes.append(f"{i['c']} link (smallest picture) yet {i['below']} option(s) below bar by {i['opts'][-1]['bot'] - i['barTop']} px: text alone too long p={len(i['p'])}ch: {i['p'][:50]}")
                elif i["below"]:
                    issues.append(f"{i['c']} {k} target={i['target']} long={lng}: {i['below']} option(s) below bar (barTop {i['barTop']}, last bottom {i['opts'][-1]['bot']}) p={len(i['p'])}ch prH={i['prH']} dgH={i['dgH']}")
                small = H < 760
                if i["fit"] in ("undef", "nofiber"): issues.append(f"{i['c']} {k} fit not measured ({i['fit']})")
                if i["target"] and (i["imgH"] or 0) < (122 if small else 138): issues.append(f"{i['c']} lettered figure PICTURE only {i['imgH']} px (panel {i['dgH']}, fit {i['fit']})")
                cp = i["cps"] or {}
                if k in ("normal", "slim"):
                    if not cp.get("panelH"): issues.append(f"{i['c']} {k} panel never measured (panelH {cp.get('panelH')})")
                    elif cp.get("room") is not None and (i["dgH"] or 0) > cp["room"] + 4 and (i["imgH"] or 0) > (cp.get("minPic") or 0) + 2:
                        issues.append(f"{i['c']} {k} panel {i['dgH']} > room {cp['room']} (img {i['imgH']}, minPic {cp.get('minPic')})")
                    key = (cp.get("pid"), cp.get("room"))
                    if cp.get("room") is not None and i["imgH"]:
                        prev = sizes.setdefault(key, i["imgH"])
                        if abs(prev - i["imgH"]) > 2: issues.append(f"{i['c']} same picture+room {key} gave {prev} then {i['imgH']} px")
                if i["ovl"]["circles"] and not i["target"] and (i["imgH"] or 0) < (122 if small else 138): issues.append(f"{i['c']} letters/no-target PICTURE only {i['imgH']} px (fit {i['fit']})")
                asked = [x for x in o if re.fullmatch(r"[A-Z]", x.strip())] if re.search(r"which letter", i["p"], re.I) else []
                if i["target"]: asked.append(i["target"])
                miss = [x for x in asked if x not in i["drawn"]]
                if i["ovl"]["circles"] or asked: stats["lettered"] = stats.get("lettered", 0) + 1
                if miss: issues.append(f"{i['c']} asked letter(s) {miss} not drawn (drawn {i['drawn']}): {i['p'][:50]}")
                if i["ovl"]["circles"] and os.environ.get("ZALL") and k in ("normal", "slim"): await zoom_check(page, issues, i["c"], "lettered")
                if i["ovl"]["n"]: issues.append(f"{i['c']} letters overlap: {i['ovl']} imgH={i['imgH']} imgW={i['imgW']}")
                if i["target"] and k == "slim" and i["heading"]: issues.append(f"{i['c']} slim lettered card still shows heading {i['heading']}")
                if not i["dctx"] and k in ("chip", "link"): issues.append(f"{i['c']} non-context picture (target={i['target']}) became {k}")
                if not i["dctx"] and not i["target"] and (i["imgH"] or 0) < (110 if small else 128) and (i["imgW"] or 0) < W - 60: issues.append(f"{i['c']} photo PICTURE only {i['imgH']}x{i['imgW']} px (panel {i['dgH']}, fit {i['fit']})")
                if k in ("slim", "chip", "link") and i["lines"] and i["lines"] > 1: issues.append(f"{i['c']} {k} credit {i['lines']} lines")
                if lng and k in ("normal", "slim") and i["dctx"]: issues.append(f"{i['c']} long context question but {k}: {i['p'][:60]}")
                if isinstance(i["fit"], (int, float)) and i["dctx"] and i["fit"] < 60 and k != "link": issues.append(f"{i['c']} context fit {i['fit']}<60 but {k}")
                if i["dctx"]:
                    stats["ctx"] = stats.get("ctx", 0) + 1
                    if i["ovl"]["circles"] or i["drawn"]: issues.append(f"{i['c']} CONTEXT picture {k} shows letters circles={i['ovl']['circles']} drawn={i['drawn']}: {i['p'][:50]}")
                if BANNED.search(i["p"] + " | " + " | ".join(o)): issues.append(f"{i['c']} banned label text: {i['p'][:50]} {o}")
                if k not in zoomed or (i["dctx"] and stats.get("ctxz", 0) < int(os.environ.get("CTXZ", "4"))):
                    if i["dctx"]: stats["ctxz"] = stats.get("ctxz", 0) + 1
                    zoomed.add(k); await zoom_check(page, issues, i["c"], k, bool(i["dctx"]))
                if SHOT: await page.screenshot(path=f"/tmp/{SHOT}_{seen}.jpg", quality=40, full_page=False)
                d_by = (i["opts"][-1]["bot"] - i["barTop"]) if i["opts"] else None
                print(json.dumps({x: i[x] for x in ("c", "src", "fit", "kind", "target", "drawn", "dctx", "imgH", "imgW", "dgH", "lines", "below", "ovl", "cps")} | {"rows": len({x["top"] for x in i["opts"]}) == len(i["opts"]), "Dvsbar": d_by, "long": lng, "p": i["p"][:70].replace("\n", " "), "cr": (i["credit"] or "")[:60]}, ensure_ascii=False))
            if i["docW"] > W: issues.append(f"{i['c']} horizontal overflow")
            if re.search(r"Mucor|\(i\)", i["p"]): print("  SPECIAL", i["c"], i["kind"], "below", i["below"], i["p"][:120].replace("\n", " "))
            if i["kind"] and os.environ.get("STAB"):
                await page.wait_for_timeout(2500); j = await page.evaluate(PROBE, P)
                print("  STAB", i["c"], "imgH", i["imgH"], "->", j["imgH"], "dgH", i["dgH"], "->", j["dgH"], "fit", i["fit"], "->", j["fit"])
            await page.click(f'[data-testid="{P}-option-0"]', force=True); await page.wait_for_timeout(900)
            if i["kind"] and i["imgH"]:
                after = await page.evaluate(f"""() => {{ const e = document.querySelector('[data-testid="{P}-card-diagram-image"]'); return e ? Math.round(e.getBoundingClientRect().height) : null; }}""")
                if after is not None and abs(after - i["imgH"]) > 3: issues.append(f"{i['c']} picture changed size after answering {i['imgH']} -> {after}")
            if MODE != "duel":
                label = await page.inner_text('[data-testid="rf-next-button"]')
                await page.click('[data-testid="rf-next-button"]', force=True)
                if "Finish" in label: break
            if seen >= N: break
        print("SEEN", seen, "STATS", stats)
        print("NOTES", len(notes)); [print(" ~", x) for x in notes]
        print("ISSUES", len(issues)); [print(" -", x) for x in issues]
        await b.close()


asyncio.run(main())
