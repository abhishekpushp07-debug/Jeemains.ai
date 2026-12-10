# T1 iter 199: squeezed jewel card on JEE PYQs slide 2 after arriving from Friends by taps (seen in the walk screenshots).
import asyncio, sys
sys.argv = ["x", "probe", sys.argv[1] if len(sys.argv) > 1 else "375", sys.argv[2] if len(sys.argv) > 2 else "667"]
exec(open("/app/tests/t1_stories_iter199.py").read().split("async def main():")[0])

async def jewel(page):
    return await page.evaluate("""() => { const pg=[...document.querySelectorAll('[data-testid^="story-page-"]')].find(e=>{const r=e.getBoundingClientRect(); return Math.abs(r.left)<2 && r.width>100});
        if(!pg) return null; const s=pg.querySelector('[data-testid="story-slide"]'); const j=s && s.querySelector('[data-testid^="story-jewel"]'); if(!j) return pg.dataset.testid+' no jewel';
        const r=j.getBoundingClientRect(), sr=s.getBoundingClientRect(); return pg.dataset.testid+` jewel x=${Math.round(r.left)} w=${Math.round(r.width)} slideW=${Math.round(sr.width)} tf=${getComputedStyle(j).transform} inline=${j.getAttribute('style')} parentW=${Math.round(j.parentElement.getBoundingClientRect().width)} childInline=${(j.firstElementChild&&j.firstElementChild.getAttribute('style')||'').slice(0,200)}` }""")

async def run():
    async with async_playwright() as p:
        b, page = await setup(p)
        await page.click(tid("story-ring-friends")); await page.wait_for_selector(tid("story-viewer")); await wait_live(page, "friends")
        for _ in range(3):
            await page.mouse.click(W * 0.85, H * 0.45); await asyncio.sleep(0.9)
        print("  at:", await label(page), await jewel(page))
        await page.mouse.click(W * 0.85, H * 0.45)
        for t in (0.3,):
            await asyncio.sleep(t - (0 if t == 0.3 else prev_t[0])); prev_t[0] = t
            print(f"  t={t}: {await label(page)} :: {await jewel(page)}", flush=True)
        await page.screenshot(path=f"{OUT}/squeeze_{W}.jpeg", quality=40)
        await b.close()
prev_t = [0.3]
asyncio.run(run())
