# Phase 19 retest (TEST-ONLY, testing agent, iteration 369b): keyboard ring on dark feature cards measured on real pixels.
# For each target: Tab until it is focused (fallback: focus() after a Tab, keyboard modality), screenshot the box +-10 px
# before (blurred) and after (focused). Pixels that changed and are close to the outline colour = ring pixels.
# Ring contrast = outline colour vs the pixels the ring is drawn next to (pre-focus pixels at ring spots + the pixels just
# inside/outside the ring after focus). Also counts ring pixels per side (clipping check).
import asyncio, io, json, re, sys, statistics
from PIL import Image
sys.path.insert(0, '/app/tests')
from playwright.async_api import async_playwright
from p18_retest import BASE, AID, mocks, cr, rgba
from p19_focus import player_mocks, PID

TARGETS = [
    ('out', '/', '[data-testid=series-feature-cta]'),
    ('student', '/home', '[data-testid=series-feature-cta]'),
    ('student', f'/results/{AID}', '[data-testid=a2-verdict]'),
    ('student', f'/results/{AID}', 'button[data-testid^=a2-tile-]'),
    ('student', f'/results/{AID}', '[data-testid^=a2-info-]'),
    ('student', f'/attempts/{PID}', '.player-header a[href]'),
    ('student', '/rank', '.rk-tile'),
    ('student', '/series/all-india-jee', '[data-testid=today-analysis-button]'),
    ('student', '/series/all-india-jee', '[data-testid=today-marks-button]'),
]
INFO = """(s)=>{const e=document.querySelector(s); if(!e) return null; e.scrollIntoView({block:'center'}); const r=e.getBoundingClientRect(); const c=getComputedStyle(e);
 return {x:r.left,y:r.top,w:r.width,h:r.height,dis:e.disabled||false}}"""
ACT = """(s)=>{const a=document.activeElement; const e=document.querySelector(s); if(!a||!e) return null; const c=getComputedStyle(a);
 return {same:a===e, fv:a.matches(':focus-visible'), oc:c.outlineColor, ow:c.outlineWidth, oo:c.outlineOffset, os:c.outlineStyle, bs:c.boxShadow}}"""


async def one(b, theme, who, url, sel):
    c = await b.new_context(viewport={'width': 1440, 'height': 900})
    await c.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
    pg = await c.new_page()
    if who == 'student':
        r = await pg.request.post(BASE + '/api/auth/phone', data={'phone': '6000000933', 'pin': '4821'}); assert r.status == 200
        await mocks(pg, result=True); await player_mocks(pg)
    await pg.goto(BASE + url, wait_until='domcontentloaded'); await pg.wait_for_timeout(5000)
    await pg.add_style_tag(content='*{transition:none!important;animation:none!important}')
    inf = await pg.evaluate(INFO, sel)
    if not inf: await c.close(); return {'sel': sel, 'err': 'not found', 'url': pg.url.replace(BASE, '')}
    if inf['dis']: await c.close(); return {'sel': sel, 'err': 'disabled (not focusable)'}
    await pg.wait_for_timeout(300); inf = await pg.evaluate(INFO, sel)
    clip = {'x': max(0, inf['x'] - 10), 'y': max(0, inf['y'] - 10), 'width': inf['w'] + 20, 'height': inf['h'] + 20}
    before = Image.open(io.BytesIO(await pg.screenshot(clip=clip, type='png'))).convert('RGB')
    how = 'tab'
    a = None
    for i in range(90):
        await pg.keyboard.press('Tab')
        a = await pg.evaluate(ACT, sel)
        if a and a['same']: break
    else:
        how = 'focus()'; await pg.keyboard.press('Tab'); await pg.focus(sel); a = await pg.evaluate(ACT, sel)
    await pg.evaluate(INFO, sel); await pg.wait_for_timeout(250)
    inf2 = await pg.evaluate(INFO, sel)
    clip2 = {'x': max(0, inf2['x'] - 10), 'y': max(0, inf2['y'] - 10), 'width': inf2['w'] + 20, 'height': inf2['h'] + 20}
    if abs(clip2['y'] - clip['y']) > 1:  # scrolled by tab: retake before
        await pg.evaluate('document.activeElement.blur()'); await pg.wait_for_timeout(150)
        before = Image.open(io.BytesIO(await pg.screenshot(clip=clip2, type='png'))).convert('RGB')
        await pg.keyboard.press('Shift+Tab'); await pg.keyboard.press('Tab'); a = await pg.evaluate(ACT, sel); await pg.wait_for_timeout(150)
    after = Image.open(io.BytesIO(await pg.screenshot(clip=clip2, type='png'))).convert('RGB')
    await pg.screenshot(path=f"/tmp/p19r_{theme}_{re.sub('[^a-z0-9]', '', sel)[:20]}.jpg", type='jpeg', quality=40, clip={'x': max(0, clip2['x'] - 30), 'y': max(0, clip2['y'] - 30), 'width': clip2['width'] + 60, 'height': clip2['height'] + 60})
    oc, _ = rgba(a['oc']) if a else ([0, 0, 0], 1)
    W, H = after.size
    ring, sides = [], {'top': 0, 'bottom': 0, 'left': 0, 'right': 0}
    for y in range(min(H, before.size[1])):
        for x in range(min(W, before.size[0])):
            p, q = after.getpixel((x, y)), before.getpixel((x, y))
            if sum(abs(p[k] - q[k]) for k in range(3)) > 40 and sum(abs(p[k] - oc[k]) for k in range(3)) < 45:
                ring.append((x, y, q))
                if y < H * .25: sides['top'] += 1
                if y > H * .75: sides['bottom'] += 1
                if x < W * .25: sides['left'] += 1
                if x > W * .75: sides['right'] += 1
    # adjacent pixels: pre-focus ground at ring spots
    rs = sorted(cr(oc, q) for _, _, q in ring)
    res = {'theme': theme, 'url': url[:30], 'sel': sel, 'how': how, 'fv': a and a['fv'], 'oc': a and a['oc'], 'oo': a and a['oo'], 'ow': a and a['ow'],
           'ring_px': len(ring), 'sides': sides}
    if rs:
        res['ring_vs_ground_median'] = round(statistics.median(rs), 2); res['ring_vs_ground_p10'] = round(rs[len(rs) // 10], 2)
        res['pass'] = res['ring_vs_ground_p10'] >= 3 and min(sides.values()) > 10
    else:
        res['pass'] = False
    await c.close(); return res


async def main():
    out = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for th in ('light', 'dark'):
            for who, url, sel in TARGETS:
                try: r = await one(b, th, who, url, sel)
                except Exception as e: r = {'theme': th, 'sel': sel, 'err': str(e)[:160]}
                out.append(r); print(json.dumps(r), flush=True)
        await b.close()
    json.dump(out, open('/tmp/p19_ring.json', 'w'), indent=1)

if __name__ == '__main__':
    asyncio.run(main())
