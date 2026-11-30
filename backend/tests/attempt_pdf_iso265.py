"""TEST-ONLY iteration 265: 2027 JEE Main Jan Attempt, the Upload PDF road end to end (pockets 2-3). A real small PDF goes in with its
identity, is read into a Draft, has its identity changed on its row, goes Live and reaches students; a second paper of the same
identity cannot go Live; the NTA paper of the shift hides the memory-based one and gives it back when switched Off.
Throw-away isolated DB (dropped at the end); storage and AI mocked.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/attempt_pdf_iso265.py
"""
import asyncio
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import RESULTS, H, check, client, complete, drain, mkstaff, upload
from cut_bridge207 import BM, DB, M, cut_pdf
from structure_iso173 import start

from tejas import attempt_papers as AP
from tejas import shift_papers as SP
from tejas import structure

SID = 'jee-main:jan-2027'
LIST = f'/api/admin/master/types/{SID}/mocks'
STATUS, PAPERS, IDENT = '/api/attempt-papers/jan-2027/status', '/api/attempt-papers/jan-2027', '/api/admin/attempt-papers/identity'


async def rows(own):
    r = await own.get(LIST)
    return {i['id']: i for i in r.json()['items']}


async def pdf(own, tag, paper):
    b = await upload(own, cut_pdf(tag), 'TEST_' + tag, section_id=SID, paper=paper)
    await complete(own, b['id'])
    await drain()
    return await BM.find_one({'book_id': b['id']})


async def live(own, mid):
    r = await own.post(M + '/status', json={'items': [{'kind': 'book_mock', 'id': mid}], 'to': 'live'})
    await drain()
    await asyncio.sleep(1)
    await drain()
    await structure.visibility(force=True)
    return r, (await BM.find_one({'_id': mid})).get('set_id')


async def learner():
    c = client()
    r = await c.post('/api/auth/phone/signup', json={'phone': '91' + str(uuid.uuid4().int)[:8], 'pin': '8261', 'confirm_pin': '8261'})
    assert r.status_code == 200, r.text
    return c


async def listed(c):
    return (await c.get(PAPERS)).json()['items']


