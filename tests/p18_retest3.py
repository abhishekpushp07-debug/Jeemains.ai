# Phase 18 retest part 3 (TEST-ONLY, iteration 368): Mission share card gold text on royal, sampled (light + dark).
import asyncio, json
from playwright.async_api import async_playwright
import p18_retest as T
from p18_retest import sample, ctx_for, go
T.COLLECT = T.COLLECT.replace("p==='fixed'||p==='sticky'", "p==='fixed'")


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for th in ('light', 'dark'):
            ctx, pg = await ctx_for(b, th)
            await go(pg, '/mission', 5000)
            print(th, pg.url, 'cards', await pg.locator('.ms-card, [class*=ms-card]').count())
            res = await sample(pg)
            for e in res:
                if e['y'] > 290 and e['x'] < 620 and e['y'] < 760:
                    print('  ', e['t'][:30], '|', e['id'][:30], e['r'], e['worst'], e['fg'], e['bg'])
            await pg.screenshot(path=f'/tmp/p18r3_{th}_mission.jpg', quality=40, type='jpeg')
            await ctx.close()
        await b.close()

asyncio.run(main())
