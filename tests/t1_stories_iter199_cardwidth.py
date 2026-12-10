# T1 iter 199: width of the active story's card (jewel / soon) on every slide while tapping through all stories.
import asyncio, sys
mode = sys.argv[3] if len(sys.argv) > 3 else "normal"
sys.argv = ["x", "probe", sys.argv[1] if len(sys.argv) > 1 else "390", sys.argv[2] if len(sys.argv) > 2 else "844"]
exec(open("/app/tests/t1_stories_iter199.py").read().split("async def main():")[0])

async def card(page):
    return await page.evaluate("""() => { const pg=[...document.querySelectorAll('[data-testid^="story-page-"]')].find(e=>{const r=e.getBoundingClientRect(); return Math.abs(r.left)<2 && r.width>100});
        if(!pg) return null; const j=pg.querySelector('[data-testid^="story-jewel"],[data-testid="story-soon"]'); if(!j) return [pg.dataset.testid.slice(11), 'none'];
        return [pg.dataset.testid.slice(11), Math.round(j.getBoundingClientRect().width)] }""")

async def run():
    async with async_playwright() as p:
        b, page = await setup(p, reduced="reduce" if mode == "reduce" else None)
        await page.click(tid("story-ring-friends")); await page.wait_for_selector(tid("story-viewer")); await wait_live(page, "friends"); await asyncio.sleep(0.6)
        res = []
        for _ in range(40):
            if not await page.locator(tid("story-viewer")).count(): break
            res.append(await card(page))
            await page.mouse.click(W * 0.85, H * 0.45); await asyncio.sleep(0.9)
        squeezed = sorted({r[0] for r in res if r and isinstance(r[1], int) and r[1] < W * 0.6})
        print("  widths:", res)
        check(f"{mode}: no squeezed story card while tapping through ({W})", not squeezed, squeezed)
        await b.close()
asyncio.run(run())
print(f"RESULT cardwidth {mode} {W}: {len(OK)} passed, {len(BAD)} failed: {BAD}")
sys.exit(1 if BAD else 0)
