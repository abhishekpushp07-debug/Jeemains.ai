# TEST-ONLY debug: why few texts measured on a page
import asyncio, sys, io
sys.path.insert(0, '/app/tests')
from PIL import Image
from playwright.async_api import async_playwright
from p19_walk import ctx, go, COLLECT_ALL
U = sys.argv[1]; W = int(sys.argv[2]); TH = sys.argv[3] if len(sys.argv) > 3 else 'light'


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); c, pg = await ctx(b, TH, W, U.startswith('/super'))
        await go(pg, U); from p19_walk import SETTLE; await pg.evaluate(SETTLE); await pg.wait_for_timeout(300)
        els = await pg.evaluate(COLLECT_ALL)
        allt = await pg.evaluate("()=>[...document.querySelectorAll('body *')].filter(e=>[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())).length")
        img = Image.open(io.BytesIO(await pg.screenshot(full_page=True, type='png')))
        dims = await pg.evaluate("[document.documentElement.scrollHeight, document.body.scrollHeight, innerHeight]")
        print('url', pg.url, 'collected', len(els), 'all text els', allt, 'img', img.size, 'dims', dims)
        out = [e for e in els if e['y'] + e['h'] > img.size[1] or e['x'] + e['w'] > img.size[0] or e['x'] < 0]
        print('out of image', len(out), [(e['t'][:20], int(e['y']), int(e['x']), int(e['w'])) for e in out[:8]])
        await pg.screenshot(path=f'/tmp/p19dbg.jpg', quality=40, type='jpeg')
        await b.close()
asyncio.run(main())
