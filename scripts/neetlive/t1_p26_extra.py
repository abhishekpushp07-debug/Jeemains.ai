"""TEST-ONLY (T1 iteration 381, Phase 26 extra checks): keys A/C/D answer, digit keys with source labels, result views progress/accuracy/rank words,
Score 650 empty state contrast and empty-state card click, owner paste A,D,E,5 flags in UI. Run via neet_bridge_run.sh."""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin, SIDE  # noqa: E402
from p24_walk import api, unwrap, NOFOOT  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

BAD = re.compile(r'(?i)\b(numerical|integer)\b')
CONTRAST = """(sel) => { const el=document.querySelector(sel); if(!el) return null;
 const p=s=>{const m=s.match(/[\\d.]+/g).map(Number);return m};
 const L=c=>{const [r,g,b]=c.slice(0,3).map(v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)});return 0.2126*r+0.7152*g+0.0722*b};
 const cs=getComputedStyle(el); let fg=p(cs.color); let n=el, bg=null;
 while(n){const b=getComputedStyle(n).backgroundColor; const v=p(b); if(v.length<4||v[3]>0.5){ if(!(v.length>=4&&v[3]===0)){bg=v;break;} } n=n.parentElement;}
 const op=parseFloat(cs.opacity);
 return {color:cs.color, bg: bg&&bg.join(','), opacity: op, ratio: bg?((Math.max(L(fg),L(bg))+0.05)/(Math.min(L(fg),L(bg))+0.05)).toFixed(2):null}; }"""


async def words(pg):
    return sorted({m.group(0) for m in BAD.finditer(await pg.evaluate(NOFOOT))})


async def main():
    out = {}
    async with async_playwright() as pw:
        for w, dark in ((390, False), (1440, True)):
            br, ctx, pg = await context(pw, w, dark)
            tag = f"{w}_{'dark' if dark else 'light'}"
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
            res = {'login': await signin(pg, '/api/auth/phone', {'phone': B['phones'][1 if dark else 0], 'pin': B['pin']})}
            sid = B['n180']
            await api(pg, f'/api/sets/{sid}/preflight', {}, 'POST')
            r = await api(pg, f'/api/sets/{sid}/start', {'start_key': 't1p26-' + os.urandom(4).hex(), 'device_checked': True}, 'POST')
            aid = unwrap(r).get('id')
            await pg.goto(BASE + f'/attempts/{aid}', wait_until='networkidle')
            if await pg.locator('[data-testid=get-ready-begin]').count():
                await pg.wait_for_selector('[data-testid=get-ready-begin]:not([disabled])', timeout=30000); await pg.click('[data-testid=get-ready-begin]')
            await pg.wait_for_selector('[data-testid=player-subject-tabs]', timeout=30000)
            keys = {}
            for i, k in enumerate(('a', 'c', 'd', '9', '0')):
                if i:
                    await pg.keyboard.press('ArrowRight'); await pg.wait_for_timeout(300)
                await pg.click('[data-testid=player-question-heading]')
                await pg.keyboard.press(k); await pg.wait_for_timeout(400)
                keys[k] = 'answered' in (await pg.get_attribute(f'[data-testid=player-question-nav-{i + 1}]', 'class') or '')
            res['keys'] = keys
            res['m_marks'] = None
            await api(pg, f'/api/attempts/{aid}/submit', {'manual': True}, 'POST')
            for v in ('analysis', 'progress', 'accuracy', 'rank', 'solutions'):
                await pg.goto(BASE + f'/results/{aid}?view={v}', wait_until='networkidle'); await pg.wait_for_timeout(1500)
                res['view_' + v] = await words(pg)
            await pg.goto(BASE + '/score-200', wait_until='networkidle'); await pg.wait_for_timeout(1000)
            res['empty_contrast'] = await pg.evaluate(CONTRAST, '[data-testid=s2-hub-empty]')
            links = await pg.locator('a[href^="/score-200/"]').evaluate_all('els=>els.map(e=>e.getAttribute("href"))')
            res['hub_links'] = links
            if links:
                await pg.goto(BASE + links[0], wait_until='networkidle'); await pg.wait_for_timeout(1200)
                body = await pg.evaluate(NOFOOT)
                res['empty_series'] = {'open_sets': await pg.locator('a[href^="/sets/"]').count(), 'words': await words(pg), 'sideways': await pg.evaluate(SIDE),
                                       'snippet': re.sub(r'\s+', ' ', body)[:400]}
                await pg.screenshot(path=f'/root/p2/t1_p26_empty_series_{tag}.jpg', quality=40, type='jpeg')
            res['errors'] = errs
            out[tag] = res
            await br.close()
        # owner paste flags in UI
        br, ctx, pg = await context(pw, 1440, False)
        res = {'login': await signin(pg, '/api/auth/login', B['owner'])}
        wid = unwrap(await api(pg, '/api/admin/master/types/neet-ug:mocks/written', {'title': 'TEST T1 P26 Paste'}, 'POST')).get('id')
        await pg.goto(BASE + f'/super-admin/write/{wid}', wait_until='networkidle'); await pg.wait_for_timeout(1000)
        res['type_select_options'] = await pg.locator('select').evaluate_all('els=>els.map(s=>[...s.options].map(o=>o.textContent))')
        res['radio_labels'] = await pg.locator('label').evaluate_all('els=>els.map(e=>e.textContent.trim()).filter(t=>/type|mcq|numer|integer/i.test(t))')
        await pg.get_by_text('Paste whole paper', exact=True).click(); await pg.wait_for_timeout(500)
        res['paste_testids'] = await pg.locator('[data-testid]').evaluate_all('els=>els.map(e=>e.dataset.testid).filter(t=>/paste|write/i.test(t))')
        out['owner'] = res
        await pg.screenshot(path='/root/p2/t1_p26_paste.jpg', quality=40, type='jpeg')
        await br.close()
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    asyncio.run(main())
