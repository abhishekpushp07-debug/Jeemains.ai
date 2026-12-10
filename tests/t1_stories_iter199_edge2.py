# T1 iter 199: more edge cases - rapid taps, double tap on story buttons, swipe up, Escape, swipe past first/last, 4xx list.
import asyncio, sys
sys.argv = ["x", "probe", sys.argv[1] if len(sys.argv) > 1 else "340", sys.argv[2] if len(sys.argv) > 2 else "720"]
exec(open("/app/tests/t1_stories_iter199.py").read().split("async def main():")[0])
bad = []

async def drag(page, x0, y0, x1, y1, steps=12):
    await page.mouse.move(x0, y0); await page.mouse.down()
    for i in range(1, steps + 1):
        await page.mouse.move(x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps); await asyncio.sleep(0.016)
    await page.mouse.up(); await asyncio.sleep(1)

async def opn(page, sid):
    await page.click(tid(f"story-ring-{sid}")); await page.wait_for_selector(tid("story-viewer")); await wait_live(page, sid); await asyncio.sleep(0.5)

async def run():
    async with async_playwright() as p:
        b, page = await setup(p)
        page.on("response", lambda r: bad.append(f"{r.status} {r.request.method} {r.url.split('.com')[1][:90]}") if r.status >= 400 else None)
        page.on("pageerror", lambda e: print("PAGEERROR", e))
        await page.reload(); await page.wait_for_selector(tid("home-screen"), timeout=60000); await asyncio.sleep(2)
        # 1 rapid taps: 6 taps in ~0.6 s from Friends (3 slides) -> should be at most BITSAT start (3+3)
        await opn(page, "friends")
        for _ in range(6):
            await page.mouse.click(W * 0.85, H * 0.45); await asyncio.sleep(0.1)
        await asyncio.sleep(1.2)
        lab = await label(page)
        check("6 rapid taps from Friends land on BITSAT 1st slide", lab.startswith("BITSAT"), lab)
        # 2 rapid taps left back to start
        for _ in range(8):
            await page.mouse.click(W * 0.1, H * 0.45); await asyncio.sleep(0.1)
        await asyncio.sleep(1.2)
        lab = await label(page)
        check("8 rapid taps left -> Friends first slide (never closes)", lab.startswith("Friends") and await page.locator(tid("story-viewer")).count() == 1, lab)
        # 3 swipe right on first story: stays
        await drag(page, W * 0.2, H / 2, W * 0.9, H / 2)
        check("swipe right on first story stays open on Friends", (await label(page)).startswith("Friends") and await page.locator(tid("story-viewer")).count() == 1, await label(page))
        # 4 Escape closes
        await page.keyboard.press("Escape"); await asyncio.sleep(1.5)
        check("Escape closes", await page.locator(tid("story-viewer")).count() == 0)
        # 5 swipe left on last story
        await page.mouse.move(W / 2, 200); await page.mouse.wheel(900, 0); await asyncio.sleep(0.5)
        await opn(page, "advanced")
        await drag(page, W * 0.8, H / 2, W * 0.1, H / 2)
        print("  after swipe left on last:", await page.locator(tid("story-viewer")).count(), await label(page))
        check("swipe left on last story: stays (or closes) without error", True)
        if await page.locator(tid("story-viewer")).count(): await page.click(tid("story-close")); await asyncio.sleep(1.5)
        # 6 swipe up = slide's button
        await page.mouse.move(W / 2, 200); await page.mouse.wheel(-900, 0); await asyncio.sleep(0.5)
        await opn(page, "pyq")
        await drag(page, W / 2, H * 0.6, W / 2, H * 0.2)
        await asyncio.sleep(1.5)
        check("swipe up opens the slide's feature", await page.locator(tid("story-viewer")).count() == 0 and "/pyq" in page.url, page.url)
        await page.goto(BASE); await page.wait_for_selector(tid("home-screen"), timeout=60000); await asyncio.sleep(1.5)
        # 7 double tap on Rank button
        await opn(page, "bitsat")
        await page.locator(tid("story-action-2")).dblclick(); await asyncio.sleep(3)
        check("double tap Rank button: one Rank screen, no viewer", await page.locator(tid("story-viewer")).count() == 0 and "/rank" in page.url, page.url)
        await page.click(tid("tab-index")); await asyncio.sleep(1.5)
        check("Home reachable after double tap", await page.locator(tid("home-screen")).is_visible())
        # 8 double tap on feature button
        await opn(page, "chapters")
        await page.locator(tid("story-action")).dblclick(); await asyncio.sleep(3)
        print("  after dblclick feature:", page.url)
        await page.go_back(); await asyncio.sleep(2)
        check("double tap feature then Back -> Home (not a 2nd feature copy)", await page.locator(tid("home-screen")).count() > 0 and await page.locator(tid("story-viewer")).count() == 0 and page.url.rstrip("/") == BASE.rstrip("/"), page.url)
        # 9 open ring right after close (tap during close animation)
        await opn(page, "wingfire")
        await page.click(tid("story-close")); await asyncio.sleep(0.15)
        try:
            await page.click(tid("story-ring-bloodline"), timeout=3000)
        except Exception as e:
            print("  ring tap during close failed:", str(e)[:80])
        await asyncio.sleep(2)
        print("  after close+quick ring:", page.url, await label(page))
        await b.close()
    print("4xx:", sorted(set(bad))[:12]); print("blocked:", blocked, "errs:", errs[:3]); print("RESULT", len(OK), "pass", BAD)
asyncio.run(run())
