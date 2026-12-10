# Phase 18 colour walk (TEST-ONLY, testing agent): student pages (TEST student 60000 00933) + Super Admin Matched/Score200/Levels/Library, light + dark.
# Flags JeeLive red / rose / baby pink in any computed colour (text, ground, border, fill, stroke, shadow, gradient) and text contrast < 4.5 (3 for big).
# Run: python /app/tests/p18_walk.py [--login]
import asyncio, json, os, sys
from playwright.async_api import async_playwright

BASE = [l.split('=', 1)[1].strip().strip('"') for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
ENV = dict(l.strip().split('=', 1) for l in open('/app/backend/.env') if '=' in l and not l.startswith('#'))
EMAIL = ENV['ADMIN_EMAIL'].strip('"'); PW = ENV['ADMIN_PASSWORD'].strip('"')
OWNER = '/tmp/p18_owner_state.json'
STUDENT_PAGES = ['/home', '/mission', '/rank', '/score-200', '/my-tests', '/series/all-india-jee', '/series/all-india-jee/analysis?tab=series', '/exams/jee-main/mocks']
ADMIN_PAGES = ['/super-admin/matched', '/super-admin/score-200', '/super-admin/levels', '/super-admin/library']
# contrast walker copied from p17_walk.py (display:contents measured by parent)
PROBE = r"""() => {
 const P=s=>{const m=s.match(/rgba?\(([^)]+)\)/);if(!m)return null;const a=m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);return [a[0],a[1],a[2],a.length>3?a[3]:1]};
 const L=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])};
 const CR=(a,b)=>{const x=L(a),y=L(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
 const bgOf=el=>{let stack=[];for(let e=el;e;e=e.parentElement){const cs=getComputedStyle(e);if(cs.backgroundImage&&cs.backgroundImage!=='none')return {grad:true};const c=P(cs.backgroundColor);if(c&&c[3]>0){stack.push(c);if(c[3]>=.99)break;}}
   const root=P(getComputedStyle(document.documentElement).backgroundColor)||[255,255,255,1];let base=root.slice(0,3);for(let i=stack.length-1;i>=0;i--){const c=stack[i];base=base.map((v,k)=>v*(1-c[3])+c[k]*c[3]);}return {c:base}};
 const dark=document.documentElement.classList.contains('dark');
 const low=[],white=[],orange=[];let checked=0;
 for(const el of document.querySelectorAll('body *')){
  const cs=getComputedStyle(el);const vis=cs.display==='contents'?el.parentElement:el;if(!vis||!vis.checkVisibility({checkOpacity:true,checkVisibilityCSS:true}))continue;const r=vis.getBoundingClientRect();if(cs.visibility==='hidden'||+cs.opacity===0)continue;
  const bc=P(cs.backgroundColor);
  if(dark&&bc&&bc[3]>.9&&bc[0]>245&&bc[1]>245&&bc[2]>245&&r.width*r.height>4000)white.push((el.dataset.testid||el.className||el.tagName).toString().slice(0,60)+` ${Math.round(r.width)}x${Math.round(r.height)}`);
  const own=[...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());if(!own)continue;
  const fg=P(cs.color);if(!fg)continue;const b=bgOf(el);if(b.grad)continue;checked++;
  const fgc=fg.slice(0,3).map((v,k)=>v*fg[3]+b.c[k]*(1-fg[3]));
  const ratio=CR(fgc,b.c);const big=parseFloat(cs.fontSize)>=24||(parseFloat(cs.fontSize)>=18.6&&+cs.fontWeight>=700);
  if(ratio<(big?3:4.5)){low.push({dis:!!el.closest('[disabled],[aria-disabled=true]'),t:el.textContent.trim().slice(0,40),id:(el.dataset.testid||el.className||el.tagName).toString().slice(0,50),r:+ratio.toFixed(2),fg:cs.color,bg:'rgb('+b.c.map(Math.round)+')'});}
  if(fgc[0]>240&&fgc[1]>240&&fgc[2]>240){const [R,G,B]=b.c;if(R>190&&G>60&&G<170&&B<90)orange.push({t:el.textContent.trim().slice(0,30),bg:'rgb('+b.c.map(Math.round)+')'});}
 }
 return {checked,low:low.slice(0,15),nlow:low.length,white:white.slice(0,8),nwhite:white.length,orange,hs:document.documentElement.scrollWidth-document.documentElement.clientWidth,dark};
}"""

BANNED = r"""() => {
 const BAD=[[217,18,33],[217,18,34],[225,29,72],[255,105,116],[244,63,94],[253,164,175],[255,120,131],[253,226,228],[252,231,243],[255,228,230],[255,241,242],[251,113,133],[236,72,153],[249,168,212],[251,207,232]];
 const near=(a,b)=>Math.abs(a[0]-b[0])<=4&&Math.abs(a[1]-b[1])<=4&&Math.abs(a[2]-b[2])<=4;
 const out=[];
 for(const el of document.querySelectorAll('body *')){
  const r=el.getBoundingClientRect(); if(!r.width||!r.height)continue; const cs=getComputedStyle(el); if(cs.visibility==='hidden'||+cs.opacity===0||cs.display==='none')continue;
  for(const p of ['color','backgroundColor','borderTopColor','borderLeftColor','fill','stroke','boxShadow','backgroundImage','outlineColor']){
   const v=cs[p]; if(!v||v==='none')continue;
   if(p.startsWith('border')&&parseFloat(cs[p.replace('Color','Width')])===0)continue;
   if(p==='outlineColor'&&cs.outlineStyle==='none')continue;
   if((p==='fill'||p==='stroke')&&!(el instanceof SVGElement))continue;
   if(p==='color'&&![...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&!(el instanceof SVGElement))continue;
   for(const m of v.matchAll(/rgba?\(([^)]+)\)/g)){const a=m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); if(a.length>3&&a[3]===0)continue;
     if(BAD.some(b=>near(a,b))){out.push({id:(el.dataset.testid||el.getAttribute('class')||el.tagName).toString().slice(0,60),p,v:m[0],t:(el.textContent||'').trim().slice(0,30)});break;}}
  }
 }
 return out.slice(0,20).concat(out.length>20?[{more:out.length-20}]:[]);
}"""


async def owner_login(b):
    ctx = await b.new_context(viewport={'width': 1440, 'height': 900})
    pg = await ctx.new_page()
    await pg.goto(BASE + '/owner-login'); await pg.wait_for_timeout(2500)
    await pg.fill('#login-email-input', EMAIL); await pg.fill('#login-password-input', PW)
    await pg.locator('form button[type=submit]').first.click()
    await pg.wait_for_url('**/super-admin**', timeout=20000)
    await ctx.storage_state(path=OWNER); await ctx.close()


async def walk(b, theme, pages, state=None, student=False):
    ctx = await b.new_context(viewport={'width': 1440, 'height': 900}, storage_state=state)
    await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
    pg = await ctx.new_page(); res = {}
    if student:
        r = await pg.request.post(BASE + '/api/auth/phone', data={'phone': '6000000933', 'pin': '4821'})
        assert r.status == 200, r.status
    for u in pages:
        await pg.goto(BASE + u, wait_until='domcontentloaded'); await pg.wait_for_timeout(4000)
        try:
            await pg.evaluate("window.scrollTo(0, document.body.scrollHeight)"); await pg.wait_for_timeout(600); await pg.evaluate("window.scrollTo(0,0)")
        except Exception:
            pass
        bad = await pg.evaluate(BANNED); con = await pg.evaluate(PROBE)
        res[u] = {'url': pg.url.replace(BASE, ''), 'banned': bad, 'checked': con['checked'], 'nlow': con['nlow'], 'low': [x for x in con['low'] if not x['dis']][:8], 'white_on_dark': con['white'], 'hscroll': con['hs']}
        if u in ('/rank', '/home', '/super-admin/score-200'):
            await pg.screenshot(path=f"/tmp/p18w_{theme}_{u.strip('/').replace('/', '_')}.jpg", quality=40, full_page=False)
    await ctx.close()
    return res


async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        if not os.path.exists(OWNER) or '--login' in sys.argv:
            await owner_login(b)
        for theme in ('light', 'dark'):
            out[theme] = await walk(b, theme, STUDENT_PAGES, student=True)
            out[theme].update(await walk(b, theme, ADMIN_PAGES, state=OWNER))
        await b.close()
    open('/tmp/p18_walk.json', 'w').write(json.dumps(out, indent=1))
    for th, pages in out.items():
        for u, r in pages.items():
            print(th, u, '->', r['url'], 'banned', len(r['banned']), 'low', r['nlow'], 'checked', r['checked'], 'hs', r['hscroll'])
            for x in r['banned'][:6]: print('   BAN', x)
            for x in r['low'][:5]: print('   LOW', x)

asyncio.run(main())
