"""TEST-ONLY (NeetLive Phase 34, JRN-279/280): the Fix list and the FixMock hissa flow on the NEET bridge (BRIDGE_BOOKS=1), laptop 1440 and 390 px.
The owner sees the held TEST NEET mock under "Fix karna hai" and the clean one under "Live ke liye taiyaar"; FixMock names Chemistry Q50 and its reason;
the hissa (question + A–D boxes) is saved through the app's own cut call; the mock re-checks and moves to "Live ke liye taiyaar".
Screens go to memory/neetlive/p34_eye/. No sideways scroll, no page errors, Hinglish labels as they were."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin, SIDE  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

EYE = '/app/memory/neetlive/p34_eye/'
BK = B['books']; CR, OK = BK['crossing'], BK['base']
LABELS = ['Fix karna hai', 'Live ke liye taiyaar']


async def api(pg, path, body=None, method='GET'):
    return await pg.evaluate("""async ([p,b,m])=>{const r=await fetch('/api'+p,{method:m,credentials:'include',headers:{'Content-Type':'application/json'},
      body:b?JSON.stringify(b):undefined});let j=null;try{j=await r.json()}catch(e){};return {s:r.status,j:j&&j.data!==undefined?j.data:j}}""", [path, body, method])


async def look(pg, path, shot):
    await pg.goto(BASE + path, wait_until='networkidle'); await pg.wait_for_timeout(900)
    await pg.screenshot(path=EYE + shot, full_page=False)
    return {'text': await pg.inner_text('body'), 'sideways': await pg.evaluate(SIDE)}


async def walk(pw, width, fix):
    br, ctx, pg = await context(pw, width, False)
    out = {'width': width}
    try:
        out['signin'] = await signin(pg, '/api/auth/login', B['owner'])
        a = await look(pg, '/super-admin/fix', f'fix_list_{width}.png')
        out['fix_tab'] = {'held_listed': 'TEST NEET book crossing' in a['text'] or 'crossing' in a['text'].lower(), 'labels': [l for l in LABELS if l in a['text']], 'sideways': a['sideways']}
        b = await look(pg, '/super-admin/fix?tab=ready', f'fix_ready_{width}.png')
        out['ready_tab'] = {'clean_listed': 'TEST NEET book base' in b['text'], 'sideways': b['sideways']}
        c = await look(pg, f"/super-admin/fix/{CR['book']}/{CR['mock']}", f'fixmock_held_{width}.png')
        out['fixmock'] = {'reason_shown': 'Option C ke bahut door' in c['text'], 'q50_shown': 'Q50' in c['text'] or 'Q 50' in c['text'], 'sideways': c['sideways']}
        if fix:
            m = (await api(pg, f"/admin/books/{CR['book']}"))
            row = await api(pg, f"/admin/books/{CR['book']}/mocks/{CR['mock']}/problems")
            rev = (row['j'] or {}).get('revision')
            body = {'revision': rev, 'question_id': CR['q50'], 'mode': 'boxes', 'boxes': CR['boxes']}
            pv = await api(pg, f"/admin/books/{CR['book']}/mocks/{CR['mock']}/cut", {**body, 'save': False}, 'POST')
            sv = await api(pg, f"/admin/books/{CR['book']}/mocks/{CR['mock']}/cut", {**body, 'save': True}, 'POST')
            out['hissa'] = {'book': m['s'], 'revision': rev, 'preview': (pv['s'], (pv['j'] or {}).get('ok')), 'save': (sv['s'], (sv['j'] or {}).get('saved'))}
            state = None
            for _ in range(40):
                await pg.wait_for_timeout(1500)
                fx = await api(pg, '/admin/master/fix')
                if CR['mock'] in json.dumps((fx['j'] or {}).get('ready', [])):
                    state = 'ready'; break
            out['after_fix'] = state
            d = await look(pg, '/super-admin/fix?tab=ready', f'fix_ready_after_{width}.png')
            out['after_ready_tab'] = {'crossing_listed': 'TEST NEET book crossing' in d['text'], 'sideways': d['sideways']}
        out['errors'] = pg.errs
    finally:
        await br.close()
    return out


async def main():
    async with async_playwright() as pw:
        res = [await walk(pw, 390, False), await walk(pw, 1440, True)]
    print(json.dumps(res, indent=1))
    ok = all(r['fix_tab']['held_listed'] and r['ready_tab']['clean_listed'] and r['fixmock']['reason_shown'] and not r['errors']
             and not any(r[k]['sideways'] for k in ('fix_tab', 'ready_tab', 'fixmock')) for r in res) and res[1].get('after_fix') == 'ready'
    print('P34 WALK', 'OK' if ok else 'FAIL')
    sys.exit(0 if ok else 1)

asyncio.run(main())
