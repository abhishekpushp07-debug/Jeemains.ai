# Phase 18 retest (TEST-ONLY, testing agent, iteration 368): gradient-aware contrast walker (render-and-sample: hide all text,
# screenshot, median ground under each text box vs its computed colour), pink scan, and the specific retest items.
# Uses route mocks only (no data written). Run: python /app/tests/p18_retest.py
import asyncio, json, re, io, statistics
from PIL import Image
from playwright.async_api import async_playwright

BASE = [l.split('=', 1)[1].strip().strip('"') for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
OWNER = '/tmp/p18_owner_state.json'
SRC = open('/app/tests/p18_walk.py').read()
BANNED = re.search(r'BANNED = r"""(.*?)"""', SRC, re.S).group(1)
MOCK = json.load(open('/tmp/p18t/mock.json')); AID = MOCK['attempt_id']

DATES = ['2026-12-09', '2026-12-10', '2026-12-11', '2026-12-12']
SUBJ = lambda s: {'Physics': {'score': s, 'maximum': 40, 'accuracy': 60, 'attempted': 8, 'count': 10}, 'Chemistry': {'score': s - 4, 'maximum': 40, 'accuracy': 50, 'attempted': 7, 'count': 10}, 'Mathematics': {'score': s - 8, 'maximum': 40, 'accuracy': 40, 'attempted': 6, 'count': 10}}
HIST = {'items': [{'id': f'TEST_p18_{i}', 'title': f'TEST_Day {i+1}', 'mode': 'series_live', 'series_date': d, 'status': 'completed', 'started_at': 1765260000 + i * 86400, 'submitted_at': 1765263600 + i * 86400,
                   'summary': {'score': 40 + i * 6, 'maximum': 120, 'correct': 12 + i, 'incorrect': 5, 'skipped': 13 - i, 'accuracy': 70 + i, 'attempt_rate': 55 + i * 5}} for i, d in enumerate(DATES)], 'total': 4, 'page': 1}
DAYS = [{'day': i + 1, 'date': d, 'attempt_id': f'TEST_p18_{i}', 'mode': 'live', 'score': 40 + i * 6, 'maximum': 120, 'accuracy': 70 + i, 'attempt_rate': 55 + i * 5, 'correct': 12 + i, 'incorrect': 5, 'skipped': 13 - i,
         'minutes': 50 + i * 3, 'sec_per_attempted': 150, 'subjects': SUBJ(20 + i * 2), 'class': {'state': 'ready', 'students': 30, 'average': 45, 'topper': 90, 'accuracy': 60}} for i, d in enumerate(DATES)]
INS = {'total_days': 50, 'days': DAYS, 'subjects': [{'subject': n, 'points': [{'day': i + 1, 'score': 20 + i, 'maximum': 40, 'accuracy': 50} for i in range(4)], 'average': 21, 'best': 23, 'maximum': 40, 'direction': 'up', 'change': 3, 'lost': 70, 'accuracy': 50} for n in ('Physics', 'Chemistry', 'Mathematics')],
       'chapters': [], 'chapters_tagged': False, 'overall': {'days': 4, 'live_days': 4, 'average': 49, 'best': 58, 'direction': 'up', 'change': 6, 'accuracy': 71.5, 'accuracy_direction': 'up', 'accuracy_change': 1, 'minutes': 54, 'compared_days': 4, 'above_average_days': 2}}
ENV = lambda d: json.dumps({'data': d, 'error': None, 'meta': {'api_version': 1}})

COLLECT = r"""() => {
 const out=[];
 for(const el of document.querySelectorAll('body *')){
  if(el.closest('svg'))continue;
  const cs=getComputedStyle(el); if(cs.display==='contents'||cs.visibility==='hidden'||+cs.opacity===0)continue;
  if(!el.checkVisibility({checkOpacity:true,checkVisibilityCSS:true}))continue;
  if(![...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()))continue;
  let fixed=false; for(let e=el;e;e=e.parentElement){const p=getComputedStyle(e).position;if(p==='fixed'||p==='sticky'){fixed=true;break;}} if(fixed)continue;
  let grad=false; for(let e=el;e;e=e.parentElement){const c=getComputedStyle(e);if(c.backgroundImage&&c.backgroundImage!=='none'){grad=true;break;} const m=c.backgroundColor.match(/[\d.]+/g); if(m&&(m.length<4||+m[3]>.99))break;}
  const range=document.createRange(); range.selectNodeContents(el); const rr=range.getBoundingClientRect(); const r=rr.width>2?rr:el.getBoundingClientRect();
  if(r.width<3||r.height<3)continue;
  const fs=parseFloat(cs.fontSize),fw=+cs.fontWeight;
  out.push({t:el.textContent.trim().slice(0,40),id:(el.dataset.testid||el.closest('[data-testid]')?.dataset.testid||el.className||el.tagName).toString().slice(0,50),
   fg:cs.color,x:r.left+scrollX,y:r.top+scrollY,w:r.width,h:r.height,big:fs>=24||(fs>=18.6&&fw>=700),grad,dis:!!el.closest('[disabled],[aria-disabled=true]')});
 }
 return out;
}"""
HIDE = "*,*::before,*::after{color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important;text-decoration-color:transparent!important;caret-color:transparent!important}"
CALM = "*,*::before,*::after{animation:none!important;transition:none!important}"


def lum(c):
    f = lambda v: (v / 255) / 12.92 if v / 255 <= .03928 else (((v / 255) + .055) / 1.055) ** 2.4
    return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2])


