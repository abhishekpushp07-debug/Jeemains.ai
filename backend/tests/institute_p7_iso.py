"""TEST-ONLY: Run Your Institute pocket 7 (the Drive) in a disposable DB, storage in memory.
Run: cd /app/backend && python tests/institute_p7_iso.py   (MONGO_URL/DB_NAME untouched; the test DB is dropped at the end)."""
import asyncio, hashlib, os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.institute import inst_drive as D, inst_store as S, inst_timetable as TT  # noqa: E402

PDF = b'%PDF-1.4\n'
SHA = lambda b: hashlib.sha256(b).hexdigest()  # noqa: E731


async def start(c, dv, name, raw, folder=None):
    return await c.post(dv + '/files', json={'name': name, 'size': len(raw), 'sha256': SHA(raw), 'folder_id': folder})


async def send(c, dv, fid, raw, only=None):
    n = max(1, -(-len(raw) // D.CHUNK))
    for i in range(n):
        if only is None or i in only:
            part = raw[i * D.CHUNK:(i + 1) * D.CHUNK]
            r = await c.put(f'{dv}/files/{fid}/parts/{i}', params={'sha256': SHA(part)}, content=part)
            assert r.status_code == 200, r.text
    return n


async def upload(c, dv, name, raw, folder=None):
    r = await start(c, dv, name, raw, folder)
    assert r.status_code == 200, r.text
    fid = body(r)['id']
    await send(c, dv, fid, raw)
    r = await c.post(f'{dv}/files/{fid}/complete')
    assert r.status_code == 200, r.text
    return fid


async def used(iid):
    return ((await S.institutes.find_one({'id': iid})).get('usage') or {}).get('drive_bytes', 0)


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    a, a_id, _ = await user()
    (t, t_id, t_ph), (t2, t2_id, t2_ph) = [await user() for _ in range(2)]
    (s1, s1_id, _), (s2, s2_id, _) = [await user() for _ in range(2)]
    x, _, _ = await user()
    iid = body(await a.post('/api/institutes', json={'name': 'Drive Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, dv = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'drive'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    eb = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    for ph, c in ((t_ph, t), (t2_ph, t2)):
        await a.post(pe + '/staff', json={'phone': ph, 'role': 'teacher'}); await c.get('/api/institutes/mine')
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [t_id]})
    await s1.post('/api/institutes/join', json={'code': mb['code']})
    await s2.post('/api/institutes/join', json={'code': eb['code']})
    # ---- folders
    r = await a.post(dv + '/folders', json={'name': 'Physics Notes'})
    fo = body(r)['item']
    check('owner makes a folder', r.status_code == 200 and fo['kind'] == 'folder', r.text[:200])
    check('same name again (any case) 409', (await a.post(dv + '/folders', json={'name': 'physics notes'})).status_code == 409)
    check('teacher makes a folder', (await t.post(dv + '/folders', json={'name': 'Teacher Sheets'})).status_code == 200)
    check('student cannot make a folder (403)', (await s1.post(dv + '/folders', json={'name': 'Mine'})).status_code == 403)
    check('outsider 404', (await x.get(dv)).status_code == 404)
    # ---- a small upload
    small = PDF + os.urandom(10_000)
    f1 = await upload(a, dv, 'Kinematics.pdf', small, fo['id'])
    ls = body(await a.get(dv, params={'folder': fo['id']}))
    check('file in the folder, ready, counted', [i['name'] for i in ls['items']] == ['Kinematics.pdf'] and ls['items'][0]['state'] == 'ready'
          and ls['usage']['used'] == len(small) and ls['usage']['limit'] == 2 * S.GB and ls['trail'] == [{'id': fo['id'], 'name': 'Physics Notes'}], ls)
    r = await a.get(f'{dv}/files/{f1}/download')
    check('download gives the same bytes, as attachment, not cached', r.status_code == 200 and r.content == small
          and r.headers['content-disposition'].startswith('attachment') and 'no-store' in r.headers['cache-control'])
    # ---- a big upload that drops and resumes
    big = PDF + os.urandom(2 * D.CHUNK + 5000)
    r = await start(a, dv, 'Full Book.pdf', big)
    up = body(r)
    check('9 MB file: 3 parts of 4 MB', up['parts'] == 3 and up['received_parts'] == [], up)
    await send(a, dv, up['id'], big, only={0, 2})
    r = await a.post(f'{dv}/files/{up["id"]}/complete')
    check('complete with a part missing: 409 with how many arrived', r.status_code == 409 and '2 of 3' in r.text, r.text[:200])
    again = body(await start(a, dv, 'Full Book.pdf', big))
    check('choosing the same file again resumes: parts 0 and 2 already there', again['id'] == up['id'] and again['received_parts'] == [0, 2], again)
    await send(a, dv, up['id'], big, only={1})
    r = await a.post(f'{dv}/files/{up["id"]}/complete')
    check('resumed upload completes', r.status_code == 200, r.text[:200])
    check('joined file is exact', (await a.get(f'{dv}/files/{up["id"]}/download')).content == big)
    check('parts cleared after joining', await D.parts.count_documents({'file_id': up['id'], 'data': {'$exists': True}}) == 0)
    check('completing twice 409', (await a.post(f'{dv}/files/{up["id"]}/complete')).status_code == 409)
    check('usage counts both files', await used(iid) == len(small) + len(big))
    # ---- what is refused
    junk = b'MZ' + os.urandom(3000)
    fid = body(await start(a, dv, 'Notes.pdf', junk))['id']
    r = await a.put(f'{dv}/files/{fid}/parts/0', params={'sha256': SHA(junk)}, content=junk)
    check('a renamed non-PDF is refused (415)', r.status_code == 415 and 'not a real PDF' in r.text, r.text[:200])
    await a.post(f'{dv}/files/{fid}/cancel')
    r = await start(a, dv, 'Lecture.mp4', PDF)
    check('videos refused (415)', r.status_code == 415 and 'Videos' in r.text, r.text[:200])
    check('.exe refused (415)', (await start(a, dv, 'tool.exe', PDF)).status_code == 415)
    check('over 100 MB refused (422)', (await a.post(dv + '/files', json={'name': 'x.pdf', 'size': D.FILE_MAX + 1, 'sha256': '0' * 64})).status_code == 422)
    raw = PDF + os.urandom(500)
    fid = body(await start(a, dv, 'Bad.pdf', raw))['id']
    check('damaged part 422', (await a.put(f'{dv}/files/{fid}/parts/0', params={'sha256': '0' * 64}, content=raw)).status_code == 422)
    check('short part 422', (await a.put(f'{dv}/files/{fid}/parts/0', params={'sha256': SHA(raw[:-1])}, content=raw[:-1])).status_code == 422)
    check('part outside the file 422', (await a.put(f'{dv}/files/{fid}/parts/5', params={'sha256': SHA(raw)}, content=raw)).status_code == 422)
    check('someone else cannot send parts to my upload (404)', (await t.put(f'{dv}/files/{fid}/parts/0', params={'sha256': SHA(raw)}, content=raw)).status_code == 404)
    before = await used(iid)
    r = await a.post(f'{dv}/files/{fid}/cancel')
    check('cancel gives the reserved space back', r.status_code == 200 and await used(iid) == before - len(raw))
    check('student cannot upload (403)', (await start(s1, dv, 'a.pdf', raw)).status_code == 403)
    # ---- the Drive space
    await S.institutes.update_one({'id': iid}, {'$set': {'limits.drive_bytes': await used(iid) + 1000}})
    r = await start(a, dv, 'Large.pdf', PDF + os.urandom(2000))
    check('Drive full: 413 with the size', r.status_code == 413 and 'Drive is full' in r.text, r.text[:200])
    check('nothing reserved by the refused upload', await used(iid) == len(small) + len(big))
    await S.institutes.update_one({'id': iid}, {'$unset': {'limits.drive_bytes': ''}})
    # ---- sharing
    check('student sees nothing before sharing', body(await s1.get(dv))['items'] == [])
    check('student cannot open the folder (404)', (await s1.get(dv, params={'folder': fo['id']})).status_code == 404)
    check('student cannot download (404)', (await s1.get(f'{dv}/files/{f1}/download')).status_code == 404)
    r = await a.patch(f'{dv}/items/{fo["id"]}', json={'batch_ids': [mb['id']]})
    check('owner shares the folder with Morning', r.status_code == 200 and body(r)['item']['batch_ids'] == [mb['id']], r.text[:200])
    sl = body(await s1.get(dv))
    check('Morning student sees the folder at the top, no Drive usage shown', [i['name'] for i in sl['items']] == ['Physics Notes'] and sl['usage'] is None and not sl['staff'], sl)
    inner = body(await s1.get(dv, params={'folder': fo['id']}))
    check('...and the file inside', [i['name'] for i in inner['items']] == ['Kinematics.pdf'] and inner['trail'][0]['name'] == 'Physics Notes', inner)
    check('...and downloads it', (await s1.get(f'{dv}/files/{f1}/download')).content == small)
    check('Evening student sees nothing', body(await s2.get(dv))['items'] == [])
    check('Evening student cannot download (404)', (await s2.get(f'{dv}/files/{f1}/download')).status_code == 404)
    await a.patch(f'{dv}/items/{f1}', json={'view_only': True})
    r = await s1.get(f'{dv}/files/{f1}/download')
    check('view only: student gets it to open, not to save', r.headers['content-disposition'].startswith('inline'))
    check('staff still downloads', (await a.get(f'{dv}/files/{f1}/download')).headers['content-disposition'].startswith('attachment'))
    check('unknown batch 404', (await a.patch(f'{dv}/items/{f1}', json={'batch_ids': ['0' * 8 + '-0000-4000-8000-' + '0' * 12]})).status_code == 404)
    # ---- teacher's own and others'
    tf = await upload(t, dv, 'DPP 1.pdf', PDF + os.urandom(800))
    check('teacher cannot rename the owner\'s file (403)', (await t.patch(f'{dv}/items/{f1}', json={'name': 'X'})).status_code == 403)
    r = await t.patch(f'{dv}/items/{tf}', json={'name': 'DPP One'})
    check('teacher renames his own; the .pdf stays', r.status_code == 200 and body(r)['item']['name'] == 'DPP One.pdf', r.text[:200])
    check('teacher shares his file with the batch he teaches', (await t.patch(f'{dv}/items/{tf}', json={'batch_ids': [mb['id']]})).status_code == 200)
    check('...not with a batch he does not teach (403)', (await t.patch(f'{dv}/items/{tf}', json={'batch_ids': [mb['id'], eb['id']]})).status_code == 403)
    check('student sees the shared file at the top too', {i['name'] for i in body(await s1.get(dv))['items']} == {'Physics Notes', 'DPP One.pdf'})
    # ---- moving
    check('folder into itself 422', (await a.patch(f'{dv}/items/{fo["id"]}', json={'folder_id': fo['id']})).status_code == 422)
    sub = body(await a.post(dv + '/folders', json={'name': 'Old', 'parent_id': fo['id']}))['item']
    check('folder into its own sub-folder 422', (await a.patch(f'{dv}/items/{fo["id"]}', json={'folder_id': sub['id']})).status_code == 422)
    await upload(a, dv, 'Kinematics.pdf', PDF + os.urandom(100), sub['id'])
    check('moving onto a same-name file 409', (await a.patch(f'{dv}/items/{f1}', json={'folder_id': sub['id']})).status_code == 409)
    r = await a.patch(f'{dv}/items/{f1}', json={'to_root': True})
    check('move to the top', r.status_code == 200 and body(r)['item']['folder_id'] is None, r.text[:200])
    await a.patch(f'{dv}/items/{f1}', json={'folder_id': fo['id']})
    # ---- bin and restore
    check('teacher cannot bin a folder with the owner\'s files (403)', (await t.post(f'{dv}/items/{fo["id"]}/bin')).status_code == 403)
    r = await a.post(f'{dv}/items/{fo["id"]}/bin')
    check('owner bins the folder', r.status_code == 200 and '30 days' in r.text, r.text[:200])
    check('folder and what is inside are gone from the Drive', 'Physics Notes' not in [i['name'] for i in body(await a.get(dv))['items']]
          and (await a.get(f'{dv}/files/{f1}/download')).status_code == 404)
    check('student loses it', (await s1.get(f'{dv}/files/{f1}/download')).status_code == 404)
    bn = body(await a.get(dv + '/bin'))
    check('bin lists only the folder, 30 days left', [i['name'] for i in bn['items']] == ['Physics Notes'] and bn['items'][0]['days_left'] == 30, bn)
    check('a file inside cannot come back alone (409)', (await a.post(f'{dv}/items/{f1}/restore')).status_code == 409)
    check('binned space still counted', await used(iid) >= len(small) + len(big))
    r = await a.post(f'{dv}/items/{fo["id"]}/restore')
    check('restore brings folder and files back', r.status_code == 200 and (await s1.get(f'{dv}/files/{f1}/download')).status_code == 200, r.text[:200])
    check('student bin 403', (await s1.get(dv + '/bin')).status_code == 403)
    # ---- 30 days later
    await a.post(f'{dv}/items/{up["id"]}/bin')
    await D.items.update_one({'id': up['id']}, {'$set': {'binned_at': D.now() - 31 * 86400}})
    before = await used(iid)
    await a.get(dv)
    d = await D.items.find_one({'id': up['id']})
    check('after 30 days: purged and its space is free', d['status'] == 'purged' and await used(iid) == before - len(big), (d['status'], before, await used(iid)))
    check('purged cannot be restored (404)', (await a.post(f'{dv}/items/{up["id"]}/restore')).status_code == 404)
    check('purged file still kept in storage (nothing erased)', any(k.endswith(up['id'] + '.pdf') for k in H.STORE))
    half = PDF + os.urandom(1000)
    hid = body(await start(t, dv, 'Half.pdf', half))['id']
    await D.items.update_one({'id': hid}, {'$set': {'created_at': D.now() - 2 * 86400}})
    before = await used(iid)
    await t.get(dv)
    check('an upload left half-sent for a day gives its space back', (await D.items.find_one({'id': hid}))['state'] == 'abandoned' and await used(iid) == before - len(half))
    # ---- files on a class
    c = TT._class(iid, {'batch_id': eb['id'], 'subject_id': phy['id'], 'teacher_id': t2_id, 'room_id': None, 'start': 600, 'end': 660},
                  TT.ist_now().date().isoformat(), a_id, None)
    await TT.classes.insert_one(dict(c))
    cf = f'/api/institutes/{iid}/drive/classes/{c["id"]}/files'
    check('another teacher cannot attach to this class (403)', (await t.put(cf, json={'file_ids': [tf]})).status_code == 403)
    r = await t2.put(cf, json={'file_ids': [f1]})
    check('class teacher attaches a file', r.status_code == 200 and body(r)['files'][0]['name'] == 'Kinematics.pdf', r.text[:200])
    check('attaching shares it with the class batch: Evening student downloads', (await s2.get(f'{dv}/files/{f1}/download')).status_code == 200)
    wk = body(await s2.get(f'/api/institutes/{iid}/timetable/week', params={'start': c['date']}))
    check('the class shows its file', any(cl.get('files') == [{'id': f1, 'name': 'Kinematics.pdf'}] for cl in wk['classes']), [cl.get('files') for cl in wk['classes']])
    check('more than 10 files 422', (await t2.put(cf, json={'file_ids': [f1] * 11})).status_code == 422)
    # ---- another institute
    b, _, _ = await user()
    iid2 = body(await b.post('/api/institutes', json={'name': 'Other Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    check('another institute cannot reach this file', (await b.get(f'/api/institutes/{iid2}/drive/files/{f1}/download')).status_code == 404)
    check('...nor rename it', (await b.patch(f'/api/institutes/{iid2}/drive/items/{f1}', json={'name': 'x'})).status_code == 404)
    # ---- usage stays exact
    live = [d async for d in D.items.find({'institute_id': iid, 'kind': 'file', 'status': {'$in': ['active', 'binned']}, 'state': {'$in': ['ready', 'uploading']}})]
    check('usage equals the files kept', await used(iid) == sum(d['size'] for d in live), (await used(iid), sum(d['size'] for d in live)))
    # ---- request budgets raised for big batches and Hindi notices
    at = f'/api/institutes/{iid}/attendance/classes/{c["id"]}'
    marks = {f'{i:08d}-0000-4000-8000-000000000000': 'present' for i in range(900)}
    r = await t2.put(at, json={'marks': marks})
    check('a 900-student sheet is read, not refused for size', r.status_code != 413, r.status_code)
    r = await a.post(f'/api/institutes/{iid}/notices', json={'audience': 'all', 'title': 'सूचना', 'body': 'कल अवकाश है। ' * 140})
    check('a long Hindi notice is accepted', r.status_code == 200, r.text[:200])


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        if H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB:  # only this run's disposable test database
            await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in P.RESULTS if not r[1]]
        print(f'TOTAL {len(P.RESULTS)} PASS {len(P.RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
