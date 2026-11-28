"""TEST-ONLY iteration 264: 2027 JEE Main Jan Attempt (pockets 1-3). Throw-away isolated DB (dropped at the end); storage and AI mocked.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/attempt_iso264.py
"""
import asyncio
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import RESULTS, H, T, check, client, err, staff, student

from tejas import attempt_papers as AP
from tejas import structure

SID = 'jee-main:jan-2027'
RULES = {'minutes': 180, 'correct': 4, 'wrong': -1, 'skipped': 0, 'numeric_rule': '', 'navigation': 'free', 'numeric_policy': 'integer_exact',
         'solution_release': 'after_submit'}


def paper(pid, date, shift, origin, n=3, **extra):
    t = time.time()
    qs = [{'id': f'{pid}-q{i}', 'number': i, 'type': 'mcq', 'subject': ('Physics', 'Chemistry', 'Mathematics')[i % 3], 'section': 'A',
           'text': f'TEST {pid} question {i}', 'options': {'A': '1', 'B': '2', 'C': '3', 'D': '4'}, 'answer': 'B', 'solution': 'TEST',
           'approved': True, 'disposition': 'standard'} for i in range(1, n + 1)]
    p = {'date': date, 'shift': shift, 'origin': origin}
    return {'id': pid, 'title': AP.paper_name(p), 'display_title': AP.paper_name(p), 'exam': 'JEE Main', 'year': '', 'status': 'published',
            'audience': 'all', 'allowed_emails': [], 'allowed_phones': [], 'expires': '', 'rules': RULES, 'version': 1, 'revision': 1,
            'test_kind': 'pyq', 'master_pyq': True, 'full_length': True, 'pyq_year': 2027, 'pyq_date': date, 'pyq_shift': shift, 'attempt_origin': origin,
            'catalog_section_id': SID, 'catalog_order': 1, 'live_enabled': True, 'start_at': t - 600, 'created_at': t, 'rights_report': True,
            'attribution': '', 'source': 'TEST', 'questions': qs, **extra}


async def fresh():
    await structure.visibility(force=True)