def cr(a, b):
    x, y = lum(a), lum(b); return (max(x, y) + .05) / (min(x, y) + .05)


def rgba(s):
    a = [float(v) for v in re.findall(r'[\d.]+', s)]
    if s.startswith('color(srgb'): a = [v * 255 for v in a[:3]] + a[3:]
    return a[:3], (a[3] if len(a) > 3 else 1)


async def sample(pg, only=None):
    els = await pg.evaluate(COLLECT)
    h = await pg.add_style_tag(content=HIDE); await pg.wait_for_timeout(150)
    img = Image.open(io.BytesIO(await pg.screenshot(full_page=True, type='png'))).convert('RGB')
    await h.evaluate('e=>e.remove()')
    W, H = img.size; res = []
    for e in els:
        if only and not re.search(only, e['id'] + ' ' + e['t']): continue
        x0, y0, x1, y1 = int(e['x']), int(e['y']), int(e['x'] + e['w']), int(e['y'] + e['h'])
        if x1 > W or y1 > H or x0 < 0 or y0 < 0: continue
        px = list(img.crop((x0, y0, x1, y1)).resize((min(40, x1 - x0), min(20, y1 - y0))).getdata())
        bg = [statistics.median(p[k] for p in px) for k in range(3)]
        fg, al = rgba(e['fg']); fgc = [fg[k] * al + bg[k] * (1 - al) for k in range(3)]
        worst = min(cr(fgc, p) for p in px)  # worst single ground pixel under the box
        e.update(r=round(cr(fgc, bg), 2), worst=round(worst, 2), bg='rgb(%d,%d,%d)' % tuple(bg)); res.append(e)
    return res


def low(res, grad_only=False):
    return [{k: e[k] for k in ('t', 'id', 'r', 'worst', 'fg', 'bg', 'grad')} for e in res if not e['dis'] and rgba(e['fg'])[1] > 0.05 and e['r'] < (3 if e['big'] else 4.5) and (e['grad'] or not grad_only)]


async def mocks(pg, hist=False, result=False):
    if hist:
        await pg.route(re.compile(r'.*/api/series/all-india-jee/history.*'), lambda r: r.fulfill(status=200, content_type='application/json', body=ENV(HIST)))
        await pg.route(re.compile(r'.*/api/series/all-india-jee/insights.*'), lambda r: r.fulfill(status=200, content_type='application/json', body=ENV(INS)))
    if result:
        async def h(route):
            u = route.request.url.split('/api/', 1)[1]; key = '/api/' + u.replace(AID, 'AID')
            m = MOCK.get(key) or MOCK.get(key.split('?')[0])
            if m: await route.fulfill(status=m['status'], content_type='application/json', body=m['body'])
            else: await route.continue_()
        await pg.route(re.compile(r'.*/api/attempts/' + AID + r'.*'), h)
        await pg.route(re.compile(r'.*/api/auth/me$'), lambda r: r.fulfill(status=200, content_type='application/json', body=MOCK['/api/auth/me']['body']))


async def ctx_for(b, theme, owner=False):
    ctx = await b.new_context(viewport={'width': 1440, 'height': 900}, storage_state=OWNER if owner else None)
    await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
    pg = await ctx.new_page()
    if not owner:
        r = await pg.request.post(BASE + '/api/auth/phone', data={'phone': '6000000933', 'pin': '4821'}); assert r.status == 200, r.status
    return ctx, pg


async def go(pg, u, wait=4500):
    await pg.goto(BASE + u, wait_until='domcontentloaded'); await pg.wait_for_timeout(wait)
    await pg.add_style_tag(content=CALM)
    await pg.evaluate("window.scrollTo(0,document.body.scrollHeight)"); await pg.wait_for_timeout(500); await pg.evaluate("window.scrollTo(0,0)"); await pg.wait_for_timeout(300)


