"""TEST-ONLY: Run Your Institute Phase 2 pocket 1 (homework uploads) in a disposable DB, storage in memory.
Run: cd /app/backend && python tests/institute_ph2_homework_iso.py   (MONGO_URL/DB_NAME untouched; only this run's test DB is dropped at the end)."""
import asyncio, hashlib, os, sys, uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check, png  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.db import now  # noqa: E402
from tejas.institute import inst_drive as D, inst_homework as HW, inst_store as S  # noqa: E402

CH = D.CHUNK


async def part(own, name, on):
    r = await own.put('/api/admin/institutes/parts', json={'part': name, 'on': on})
    S._settings.update(at=-1e9)
    return r


async def send(c, base, name, raw, stop_after=None):
    """New upload + its parts + complete; returns the last response (stop_after=n: send parts up to n and stop)."""
    r = await c.post(base, json={'name': name, 'size': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})
    if r.status_code != 200:
        return r
    f = body(r)
    for n in range(f['parts']):
        if n in f['received_parts']:
            continue
        chunk = raw[n * CH:(n + 1) * CH]
        pr = await c.put(f"{base}/{f['id']}/parts/{n}?sha256={hashlib.sha256(chunk).hexdigest()}", content=chunk, headers={'Content-Type': 'application/octet-stream'})
        if pr.status_code != 200 or stop_after == n:
            return pr
    return await c.post(f"{base}/{f['id']}/complete")


