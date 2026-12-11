"""TEST-ONLY (NeetLive Phase 42, JRN-324): the owner's screens on the PREVIEW with the G4 TEST fixtures, at 1440 and 390.
Master home, Fix list, the Draft TEST mock in Master, the Live TEST PYQ 2025, the Library, Key sudhaaro (the PYQ) and the Machine screen.
Each: opens, NEET wording, no JEE / BITSAT / COMEDK word, no sideways scroll, no page error. Reads only (no click that changes data). Screens → p42_eye/.
Run: cd /app/backend && set -a && . ./.env && set +a && PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python ../scripts/neetlive/p42_preview_walk.py"""
import asyncio, os, re
from pymongo import MongoClient
from playwright.async_api import async_playwright

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
DB = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
EYE = '/app/memory/neetlive/p42_eye/'; os.makedirs(EYE, exist_ok=True)
PYQ = DB.tejas_sets.find_one({'title': 'TEST NEET UG PYQ 2025 (fixture)', 'archived': {'$ne': True}})['id']
DRAFT = 'TEST NEET G4 Draft mock (fixture)'
DRAFT_MOCK = DB.tejas_book_mocks.find_one({'book_id': DB.tejas_books.find_one({'payload.title': DRAFT, 'removed': False})['_id']})['_id']
STATUS = {'mocks': (DRAFT_MOCK, 'Draft'), 'pyq': (PYQ, 'Live')}   # the row's own status, not just its title
BAD = re.compile(r'\b(JEE|BITSAT|COMEDK|JoSAA)\b')
PAGES = [('home', '/super-admin', 'NEET'), ('fix', '/super-admin/fix', None), ('mocks', '/super-admin/exam/neet-ug/neet-ug:mocks', DRAFT),
         ('pyq', '/super-admin/exam/neet-ug/neet-ug:pyq', '2025'), ('library', '/super-admin/library', None), ('key', f'/super-admin/key/{PYQ}', 'Physics')]


async def look(pg, width, errs):
    out = {}
    await pg.set_viewport_size({'width': width, 'height': 900 if width > 500 else 800})
    for name, path, want in PAGES:
        n = len(errs)
        await pg.goto(BASE + path, wait_until='networkidle', timeout=60000)
        body = await pg.inner_text('body')
        out[name] = {'want': (want in body) if want else True, 'neet': 'NEET' in body or name in ('fix', 'key'), 'bad': BAD.findall(body)[:3],
                     'sideways': await pg.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1'), 'errors': errs[n:]}
        if name in STATUS:
            sid, word = STATUS[name]
            st = pg.locator(f'[data-testid=mock-status-{sid}]')
            out[name]['status'] = (await st.first.inner_text()) if await st.count() else None
            out[name]['want'] = out[name]['want'] and word in (out[name]['status'] or '')
        await pg.screenshot(path=f'{EYE}{name}_{width}.jpeg', quality=40)
    await pg.goto(BASE + '/super-admin', wait_until='networkidle')
    await pg.click('[data-testid=storage-badge]'); await pg.wait_for_selector('[data-testid=machine-panel]', timeout=30000)
    await pg.wait_for_function("document.querySelector('[data-testid=storage-details]').getAnimations({subtree: true}).every(a => a.playState !== 'running')", timeout=10000)
    out['machine'] = {'want': True, 'neet': True, 'bad': BAD.findall(await pg.inner_text('[data-testid=machine-panel]'))[:3],
                      'sideways': await pg.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1'), 'errors': []}
    await pg.screenshot(path=f'{EYE}machine_{width}.jpeg', quality=40)
    return out


async def main():
    bad = []
    async with async_playwright() as p:
        br = await p.chromium.launch(); ctx = await br.new_context(); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        await pg.goto(BASE + '/owner-login', wait_until='domcontentloaded')
        st = await pg.evaluate("([e, p]) => fetch('/api/auth/login', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({email: e, password: p}), credentials: 'include'}).then(r => r.status)",
                               [os.environ['ADMIN_EMAIL'], os.environ['ADMIN_PASSWORD']])
        print('login', st)
        for w in (1440, 390):
            o = await look(pg, w, errs)
            for k, v in o.items():
                print(w, k, v)
                if not v['want'] or not v['neet'] or v['bad'] or v['sideways'] or v['errors']:
                    bad.append((w, k, v))
        await br.close()
    print('P42 PREVIEW WALK', 'OK' if not bad else 'FAIL', bad)


asyncio.run(main())