async def main():
    await structure.seed()
    await structure.seed()
    secs = await T.tejas_catalog_sections.find({'exam_slug': 'jee-main'}, {'_id': 1, 'kind': 1, 'order': 1, 'slug': 1}).to_list(20)
    mine = [s for s in secs if s['_id'] == SID]
    check('seed: one 2027 Jan Attempt section, kind attempt, slug jan-2027, after the others',
          len(mine) == 1 and mine[0]['kind'] == 'attempt' and mine[0]['slug'] == 'jan-2027' and mine[0]['order'] == max(s['order'] for s in secs), secs)
    anon = client()
    r = await anon.get('/api/attempt-papers/jan-2027/status')
    check('status: public, no paper -> live false (ribbon stays)', r.status_code == 200 and r.json() == {'live': False, 'count': 0}, r.text)
    check('status: unknown attempt -> 404', (await anon.get('/api/attempt-papers/apr-2027/status')).status_code == 404)
    check('list: needs sign-in', (await anon.get('/api/attempt-papers/jan-2027')).status_code == 401)
    own = await staff('owner')
    riya = await student('9' + str(uuid.uuid4().int)[:9])
    r = await riya.get('/api/attempt-papers/jan-2027')
    check('list: empty before any Live paper', r.status_code == 200 and r.json()['total'] == 0 and r.json()['section']['name'] == '2027 Jan Attempt', r.text)

    # Write: identity required, name automatic
    w = lambda body: own.post(f'/api/admin/master/types/{SID}/written', json={'title': 'TEST x', **body})  # noqa: E731
    r = await w({'exam_date': '2026-01-22', 'shift': 1, 'origin': 'memory'})
    check('write: a 2026 date is refused here', r.status_code == 422 and '2027' in (err(r) or ''), r.text)
    r = await w({'exam_date': '2027-01-22', 'shift': 1})
    check('write: kind missing is refused', r.status_code == 422, r.text)
    r = await w({'exam_date': '2027-01-22', 'shift': 3, 'origin': 'nta'})
    check('write: shift 3 is refused', r.status_code == 422, r.text)
    r = await w({'exam_date': '2027-01-22', 'shift': 1, 'origin': 'memory'})
    wid = r.json().get('id') if r.status_code == 200 else None
    doc = await T.tejas_sets.find_one({'id': wid}) or {}
    check('write: draft is a JEE Main paper with its identity and name', doc.get('test_kind') == 'pyq' and doc.get('master_pyq') and doc.get('pyq_date') == '2027-01-22'
          and doc.get('pyq_shift') == 1 and doc.get('attempt_origin') == 'memory' and doc.get('title') == '22 Jan 2027 · Shift 1 · Memory-based'
          and doc.get('catalog_section_id') == SID and doc.get('status') == 'draft', doc)

    # Book upload: identity required and kept on the upload
    body = {'filename': 'TEST.pdf', 'title': 'TEST paper', 'sha256': 'a' * 64, 'size': 1000, 'rights_confirmed': True, 'section_id': SID}
    r = await own.post('/api/admin/books', json=body)
    check('upload: no identity -> 422', r.status_code == 422, r.text)
    r = await own.post('/api/admin/books', json={**body, 'paper': {'date': '2027-01-23', 'shift': 2, 'origin': 'nta'}})
    bid = r.json().get('id') if r.status_code == 200 else None
    b = await T.tejas_books.find_one({'_id': bid}) or {}
    d = (b.get('payload') or {}).get('destination') or {}
    check('upload: destination keeps the identity, year 2027, as a PYQ-kind paper', d.get('attempt') == {'date': '2027-01-23', 'shift': 2, 'origin': 'nta'}
          and d.get('pyq') and d.get('year') == 2027 and 'paper' not in b.get('payload', {}), d)
    r = await own.post('/api/admin/books', json={**body, 'sha256': 'b' * 64, 'section_id': 'jee-main:pyq', 'year': 2024})
    check('upload: PYQ Papers upload unchanged (year, no identity)', r.status_code == 200, r.text)

    # Live papers: memory first
    await T.tejas_sets.insert_many([paper('TEST_M1', '2027-01-22', 1, 'memory'), paper('TEST_M2', '2027-01-24', 2, 'memory', n=2),
                                    paper('TEST_PYQ', '2025-01-22', 1, 'memory', catalog_section_id='jee-main:pyq')])
    await T.tejas_sets.update_one({'id': 'TEST_PYQ'}, {'$unset': {'attempt_origin': ''}})
    await fresh()
    r = await anon.get('/api/attempt-papers/jan-2027/status')
    check('status: first Live paper -> live true (ribbon goes)', r.json() == {'live': True, 'count': 2}, r.text)
    r = await riya.get('/api/attempt-papers/jan-2027')
    items = r.json()['items']
    check('list: newest date first, origin and marks given', [i['id'] for i in items] == ['TEST_M2', 'TEST_M1'] and items[1]['origin'] == 'memory'
          and items[1]['count'] == 3 and items[1]['minutes'] == 180 and items[1]['correct'] == 4 and items[1]['wrong'] == -1, items)
    r = await riya.get('/api/pyq/jee-main')
    ids = [i['id'] for i in r.json()['items']]
    check('PYQ Papers: lists its own paper, never the 2027 attempt papers', 'TEST_PYQ' in ids and 'TEST_M1' not in ids and 'TEST_M2' not in ids, ids)
    r = await riya.get('/api/catalog/exams/jee-main')
    check('JEE Main hub: no 2027 attempt tile (only its Home card)', r.status_code == 200 and all(s['kind'] != 'attempt' for s in r.json()['sections']), r.text)
    r = await riya.post('/api/sets/TEST_M1/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    aid = r.json().get('id') if r.status_code == 200 else None
    check('student: starts the memory-based paper', r.status_code == 200 and aid, r.text)

    # NTA arrives
    await T.tejas_sets.insert_one(paper('TEST_N1', '2027-01-22', 1, 'nta', n=4))
    await fresh()
    r = await riya.get('/api/attempt-papers/jan-2027')
    ids = [i['id'] for i in r.json()['items']]
    check('NTA Live: its shift shows the NTA paper only', ids == ['TEST_M2', 'TEST_N1'], ids)
    check('NTA Live: status still live, one card per shift', (await anon.get('/api/attempt-papers/jan-2027/status')).json()['count'] == 2)
    check('NTA Live: memory-based paper page hidden from students', (await riya.get('/api/my/sets/TEST_M1')).status_code == 404)
    nori = await student('8' + str(uuid.uuid4().int)[:9])
    r = await nori.post('/api/sets/TEST_M1/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    check('NTA Live: no new start on the memory-based paper', r.status_code == 404, r.text)
    r = await riya.post('/api/sets/TEST_M1/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    check('NTA Live: the attempt already running is kept (resumes)', r.status_code == 200 and r.json().get('id') == aid, r.text)
    r = await riya.get('/api/my/sets')
    ids = [i['id'] for i in r.json()['items']]
    check('NTA Live: generic catalogue leaves out the hidden memory-based paper', 'TEST_M1' not in ids and 'TEST_N1' in ids, ids)
    r = await own.get(f'/api/admin/master/types/{SID}/mocks')
    rows = {i['id']: i for i in r.json()['items']}
    check('owner row: memory-based says "NTA aa gaya · students se chhupa"', rows.get('TEST_M1', {}).get('paper_note') == AP.NOTES['nta']
          and rows['TEST_M1']['paper']['name'] == '22 Jan 2027 · Shift 1 · Memory-based' and 'paper_note' not in rows['TEST_N1'], rows.get('TEST_M1'))
    check('owner row: the NTA paper row carries its own identity', rows.get('TEST_N1', {}).get('paper', {}).get('name') == '22 Jan 2027 · Shift 1 · NTA', rows.get('TEST_N1'))
    check('owner: still opens the hidden paper', (await own.get('/api/my/sets/TEST_M1')).status_code == 200)

    # One Live paper per date + shift + kind
    await T.tejas_sets.insert_one(paper('TEST_N2', '2027-01-22', 1, 'nta', owner_unlive=True))
    r = await own.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': 'TEST_N2'}], 'to': 'live'})
    check('clash: a second NTA of the same shift cannot go Live', r.status_code == 200 and r.json()['done'] == 0 and 'pehle se Live' in r.json()['skipped'][0]['reason'], r.text)
    r = await own.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': 'TEST_N1'}], 'to': 'off'})
    check('NTA Off: owner switches it off', r.status_code == 200 and r.json()['done'] == 1, r.text)
    await fresh()
    r = await riya.get('/api/attempt-papers/jan-2027')
    ids = [i['id'] for i in r.json()['items']]
    check('NTA Off: memory-based paper comes back', ids == ['TEST_M2', 'TEST_M1'], ids)
    check('NTA Off: memory-based page open again', (await nori.get('/api/my/sets/TEST_M1')).status_code == 200)
    r = await own.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': 'TEST_N2'}, {'kind': 'set', 'id': 'TEST_N1'}], 'to': 'live'})
    check('clash: two of the same paper in one press -> only the first goes Live', r.json()['done'] == 1 and len(r.json()['skipped']) == 1, r.text)

    # Identity edits
    e = lambda kind, id, p: own.post('/api/admin/attempt-papers/identity', json={'kind': kind, 'id': id, **p})  # noqa: E731
    r = await e('set', 'TEST_M2', {'date': '2027-01-25', 'shift': 1, 'origin': 'memory'})
    m2 = await T.tejas_sets.find_one({'id': 'TEST_M2'})
    check('edit: date and shift change, the name follows', r.status_code == 200 and m2['pyq_date'] == '2027-01-25' and m2['pyq_shift'] == 1
          and m2['display_title'] == '25 Jan 2027 · Shift 1 · Memory-based' and m2['revision'] == 1, r.text)
    r = await e('set', 'TEST_M2', {'date': '2027-01-22', 'shift': 1, 'origin': 'memory'})
    check('edit: a Live paper cannot take a Live identity', r.status_code == 409 and 'pehle se Live' in (err(r) or ''), r.text)
    r = await e('set', 'TEST_M2', {'date': '2028-01-22', 'shift': 1, 'origin': 'memory'})
    check('edit: wrong year -> 422', r.status_code == 422, r.text)
    r = await e('set', 'TEST_PYQ', {'date': '2027-01-22', 'shift': 1, 'origin': 'memory'})
    check('edit: a PYQ Papers paper is not touched here', r.status_code == 404, r.text)
    check('edit: a student cannot', (await riya.post('/api/admin/attempt-papers/identity', json={'kind': 'set', 'id': 'TEST_M2', 'date': '2027-01-25', 'shift': 2, 'origin': 'nta'})).status_code == 403)
    await T.tejas_book_mocks.insert_one({'_id': 'TEST_bm1', 'book_id': bid, 'label': 'Mock 1', 'order': 1, 'state': 'ready', 'set_id': None, 'archived': False,
                                         'publish_requested': False, 'questions': []})
    r = await e('book_mock', 'TEST_bm1', {'date': '2027-01-23', 'shift': 1, 'origin': 'memory'})
    got = await AP.paper_for_book(bid, d)
    check('edit: a PDF draft keeps the new identity for its publication', r.status_code == 200 and got == {'date': '2027-01-23', 'shift': 1, 'origin': 'memory'}, (r.text, got))
    check('publish fields: name and identity copied to the paper', AP.set_fields(got) == {'pyq_date': '2027-01-23', 'pyq_shift': 1, 'attempt_origin': 'memory',
          'display_title': '23 Jan 2027 · Shift 1 · Memory-based'})

    # Moves, hidden type, results kept
    r = await own.patch('/api/admin/catalog/tests/TEST_PYQ', json={'section_id': SID})
    check('move: a PYQ Papers paper cannot move into the attempt type', r.status_code == 409, r.text)
    r = await own.patch('/api/admin/catalog/tests/TEST_M2', json={'section_id': 'jee-main:pyq'})
    check('move: an attempt paper cannot move out', r.status_code == 409, r.text)
    await own.patch('/api/admin/catalog/sections/' + SID, json={'hidden': True})
    await fresh()
    check('type hidden by owner: card says COMING SOON again', (await anon.get('/api/attempt-papers/jan-2027/status')).json()['live'] is False)
    check('type hidden by owner: list empty', (await riya.get('/api/attempt-papers/jan-2027')).json()['total'] == 0)
    await own.patch('/api/admin/catalog/sections/' + SID, json={'hidden': False})
    await T.tejas_sets.update_many({'catalog_section_id': SID}, {'$set': {'owner_unlive': True}})
    await fresh()
    check('all Off: COMING SOON again', (await anon.get('/api/attempt-papers/jan-2027/status')).json() == {'live': False, 'count': 0})
    check('all Off: the student attempt is still there', bool(await T.tejas_attempts.find_one({'id': aid})))
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # the throw-away test DB only
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
