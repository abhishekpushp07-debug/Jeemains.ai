# Phase 19 independent proof walk (TEST-ONLY, testing agent, iteration 369). Own measurements, not the main agent's walker.
# Per page x theme x width: (a) text contrast on real pixels (text hidden, median + worst pixel under each text box),
# (b) glass text (header / bottom bar / dialog / toast) composited over white AND black (DOM, worst case),
# (c) lucide icons at 3:1 on sampled pixels, (d) white-on-orange, (e) teal text not Teal Ink, (f) sideways scroll (also at 340).
# Route mocks only for the result page (no data written). Run: python /app/tests/p19_walk.py [light|dark] [390|1440]
import asyncio, json, re, io, statistics, sys, colorsys
from PIL import Image
from playwright.async_api import async_playwright
sys.path.insert(0, '/app/tests')
from p18_retest import BASE, OWNER, AID, mocks, cr, rgba, CALM, COLLECT

STUDENT = ['/', '/home', '/exams', '/mission', '/rank', f'/results/{AID}', f'/results/{AID}?view=rank', f'/results/{AID}?view=solutions',
           '/series/all-india-jee', '/series/all-india-jee/analysis', '/exams/jee-main/results', '/exams/jee-main/pyq', '/exams/jee-main/chapters', '/profile', '/score-200']
ADMIN = ['/super-admin', '/super-admin/high-chance', '/super-admin/matched', '/super-admin/score-200']
COLLECT_ALL = COLLECT.replace("let fixed=false; for(let e=el;e;e=e.parentElement){const p=getComputedStyle(e).position;if(p==='fixed'||p==='sticky'){fixed=true;break;}} if(fixed)continue;",
                              "let fixed=false; for(let e=el;e;e=e.parentElement){const p=getComputedStyle(e).position;if(p==='fixed'||p==='sticky'){fixed=true;break;}}").replace(
                              "grad,dis:", "fixed,grad,dis:").replace(
                              "if(cs.display==='contents'||cs.visibility==='hidden'||+cs.opacity===0)continue;", "const V=cs.display==='contents'?el.parentElement:el; if(cs.visibility==='hidden'||+getComputedStyle(V).opacity===0)continue;").replace(
                              "if(!el.checkVisibility({checkOpacity:true,checkVisibilityCSS:true}))continue;", "if(!V.checkVisibility({checkOpacity:true,checkVisibilityCSS:true}))continue;")
HIDE = "*,*::before,*::after{color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important;text-decoration-color:transparent!important;caret-color:transparent!important} svg.lucide{visibility:hidden!important} .bottom-tabs,[data-sonner-toaster]{visibility:hidden!important}"
ICONS = r"""() => [...document.querySelectorAll('svg.lucide')].filter(s=>s.checkVisibility({checkOpacity:true,checkVisibilityCSS:true})).map(s=>{const r=s.getBoundingClientRect();const cs=getComputedStyle(s);
 let fixed=false;for(let e=s;e;e=e.parentElement){const p=getComputedStyle(e).position;if(p==='fixed'||p==='sticky'){fixed=true;break;}}
 const col=cs.stroke&&cs.stroke!=='none'?cs.stroke:cs.color; let op=1; for(let e=s;e;e=e.parentElement){op*=+getComputedStyle(e).opacity;}
 return {id:(s.closest('[data-testid]')?.dataset.testid||s.getAttribute('class')).slice(0,50),fg:col,op,x:r.left+(fixed?0:scrollX),y:r.top+(fixed?0:scrollY),w:r.width,h:r.height,fixed,dis:!!s.closest('[disabled],[aria-disabled=true]'),aria:s.closest('[aria-hidden=true]')?1:0}}).filter(o=>o.w>=8&&o.h>=8)"""
