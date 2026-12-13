# Iter225: timed-out card waits. (a) timed-out + reveal zoom open 10 s -> card must not change; after X ~5 s.
# (b) timed-out card without any picture opened -> auto-advance ~2.4 s (non-reveal) / ~5 s (reveal).
# (c) card diagram open large while the clock runs out -> stays open, card unchanged. Guest play, NEET Morphology.
# Usage: python3 t1_iter225_timeout_wait.py WxH
import asyncio, sys, time
WH = sys.argv[1] if len(sys.argv) > 1 else "390x844"
sys.argv = [sys.argv[0], "solo", WH]
src = open("/app/backend/tests/t1_iter223_zoom_ui.py").read().split("async def main():")[0]; g = {}; exec(src, g)
from playwright.async_api import async_playwright
W, H = g["W"], g["H"]; P = "rf-feedback-reveal"; T = P + "-big"; D = "rf-card-diagram"; DT = D + "-big"
vis = lambda page, s: page.is_visible(f'[data-testid="{s}"]')
async def cardno(page): return (await page.inner_text('[data-testid="rf-card-counter"]')).strip()
async def timed_out(page):
    try: return "Timed out" in await page.inner_text('[data-testid="rf-feedback"]', timeout=300)
    except Exception: return False
async def wait_change(page, c0, cap=12):
    t = time.time()
    while await cardno(page) == c0 and time.time() - t < cap: await page.wait_for_timeout(100)
    return time.time() - t
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); page = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        errs = []; page.on("pageerror", lambda e: errs.append(str(e)))
        await g["start"](page, "neet")
        await page.click('[data-testid="rf-start-button"]', force=True); await page.wait_for_timeout(2000)
        await page.click('[data-testid="rf-scope-tab-botany"]', force=True); await page.wait_for_timeout(800)
        await page.click('[data-testid="rf-scope-chapter-morphology-of-flowering-plants"]', force=True); await page.wait_for_timeout(300)
        await page.click('[data-testid="rf-scope-done"]', force=True); await page.wait_for_selector('[data-testid="rf-card"]', timeout=25000)
        need = {"reveal_zoom": 1, "plain": 2, "reveal_plain": 1, "diagram": 1}
        for _ in range(30):
            if all(v <= 0 for v in need.values()): break
            c0 = await cardno(page); await page.wait_for_timeout(500)
            diag_mode = need["diagram"] > 0 and await vis(page, f"{D}-open")
            if diag_mode:
                await page.click(f'[data-testid="{D}-open"]', force=True)
                await page.wait_for_selector(f'[data-testid="{DT}"]', timeout=3000)
            t0 = time.time()
            while not await timed_out(page) and time.time() - t0 < 26: await page.wait_for_timeout(100)
            if not await timed_out(page): print("no timeout seen on", c0, "now", await cardno(page)); continue
            tt = time.time(); reveal = await vis(page, f"{P}-open")
            if diag_mode:
                await page.wait_for_timeout(6000)
                print(f"DIAGRAM card {c0}: timed out while big open; 6s later big open: {await vis(page, DT)}; card now {await cardno(page)} (unchanged={await cardno(page) == c0})")
                await page.click(f'[data-testid="{DT}-close"]', force=True); tc = time.time()
                el = await wait_change(page, c0); print(f"  after X: advance {el:.1f}s (reveal={reveal}); card -> {await cardno(page)}")
                need["diagram"] -= 1; continue
            if reveal and need["reveal_zoom"] > 0:
                await page.click(f'[data-testid="{P}-open"]', force=True)
                try: await page.wait_for_selector(f'[data-testid="{T}"]', timeout=2000)
                except Exception: print("reveal big did not open", c0); continue
                t1 = time.time(); changed = False
                while time.time() - t1 < 10:
                    if await cardno(page) != c0 or not await vis(page, T): changed = True; break
                    await page.wait_for_timeout(200)
                print(f"TIMEOUT+REVEAL card {c0}: still open after 10s: {await vis(page, T)}; card unchanged during view: {not changed} (now {await cardno(page)})")
                await page.screenshot(path=f"/tmp/z225_to_rev_{W}.jpg", quality=40, type="jpeg")
                await page.click(f'[data-testid="{T}-close"]', force=True); await page.wait_for_timeout(100)
                print("  closed by X:", not await vis(page, T))
                el = await wait_change(page, c0) + 0.1; print(f"  after X: advance {el:.1f}s; card -> {await cardno(page)}")
                need["reveal_zoom"] -= 1; continue
            await wait_change(page, c0); el = time.time() - tt
            kind = "reveal_plain" if reveal else "plain"
            print(f"TIMEOUT {kind} card {c0}: auto-advance {el:.1f}s after 'Timed out'; card -> {await cardno(page)}")
            need[kind] -= 1
        print("left:", need); print("page errors:", errs[:3])
        await b.close()
asyncio.run(main())
