# Phase 19 misc checks (TEST-ONLY, testing agent, iteration 369b):
# (1) header logo crisp at DPR 1/2/3 light/dark (vector or raster natural px >= css px * DPR)
# (2) reduced motion: with prefers-reduced-motion: reduce, no running CSS animation / transition longer than 0.05s
# (3) tap targets < 44 px at 390 light on 4 screens (compare with a11y_baseline.csv)
import asyncio, json, sys
sys.path.insert(0, '/app/tests')
from playwright.async_api import async_playwright
from p18_retest import BASE, AID, mocks

LOGO = """()=>[...document.querySelectorAll('header img, header svg[aria-label], [class*=logo] img, img[src*=brand]')].filter(e=>e.checkVisibility()).slice(0,4).map(e=>{const r=e.getBoundingClientRect();
 return {tag:e.tagName, src:(e.currentSrc||e.getAttribute('src')||'inline').split('/').pop(), cssw:+r.width.toFixed(1), cssh:+r.height.toFixed(1), nw:e.naturalWidth||null, nh:e.naturalHeight||null, dpr:devicePixelRatio, ok:e.tagName!=='IMG'||/\\.svg/.test(e.currentSrc)||e.naturalWidth>=r.width*devicePixelRatio-1, cls:(e.className.baseVal??e.className).toString().slice(0,30)}})"""
MOTION = """()=>{const run=document.getAnimations().filter(a=>a.playState==='running').map(a=>{const t=a.effect&&a.effect.getTiming?a.effect.getTiming():{}; return {n:a.animationName||a.transitionProperty||a.constructor.name, d:t.duration, it:t.iterations, el:(a.effect&&a.effect.target&&(a.effect.target.dataset?.testid||a.effect.target.className?.toString()))?.slice(0,40)}}).filter(a=>typeof a.d==='number'?a.d>50:true);
 let longT=0, ex=[]; for(const e of document.querySelectorAll('body *')){const c=getComputedStyle(e); const ad=parseFloat(c.animationDuration)||0; if(c.animationName!=='none'&&ad>0.05&&c.animationPlayState==='running'){longT++; if(ex.length<6) ex.push((e.dataset.testid||e.className.toString()).slice(0,40)+':'+c.animationName+' '+c.animationDuration+' x'+c.animationIterationCount)}}
 return {running:run.slice(0,8), n_running:run.length, css_anim_over_50ms:longT, examples:ex, smooth:getComputedStyle(document.documentElement).scrollBehavior}}"""
TAP = """()=>{const els=[...document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,[role=button],[role=tab],[role=switch],[role=checkbox],[role=radio],summary')].filter(e=>e.checkVisibility({checkOpacity:true,checkVisibilityCSS:true}));
 const small=els.filter(e=>{const r=e.getBoundingClientRect(); return r.width>0&&(r.width<44||r.height<44)&&!e.closest('p,li>span')}); return {controls:els.length, under44:small.length, ex:small.slice(0,8).map(e=>(e.dataset.testid||e.getAttribute('aria-label')||e.textContent.trim()).slice(0,30)+' '+Math.round(e.getBoundingClientRect().width)+'x'+Math.round(e.getBoundingClientRect().height))}}"""


async def page(b, theme, dpr=1, w=1440, student=True, reduce=False):
    c = await b.new_context(viewport={'width': w, 'height': 900}, device_scale_factor=dpr, reduced_motion='reduce' if reduce else 'no-preference')
    await c.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
    pg = await c.new_page()
    if student:
        r = await pg.request.post(BASE + '/api/auth/phone', data={'phone': '6000000933', 'pin': '4821'}); assert r.status == 200
        await mocks(pg, result=True)
    return c, pg


async def main():
    out = {'logo': [], 'motion': {}, 'tap': {}}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for th in ('light', 'dark'):
            for dpr in (1, 2, 3):
                for stu, u in ((False, '/'), (True, '/home')):
                    c, pg = await page(b, th, dpr, 390 if dpr == 3 else 1440, stu)
                    await pg.goto(BASE + u, wait_until='domcontentloaded'); await pg.wait_for_timeout(3500)
                    l = await pg.evaluate(LOGO); out['logo'].append({'th': th, 'dpr': dpr, 'u': u, 'logos': l}); print('LOGO', th, dpr, u, l, flush=True)
                    if dpr == 2 and stu: await pg.screenshot(path=f'/tmp/p19_logo_{th}.jpg', type='jpeg', quality=50, clip={'x': 0, 'y': 0, 'width': 500, 'height': 90})
                    await c.close()
        for u in ('/', '/home', '/rank', f'/results/{AID}', '/series/all-india-jee'):
            c, pg = await page(b, 'light', 1, 390, True, reduce=True)
            await pg.goto(BASE + u, wait_until='domcontentloaded'); await pg.wait_for_timeout(2500)
            m = await pg.evaluate(MOTION); out['motion'][u] = m; print('MOTION reduce', u, json.dumps(m)[:600], flush=True)
            await c.close()
        c, pg = await page(b, 'light', 1, 390, True, reduce=False)
        await pg.goto(BASE + '/rank', wait_until='domcontentloaded'); await pg.wait_for_timeout(1000)
        m = await pg.evaluate(MOTION); print('MOTION normal /rank (control)', json.dumps(m)[:300]); await c.close()
        for stu, name, u in ((False, 'landing', '/'), (False, 'signin', '/login'), (True, 'home', '/home'), (True, 'result', f'/results/{AID}'), (True, 'rank', '/rank')):
            c, pg = await page(b, 'light', 1, 390, stu)
            await pg.goto(BASE + u, wait_until='domcontentloaded'); await pg.wait_for_timeout(4000)
            t = await pg.evaluate(TAP); out['tap'][name] = t; print('TAP', name, t, flush=True); await c.close()
        await b.close()
    json.dump(out, open('/tmp/p19_misc.json', 'w'), indent=1)
asyncio.run(main())