GLASS = r"""() => {
 const P=s=>{const m=s.match(/[\d.]+/g);if(!m)return null;let a=m.map(Number);if(s.startsWith('color(srgb'))a=[a[0]*255,a[1]*255,a[2]*255,a.length>3?a[3]:1];return [a[0],a[1],a[2],a.length>3?a[3]:1]};
 const L=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])};
 const CR=(a,b)=>{const x=L(a),y=L(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
 const out=[];
 const glass=[...document.querySelectorAll('.simple-header,.bottom-tabs,[role=dialog],[data-sonner-toast],.master-topbar')].filter(g=>g.checkVisibility());
 for(const g of glass){ const gcs=getComputedStyle(g); const blur=(gcs.backdropFilter||'none')!=='none';
  const nodes=[...g.querySelectorAll('*')].filter(el=>(getComputedStyle(el).display==='contents'?el.parentElement:el).checkVisibility({checkOpacity:true,checkVisibilityCSS:true})&&([...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())||el.matches('svg.lucide')));
  for(const el of nodes){ const cs=getComputedStyle(el); const isIcon=el.matches('svg.lucide');
   const stack=[]; let grad=null; for(let e=el;e&&e!==g.parentElement;e=e.parentElement){const c=getComputedStyle(e); if(c.backgroundImage&&c.backgroundImage!=='none'&&e!==g){grad=c.backgroundImage.slice(0,80);break;} const b=P(c.backgroundColor); if(b&&b[3]>0){stack.push(b); if(b[3]>=.99)break;}}
   if(grad)continue;
   const worst=[[255,255,255],[0,0,0]].map(base=>{let c=base.slice();for(let i=stack.length-1;i>=0;i--){const s=stack[i];c=c.map((v,k)=>v*(1-s[3])+s[k]*s[3]);} const f=P(isIcon&&cs.stroke!=='none'?cs.stroke:cs.color); const fc=f.slice(0,3).map((v,k)=>v*f[3]+c[k]*(1-f[3])); return CR(fc,c);});
   const fs=parseFloat(cs.fontSize),fw=+cs.fontWeight; const need=isIcon?3:(fs>=24||(fs>=18.6&&fw>=700)?3:4.5); const r=Math.min(...worst);
   out.push({g:(g.dataset.testid||g.className).toString().slice(0,30),blur,t:isIcon?'[icon]':el.textContent.trim().slice(0,30),id:(el.dataset?.testid||el.getAttribute('class')||el.tagName).toString().slice(0,40),w:+worst[0].toFixed(2),b:+worst[1].toFixed(2),need,fail:r<need,dis:!!el.closest('[disabled],[aria-disabled=true]')});
  }}
 return out;
}"""


def hsl(c):
    h, l, s = colorsys.rgb_to_hls(*[v / 255 for v in c]); return h * 360, s, l


def near(a, hexs):
    b = [int(hexs[i:i + 2], 16) for i in (1, 3, 5)]; return all(abs(a[k] - b[k]) <= 3 for k in range(3))


SETTLE = "()=>{let n=0;for(const a of document.getAnimations()){try{a.finish();n++}catch(e){try{a.pause();a.currentTime=0}catch(e2){}}}return n}"