async def main():
    assert not H.leftover_real_handles()
    await H.tdbmod.indexes()
    await structure.seed()
    own, _ = await mkstaff('owner', 'at265')
    riya, anon = await learner(), client()

    # Upload: the PDF becomes one Draft named by its identity
    first = {'date': '2027-01-22', 'shift': 1, 'origin': 'memory'}
    m = await pdf(own, 'MEM', first)
    check('pdf: read into one Draft of 3 questions, nothing held', bool(m) and m['state'] == 'ready' and len(m['questions']) == 3 and not m['issues'],
          m and (m['state'], m['issues'], len(m['questions'])))
    row = (await rows(own)).get(m['_id'], {})
    check('draft row: Draft, named by its identity', row.get('kind') == 'book_mock' and row.get('status') == 'draft' and row.get('title') == AP.paper_name(first)
          and (row.get('paper') or {}).get('name') == AP.paper_name(first), row)
    check('draft: students see nothing, the card still says COMING SOON', (await anon.get(STATUS)).json() == {'live': False, 'count': 0} and not await listed(riya))

    # Identity changed on the Draft's row, then Live
    second = {'date': '2027-01-23', 'shift': 2, 'origin': 'memory'}
    r = await own.post(IDENT, json={'kind': 'book_mock', 'id': m['_id'], **second})
    row = (await rows(own)).get(m['_id'], {})
    check('draft row: identity changed on the row, the name follows', r.status_code == 200 and row.get('title') == AP.paper_name(second), (r.text[:200], row.get('title')))
    r, sid = await live(own, m['_id'])
    s = await DB.tejas_sets.find_one({'id': sid}) or {}
    check('Live: the paper is built', r.status_code == 200 and bool(sid) and s.get('status') == 'published', (r.text[:300], sid))
    check('Live: built with the changed identity and its name', (s.get('pyq_date'), s.get('pyq_shift'), s.get('attempt_origin')) == ('2027-01-23', 2, 'memory')
          and s.get('title') == AP.paper_name(second) and s.get('display_title') == AP.paper_name(second),
          {k: s.get(k) for k in ('pyq_date', 'pyq_shift', 'attempt_origin', 'title', 'display_title')})
    rules = s.get('rules') or {}
    want = SP.minutes_of(s.get('questions') or [])   # charan 9: a part paper by the ratio, a whole one 180
    check('Live: a JEE Main paper of this type, time by the ratio (part paper), +4 / -1, as many questions as printed (3)', s.get('exam') == 'JEE Main' and s.get('test_kind') == 'pyq'
          and s.get('master_pyq') is True and s.get('pyq_year') == 2027 and s.get('catalog_section_id') == SID and want and want < 180 and rules.get('minutes') == want
          and rules.get('correct') == 4 and rules.get('wrong') == -1 and len(s.get('questions') or []) == 3,
          ({k: s.get(k) for k in ('exam', 'test_kind', 'master_pyq', 'pyq_year', 'catalog_section_id')}, rules, len(s.get('questions') or [])))
    check('Live: the card loses COMING SOON', (await anon.get(STATUS)).json() == {'live': True, 'count': 1})
    items = await listed(riya)
    check('Live: students get the paper with its kind and marks', len(items) == 1 and items[0]['id'] == sid and items[0]['origin'] == 'memory' and items[0]['count'] == 3
          and items[0]['minutes'] == want and items[0]['title'] == AP.paper_name(second), items)
    ids = [i['id'] for i in (await riya.get('/api/pyq/jee-main')).json()['items']]
    check('Live: never in PYQ Papers', sid not in ids, ids)
    row = (await rows(own)).get(sid, {})
    check('Live row: the built paper keeps its identity', row.get('kind') == 'set' and row.get('status') == 'live' and (row.get('paper') or {}).get('name') == AP.paper_name(second), row)
    r = await own.post(IDENT, json={'kind': 'book_mock', 'id': m['_id'], **first})
    check('built paper: its Draft can no longer be renamed (409)', r.status_code == 409, r.text[:200])
    r = await start(riya, sid)
    aid = r.json().get('id') if r.status_code == 200 else None
    check('student: starts the paper', bool(aid), r.text[:300])

    # One Live paper per date + shift + kind
    m2 = await pdf(own, 'MEMB', second)
    r = await own.post(M + '/status', json={'items': [{'kind': 'book_mock', 'id': m2['_id']}], 'to': 'live'})
    await drain()
    out = r.json() if r.status_code == 200 else {}
    check('clash: a second PDF of the same date, shift and kind stays Draft, with the reason', out.get('done') == 0 and 'pehle se Live' in (out.get('skipped') or [{}])[0].get('reason', '')
          and not (await BM.find_one({'_id': m2['_id']})).get('set_id'), r.text[:300])

    # NTA of the same shift
    m3 = await pdf(own, 'NTA', {**second, 'origin': 'nta'})
    r, sid3 = await live(own, m3['_id'])
    items = await listed(riya)
    check('NTA Live: the shift shows the NTA paper only', r.status_code == 200 and bool(sid3) and [i['id'] for i in items] == [sid3] and items[0]['origin'] == 'nta', (r.text[:200], items))
    check('NTA Live: the memory-based paper is closed to a new student', (await (await learner()).get(f'/api/my/sets/{sid}')).status_code == 404)
    r = await start(riya, sid)
    check('NTA Live: the attempt already running is kept', r.status_code == 200 and r.json().get('id') == aid, r.text[:200])
    check('NTA Live: the memory-based row says why it is hidden', ((await rows(own)).get(sid) or {}).get('paper_note') == AP.NOTES['nta'])
    r = await own.post(M + '/status', json={'items': [{'kind': 'set', 'id': sid3}], 'to': 'off'})
    await structure.visibility(force=True)
    items = await listed(riya)
    check('NTA Off: the memory-based paper is back', r.status_code == 200 and [i['id'] for i in items] == [sid], (r.text[:200], items))
    check('nothing deleted: three uploads, two built papers, the one attempt', await DB.tejas_books.count_documents({'payload.destination.section_id': SID}) == 3
          and await DB.tejas_sets.count_documents({'catalog_section_id': SID}) == 2 and await DB.tejas_attempts.count_documents({'set_id': sid}) == 1)
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # the throw-away test DB only
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
