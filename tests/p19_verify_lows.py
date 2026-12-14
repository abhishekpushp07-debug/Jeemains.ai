# TEST-ONLY verifier (iteration 369): re-check every low from p19_walk on the viewport (element scrolled into view, text hidden),
# so full-page re-layout / clipped scrollers cannot fake a ground. Prints ratio = computed text colour vs median ground.
import asyncio, json, sys, io, statistics, glob
from PIL import Image
sys.path.insert(0, '/app/tests')
from playwright.async_api import async_playwright
from p19_walk import ctx, go, HIDE, SETTLE
from p18_retest import cr, rgba


async def main():
    lows = []
    for f in glob.glob('/tmp/p19_walk_*.json'):
        for k, v in json.load(open(f)).items():
            th, w, u = k.split('|', 2)
            for x in v.get('low', []): lows.append((th, int(w), u, x))
    async with async_playwright() as p:
        b = await p.chromium.launch(); cur = None
        for th, w, u, x in lows:
            if (th, w, u.startswith('/super')) != cur:
                if cur: await c.close()
                c, pg = await ctx(b, th, w, u.startswith('/super')); cur = (th, w, u.startswith('/super')); last = None
            if last != u: await go(pg, u, 4500); await pg.evaluate(SETTLE); last = u
            loc = pg.locator(f"[data-testid='{x['id']}']").filter(has_text=x['t'][:20]).first
            try:
                await loc.scroll_into_view_if_needed(timeout=3000); await pg.wait_for_timeout(300)
                box = await loc.evaluate("(e,t)=>{const w=document.createTreeWalker(e,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(n.textContent.trim().startsWith(t)){const r=document.createRange();r.selectNodeContents(n);const b=r.getBoundingClientRect();return [b.left,b.top,b.width,b.height,getComputedStyle(n.parentElement).color]}}return null}", x['t'][:15])
                h = await pg.add_style_tag(content=HIDE + ' *{transition:none!important}'); await pg.wait_for_timeout(150)
                img = Image.open(io.BytesIO(await pg.screenshot(type='png'))).convert('RGB'); await h.evaluate('e=>e.remove()')
                x0, y0, x1, y1 = int(box[0]), int(box[1]), int(box[0] + box[2]), int(box[1] + box[3])
                px = list(img.crop((x0, y0, x1, y1)).get_flattened_data()); bg = [statistics.median(q[k] for q in px) for k in range(3)]
                fg, al = rgba(box[4]); fgc = [fg[k] * al + bg[k] * (1 - al) for k in range(3)]
                print(th, w, u[:45], x['id'], repr(x['t'][:25]), 'walk', x['r'], '-> viewport', round(cr(fgc, bg), 2), 'bg', [round(v) for v in bg], 'fg', box[4])
            except Exception as ex:
                print(th, w, u[:45], x['id'], 'ERR', str(ex)[:80])
        await b.close()
asyncio.run(main())
