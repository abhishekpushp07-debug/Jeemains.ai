"""TEST-ONLY (T1 iteration 248): edge probes for Picture badlo beyond replace_iso300.
1) Draft replacement -> mock goes Live -> owner presses undo on that (Draft-time) replacement: does the Live paper really get the machine picture back?
2) Live: replace the same picture twice, then undo -> the ORIGINAL machine picture is back (not the first replacement).
3) Live: preview on a Live mock changes nothing in files.
Isolated DB, storage + AI mocked (harness). Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/replace_edges_t1_300.py
"""
import asyncio, hashlib, json, os
import book_publishing_iso170 as T  # noqa: F401
from book_publishing_iso170 import H, check, mkstaff, upload, complete, drain, RESULTS, OUT
from book_publishing_ext170 import view
from solution_reread_iso300 import book, J, M
from replace_iso300 import png, send, problems, by_number, replace, sha
from tejas import structure


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own300e')
    slug = J(await own.post('/api/admin/catalog/exams', json={'name': 'REPE', 'short': 'RE', 'subjects': ['Physics', 'Chemistry'], 'color': 'rose'})).get('slug')
    sec = J(await own.post(f'/api/admin/catalog/exams/{slug}/sections', json={'name': 'Mock Tests', 'description': '', 'layout': 'list', 'kind': 'mocks'})).get('id')
    await structure.exams.update_one({'_id': slug}, {'$set': {'shown': True}})
    b = await upload(own, book('REPE'), 'TEST_QA300 Replace edges', section_id=sec); _, v = await complete(own, b['id']); bid = b['id']
    m = next(m for m in v['mocks'] if m['label'] == 'Mock 1'); mid = m['id']
    p = await problems(own, bid, mid); q2 = by_number(p, 2)
    r, s1 = await send(own, bid, mid, png('EDGE ONE', (700, 400)), 'one.png')
    r, s2 = await send(own, bid, mid, png('EDGE TWO', (700, 400)), 'two.png')
    machine_sol = (await own.get(f"/api/admin/books/{bid}/mocks/{mid}/questions/{q2['id']}/asset/solution/0")).content
    r = await replace(own, bid, mid, p['revision'], q2['id'], 'solution:0', s1['id'], save=True)
    check('Draft: Q2 solution replaced', r.status_code == 200, r.text[:200])
    r = await own.post(M + '/status', json={'items': [{'kind': 'book_mock', 'id': mid}], 'to': 'live'}); await drain()
    v = await view(own, bid); m = next(m for m in v['mocks'] if m['label'] == 'Mock 1')
    check('mock Live', m['state'] == 'published', m['state'])
    if m['state'] != 'published':
        return
    s = await H.TDB.tejas_sets.find_one({'id': m['set_id']}); sq = {q['number']: q for q in s['questions']}
    mock = await H.TDB.tejas_book_mocks.find_one({'_id': mid})
    owner_fid = next(e['solution:0']['file_id'] for e in mock['replaced'].values() if 'solution:0' in e)
    check('Live paper uses the Draft replacement', sq[2]['s_refs'][0]['file_id'] == owner_fid)
    # 1) undo the Draft-time replacement on the Live mock
    p = await problems(own, bid, mid); q2 = by_number(p, 2)
    check('fix screen still shows Q2 solution:0 as replaced after Live', q2['replaced'] == ['solution:0'], q2['replaced'])
    entry = next(e['solution:0'] for e in (await H.TDB.tejas_book_mocks.find_one({'_id': mid}))['replaced'].values() if 'solution:0' in e)
    machine = await H.TDB.tejas_files.find_one({'id': entry.get('machine') or ''})
    check('publishing remembered the machine picture of the replaced slot', bool(machine) and machine['id'] != owner_fid, entry)
    r = await own.post(f'/api/admin/books/{bid}/mocks/{mid}/replace/undo', json={'revision': p['revision'], 'question_id': q2['id'], 'target': 'solution:0'})
    s_after = await H.TDB.tejas_sets.find_one({'id': m['set_id']}); ref_after = {q['number']: q for q in s_after['questions']}[2]['s_refs'][0]
    f_after = await H.TDB.tejas_files.find_one({'id': ref_after['file_id']})
    live_bytes = H.STORE.get(f_after['path']) if f_after else None
    print('INFO undo on Live of Draft-time replacement:', r.status_code, r.text[:200], '| live ref still owner file:', ref_after['file_id'] == owner_fid)
    check('EDGE1 undo of a Draft-time replacement on a Live mock either refuses (409) or really puts the machine picture back for students',
          r.status_code == 409 or (r.status_code == 200 and ref_after['file_id'] != owner_fid) or (r.status_code == 200 and bool(machine) and live_bytes is not None and hashlib.sha256(live_bytes).hexdigest() == machine['sha256'] == f_after['sha256']),
          (r.status_code, ref_after['file_id'] == owner_fid))
    # 2) Live: replace Q3 solution twice, then undo
    p = await problems(own, bid, mid); q3 = by_number(p, 3)
    fid3 = sq[3]['s_refs'][0]['file_id']; before = await H.TDB.tejas_files.find_one({'id': fid3})
    r = await replace(own, bid, mid, p['revision'], q3['id'], 'solution:0', s1['id'])
    still = await H.TDB.tejas_files.find_one({'id': fid3})
    check('Live preview changes no file record', r.status_code == 200 and still == before, r.status_code)
    r = await replace(own, bid, mid, p['revision'], q3['id'], 'solution:0', s1['id'], save=True)
    p = await problems(own, bid, mid)
    r2 = await replace(own, bid, mid, p['revision'], q3['id'], 'solution:0', s2['id'], save=True)
    mid_rec = await H.TDB.tejas_files.find_one({'id': fid3})
    check('Live replace twice: both 200, from= original', r.status_code == 200 and r2.status_code == 200 and mid_rec['replaced']['from']['path'] == before['path'], (r.status_code, r2.status_code, r2.text[:150]))
    p = await problems(own, bid, mid)
    r = await own.post(f'/api/admin/books/{bid}/mocks/{mid}/replace/undo', json={'revision': p['revision'], 'question_id': q3['id'], 'target': 'solution:0'})
    back = await H.TDB.tejas_files.find_one({'id': fid3})
    check('undo after two Live replaces restores the ORIGINAL machine record', r.status_code == 200 and back['path'] == before['path'] and back['sha256'] == before['sha256'] and 'replaced' not in back, (r.status_code, back.get('path')))


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB)
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')
        json.dump(RESULTS, open(OUT / 'results300e_t1.json', 'w'), indent=1)

if __name__ == '__main__':
    asyncio.run(run())