async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for th in ('light', 'dark'):
            R = out[th] = {}
            # 1. Result overview hero
            ctx, pg = await ctx_for(b, th); await mocks(pg, result=True)
            await go(pg, f'/results/{AID}', 6000)
            R['result_url'] = pg.url.replace(BASE, '')
            hero = await sample(pg)
            R['hero'] = [{k: e[k] for k in ('t', 'id', 'r', 'worst', 'fg', 'bg')} for e in hero if re.search(r'SAWAAL|^#\d|^\d+(\.\d+)?%$', e['t'])]
            R['result_low'] = low(hero); R['result_pink'] = await pg.evaluate(BANNED)
            await pg.screenshot(path=f'/tmp/p18r_{th}_result.jpg', quality=40, type='jpeg')
            await ctx.close()
            # 2. Series hub real (empty) + mocked history
            for tag, hist in (('hub_real', False), ('hub_mock', True)):
                ctx, pg = await ctx_for(b, th); await mocks(pg, hist=hist)
                await go(pg, '/series/all-india-jee')
                res = await sample(pg)
                R[tag] = {'low': low(res), 'pink': await pg.evaluate(BANNED),
                          'empty': [{k: e[k] for k in ('t', 'r', 'worst', 'fg', 'bg')} for e in res if e['id'].startswith('series-results-empty') or 'sh-empty' in e['id']],
                          'red': [{k: e[k] for k in ('t', 'id', 'r', 'worst', 'fg', 'bg')} for e in res if re.search(r'today-|MARKS|Analysis', e['id'] + e['t'])][:8],
                          'grounds': await pg.evaluate("()=>Object.fromEntries(['series-results-empty','series-calendar','today-marks-button','today-analysis-button'].map(t=>{const e=document.querySelector(`[data-testid=${t}]`);if(!e)return [t,null];const g=t.startsWith('today')?e.querySelector('.sh-red-body'):e;const c=getComputedStyle(g);return [t,(c.backgroundImage.slice(0,160)+' | '+c.backgroundColor)]}))"),
                          'tones': await pg.evaluate("()=>{const o={};for(const e of document.querySelectorAll('[class*=tone-]')){const t=[...e.classList].find(c=>c.startsWith('tone-'));o[t]=(o[t]||0)+1}return o}")}
                await pg.screenshot(path=f'/tmp/p18r_{th}_{tag}.jpg', quality=40, type='jpeg')
                await ctx.close()
            # 3. Series analysis list + insights charts
            ctx, pg = await ctx_for(b, th); await mocks(pg, hist=True)
            await go(pg, '/series/all-india-jee/analysis')
            res = await sample(pg); R['list_low'] = low(res); R['list_red'] = [{k: e[k] for k in ('t', 'r', 'worst', 'fg', 'bg')} for e in res if 'Analysis dekho' in e['t']][:2]
            await go(pg, '/series/all-india-jee/analysis?tab=series')
            R['charts'] = await pg.evaluate("""()=>{const g=t=>{const e=document.querySelector(`[data-testid=${t}]`);if(!e)return null;const s={};for(const x of e.querySelectorAll('svg *')){const c=getComputedStyle(x);for(const p of ['stroke','fill']){const v=x.getAttribute(p)||'';if(v&&v!=='none'&&!v.startsWith('url'))s[v]=(s[v]||0)+1}}
               return {strokes:s,legend:[...e.querySelectorAll('li,span')].filter(x=>/Aap|Kitne/.test(x.textContent)&&x.children.length<3).map(x=>x.textContent.trim().slice(0,30)+' '+[...x.querySelectorAll('i,span')].map(i=>getComputedStyle(i).backgroundColor).join(',')).slice(0,4)}};
               return {vs:g('si-vs'),acc:g('si-accuracy-chart'),card:getComputedStyle(document.querySelector('[data-testid=si-vs]')||document.body).backgroundColor}}""")
            res = await sample(pg); R['insights_low'] = low(res); R['insights_pink'] = await pg.evaluate(BANNED)
            await pg.screenshot(path=f'/tmp/p18r_{th}_insights.jpg', quality=40, type='jpeg', full_page=False)
            # other student pages: gradient grounds only
            for u in ('/mission', '/score-200', '/home'):
                await go(pg, u); res = await sample(pg); R[u] = {'low': low(res), 'pink': await pg.evaluate(BANNED), 'n': len(res)}
            await ctx.close()
            # 4. Super Admin levels
            ctx, pg = await ctx_for(b, th, owner=True)
            await go(pg, '/super-admin/levels')
            R['levels_url'] = pg.url.replace(BASE, '')
            R['levels_extreme'] = await pg.evaluate("()=>[...document.querySelectorAll('.lvl-extreme')].slice(0,3).map(e=>{const c=getComputedStyle(e);return e.textContent.trim().slice(0,30)+' | '+c.color+' | '+c.backgroundColor+' | '+c.borderTopColor})")
            R['levels_pink'] = await pg.evaluate(BANNED); res = await sample(pg); R['levels_low'] = low(res)
            await ctx.close()
        await b.close()
    open('/tmp/p18_retest.json', 'w').write(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1)[:60000])

if __name__ == '__main__':
    asyncio.run(main())
