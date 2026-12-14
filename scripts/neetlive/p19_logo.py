"""TEST-ONLY tooling (NeetLive Phase 19, REQ-186 / JRN-169): logo crispness at DPR 1 / 2 / 3 (light, dark), favicon and og:image checks, print styles,
reduced-motion. Public pages only (no sign-in), preview URL. Writes /root/p2/p19_logo/*.png and prints one JSON line.
python3 scripts/neetlive/p19_logo.py"""
import asyncio, io, json, os
from urllib.request import urlopen
from PIL import Image
from playwright.async_api import async_playwright

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
OUT = '/root/p2/p19_logo'


def fetch(path):
    with urlopen(BASE + path, timeout=30) as r:
        return r.status, r.headers.get('content-type', ''), r.read()


async def main():
    os.makedirs(OUT, exist_ok=True); res = {'logo': {}}
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for theme in ('light', 'dark'):
            for dpr in (1, 2, 3):
                ctx = await br.new_context(viewport={'width': 390, 'height': 800}, device_scale_factor=dpr)
                await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
                pg = await ctx.new_page(); await pg.goto(BASE + '/', wait_until='networkidle')
                logo = pg.locator('header img').first
                info = await logo.evaluate("e => ({src: e.currentSrc || e.src, natural: [e.naturalWidth, e.naturalHeight], box: [e.getBoundingClientRect().width, e.getBoundingClientRect().height], ground: getComputedStyle(e.closest('header')).backgroundColor})")
                png = await logo.screenshot(); Image.open(io.BytesIO(png)).save(f'{OUT}/logo_{theme}_x{dpr}.png')
                im = Image.open(io.BytesIO(png)); info['shot_px'] = im.size
                # crisp: an SVG paints at device pixels; a raster must carry ≥ box × DPR pixels
                info['crisp'] = info['src'].endswith('.svg') or (info['natural'][0] >= info['box'][0] * dpr - 1)
                res['logo'][f'{theme}_x{dpr}'] = info
                if theme == 'light' and dpr == 1:
                    res['favicon_links'] = await pg.evaluate("[...document.querySelectorAll('link[rel~=icon],link[rel=apple-touch-icon]')].map(l => l.getAttribute('href'))")
                    res['og'] = await pg.evaluate("[...document.querySelectorAll('meta[property^=\"og:\"]')].map(m => [m.getAttribute('property'), m.getAttribute('content')])")
                await ctx.close()
        ctx = await br.new_context(viewport={'width': 390, 'height': 800}, reduced_motion='reduce'); pg = await ctx.new_page()
        await pg.goto(BASE + '/', wait_until='networkidle')
        res['reduced_motion'] = await pg.evaluate("""() => { const long = [...document.querySelectorAll('body *')].filter(e => { const c = getComputedStyle(e);
            const d = Math.max(...c.animationDuration.split(',').map(parseFloat)) * (c.animationIterationCount.includes('infinite') ? 99 : 1); return c.animationName !== 'none' && d > 0.05; });
            return {matches: matchMedia('(prefers-reduced-motion: reduce)').matches, still_animating: long.length, sample: long.slice(0, 5).map(e => e.className.toString().slice(0, 40))}; }""")
        async def fetch(path):
            r = await pg.request.get(path if path.startswith('http') else BASE + path); b = await r.body()
            return r.status, r.headers.get('content-type', ''), b
        for href in res['favicon_links']:
            st, ct, body = await fetch(href)
            res.setdefault('favicon', []).append([href, st, ct, len(body), Image.open(io.BytesIO(body)).size])
        og = dict(res['og']).get('og:image', '')
        st, ct, body = await fetch(og)
        res['og_image'] = [og, st, ct, Image.open(io.BytesIO(body)).size, len(body)]
        await br.close()
    print(json.dumps(res))


asyncio.run(main())
