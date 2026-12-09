"""TEST-ONLY: Run Your Institute Phase 2 pocket 5 (public page and admission enquiries) in a disposable DB, storage in memory.
Run: cd /app/backend && python tests/institute_ph2_public_iso.py   (MONGO_URL/DB_NAME untouched; only this run's test DB is dropped at the end)."""
import asyncio, sys, uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check, client  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.institute import inst_public as PU, inst_store as S, inst_timetable as TT  # noqa: E402


async def part(own, name, on):
    r = await own.put('/api/admin/institutes/parts', json={'part': name, 'on': on})
    S._settings.update(at=-1e9)
    return r


def enq(phone, **k):
    return {'name': 'TEST Rohan Gupta', 'phone': phone, 'class_level': '11', **k}


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    (a, _, a_ph), (b, _, _), (t, _, t_ph), (co, _, co_ph), (fd, _, fd_ph), (ac, _, ac_ph), (s1, _, _), (x, _, _) = [await user() for _ in range(8)]
    anon = client()
    iid = body(await a.post('/api/institutes', json={'name': 'Public Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    bid = body(await b.post('/api/institutes', json={'name': 'Other Academy', 'city': 'Pune', 'exams': ['NEET UG']}))['id']
    su, pe, pg, en = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'public', 'enquiries'))
    c1 = body(await a.post(su + '/courses', json={'name': 'JEE 2027 Two-year'}))['item']
    c2 = body(await a.post(su + '/courses', json={'name': 'Crash course'}))['item']
    c3 = body(await a.post(su + '/courses', json={'name': 'Not shown'}))['item']
    oc = body(await b.post(f'/api/institutes/{bid}/setup/courses', json={'name': 'Other course'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': c1['id']}))['item']
    await a.post(pe + '/staff', json={'phone': t_ph, 'role': 'teacher'}); await t.get('/api/institutes/mine')
    await part(own, 'roles', True)
    for ph, c, role in ((co_ph, co, 'counsellor'), (fd_ph, fd, 'front_desk'), (ac_ph, ac, 'accounts')):
        await a.post(pe + '/staff', json={'phone': ph, 'role': role}); await c.get('/api/institutes/mine')
    await s1.post('/api/institutes/join', json={'code': mb['code']})
    check('switch Off: page settings and enquiries closed (404)', (await a.get(pg)).status_code == 404 and (await a.get(en)).status_code == 404)
    await part(own, 'public', True)
    # ---- the page (owner and managers only)
    st = body(await a.get(pg))
    check('the owner opens the editor: a suggested address, hidden, revision 0, his 3 courses', st['page']['slug'] == 'public-classes-kota' and st['page']['published'] is False
          and st['page']['revision'] == 0 and len(st['courses']) == 3 and st['live'] is True, st['page'])
    for who, c in (('a teacher', t), ('the counsellor', co), ('front desk', fd), ('accounts', ac), ('a student', s1)):
        check(f'{who} cannot open the page editor (403)', (await c.get(pg)).status_code == 403)
    check('an outsider gets 404', (await x.get(pg)).status_code == 404)
    good = {'slug': 'public-classes-kota', 'published': True, 'about': 'Small batches for JEE in Kota since 2015.\n\nTeachers who answer every doubt.',
            'highlights': ['Batches of 30 students', '  Weekly tests with analysis  '], 'course_ids': [c1['id'], c2['id']], 'phone': '98290 12345',
            'email': 'Admissions@PublicClasses.in', 'address': 'Near Talwandi Circle, Kota', 'timings': 'Mon-Sat, 9 am - 7 pm', 'revision': 0}
    for why, bad, code in (('too short an about to publish', {'about': 'Hi'}, 422), ('a JeeLive address', {'slug': 'admin'}, 422), ('an address with spaces', {'slug': 'a b'}, 422),
                           ('a bad email', {'email': 'nope'}, 422), ('a course of another institute', {'course_ids': [oc['id']]}, 422), ('a bad phone', {'phone': '12'}, 422),
                           ('7 highlights', {'highlights': ['x'] * 7}, 422)):
        check(f'refused: {why} ({code})', (await a.put(pg, json={**good, **bad})).status_code == code)
    r = await a.put(pg, json=good)
    p1 = body(r)['page']
    check('the owner publishes: revision 1, email lower-case, phone as +91, highlights trimmed', r.status_code == 200 and p1['revision'] == 1 and p1['email'] == 'admissions@publicclasses.in'
          and p1['phone'] == '+919829012345' and p1['highlights'] == ['Batches of 30 students', 'Weekly tests with analysis'], r.text[:300])
    check('...and it is in the logbook', await S.logbook.count_documents({'institute_id': iid, 'what': 'public page saved'}) == 1)
    check('saving with an old revision is refused (409)', (await a.put(pg, json={**good, 'revision': 0})).status_code == 409
          and (await a.put(pg, json={**good, 'revision': 5})).status_code == 409)
    await part(own, 'public', True)
    taken = await b.put(f'/api/institutes/{bid}/public', json={**good, 'course_ids': [], 'revision': 0})
    check('another coaching cannot take the same address (409)', taken.status_code == 409 and 'Another coaching' in taken.text, taken.text[:200])
    check("the other coaching's suggested address is its own", body(await b.get(f'/api/institutes/{bid}/public'))['page']['slug'] == 'other-academy-pune')
    # ---- the public side
    pub = await anon.get('/api/public/coaching/public-classes-kota')
    d = body(pub)
    check('anyone (no login) reads the page: name, city, about, highlights, the 2 chosen courses, contact', pub.status_code == 200 and d['name'] == 'Public Classes'
          and d['city'] == 'Kota' and [c['name'] for c in d['courses']] == ['Crash course', 'JEE 2027 Two-year'] and d['contact']['phone'] == '+919829012345'
          and len(d['highlights']) == 2, pub.text[:300])
    check('the page shows nothing the owner did not write for it (no ids, no owner phone, no hidden course)', 'institute_id' not in pub.text and iid not in pub.text
          and a_ph[-8:] not in pub.text and 'Not shown' not in pub.text and 'revision' not in pub.text)
    check('an unknown address is 404', (await anon.get('/api/public/coaching/no-such-place')).status_code == 404)
    await a.put(pg, json={**good, 'published': False, 'revision': 1})
    check('a hidden page is 404', (await anon.get('/api/public/coaching/public-classes-kota')).status_code == 404)
    await a.put(pg, json={**good, 'revision': 2})
    await P.mode(own, 'test'); S._settings.update(at=-1e9)
    check('while Run Your Institute is open only to test accounts, the public page is 404', (await anon.get('/api/public/coaching/public-classes-kota')).status_code == 404)
    await P.mode(own, 'all'); S._settings.update(at=-1e9)
    await own.post(f'/api/admin/institutes/{iid}/suspend', json={'reason': 'Checking a complaint'})
    check('a paused institute: the page and its form are 404', (await anon.get('/api/public/coaching/public-classes-kota')).status_code == 404
          and (await anon.post('/api/public/coaching/public-classes-kota/enquiries', json=enq('9876500001'))).status_code == 404)
    await own.post(f'/api/admin/institutes/{iid}/unsuspend')
    # ---- enquiries
    url = '/api/public/coaching/public-classes-kota/enquiries'
    r = await anon.post(url, json=enq('98765 00001', course_id=c1['id'], message='Is there a hostel nearby?'))
    check('anyone sends an enquiry: thanked by name', r.status_code == 200 and 'Public Classes will call you' in body(r)['message'], r.text[:200])
    e1 = await PU.enquiries.find_one({'institute_id': iid})
    check('it is kept as New with the phone as +91, the course and the message', e1 and e1['status'] == 'new' and e1['phone'] == '+919876500001'
          and e1['course'] == 'JEE 2027 Two-year' and e1['message'] == 'Is there a hostel nearby?', e1)
    bot = await anon.post(url, json=enq('9876500002', website='http://spam.example'))
    check('a bot filling the hidden field is thanked, but nothing is kept', bot.status_code == 200 and await PU.enquiries.count_documents({'institute_id': iid}) == 1)
    for why, bad in (('a course not on the page', {'course_id': c3['id']}), ('a bad phone', {'phone': '123'}), ('no class', {'class_level': 'x'}), ('a one-letter name', {'name': 'A'})):
        check(f'refused: {why} (422)', (await anon.post(url, json={**enq('9876500003'), **bad})).status_code == 422)
    await anon.post(url, json=enq('9876500001'))
    third = await anon.post(url, json=enq('9876500001'))
    check('the same phone a third time today is turned away kindly (429)', third.status_code == 429 and 'already has your enquiry' in third.text, third.text[:200])
    xff = {'X-Forwarded-For': '49.36.10.20, 173.245.48.1'}
    codes = [(await anon.post(url, json=enq(f'98111000{i:02d}'), headers=xff)).status_code for i in range(7)]
    check('one visitor (address) can send 6 an hour; the 7th is 429', codes == [200] * 6 + [429], codes)
    check('8 kept so far (1 + 1 + 6)', await PU.enquiries.count_documents({'institute_id': iid}) == 8)
    # ---- the desk
    li = body(await a.get(en))
    check('the owner sees all 8 newest first, with counts', len(li['items']) == 8 and li['counts']['new'] == 8 and li['items'][-1]['phone'] == '+919876500001', li['counts'])
    for who, c in (('the counsellor', co), ('front desk', fd)):
        check(f'{who} sees the enquiries', (await c.get(en)).status_code == 200)
    for who, c, code in (('a teacher', t, 403), ('accounts', ac, 403), ('a student', s1, 403), ('an outsider', x, 404), ('another coaching owner', b, 404)):
        check(f'{who} cannot ({code})', (await c.get(en)).status_code == code)
    check("the other coaching's desk is empty", body(await b.get(f'/api/institutes/{bid}/enquiries'))['items'] == [])
    eid, today = e1['id'], TT.ist_now().date().isoformat()
    r = await co.patch(f'{en}/{eid}', json={'status': 'called', 'note': ' Will visit  on Sunday ', 'next_on': today, 'revision': 1})
    it = body(r)['item']
    check('the counsellor marks it Called with a note and a call date', r.status_code == 200 and it['status'] == 'called' and it['note'] == 'Will visit on Sunday'
          and it['next_on'] == today and it['revision'] == 2 and it['by'], r.text[:200])
    check('an old revision is refused (409)', (await fd.patch(f'{en}/{eid}', json={'status': 'joined', 'revision': 1})).status_code == 409)
    check('a bad date is refused (422)', (await co.patch(f'{en}/{eid}', json={'status': 'called', 'next_on': '2026-02-31', 'revision': 2})).status_code == 422)
    check("another coaching cannot touch it (404), nor a teacher (403)", (await b.patch(f'/api/institutes/{bid}/enquiries/{eid}', json={'status': 'closed', 'revision': 2})).status_code == 404
          and (await t.patch(f'{en}/{eid}', json={'status': 'closed', 'revision': 2})).status_code == 403)
    check('filter by status: 1 Called', len(body(await a.get(en + '?status=called'))['items']) == 1)
    td = body(await co.get(f'/api/institutes/{iid}/today'))
    check("the counsellor's Today: 7 new, 1 to call today", td.get('enquiries') == {'new': 7, 'due': 1}, td.get('enquiries'))
    check("a teacher's Today has no enquiries line", 'enquiries' not in body(await t.get(f'/api/institutes/{iid}/today')))
    check('updating is in the logbook', await S.logbook.count_documents({'institute_id': iid, 'what': 'enquiry updated'}) == 1)
    await part(own, 'public', False)
    check('switch Off: public page, form, desk and Today line go (404)', (await anon.get('/api/public/coaching/public-classes-kota')).status_code == 404
          and (await anon.post(url, json=enq('9876500009'))).status_code == 404 and (await a.get(en)).status_code == 404
          and 'enquiries' not in body(await co.get(f'/api/institutes/{iid}/today')))
    check('switching Off keeps every enquiry', await PU.enquiries.count_documents({'institute_id': iid}) == 8)
    await anon.aclose()
    _ = uuid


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
