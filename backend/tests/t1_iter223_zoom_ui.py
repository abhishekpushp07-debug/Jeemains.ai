# Picture Zoom retest (iter 223): help line + separate credit, backdrop 0.95, focal double-tap, mouse pan on unlettered photos. Usage: python3 t1_iter223_zoom_ui.py solo|duel|jee WxH
import asyncio, os, sys, json, re
from dotenv import load_dotenv
from playwright.async_api import async_playwright
load_dotenv("/app/frontend/.env"); BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
MODE = sys.argv[1]; W, H = (int(x) for x in sys.argv[2].split("x")); CH = sys.argv[3] if len(sys.argv) > 3 else "plant-kingdom"
RES = {}
def ok(name, cond, info=""):
    RES[name] = bool(cond); print(("PASS " if cond else "FAIL ") + name, info)

GEOM = """(T) => { const q = s => document.querySelector(`[data-testid="${s}"]`); const R = e => { if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)]; };
  const st = q(T); const paper = st && st.firstElementChild; const m = paper ? new DOMMatrix(getComputedStyle(paper).transform === 'none' ? undefined : getComputedStyle(paper).transform) : null;
  const foot = [...document.querySelectorAll('div[dir="auto"],span')].reverse().find(e => /^Pinch or double-tap/.test((e.innerText || '').trim()));
  const cr = q(T + '-credit'); const crs = cr ? getComputedStyle(cr) : null;
  const circles = [...document.querySelectorAll(`[data-testid="${T}-letters"] circle`)].map(c => c.getAttribute('fill'));
  return { stage: R(st), paper: R(paper), img: R(q(T + '-image')), close: R(q(T + '-close')), letters: !!q(T + '-letters'), circles,
    scale: m ? Math.round(m.a * 100) / 100 : null, tx: m ? Math.round(m.e) : null, ty: m ? Math.round(m.f) : null, foot: foot ? foot.innerText : null, footR: R(foot), footLines: foot ? Math.round(foot.getBoundingClientRect().height / parseFloat(getComputedStyle(foot).lineHeight || 16)) : null,
    credit: cr ? cr.innerText : null, creditR: R(cr), creditFull: cr ? cr.scrollHeight <= cr.clientHeight + 1 : null, creditClamp: crs ? crs.webkitLineClamp : null,
    bg: q(T + '-close') ? getComputedStyle(q(T + '-close').parentElement).backgroundColor : null }; }"""
CLOCK = """() => { const s = document.querySelector('[data-testid="rf-session-screen"], [data-testid="duel-screen"]'); const t = [...s.querySelectorAll('div[dir="auto"]')].map(e => e.innerText.trim()).filter(x => /^\\d{1,2}s?$/.test(x)); return t.slice(0,3).join(','); }"""

async def start(page, exam):
    await page.goto(BASE); await page.wait_for_timeout(5000)
    await page.click(f'[data-testid="wc-exam-{exam}"]', force=True); await page.wait_for_timeout(1200)
    if await page.is_visible('[data-testid="wc-class-11"]'): await page.click('[data-testid="wc-class-11"]', force=True)
    await page.click('[data-testid="wc-choose-save"]', force=True); await page.wait_for_timeout(3000)
    await page.click('[data-testid="entry-quiz-card"]', force=True); await page.wait_for_timeout(5000)
    if await page.is_visible('[data-testid="rf-daily-popup-exit"]'): await page.click('[data-testid="rf-daily-popup-exit"]', force=True); await page.wait_for_timeout(600)

