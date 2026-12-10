# T1 iter 199: does the slide card render squeezed after tap-right at 340x720? Screens at several times.
import asyncio, sys
sys.argv = ["x", "probe", sys.argv[1] if len(sys.argv) > 1 else "340", sys.argv[2] if len(sys.argv) > 2 else "720"]
exec(open("/app/tests/t1_stories_iter199.py").read().split("async def main():")[0])

async def run():
    async with async_playwright() as p:
        b, page = await setup(p)
        await page.click(tid("story-ring-pyq")); await page.wait_for_selector(tid("story-viewer")); await wait_live(page, "pyq")
        await asyncio.sleep(1)
        for round_ in range(2):
            await page.mouse.click(W * 0.85, H * 0.45)
            for t in (0.15, 0.6, 1.5, 3.0):
                await asyncio.sleep(t if t == 0.15 else t - prev)
                prev = t
                bb = await page.evaluate("""() => { const pg=[...document.querySelectorAll('[data-testid^="story-page-"]')].find(e=>Math.abs(e.getBoundingClientRect().left)<2);
                    const j=pg && pg.querySelector('[data-testid^="story-jewel"]'); if(!j) return null; const r=j.getBoundingClientRect(); return [Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height), getComputedStyle(j).transform, getComputedStyle(j).opacity] }""")
                print(f"round {round_} t={t}: jewel {bb}  label={await label(page)}", flush=True)
                await page.screenshot(path=f"{OUT}/probe_{W}_{round_}_{t}.jpeg", quality=40)
            prev = 0
        await b.close()
prev = 0
asyncio.run(run())