async def usage(iid):
    return ((await S.institutes.find_one({'id': iid}, {'usage': 1})).get('usage') or {}).get('drive_bytes', 0)


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    a, _, _ = await user()
    (mg, _, mg_ph), (t, t_id, t_ph), (t2, t2_id, t2_ph), (t3, t3_id, t3_ph), (s1, s1_id, _), (s2, s2_id, _), (s3, s3_id, _), (x, _, _) = [await user() for _ in range(8)]
    for c, n in ((s1, 'TEST Riya Sharma'), (s2, 'TEST Aman Verma'), (s3, 'TEST Kabir'), (t, 'TEST Mehta Sir')):
        await c.put('/api/profile/display-name', json={'name': n})
    iid = body(await a.post('/api/institutes', json={'name': 'Homework Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, hw = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'homework'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    eb = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    chem = body(await a.post(su + '/subjects', json={'name': 'Chemistry'}))['item']
    for c, ph, role in ((mg, mg_ph, 'manager'), (t, t_ph, 'teacher'), (t2, t2_ph, 'teacher'), (t3, t3_ph, 'teacher')):
        await a.post(pe + '/staff', json={'phone': ph, 'role': role}); await c.get('/api/institutes/mine')
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [t_id]})
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': chem['id'], 'teacher_ids': [t3_id]})
    await a.put(su + '/assignments', json={'batch_id': eb['id'], 'subject_id': phy['id'], 'teacher_ids': [t2_id]})
    for c in (s1, s2):
        await c.post('/api/institutes/join', json={'code': mb['code']})
    await s3.post('/api/institutes/join', json={'code': eb['code']})
    due = int(now()) + 2 * 86400
    # ---- the switch
    check('homework Off: the list is refused (404)', (await t.get(hw)).status_code == 404 and (await s1.get(hw + '/mine')).status_code == 404)
    check("homework Off: no homework line on Today", 'homework' not in body(await s1.get(f'/api/institutes/{iid}/today')))
    check('an unknown part name is refused (422)', (await part(own, 'nonsense', True)).status_code == 422)
    check('Super Admin turns homework On', body(await part(own, 'homework', True))['settings']['parts']['homework'] is True)
    # ---- giving
    g = {'title': 'NLM exercise 4.2', 'batch_ids': [mb['id']], 'due_at': due, 'out_of': 10, 'late': True, 'note': 'Q 1 to 15, show working'}
    check('a teacher cannot give to a batch he does not teach (403)', (await t.post(hw, json={**g, 'batch_ids': [eb['id']]})).status_code == 403)
    check('a due time 5 minutes away is refused (422)', (await t.post(hw, json={**g, 'due_at': int(now()) + 300})).status_code == 422)
    check('a student cannot give homework (403)', (await s1.post(hw, json=g)).status_code == 403)
    check('an outsider is told nothing (404)', (await x.post(hw, json=g)).status_code == 404)
    fid = str(uuid.uuid4())
    await D.items.insert_one({'id': fid, 'institute_id': iid, 'kind': 'file', 'name': 'NLM sheet.pdf', 'name_key': 'nlm sheet.pdf', 'ext': 'pdf', 'size': 1000,
                              'state': 'ready', 'status': 'active', 'batch_ids': [], 'folder_id': None, 'by': t_id, 'created_at': now()})
    r = await t.post(hw, json={**g, 'file_id': fid})
    h1 = body(r)['item']
    check('the teacher gives homework to Morning, with a question file', r.status_code == 200 and h1['batches'] == ['Morning'] and h1['file']['name'] == 'NLM sheet.pdf', r.text[:200])
    check('the question file is now shared with Morning in the Drive', mb['id'] in (await D.items.find_one({'id': fid}))['batch_ids'])
    h2 = body(await mg.post(hw, json={**g, 'title': 'Evening sheet', 'batch_ids': [eb['id']], 'out_of': 0}))['item']
    check('a manager gives to any batch (Evening, just "checked")', h2['out_of'] == 0)
    # ---- what each one sees
    m1 = body(await s1.get(hw + '/mine'))
    check('Riya (Morning) sees the homework as To do, not the Evening one', [(i['title'], i['state']) for i in m1['items']] == [('NLM exercise 4.2', 'to_do')], m1['items'])
    r = await s3.get(f"{hw}/mine/{h1['id']}")
    check('Kabir (Evening) cannot open the Morning homework (404)', r.status_code == 404, (r.status_code, r.text[:200]))
    r = await t2.get(f"{hw}/{h1['id']}")
    check('a teacher of another batch cannot open it (404)', r.status_code == 404, (r.status_code, r.text[:200]))
    r = await t3.get(f"{hw}/{h1['id']}")
    check('a teacher who teaches Morning another subject can see it', r.status_code == 200, (r.status_code, r.text[:200]))
    check("staff have no 'mine' list (403)", (await t.get(hw + '/mine')).status_code == 403)
    # ---- sending files
    mine = f"{hw}/mine/{h1['id']}/files"
    pic = png((800, 600))
    r = await s1.post(mine, json={'name': 'a.docx', 'size': 10, 'sha256': '0' * 64})
    check('a Word file is refused (415)', r.status_code == 415, (r.status_code, r.text[:200]))
    check('a file over 15 MB is refused (422)', (await s1.post(mine, json={'name': 'a.pdf', 'size': 16 * 2 ** 20, 'sha256': '0' * 64})).status_code == 422)
    u_fake = await usage(iid)
    check('a picture renamed .pdf is refused at its first part (415)', (await send(s1, mine, 'fake.pdf', pic)).status_code == 415)
    check('...and its reserved space comes straight back', await usage(iid) == u_fake)
    wav = b'RIFF' + (1000).to_bytes(4, 'little') + b'WAVEfmt ' + os.urandom(1000)
    check('a WAV sound renamed .webp (RIFF, but not WEBP inside) is refused (415)', (await send(s1, mine, 'voice.webp', wav)).status_code == 415)
    big = b'%PDF-1.4\n' + os.urandom(9 * 2 ** 20)
    r = await send(s1, mine, 'answers.pdf', big, stop_after=0)
    first = body(await s1.post(mine, json={'name': 'answers.pdf', 'size': len(big), 'sha256': hashlib.sha256(big).hexdigest()}))
    check('a 9 MB PDF in 3 parts: after a drop it carries on from part 1', r.status_code == 200 and first['parts'] == 3 and first['received_parts'] == [0], first.get('received_parts'))
    bad = await s1.put(f"{mine}/{first['id']}/parts/1?sha256={'0' * 64}", content=big[CH:2 * CH], headers={'Content-Type': 'application/octet-stream'})
    check('a damaged part is refused (422)', bad.status_code == 422)
    before = await usage(iid)
    r = await send(s1, mine, 'answers.pdf', big)
    f_pdf = body(r)['item']
    check('the PDF arrives whole', r.status_code == 200 and f_pdf['state'] == 'ready', r.text[:200])
    check("its space is the institute's Drive space", before >= len(big))
    f_png = body(await send(s1, mine, 'page1.png', pic))['item']
    check('a photo arrives too', f_png['state'] == 'ready')
    f_s2 = body(await send(s2, f"{hw}/mine/{h1['id']}/files", 'aman.png', png((300, 300), (10, 120, 10))))['item']
    check("Riya cannot hand in Aman's file (404)", (await s1.post(f"{hw}/mine/{h1['id']}/hand-in", json={'file_ids': [f_s2['id']]})).status_code == 404)
    # ---- handing in
    r = await s1.post(f"{hw}/mine/{h1['id']}/hand-in", json={'file_ids': [f_png['id'], f_pdf['id']], 'note': 'Q 7 not done'})
    check('Riya hands in a photo and a PDF', r.status_code == 200 and 'Handed in.' in body(r)['message'], r.text[:200])
    check("Riya's Today no longer counts it", body(await s1.get(f'/api/institutes/{iid}/today'))['homework']['due'] == 0)
    check("the teacher's Today: 1 homework to check", body(await t.get(f'/api/institutes/{iid}/today'))['homework']['to_check'] == 1)
    check("another teacher's Today counts none of it", body(await t3.get(f'/api/institutes/{iid}/today'))['homework']['to_check'] == 0)
    row = [i for i in body(await t.get(hw))['items'] if i['id'] == h1['id']][0]
    check('the list: 1 of 2 handed in, 1 to check', (row['handed'], row['students'], row['to_check']) == (1, 2, 1), row)
    f_png2 = body(await send(s1, mine, 'page2.png', png((500, 400), (0, 0, 200))))['item']
    r = await s1.post(f"{hw}/mine/{h1['id']}/hand-in", json={'file_ids': [f_png['id'], f_png2['id']], 'note': 'Now with Q 7'})
    check('before it is checked, Riya changes her hand-in (PDF out, page 2 in)', r.status_code == 200)
    check('a file in the hand-in cannot be removed (409)', (await s1.post(f"{mine}/{f_png['id']}/remove")).status_code == 409)
    draft = body(await send(s1, mine, 'extra.png', png((200, 200))))['item']
    u0 = await usage(iid)
    r = await s1.post(f"{mine}/{draft['id']}/remove")
    check('a file not handed in is removed and its space comes back', r.status_code == 200 and await usage(iid) == u0 - draft['size'])
    # ---- checking
    d = body(await t.get(f"{hw}/{h1['id']}"))
    st = {s['id']: s['status'] for s in d['students']}
    check('the teacher sees Riya handed in, Aman not yet', st == {s1_id: 'handed', s2_id: 'not_handed'} and d['can_change'], st)
    one = body(await t.get(f"{hw}/{h1['id']}/students/{s1_id}"))['hand_in']
    check("Riya's hand-in: 2 files, her note, the replaced one kept in history", [f['name'] for f in one['files']] == ['page1.png', 'page2.png']
          and one['note'] == 'Now with Q 7' and [v['status'] for v in one['history']] == ['replaced'] and len(one['history'][0]['files']) == 2, one)
    r = await t.get(f"{hw}/files/{f_png['id']}")
    check('the teacher opens her photo', r.status_code == 200 and r.headers['content-type'] == 'image/png' and r.content == pic)
    check("Aman cannot open Riya's photo (404)", (await s2.get(f"{hw}/files/{f_png['id']}")).status_code == 404)
    check("a teacher of another batch cannot open it (404)", (await t2.get(f"{hw}/files/{f_png['id']}")).status_code == 404)
    check('Riya opens her own file', (await s1.get(f"{hw}/files/{f_pdf['id']}")).status_code == 200)
    ck = f"{hw}/{h1['id']}/students/{s1_id}/check"
    rv = one['revision']
    check('marks above 10 are refused (422)', (await t.post(ck, json={'marks': 11, 'comment': '', 'redo': False, 'revision': rv})).status_code == 422)
    check('no marks are refused (422)', (await t.post(ck, json={'comment': 'ok', 'redo': False, 'revision': rv})).status_code == 422)
    check('a stale screen is refused (409)', (await t.post(ck, json={'marks': 7, 'comment': '', 'redo': False, 'revision': rv + 5})).status_code == 409)
    check('a teacher who did not give it cannot check it (403)', (await t3.post(ck, json={'marks': 7, 'comment': '', 'redo': False, 'revision': rv})).status_code == 403)
    r = await t.post(ck, json={'marks': 7.5, 'comment': 'Good. Free body diagrams in Q 4.', 'redo': False, 'revision': rv})
    check('the teacher checks: 7.5 / 10 with a comment', r.status_code == 200 and body(r)['message'] == 'Checked: 7.5 / 10.', r.text[:200])
    m1 = {i['id']: i for i in body(await s1.get(hw + '/mine'))['items']}[h1['id']]
    check('Riya sees Checked, 7.5 and the comment', (m1['state'], m1['marks'], m1['comment']) == ('checked', 7.5, 'Good. Free body diagrams in Q 4.'))
    check('after checking she cannot hand in again (409)', (await s1.post(f"{hw}/mine/{h1['id']}/hand-in", json={'file_ids': [f_png['id']]})).status_code == 409
          and (await s1.post(mine, json={'name': 'z.png', 'size': 10, 'sha256': '1' * 64})).status_code == 409)
    # ---- a redo
    await s2.post(f"{hw}/mine/{h1['id']}/hand-in", json={'file_ids': [f_s2['id']]})
    ck2 = f"{hw}/{h1['id']}/students/{s2_id}/check"
    rv2 = body(await t.get(f"{hw}/{h1['id']}/students/{s2_id}"))['hand_in']['revision']
    check('a redo needs a comment (422)', (await t.post(ck2, json={'comment': '  ', 'redo': True, 'revision': rv2})).status_code == 422)
    r = await mg.post(ck2, json={'comment': 'Photo is blurred. Send it again.', 'redo': True, 'revision': rv2})
    check('a manager asks Aman to redo it', r.status_code == 200)
    check("Aman's Today counts it again (redo)", body(await s2.get(f'/api/institutes/{iid}/today'))['homework']['due'] == 1)
    f_s2b = body(await send(s2, f"{hw}/mine/{h1['id']}/files", 'aman-clear.png', png((300, 300), (90, 0, 0))))['item']
    check('the old file cannot go into the redo (404)', (await s2.post(f"{hw}/mine/{h1['id']}/hand-in", json={'file_ids': [f_s2['id']]})).status_code == 404)
    await s2.post(f"{hw}/mine/{h1['id']}/hand-in", json={'file_ids': [f_s2b['id']]})
    two = body(await t.get(f"{hw}/{h1['id']}/students/{s2_id}"))['hand_in']
    check("Aman's redo is try 2; the first try stays with the teacher's comment", two['version'] == 2 and two['status'] == 'handed'
          and two['history'][0]['status'] == 'redo' and two['history'][0]['comment'] == 'Photo is blurred. Send it again.', two)
    # ---- late
    await HW.homework.update_one({'id': h2['id']}, {'$set': {'due_at': int(now()) - 60, 'late': False}})
    check('past due with no late hand-ins: Kabir sees Missed and cannot send (409)', {i['id']: i['state'] for i in body(await s3.get(hw + '/mine'))['items']}[h2['id']] == 'missed'
          and (await send(s3, f"{hw}/mine/{h2['id']}/files", 'k.png', pic)).status_code == 409)
    await HW.homework.update_one({'id': h2['id']}, {'$set': {'late': True}})
    fk = body(await send(s3, f"{hw}/mine/{h2['id']}/files", 'k.png', pic))['item']
    r = await s3.post(f"{hw}/mine/{h2['id']}/hand-in", json={'file_ids': [fk['id']]})
    check('with late hand-ins taken, Kabir hands in late', 'Handed in late.' in body(r)['message'])
    rk = [s for s in body(await mg.get(f"{hw}/{h2['id']}"))['students'] if s['id'] == s3_id][0]
    check('the teacher sees it marked late', rk['late'] is True and rk['status'] == 'handed')
    rvk = body(await mg.get(f"{hw}/{h2['id']}/students/{s3_id}"))['hand_in']['revision']
    r = await mg.post(f"{hw}/{h2['id']}/students/{s3_id}/check", json={'comment': '', 'redo': False, 'revision': rvk})
    check('homework "just checked": no marks needed', r.status_code == 200 and body(r)['message'] == 'Marked as checked.')
    # ---- limits
    h3 = body(await t.post(hw, json={**g, 'title': 'Ten files'}))['item']
    m3 = f"{hw}/mine/{h3['id']}/files"
    for i in range(10):
        await send(s1, m3, f'p{i}.png', png((20 + i, 20)))
    check('an 11th file at a time is refused (409)', (await send(s1, m3, 'p10.png', png((99, 20)))).status_code == 409)
    lim = await D._limit(await S.institutes.find_one({'id': iid}))
    keep = await usage(iid)
    await S.institutes.update_one({'id': iid}, {'$set': {'usage.drive_bytes': lim - 10}})
    h4 = body(await t.post(hw, json={**g, 'title': 'Full drive'}))['item']
    check("the institute's storage full: the upload is refused (413)", (await send(s1, f"{hw}/mine/{h4['id']}/files", 'q.png', pic)).status_code == 413)
    await S.institutes.update_one({'id': iid}, {'$set': {'usage.drive_bytes': keep}})
    r = await s1.post(f"{hw}/mine/{h4['id']}/files", json={'name': 'half.png', 'size': len(pic), 'sha256': hashlib.sha256(pic).hexdigest()})
    stale = body(r)['id']
    await HW.files.update_one({'id': stale}, {'$set': {'created_at': now() - 2 * 86400}})
    u1 = await usage(iid)
    await send(s1, f"{hw}/mine/{h4['id']}/files", 'other.png', png((40, 40)))
    check('an upload left half-sent for a day gives its space back', (await HW.files.find_one({'id': stale}))['state'] == 'abandoned'
          and await usage(iid) < u1 + 200000)
    # ---- take back, isolation, pause, Off
    check('a teacher who did not give it cannot take it back (403)', (await t3.post(f"{hw}/{h1['id']}/take-back")).status_code == 403)
    r = await t.post(f"{hw}/{h1['id']}/take-back")
    check('the teacher takes it back; students no longer see it; hand-ins stay saved', r.status_code == 200
          and h1['id'] not in [i['id'] for i in body(await s1.get(hw + '/mine'))['items']] and await HW.subs.count_documents({'homework_id': h1['id']}) == 2)
    check('homework never shows under Work', body(await t.get(f'/api/institutes/{iid}/releases'))['items'] == [])
    await own.post(f'/api/admin/institutes/{iid}/suspend', json={'reason': 'TEST pause'})
    check('institute paused: homework answers "paused" (423)', (await t.get(hw)).status_code == 423 and (await s1.get(hw + '/mine')).status_code == 423)
    await own.post(f'/api/admin/institutes/{iid}/unsuspend')
    await part(own, 'homework', False)
    check('homework Off again: everything closes (404), Today drops it', (await s1.get(f"{hw}/files/{f_pdf['id']}")).status_code == 404
          and 'homework' not in body(await t.get(f'/api/institutes/{iid}/today')))
    check('nothing was deleted: every hand-in and file record is kept', await HW.subs.count_documents({'institute_id': iid}) == 3
          and await HW.files.count_documents({'institute_id': iid, 'state': 'ready'}) >= 17)
    check('the audit keeps homework given and checked', await S.logbook.count_documents({'institute_id': iid, 'what': 'homework given'}) == 4
          and await S.logbook.count_documents({'institute_id': iid, 'what': 'homework checked'}) == 3)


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
