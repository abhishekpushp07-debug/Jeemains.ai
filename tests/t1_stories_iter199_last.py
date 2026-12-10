# T1 iter 199: after a swipe left on the LAST story + close, does a ring tap still open the viewer?
import asyncio, sys
variant = sys.argv[1] if len(sys.argv) > 1 else "swipe"
sys.argv = ["x", "probe", "340", "720"]
exec(open("/app/tests/t1_stories_iter199.py").read().split("async def main():")[0])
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
        await page.mouse.move(W / 2, 200); await page.mouse.wheel(900, 0); await asyncio.sleep(0.5)
        await opn(page, "advanced")
        if variant == "swipe": await drag(page, W * 0.8, H / 2, W * 0.1, H / 2)
        if variant == "tapright": await page.mouse.click(W * 0.85, H * 0.45); await asyncio.sleep(1.5)
        print("  viewer after gesture:", await page.locator(tid("story-viewer")).count(), page.url)
        if await page.locator(tid("story-viewer")).count(): await page.click(tid("story-close"))
        await asyncio.sleep(1.5)
        print("  after close:", page.url, "home", await page.locator(tid("home-screen")).count(), "viewer", await page.locator(tid("story-viewer")).count())
        await page.click(tid("story-ring-wb")); await asyncio.sleep(3)
        print("  after ring wb tap:", page.url, "viewer", await page.locator(tid("story-viewer")).count(), "visible", await page.locator(tid("story-viewer")).is_visible() if await page.locator(tid("story-viewer")).count() else None)
        await page.screenshot(path=f"{OUT}/after_last_{variant}.jpeg", quality=40)
        await b.close()
    print("errs:", errs[:3])
asyncio.run(run())