async def measure(pg, dark):
    await pg.evaluate(SETTLE); await pg.wait_for_timeout(300)
    gl = await pg.evaluate(GLASS)
    els = await pg.evaluate(COLLECT_ALL); icons = await pg.evaluate(ICONS)
    h = await pg.add_style_tag(content=HIDE + " *{transition:none!important}"); await pg.wait_for_timeout(200)
    view = Image.open(io.BytesIO(await pg.screenshot(full_page=False, type='png'))).convert('RGB')
    await pg.evaluate("()=>{for(const e of document.querySelectorAll('body *')){if(getComputedStyle(e).position==='fixed'){e.dataset.p19fixed=e.style.visibility||'-';e.style.visibility='hidden'}}}")
    full = Image.open(io.BytesIO(await pg.screenshot(full_page=True, type='png'))).convert('RGB')
    await pg.evaluate("()=>{for(const e of document.querySelectorAll('[data-p19fixed]')){e.style.visibility=e.dataset.p19fixed==='-'?'':e.dataset.p19fixed;delete e.dataset.p19fixed}}")
    await h.evaluate('e=>e.remove()')
    out = {'low': [], 'icon_low': [], 'orange': [], 'teal': [], 'n_text': 0, 'n_icon': 0}

    def ground(e, fixed):
        img = view if fixed else full
        x0, y0, x1, y1 = int(e['x']), int(e['y']), int(e['x'] + e['w']), int(e['y'] + e['h'])
        if fixed: x0, y0, x1, y1 = int(e['x'] - (0)), int(e['y']), x1, y1
        W, H = img.size
        if x1 > W or y1 > H or x0 < 0 or y0 < 0 or x1 - x0 < 2 or y1 - y0 < 2: return None
        px = list(img.crop((x0, y0, x1, y1)).resize((min(40, x1 - x0), min(20, y1 - y0))).get_flattened_data())
        return [statistics.median(p[k] for p in px) for k in range(3)], px
    for e in els:
        if e['dis']: continue
        if e.get('fixed'):  # fixed text: page coords at scroll 0 == viewport coords only if near top
            if e['y'] > view.size[1] - 90: continue
        g = ground(e, e.get('fixed'))
        if not g: continue
        bg, px = g; fg, al = rgba(e['fg'])
        if al < .05: continue
        fgc = [fg[k] * al + bg[k] * (1 - al) for k in range(3)]
        r = cr(fgc, bg); out['n_text'] += 1
        need = 3 if e['big'] else 4.5
        if r < need:
            out['low'].append({'t': e['t'], 'id': e['id'], 'r': round(r, 2), 'fg': e['fg'], 'bg': 'rgb(%d,%d,%d)' % tuple(bg), 'fixed': e.get('fixed')})
        H_, S_, L_ = hsl(fgc)
        if min(fgc) > 235 and 15 <= hsl(bg)[0] <= 40 and hsl(bg)[1] > .6 and bg[0] > 190:
            out['orange'].append({'t': e['t'], 'id': e['id'], 'bg': 'rgb(%d,%d,%d)' % tuple(bg)})
        if 160 <= H_ <= 190 and S_ > .25 and not near([round(v) for v in fg], '#A9E0D9') and not near([round(v) for v in fg], '#0D6B66'):
            out['teal'].append({'t': e['t'], 'id': e['id'], 'fg': e['fg']})
    for e in icons:
        if e['dis'] or e['op'] < .99 or (e['fixed'] and e['y'] > view.size[1] - 90): continue
        g = ground(e, e['fixed'])
        if not g: continue
        bg, px = g; fg, al = rgba(e['fg']); fgc = [fg[k] * al + bg[k] * (1 - al) for k in range(3)]
        r = cr(fgc, bg); out['n_icon'] += 1
        if r < 3: out['icon_low'].append({'id': e['id'], 'r': round(r, 2), 'fg': e['fg'], 'bg': 'rgb(%d,%d,%d)' % tuple(bg), 'aria_hidden': e['aria']})
    out['n_glass'] = len(gl); out['glass_fail'] = [x for x in gl if x['fail'] and not x['dis']][:10]
    out['hs'] = await pg.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")
    return out


async def ctx(b, theme, w, owner, reduce=False):
    c = await b.new_context(viewport={'width': w, 'height': 844 if w < 500 else 900}, storage_state=OWNER if owner else None, reduced_motion='reduce' if reduce else 'no-preference')
    await c.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
    pg = await c.new_page()
    if not owner:
        r = await pg.request.post(BASE + '/api/auth/phone', data={'phone': '6000000933', 'pin': '4821'}); assert r.status == 200
        await mocks(pg, result=True)
    return c, pg


async def go(pg, u, wait=4500):
    await pg.goto(BASE + u, wait_until='domcontentloaded'); await pg.wait_for_timeout(wait)
    await pg.evaluate("window.scrollTo(0,document.body.scrollHeight)"); await pg.wait_for_timeout(500); await pg.evaluate("window.scrollTo(0,0)"); await pg.wait_for_timeout(300)


async def main():
    themes = [a for a in sys.argv[1:] if a in ('light', 'dark')] or ['light', 'dark']
    widths = [int(a) for a in sys.argv[1:] if a.isdigit()] or [390, 1440]
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for th in themes:
            for w in widths:
                for owner, pages in ((False, STUDENT), (True, ADMIN)):
                    c, pg = await ctx(b, th, w, owner)
                    for u in pages:
                        try:
                            await go(pg, u)
                            m = await measure(pg, th == 'dark'); m['url'] = pg.url.replace(BASE, '')
                        except Exception as ex:
                            m = {'err': str(ex)[:200]}
                        res[f'{th}|{w}|{u}'] = m
                        if 'err' in m: print(th, w, u, 'ERR', m['err']); continue
                        print(f"{th} {w} {u} -> {m['url'][:40]} text {m['n_text']} low {len(m['low'])} icons {m['n_icon']} ilow {len(m['icon_low'])} glass {m['n_glass']} gfail {len(m['glass_fail'])} orange {len(m['orange'])} teal {len(m['teal'])} hs {m['hs']}", flush=True)
                        for k in ('low', 'icon_low', 'glass_fail', 'orange', 'teal'):
                            for x in m[k][:4]: print('   ', k, x)
                    await c.close()
        await b.close()
    json.dump(res, open(f"/tmp/p19_walk_{'_'.join(themes)}_{'_'.join(map(str, widths))}.json", 'w'), indent=1)

if __name__ == '__main__':
    asyncio.run(main())
