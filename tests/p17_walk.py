# Phase 17 Super Admin colour walk (TEST-ONLY): login once, walk every Super Admin + Matched tab in light/dark,
# check white cards on dark, text contrast (solid grounds), active pills, badges, solid dialogs, h-scroll.
import asyncio, json, os, re, sys
from playwright.async_api import async_playwright

BASE = [l.split('=', 1)[1].strip().strip('"') for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
ENV = dict(l.strip().split('=', 1) for l in open('/app/backend/.env') if '=' in l and not l.startswith('#'))
EMAIL = ENV['ADMIN_EMAIL'].strip('"'); PW = ENV['ADMIN_PASSWORD'].strip('"')
STATE = '/tmp/p17_owner_state.json'
TABS = ['', 'fix', 'reports', 'upload', 'library', 'students', 'team', 'choice', 'high-chance', 'solution', 'guides', 'matched', 'levels', 'final-check', 'score-200']
MT = ['upload', 'mocks', 'review', 'cards', 'papers', 'students', 'yaad', 'bank', 'january', 'exams', 'issues', 'settings']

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


async def login(b):
    ctx = await b.new_context(viewport={'width': 1440, 'height': 900})
    pg = await ctx.new_page()
    for _ in range(3):
        await pg.goto(BASE + '/owner-login'); await pg.wait_for_timeout(2500)
        if await pg.locator('#login-email-input').count(): break
    await pg.fill('#login-email-input', EMAIL); await pg.fill('#login-password-input', PW)
    await pg.locator('form button[type=submit]').first.click()
    await pg.wait_for_url('**/super-admin**', timeout=20000)
    print('LOGIN OK ->', pg.url)
    await ctx.storage_state(path=STATE); await ctx.close()


async def ctx_for(b, theme, w=1440):
    ctx = await b.new_context(viewport={'width': w, 'height': 900}, storage_state=STATE)
    await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
    return ctx


async def goto(pg, url):
    for i in range(3):
        await pg.goto(url, wait_until='domcontentloaded'); await pg.wait_for_timeout(3500)
        t = await pg.inner_text('body')
        if 'security verification' not in t.lower() and 'just a moment' not in t.lower(): return True
        await pg.wait_for_timeout(4000)
    return False


async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        if not os.path.exists(STATE) or '--login' in sys.argv: await login(b)
        for theme in (['dark'] if '--dark' in sys.argv else ['light', 'dark']):
            ctx = await ctx_for(b, theme); pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
            urls = [('/super-admin/' + t) for t in TABS] + [f'/super-admin/matched?tab={t}' for t in MT]
            for u in urls:
                errs.clear(); ok = await goto(pg, BASE + u)
                if '/owner-login' in pg.url: print('SESSION LOST at', u); return
                r = await pg.evaluate(PROBE); r['errs'] = list(errs); r['bot'] = not ok
                if 'matched?tab' in u:
                    r['pill'] = await pg.evaluate("()=>{const e=document.querySelector('.mt-tabs button.is-on');if(!e)return null;const c=getComputedStyle(e);return [e.textContent.trim(),c.backgroundColor,c.color]}")
                if u.endswith('score-200'):
                    r['pill'] = await pg.evaluate("()=>[...document.querySelectorAll('.s2a-tabs button.on')].map(e=>{const c=getComputedStyle(e);return [e.textContent.trim(),c.backgroundColor,c.color]})")
                    r['switch'] = await pg.evaluate("()=>[...document.querySelectorAll('[role=switch]')].slice(0,6).map(e=>[e.getAttribute('data-state')||e.getAttribute('aria-checked'),getComputedStyle(e).backgroundColor])")
                    r['cards'] = await pg.evaluate("()=>[...document.querySelectorAll('.s2a-card,.s2a-chip')].slice(0,4).map(e=>[e.className,getComputedStyle(e).backgroundColor,getComputedStyle(e).color])")
                r['badges'] = await pg.evaluate("()=>{const m={};document.querySelectorAll('.mt-badge').forEach(e=>{const k=e.className;if(!m[k]){const c=getComputedStyle(e);m[k]=[e.textContent.trim().slice(0,25),c.backgroundColor,c.color]}});return m}")
                r['destructive'] = await pg.evaluate("()=>{const s=new Set();document.querySelectorAll('button,a').forEach(e=>{const t=e.textContent.trim();if(/delete|hatao|remove|mitao/i.test(t)){const c=getComputedStyle(e);s.add(t.slice(0,30)+' | '+c.backgroundColor+' | '+c.color+' | '+c.borderColor)}});return [...s].slice(0,6)}")
                if u.endswith('/solution'):
                    r['sol'] = await pg.evaluate("()=>[...document.querySelectorAll('.sol-admin-row small,.solution-kicker')].slice(0,4).map(e=>[e.className,e.textContent.trim().slice(0,30),getComputedStyle(e).color])")
                out[f'{theme}{u}'] = r
                await pg.screenshot(path=f"/tmp/p17s/{theme}_{re.sub(r'[^a-z0-9]+','_',u)}.jpg", quality=40, type='jpeg')
                print(theme, u, 'bot' if not ok else '', 'chk', r['checked'], 'low', r['nlow'], 'white', r['nwhite'], 'orange', len(r['orange']), 'hs', r['hs'], 'errs', len(errs), r.get('pill'))
            # dialog / toast solidity on Super Admin (probe element) + header
            await goto(pg, BASE + '/super-admin/')
            r = await pg.evaluate("()=>{const d=document.createElement('div');d.setAttribute('role','dialog');d.textContent='probe';document.body.appendChild(d);const t=document.createElement('li');t.setAttribute('data-sonner-toast','');t.textContent='t';document.body.appendChild(t);const a=getComputedStyle(d),b=getComputedStyle(t);const h=document.querySelector('.master-topbar');const res={dialog:[a.backdropFilter,a.backgroundColor],toast:[b.backdropFilter,b.backgroundColor],header:h?[getComputedStyle(h).backdropFilter,getComputedStyle(h).backgroundColor]:null};d.remove();t.remove();return res}")
            out[f'{theme}_sa_dialog_probe'] = r; print(theme, 'SA probe', r)
            await ctx.close()
        # student page dialog keeps glass (signed-out landing)
        for theme in ['light', 'dark']:
            ctx = await b.new_context(viewport={'width': 390, 'height': 844}); await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
            pg = await ctx.new_page(); await goto(pg, BASE + '/')
            r = await pg.evaluate("()=>{const d=document.createElement('div');d.setAttribute('role','dialog');d.textContent='probe';document.body.appendChild(d);const a=getComputedStyle(d);return [a.backdropFilter,a.backgroundColor,!!document.querySelector('.master-topbar')]}")
            print(theme, 'student dialog probe', r); out[f'{theme}_student_dialog'] = r; await ctx.close()
        # 390 h-scroll
        for theme in ['light', 'dark']:
            ctx = await ctx_for(b, theme, 390); pg = await ctx.new_page(); hs = {}
            for t in TABS:
                await goto(pg, BASE + '/super-admin/' + t)
                hs[t or 'home'] = await pg.evaluate("()=>document.documentElement.scrollWidth-document.documentElement.clientWidth")
            for t in MT:
                await goto(pg, BASE + '/super-admin/matched?tab=' + t)
                hs['m_' + t] = await pg.evaluate("()=>document.documentElement.scrollWidth-document.documentElement.clientWidth")
            print(theme, '390 hscroll nonzero:', {k: v for k, v in hs.items() if v > 0}); out[f'{theme}_390_hs'] = hs; await ctx.close()
        await b.close()
    json.dump(out, open('/tmp/p17_walk.json', 'w'), indent=1)

os.makedirs('/tmp/p17s', exist_ok=True)
asyncio.run(main())
