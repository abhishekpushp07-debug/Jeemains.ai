# Phase 18 retest part 2 (TEST-ONLY, iteration 368): result hero targeted (kicker / Rank tile / ring pill), series analysis list
# 'Analysis dekho' buttons, insights chart strokes (VsClass 'Aap', AccuracyTime 'tried'), Score 200 + Home gradient grounds, toggle recolour.
import asyncio, json, re
from playwright.async_api import async_playwright
from p18_retest import BASE, AID, sample, low, mocks, ctx_for, go, BANNED

HERO = r"""()=>{const q=s=>document.querySelector(s);const f=document.querySelector('.feature-dark.a2-feature')||document.querySelector('.a2-feature');
 if(!f)return null;const k=f.querySelector('.a2-kicker');const rt=f.querySelector('[data-testid*=tile-rank]');const pill=f.querySelector('.a2-ring em');
 const c=e=>e?{t:e.textContent.trim().slice(0,50),color:getComputedStyle(e).color,bg:getComputedStyle(e).backgroundColor}:null;
 return {kicker:c(k),rank_tile:rt?c(rt.querySelector('.a2-tile-value')||rt):null,rank_html:rt?rt.className:null,pill:c(pill),brand:getComputedStyle(f).getPropertyValue('--a-brand'),info:getComputedStyle(f).getPropertyValue('--a-info')}}"""
CHART = r"""()=>{const g=t=>{const e=document.querySelector(`[data-testid=${t}]`);if(!e)return null;const s={};for(const x of e.querySelectorAll('path,line,polyline,circle')){for(const p of ['stroke','fill']){const v=getComputedStyle(x)[p];if(v&&v!=='none'&&!v.startsWith('url'))s[p+':'+v]=(s[p+':'+v]||0)+1}}
 return {s,legend:[...e.querySelectorAll('*')].filter(x=>/^(Aap|Kitne sawaal)/.test(x.textContent.trim())&&x.children.length<=2).slice(0,3).map(x=>x.textContent.trim().slice(0,32)+' | '+[...x.querySelectorAll('*')].map(i=>getComputedStyle(i).backgroundColor+'/'+getComputedStyle(i).color).join(','))}};
 return {vs:g('si-vs'),acc:g('si-accuracy-chart'),cardbg:(()=>{const e=document.querySelector('[data-testid=si-vs]');return e?getComputedStyle(e).backgroundColor:null})()}}"""


async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for th in ('light', 'dark'):
            R = out[th] = {}
            ctx, pg = await ctx_for(b, th); await mocks(pg, result=True)
            await go(pg, f'/results/{AID}', 6000)
            R['hero_css'] = await pg.evaluate(HERO)
            res = await sample(pg)
            R['hero_sampled'] = [{k: e[k] for k in ('t', 'id', 'r', 'worst', 'fg', 'bg')} for e in res if re.search(r'SAWAAL|^Rank$|^#\d+$|%$|students mein', e['t']) and 'board-row' not in e['id']][:8]
            el = pg.locator('.a2-feature').first
            if await el.count(): await el.screenshot(path=f'/tmp/p18r2_{th}_hero.jpg', quality=50, type='jpeg')
            await ctx.close()
            ctx, pg = await ctx_for(b, th); await mocks(pg, hist=True)
            await go(pg, '/series/all-india-jee/analysis', 6000)
            R['list_rows'] = await pg.locator('[data-testid^=series-analysis-row-]').count()
            res = await sample(pg)
            R['list_low'] = low(res); R['list_btn'] = [{k: e[k] for k in ('t', 'r', 'worst', 'fg', 'bg')} for e in res if re.search('Analysis dekho|Result kholo', e['t'])][:2]
            R['charts'] = await pg.evaluate(CHART)
            R['pink'] = await pg.evaluate(BANNED)
            await pg.screenshot(path=f'/tmp/p18r2_{th}_list.jpg', quality=40, type='jpeg')
            v = pg.locator('[data-testid=si-vs]')
            if await v.count(): await v.scroll_into_view_if_needed(); await v.screenshot(path=f'/tmp/p18r2_{th}_vs.jpg', quality=50, type='jpeg')
            # toggle without reload
            await pg.evaluate("window.__mark=1")
            t = pg.locator('[data-testid=theme-toggle]').first
            if await t.count():
                await t.click(force=True); await pg.wait_for_timeout(1200)
                R['after_toggle'] = {'mark': await pg.evaluate("window.__mark"), 'charts': await pg.evaluate(CHART)}
            await go(pg, '/series/all-india-jee', 5000)
            res = await sample(pg); R['hub_mock_low'] = low(res)
            R['hub_mock_red'] = [{k: e[k] for k in ('t', 'id', 'r', 'worst', 'fg', 'bg', 'dis')} for e in res if re.search(r'today-|series-chip|series-calendar-day-[1-5]$|series-result', e['id'])][:14]
            await pg.screenshot(path=f'/tmp/p18r2_{th}_hubmock.jpg', quality=40, type='jpeg')
            for u in ('/score-200', '/home'):
                await go(pg, u); res = await sample(pg); R[u] = low(res)
            await ctx.close()
        await b.close()
    open('/tmp/p18_retest2.json', 'w').write(json.dumps(out, indent=1))
    for th, R in out.items():
        print('=====', th)
        for k, v in R.items(): print(k, ':', json.dumps(v)[:1500])

asyncio.run(main())