async def zoom_checks(page, P, tag, full=True):
    """P = the diagram testID (e.g. rf-card-diagram); opens, checks layout + gestures, closes."""
    T = P + "-big"
    await page.click(f'[data-testid="{P}-open"]', force=True)
    await page.wait_for_selector(f'[data-testid="{T}"]', timeout=5000); await page.wait_for_timeout(1500)
    g = await page.evaluate(GEOM, T); print(tag, "GEOM", json.dumps(g))
    ok(f"{tag} opens", g["stage"] is not None)
    ok(f"{tag} close in viewport >=44", g["close"] and g["close"][0] >= 0 and g["close"][0] + g["close"][2] <= W and g["close"][1] >= 0 and g["close"][2] >= 44 and g["close"][3] >= 44, g["close"])
    ok(f"{tag} help line visible", g["foot"] and g["footR"][1] + g["footR"][3] <= H and g["footR"][0] >= 0, (g["foot"], g["footR"]))
    ok(f"{tag} help line is one line", g["foot"] and "\n" not in g["foot"].strip() and g["footR"][3] <= 20, (repr(g["foot"]), g["footR"]))
    ok(f"{tag} credit is separate testID, under help, in viewport", g["creditR"] and g["creditR"][1] >= g["footR"][1] + g["footR"][3] - 1 and g["creditR"][1] + g["creditR"][3] <= H, (g["credit"], g["creditR"]))
    ok(f"{tag} credit not cut (licence visible)", g["creditFull"], (g["credit"], g["creditR"], g["creditClamp"]))
    ok(f"{tag} backdrop 0.95", g["bg"] and "0.95" in g["bg"], g["bg"])
    ok(f"{tag} no overlap close/stage/help", g["close"][1] + g["close"][3] <= g["stage"][1] + 1 and g["stage"][1] + g["stage"][3] <= g["footR"][1] + 1 and g["paper"][1] >= g["stage"][1], (g["close"], g["stage"], g["footR"]))
    if g["img"]:
        exp_w_cap = W - 32
        ok(f"{tag} picture large (w<=W-32, h<=H-210, one of them hit)", g["img"][2] <= exp_w_cap + 1 and g["img"][3] <= H - 210 + 1 and (g["img"][2] >= exp_w_cap - 2 or g["img"][3] >= H - 212), g["img"])
        ok(f"{tag} picture inside viewport", g["paper"][1] >= 0 and g["paper"][1] + g["paper"][3] <= H and g["paper"][0] >= 0 and g["paper"][0] + g["paper"][2] <= W, g["paper"])
    print(tag, "letters", g["letters"], "fills", g["circles"])
    await page.screenshot(path=f"/tmp/z223_{tag}_open.jpg", quality=40, type="jpeg")
    if not full:
        await page.click(f'[data-testid="{T}-close"]', force=True); await page.wait_for_timeout(700)
        ok(f"{tag} X closes", not await page.is_visible(f'[data-testid="{T}"]')); return g
    # single click at 1x closes
    pb = g["paper"]; cx, cy = pb[0] + pb[2] / 2, pb[1] + pb[3] / 2
    await page.mouse.click(cx, cy); await page.wait_for_timeout(1200)
    ok(f"{tag} single click at 1x closes", not await page.is_visible(f'[data-testid="{T}"]'))
    if await page.is_visible(f'[data-testid="{T}"]'): await page.click(f'[data-testid="{T}-close"]', force=True); await page.wait_for_timeout(600)
    # reopen, double-click centre of picture: should zoom 2.5 with ~0 translation
    await page.click(f'[data-testid="{P}-open"]', force=True); await page.wait_for_selector(f'[data-testid="{T}"]'); await page.wait_for_timeout(1200)
    await page.mouse.dblclick(cx, cy); await page.wait_for_timeout(900)
    g2 = await page.evaluate(GEOM, T); print(tag, "after dbl centre", g2["scale"], g2["tx"], g2["ty"])
    ok(f"{tag} double-click zooms 2.5x", g2["scale"] == 2.5, g2["scale"])
    ok(f"{tag} dbl at picture centre keeps centre (|tx|,|ty|<=6)", g2["tx"] is not None and abs(g2["tx"]) <= 6 and abs(g2["ty"]) <= 6, (g2["tx"], g2["ty"]))
    await page.screenshot(path=f"/tmp/z223_{tag}_zoom_centre.jpg", quality=40, type="jpeg")
    # single click when zoomed: stays open
    await page.mouse.click(cx + 10, cy + 10); await page.wait_for_timeout(1200)
    g3 = await page.evaluate(GEOM, T)
    ok(f"{tag} single click when zoomed does nothing", g3["stage"] is not None and g3["scale"] == 2.5, g3["scale"])
    # drag far right/down: clamped to room
    roomx, roomy = (pb[2] - 8) * 0.75, (pb[3] - 8) * 0.75
    await page.mouse.move(cx, cy); await page.mouse.down()
    for k in range(1, 21): await page.mouse.move(cx + k * 30, cy + k * 30)
    await page.mouse.up(); await page.wait_for_timeout(700)
    g4 = await page.evaluate(GEOM, T); print(tag, "after drag +", g4["tx"], g4["ty"], "room", round(roomx), round(roomy))
    ok(f"{tag} drag moves picture (letters={g['letters']})", g4["tx"] is not None and g4["tx"] > 20, g4["tx"])
    ok(f"{tag} drag clamped at edges", g4["tx"] <= roomx + 2 and g4["ty"] <= roomy + 2, (g4["tx"], g4["ty"], round(roomx), round(roomy)))
    ok(f"{tag} still open after drag", g4["stage"] is not None)
    await page.mouse.move(cx, cy); await page.mouse.down()
    for k in range(1, 26): await page.mouse.move(cx - k * 30, cy - k * 30)
    await page.mouse.up(); await page.wait_for_timeout(700)
    g5 = await page.evaluate(GEOM, T); print(tag, "after drag -", g5["tx"], g5["ty"])
    ok(f"{tag} drag clamped negative", g5["tx"] >= -roomx - 2 and g5["ty"] >= -roomy - 2, (g5["tx"], g5["ty"]))
    # double click again: back to 1x
    await page.mouse.dblclick(cx, cy); await page.wait_for_timeout(900)
    g6 = await page.evaluate(GEOM, T)
    ok(f"{tag} double-click again returns 1x", g6["scale"] == 1 and abs(g6["tx"]) <= 1 and abs(g6["ty"]) <= 1, (g6["scale"], g6["tx"], g6["ty"]))
    # double click at top-left quarter of the picture: picture should shift right/down (towards spot)
    qx, qy = pb[0] + pb[2] * 0.25, pb[1] + pb[3] * 0.25
    await page.mouse.dblclick(qx, qy); await page.wait_for_timeout(900)
    g7 = await page.evaluate(GEOM, T); exp = round((pb[2] / 2 - pb[2] * 0.25) * 1.5)
    print(tag, "dbl top-left quarter", g7["scale"], g7["tx"], g7["ty"], "expected ~", exp, round((pb[3] / 2 - pb[3] * 0.25) * 1.5))
    expy = round((pb[3] / 2 - pb[3] * 0.25) * 1.5)
    ok(f"{tag} dbl quarter zooms towards spot (tx>0, ty>0)", g7["tx"] > 0 and g7["ty"] > 0, (g7["tx"], g7["ty"]))
    ok(f"{tag} dbl quarter ~ expected (+-8)", abs(g7["tx"] - exp) <= 8 and abs(g7["ty"] - expy) <= 8, (g7["tx"], g7["ty"], exp, expy))
    await page.screenshot(path=f"/tmp/z223_{tag}_zoom_quarter.jpg", quality=40, type="jpeg")
    # X closes while zoomed
    await page.click(f'[data-testid="{T}-close"]', force=True); await page.wait_for_timeout(800)
    ok(f"{tag} X closes when zoomed", not await page.is_visible(f'[data-testid="{T}"]'))
    return g

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); page = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        errs = []; page.on("pageerror", lambda e: errs.append(str(e)[:200]))
        tag0 = f"{MODE}{W}"
        if MODE == "jee":
            await start(page, "jee")
            await page.click('[data-testid="rf-start-button"]', force=True); await page.wait_for_timeout(2000)
            await page.click('[data-testid="rf-scope-tab-physics"]', force=True); await page.wait_for_timeout(800)
            await page.click('[data-testid="rf-scope-chapter-kinematics"]', force=True); await page.wait_for_timeout(300)
            await page.click('[data-testid="rf-scope-done"]', force=True); await page.wait_for_selector('[data-testid="rf-card"]', timeout=25000)
            await page.screenshot(path=f"/tmp/z223_{tag0}_card.jpg", quality=40, type="jpeg")
            n_open = 0; done = 0
            for n in range(10):
                await page.wait_for_timeout(1000)
                if await page.query_selector('[data-testid$="-open"][data-testid^="rf-card-diagram"]'): n_open += 1
                await page.click(f'[data-testid="rf-option-{n % 4}"]', force=True); await page.wait_for_timeout(600)
                fb = await page.is_visible('[data-testid="rf-feedback"]')
                lab = await page.inner_text('[data-testid="rf-next-button"]'); await page.click('[data-testid="rf-next-button"]', force=True); done += fb
                if "Finish" in lab: break
            ok(f"{tag0} kinematics answer->feedback->next", done >= 5, done); print("JEE picture buttons seen", n_open)
            print("header", await page.inner_text('[data-testid="rf-session-exam"]'))
        elif MODE == "solo":
            await start(page, "neet")
            await page.click('[data-testid="rf-start-button"]', force=True); await page.wait_for_timeout(2000)
            await page.click('[data-testid="rf-scope-tab-botany"]', force=True); await page.wait_for_timeout(800)
            await page.click(f'[data-testid="rf-scope-chapter-{CH}"]', force=True); await page.wait_for_timeout(300)
            await page.click('[data-testid="rf-scope-done"]', force=True); await page.wait_for_selector('[data-testid="rf-card"]', timeout=25000)
            did_full = did_reveal = did_clock = False
            for n in range(25):
                await page.wait_for_timeout(1500)
                has = await page.query_selector('[data-testid="rf-card-diagram-open"]')
                if has and os.environ.get("UNLET"):  # full check only on a picture without the letters overlay
                    await page.wait_for_timeout(1500)
                    if await page.query_selector('[data-testid="rf-card-diagram-letters"]'): has = None
                if has and not did_full:
                    await zoom_checks(page, "rf-card-diagram", f"{tag0}-card"); did_full = True
                elif has and not did_clock:
                    c1 = await page.evaluate(CLOCK)
                    await page.click('[data-testid="rf-card-diagram-open"]', force=True); await page.wait_for_timeout(4000)
                    c2 = await page.evaluate(CLOCK)
                    await page.click('[data-testid="rf-card-diagram-big-close"]', force=True); await page.wait_for_timeout(500)
                    print("clock before/after 4s open:", c1, "|", c2); ok(f"{tag0} clock keeps running while open", c1 != c2, (c1, c2)); did_clock = True
                if await page.is_visible('[data-testid="rf-feedback"]'):
                    print("card already locked (timed out?)", n)
                else:
                    await page.click(f'[data-testid="rf-option-{n % 4}"]', force=True); await page.wait_for_timeout(900)
                    ok(f"{tag0} answer after zoom -> feedback", await page.is_visible('[data-testid="rf-feedback"]')) if has else None
                if not did_reveal and await page.query_selector('[data-testid="rf-feedback-reveal-open"]'):
                    await page.locator('[data-testid="rf-feedback-reveal-open"]').scroll_into_view_if_needed()
                    await zoom_checks(page, "rf-feedback-reveal", f"{tag0}-reveal", full=bool(os.environ.get("REVEAL_FULL"))); did_reveal = True
                lab = await page.inner_text('[data-testid="rf-next-button"]'); await page.click('[data-testid="rf-next-button"]', force=True)
                if "Finish" in lab or (did_full and did_reveal and did_clock): break
            await page.wait_for_timeout(1500)
            ok(f"{tag0} next works after zoom", await page.is_visible('[data-testid="rf-card"]') or await page.is_visible('[data-testid="rf-summary"]'))
            print("did_full", did_full, "did_reveal", did_reveal, "did_clock", did_clock)
        else:
            await start(page, "neet")
            await page.click('[data-testid="rf-chapter-picker"]', force=True); await page.wait_for_timeout(1500)
            await page.click('[data-testid="rf-scope-tab-botany"]', force=True); await page.wait_for_timeout(800)
            await page.click(f'[data-testid="rf-scope-chapter-{CH}"]', force=True); await page.wait_for_timeout(300)
            await page.click('[data-testid="rf-scope-play"]', force=True); await page.wait_for_timeout(4000)
            for tid in ("duel-quick-match", "duel-play"):
                if await page.is_visible(f'[data-testid="{tid}"]'): await page.click(f'[data-testid="{tid}"]', force=True); await page.wait_for_timeout(3000)
            await page.wait_for_selector('[data-testid="duel-card"]', timeout=45000); done = False
            for _ in range(60):
                await page.wait_for_timeout(1000)
                if await page.query_selector('[data-testid="duel-verdict"]'): continue
                if os.environ.get("WAIT") and await page.query_selector('[data-testid="duel-card-diagram-open"]'):
                    c0 = await page.inner_text('[data-testid="duel-screen"]'); c0 = re.findall(r"Card \d+ / \d+", c0)
                    await page.click('[data-testid="duel-card-diagram-open"]', force=True); await page.wait_for_selector('[data-testid="duel-card-diagram-big"]')
                    for k in range(40):
                        await page.wait_for_timeout(1000)
                        c1 = re.findall(r"Card \d+ / \d+", await page.inner_text('[data-testid="duel-screen"]'))
                        if c1 != c0: break
                    await page.wait_for_timeout(1500)
                    ok(f"{tag0}-duel zoom closes itself when the card moves on", c1 != c0 and not await page.is_visible('[data-testid="duel-card-diagram-big"]'), (c0, c1))
                    await page.screenshot(path=f"/tmp/z223_{tag0}_duel_moved.jpg", quality=40, type="jpeg"); done = True; break
                if await page.query_selector('[data-testid="duel-card-diagram-open"]'):
                    await zoom_checks(page, "duel-card-diagram", f"{tag0}-duel", full=False)
                    before = await page.inner_text('[data-testid="duel-screen"]'); print("duel before answer has '1/30 cards':", "1/30 cards" in before)
                    await page.click('[data-testid="duel-option-0"]', force=True); seen_v = False
                    for _ in range(15):
                        await page.wait_for_timeout(150)
                        if await page.query_selector('[data-testid="duel-verdict"]') or await page.query_selector('[data-testid="duel-wait-opponent"]'): seen_v = True; break
                    after = await page.inner_text('[data-testid="duel-screen"]')
                    ok(f"{tag0}-duel answer after zoom -> verdict/counted", seen_v or ("1/30 cards" in after and "1/30 cards" not in before), (seen_v, "1/30 cards" in after))
                    await page.screenshot(path=f"/tmp/z223_{tag0}_duel_after.jpg", quality=40, type="jpeg"); done = True; break
            print("duel zoom done", done)
        print("PAGE ERRORS", errs)
        print("RESULT", sum(RES.values()), "/", len(RES), [k for k, v in RES.items() if not v])
        await b.close()
asyncio.run(main())
