# T1 iter 199: browser Back after a story's buttons (web history). Prints where Back lands.
import asyncio, sys
sys.argv = ["x", "probe", "390", "844"]
exec(open("/app/tests/t1_stories_iter199.py").read().split("async def main():")[0])

async def hist(page, tag):
    try: n = await page.evaluate("() => history.length")
    except Exception: n = "?"
    print(f"  {tag}: url={page.url} history.length={n} viewer={await page.locator(tid('story-viewer')).count()} home={await page.locator(tid('home-screen')).count()}", flush=True)
    if tag.endswith("after back"):  # browser Back after a story's button returns to Home inside the app (iteration 199)
        check(f"{tag}: Back lands on Home", page.url.rstrip("/") == BASE.rstrip("/") and await page.locator(tid("home-screen")).count() == 1, page.url)

async def fresh(p, path=None):
    b, page = await setup(p)
    await page.goto(BASE); await page.wait_for_selector(tid("home-screen"), timeout=60000); await asyncio.sleep(2)
    return b, page

async def run():
    async with async_playwright() as p:
        # A: tab Rank then Back
        b, page = await fresh(p); await hist(page, "A start")
        await page.click(tid("tab-rank")); await asyncio.sleep(2); await hist(page, "A on rank")
        await page.go_back(); await asyncio.sleep(2); await hist(page, "A after back")
        await b.close()
        # B: story -> Rank button -> Back
        b, page = await fresh(p)
        await page.click(tid("story-ring-pyq")); await page.wait_for_selector(tid("story-viewer")); await wait_live(page, "pyq"); await hist(page, "B viewer")
        await page.click(tid("story-action-2")); await asyncio.sleep(2.5); await hist(page, "B on rank")
        await page.go_back(); await asyncio.sleep(2); await hist(page, "B after back")
        await b.close()
        # C: story -> feature button (router.replace) -> Back
        b, page = await fresh(p)
        await page.click(tid("story-ring-pyq")); await page.wait_for_selector(tid("story-viewer")); await wait_live(page, "pyq")
        await page.click(tid("story-action")); await asyncio.sleep(2.5); await hist(page, "C on feature")
        await page.go_back(); await asyncio.sleep(2); await hist(page, "C after back")
        await b.close()
        # D: story (Friends) -> Rapid Fire button (dismissTo tab) -> Back
        b, page = await fresh(p)
        await page.click(tid("story-ring-friends")); await page.wait_for_selector(tid("story-viewer")); await wait_live(page, "friends")
        await page.click(tid("story-action")); await asyncio.sleep(2.5); await hist(page, "D on rapid")
        await page.go_back(); await asyncio.sleep(2); await hist(page, "D after back")
        await b.close()
    print("blocked:", blocked, "errs:", errs[:3])
    print(f"RESULT back: {len(OK)} passed, {len(BAD)} failed: {BAD}")
asyncio.run(run())
sys.exit(1 if BAD else 0)
