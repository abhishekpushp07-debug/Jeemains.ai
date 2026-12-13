# Iter224: solo reveal zoom pauses auto-advance; after close the round moves on after ~5 s. Also: timed-out card + reveal zoom.
# Usage: python3 t1_iter224_reveal_timer.py WxH [timeout]
import asyncio, sys, re, time
MODE2 = sys.argv[2] if len(sys.argv) > 2 else ""
sys.argv = [sys.argv[0], "solo", sys.argv[1] if len(sys.argv) > 1 else "390x844"]
src = open("/app/backend/tests/t1_iter223_zoom_ui.py").read().split("async def main():")[0]; g = {}; exec(src, g)
from playwright.async_api import async_playwright
W, H = g["W"], g["H"]; P = "rf-feedback-reveal"; T = P + "-big"
num = lambda s: re.findall(r"\d+ / 30", s)
async def cardno(page): return (await page.inner_text('[data-testid="rf-card-counter"]')).strip()
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); page = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        errs = []; page.on("pageerror", lambda e: errs.append(str(e)))
        await g["start"](page, "neet")
        await page.click('[data-testid="rf-start-button"]', force=True); await page.wait_for_timeout(2000)
        await page.click('[data-testid="rf-scope-tab-botany"]', force=True); await page.wait_for_timeout(800)
        await page.click('[data-testid="rf-scope-chapter-morphology-of-flowering-plants"]', force=True); await page.wait_for_timeout(300)
        await page.click('[data-testid="rf-scope-done"]', force=True); await page.wait_for_selector('[data-testid="rf-card"]', timeout=25000)
        done = 0
        for n in range(30):
            await page.wait_for_timeout(800)
            if MODE2 == "timeout":
                # let the card run out without answering, then look for the reveal
                c0 = await cardno(page); found = False
                for _ in range(200):
                    await page.wait_for_timeout(150)
                    if await page.is_visible(f'[data-testid="{P}-open"]'):
                        fb = await page.inner_text('[data-testid="rf-feedback"]')
                        if "Timed out" in fb: found = True
                        break
                if not found: print("no timed-out reveal on", c0); continue
                c0 = await cardno(page)
                await page.click(f'[data-testid="{P}-open"]', force=True)
                try: await page.wait_for_selector(f'[data-testid="{T}"]', timeout=2000)
                except Exception: print("reveal big did not open (card moved on)", c0); continue
                t1 = time.time()
                while await page.is_visible(f'[data-testid="{T}"]') and time.time() - t1 < 10: await page.wait_for_timeout(200)
                vis = await page.is_visible(f'[data-testid="{T}"]'); el = time.time() - t1; cn = await cardno(page)
                print(f"TIMEOUT case card {c0}: big still open after 10s: {vis}; closed after {el:.1f}s; card now {cn}")
                break
            await page.click(f'[data-testid="rf-option-{n % 4}"]', force=True); t0 = time.time()
            try: await page.wait_for_selector(f'[data-testid="{P}-open"]', timeout=900)
            except Exception: await page.click('[data-testid="rf-next-button"]', force=True); continue
            c0 = await cardno(page)
            await page.click(f'[data-testid="{P}-open"]', force=True); await page.wait_for_selector(f'[data-testid="{T}"]')
            print(f"opened reveal big {time.time()-t0:.1f}s after answering, card {c0}")
            while await page.is_visible(f'[data-testid="{T}"]') and time.time() - t0 < 15: await page.wait_for_timeout(250)
            still = await page.is_visible(f'[data-testid="{T}"]'); c1 = await cardno(page)
            print(f"[{done}] still open after 15s: {still}; card {c0} -> {c1} (unchanged={c0 == c1})")
            await page.screenshot(path=f"/tmp/z224_rev_open_{W}_{done}.jpg", quality=40, type="jpeg")
            if not still: break
            await page.click(f'[data-testid="{T}-close"]', force=True); tc = time.time()
            await page.wait_for_timeout(300); print("  closed by X:", not await page.is_visible(f'[data-testid="{T}"]'))
            if done == 0:
                while await cardno(page) == c0 and time.time() - tc < 12: await page.wait_for_timeout(200)
                print(f"  auto-advance after close: {time.time()-tc:.1f}s; card {c0} -> {await cardno(page)}")
            else:
                await page.click('[data-testid="rf-next-button"]', force=True); await page.wait_for_timeout(600)
                print(f"  Next pressed: card {c0} -> {await cardno(page)}")
            done += 1
            if done >= 2: break
        print("page errors:", errs[:3])
        await b.close()
asyncio.run(main())
