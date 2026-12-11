"""TEST-ONLY (NeetLive Phase 39, pockets L/U/V): the Machine screen on the NEET bridge (disposable DB) at 1440 and 390.
Setup: a half-sent TEST upload (1 of 2 parts, last part 20 min ago) and a TEST book that failed with its plain reason.
Checks: the stalled upload shows with its parts and plain next step, the failed book shows its plain reason and a retry,
no sideways scroll at 390. Screens → p39_eye/."""
import asyncio, hashlib, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin  # noqa: E402
from p24_walk import api, unwrap  # noqa: E402
from pymongo import MongoClient  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

EYE = '/app/memory/neetlive/p39_eye/'; os.makedirs(EYE, exist_ok=True)
DB = MongoClient('mongodb://localhost:27017')[os.environ['BRIDGE_DB']]
FAIL_TEXT = 'TEST: PDF padhte waqt ruk gaya. Wahi PDF dobara upload kijiye.'


async def seed(pg):
    raw = b'%PDF-1.4\n' + os.urandom(7 * 1024 * 1024)
    up = unwrap(await api(pg, '/api/admin/books', {'filename': 'TEST_half.pdf', 'title': 'TEST NEET half sent', 'sha256': hashlib.sha256(raw).hexdigest(),
                                                  'size': len(raw), 'rights_confirmed': True, 'section_id': 'neet-ug:mocks'}, 'POST'))
    part = raw[:up['chunk_size']]
    await pg.evaluate("""async ([u, h, b]) => { const r = await fetch(u + '?sha256=' + h, {method: 'PUT', credentials: 'include', headers: {'content-type': 'application/octet-stream'},
        body: Uint8Array.from(atob(b), c => c.charCodeAt(0))}); return r.status; }""",
                      [f"{BASE}/api/admin/books/{up['id']}/parts/0", hashlib.sha256(part).hexdigest(), __import__('base64').b64encode(part).decode()])
    old = time.time() - 1200
    DB.tejas_books.update_one({'_id': up['id']}, {'$set': {'payload.last_part_at': old, 'updated_at': old}})
    raw2 = b'%PDF-1.4\n' + os.urandom(1000)
    bad = unwrap(await api(pg, '/api/admin/books', {'filename': 'TEST_fail.pdf', 'title': 'TEST NEET failed read', 'sha256': hashlib.sha256(raw2).hexdigest(),
                                                   'size': len(raw2), 'rights_confirmed': True, 'section_id': 'neet-ug:mocks'}, 'POST'))
    DB.tejas_books.update_one({'_id': bad['id']}, {'$set': {'state': 'failed', 'payload.message': FAIL_TEXT, 'updated_at': time.time()}})
    return up['id'], bad['id']


async def look(pg, width, up, bad):
    o = {}
    await pg.set_viewport_size({'width': width, 'height': 900})
    await pg.goto(BASE + '/super-admin', wait_until='domcontentloaded')
    await pg.click('[data-testid=storage-badge]', timeout=40000)
    await pg.wait_for_selector('[data-testid=machine-panel]', timeout=40000)
    st = pg.locator(f'[data-testid=machine-stalled-{up}]'); await st.wait_for(timeout=30000)
    o['stalled'] = await st.inner_text()
    o['failed'] = await pg.locator(f'[data-testid=machine-failed-{bad}]').inner_text()
    o['retry'] = await pg.locator(f'[data-testid=machine-retry-{bad}]').count()
    await pg.wait_for_function("document.querySelector('[data-testid=storage-details]').getAnimations({subtree: true}).every(a => a.playState !== 'running')", timeout=10000)
    o['pop_bg'] = await pg.evaluate("getComputedStyle(document.querySelector('[data-testid=storage-details]')).backgroundColor + ' op ' + getComputedStyle(document.querySelector('[data-testid=storage-details]')).opacity")
    o['sideways'] = await pg.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1')
    await pg.screenshot(path=f'{EYE}machine_{width}.jpeg', quality=40)
    return o


async def main():
    bad_list = []
    async with async_playwright() as p:
        br, ctx, pg = await context(p, 1440)
        await signin(pg, '/api/auth/login', B['owner'])
        up, bad = await seed(pg)
        for w in (1440, 390):
            o = await look(pg, w, up, bad)
            print(w, o)
            if '1' not in o['stalled'] or '2' not in o['stalled']:
                bad_list.append((w, 'stalled parts', o['stalled']))
            if FAIL_TEXT not in o['failed']:
                bad_list.append((w, 'failed reason', o['failed']))
            if not o['retry']:
                bad_list.append((w, 'retry'))
            if o['sideways']:
                bad_list.append((w, 'sideways'))
        # Phase 42: "Library mein bhejo" on the stalled row moves only that upload to the Library (restorable; nothing deleted)
        await pg.click(f'[data-testid=machine-remove-{up}]')
        await pg.wait_for_selector(f'[data-testid=machine-stalled-{up}]', state='detached', timeout=20000)
        row, other = DB.tejas_books.find_one({'_id': up}), DB.tejas_books.find_one({'_id': bad})
        print('removed', {'archived': row.get('archived'), 'removed': row.get('removed'), 'other_archived': other.get('archived')})
        if not (row.get('archived') and not row.get('removed') and not other.get('archived')):
            bad_list.append(('remove', row.get('archived'), row.get('removed'), other.get('archived')))
        await br.close()
    print('P39 MACHINE WALK', 'OK' if not bad_list else 'FAIL', bad_list)


asyncio.run(main())
