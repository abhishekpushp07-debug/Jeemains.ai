# Phase 19 keyboard walk (TEST-ONLY, testing agent, iteration 369): Tab x45 on landing, home, player, result, Super Admin home,
# light + dark. Each focused control: outline / box-shadow must be visible; the ring colour is compared with the ground
# 7-10 px outside the box on real pixels (3:1). Player and result are route-mocked (no attempt is created, writes are answered locally).
import asyncio, json, sys, io, re, time, statistics
from PIL import Image
sys.path.insert(0, '/app/tests')
from playwright.async_api import async_playwright
from p18_retest import BASE, OWNER, AID, MOCK, mocks, cr, rgba

PID = 'TEST_p19_player'
FOC = r"""() => {const e=document.activeElement; if(!e||e===document.body)return null; const c=getComputedStyle(e); const r=e.getBoundingClientRect();
 return {tag:e.tagName, id:(e.dataset.testid||e.getAttribute('aria-label')||e.textContent.trim()||e.className).toString().slice(0,40), os:c.outlineStyle, ow:parseFloat(c.outlineWidth), oc:c.outlineColor, oo:parseFloat(c.outlineOffset), bs:c.boxShadow,
  x:r.left, y:r.top, w:r.width, h:r.height, vis:r.width>0&&r.height>0&&r.bottom>0&&r.top<innerHeight, fv:e.matches(':focus-visible')}}"""


def player_body():
    b = json.loads(MOCK['/api/attempts/AID']['body']); d = b['data']; now = time.time()
    d.update(id=PID, status='in_progress', submitted_at=None, reason=None, receipt=None, summary=None, solution=None, answers={}, started_at=now - 60, deadline=now + 3600, server_now=now, visited=[])
    return json.dumps(b)


async def player_mocks(pg):
    body = player_body()
    async def h(route):
        if route.request.method == 'GET' and re.search(r'/api/attempts/' + PID + r'(\?.*)?$', route.request.url):
            await route.fulfill(status=200, content_type='application/json', body=body)
        elif route.request.method == 'GET':
            await route.fulfill(status=200, content_type='application/json', body=json.dumps({'data': None, 'error': None, 'meta': {'api_version': 1}}))
        else:  # never write: answer locally
            await route.fulfill(status=200, content_type='application/json', body=json.dumps({'data': {'ok': True}, 'error': None, 'meta': {'api_version': 1}}))
    await pg.route(re.compile(r'.*/api/attempts/' + PID + r'.*'), h)


async def walk(b, theme, who, url, w=1440):
    ctx = await b.new_context(viewport={'width': w, 'height': 900}, storage_state=OWNER if who == 'owner' else None)
    await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
    pg = await ctx.new_page()
    if who == 'student':
        r = await pg.request.post(BASE + '/api/auth/phone', data={'phone': '6000000933', 'pin': '4821'}); assert r.status == 200
        await mocks(pg, result=True); await player_mocks(pg)
    await pg.goto(BASE + url, wait_until='domcontentloaded'); await pg.wait_for_timeout(5000)
    seen, bad, lowring, steps = set(), [], [], 0
    for i in range(45):
        await pg.keyboard.press('Tab'); await pg.wait_for_timeout(120)
        f = await pg.evaluate(FOC)
        if not f: continue
        key = f['tag'] + f['id'] + str(round(f['x'])) + str(round(f['y']))
        if key in seen: continue
        seen.add(key); steps += 1
        ring = f['os'] not in ('none', 'hidden') and f['ow'] >= 2
        if not ring and (not f['bs'] or f['bs'] == 'none'):
            bad.append({k: f[k] for k in ('tag', 'id', 'os', 'ow', 'bs', 'fv')}); continue
        if ring and f['vis']:
            png = Image.open(io.BytesIO(await pg.screenshot(type='png'))).convert('RGB'); W, H = png.size
            off = f['oo'] + f['ow'] + 4
            pts = [(int(f['x'] + f['w'] / 2), int(f['y'] - off)), (int(f['x'] + f['w'] / 2), int(f['y'] + f['h'] + off)), (int(f['x'] - off), int(f['y'] + f['h'] / 2)), (int(f['x'] + f['w'] + off), int(f['y'] + f['h'] / 2))]
            grounds = [png.getpixel(p) for p in pts if 0 <= p[0] < W and 0 <= p[1] < H]
            oc, al = rgba(f['oc'])
            if grounds:
                worst = min(cr(oc, g) for g in grounds)
                if worst < 3: lowring.append({'id': f['id'], 'tag': f['tag'], 'ring': f['oc'], 'ground': grounds, 'r': round(worst, 2)})
    final = pg.url.replace(BASE, '')
    if who == 'student' and 'attempts' in url:
        await pg.screenshot(path=f'/tmp/p19f_{theme}_player.jpg', quality=40, type='jpeg')
    await ctx.close()
    return {'url': final, 'controls': steps, 'no_ring': bad, 'ring_below_3': lowring}


async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for th in ('light', 'dark'):
            for who, name, url in (('out', 'landing', '/'), ('student', 'home', '/home'), ('student', 'player', f'/attempts/{PID}'), ('student', 'result', f'/results/{AID}'), ('owner', 'sa_home', '/super-admin')):
                r = out[f'{th}|{name}'] = await walk(b, th, who, url)
                print(th, name, r['url'][:50], 'controls', r['controls'], 'no_ring', len(r['no_ring']), 'ring<3', len(r['ring_below_3']), flush=True)
                for x in r['no_ring'][:5]: print('   NO RING', x)
                for x in r['ring_below_3'][:5]: print('   LOW RING', x)
        await b.close()
    json.dump(out, open('/tmp/p19_focus.json', 'w'), indent=1)

if __name__ == '__main__':
    asyncio.run(main())
