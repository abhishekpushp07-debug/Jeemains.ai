"""TEST-ONLY (testing agent, iteration 350): adversarial checks for Phase 2 pockets 5 (public page + enquiries) and 6 (workload + calendar)
in a disposable tejas_isolated_* DB. Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/ta_ph2_p56_adv_iso.py"""
import asyncio, sys, uuid
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check, client  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.institute import inst_calendar as CA, inst_cover as CV, inst_public as PU, inst_setup as T, inst_store as S, inst_timetable as TT  # noqa: E402


async def part(own, name, on):
    r = await own.put('/api/admin/institutes/parts', json={'part': name, 'on': on})
    S._settings.update(at=-1e9)
    return r


def day(n):
    return (TT.ist_now().date() + timedelta(days=n)).isoformat()


async def cls(iid, d, start, mins, batch, subject, teacher, **extra):
    c = {'id': str(uuid.uuid4()), 'institute_id': iid, 'series_id': None, 'date': d, 'start': start, 'end': start + mins, 'batch_id': batch, 'subject_id': subject,
         'teacher_id': teacher, 'room_id': None, 'status': 'scheduled', 'edited': False, 'created_at': 0, 'by': teacher, **extra}
    await TT.classes.insert_one(dict(c))
    return c['id']


def uids(ics):
    return {ln[4:].split('@')[0] for ln in ics.split('\r\n') if ln.startswith('UID:')}


async def public_part(own, a, b, t, s1, ac, x, anon, iid, bid):
    pg, en = f'/api/institutes/{iid}/public', f'/api/institutes/{iid}/enquiries'
    c1 = body(await a.post(f'/api/institutes/{iid}/setup/courses', json={'name': 'JEE 2028'}))['item']
    good = {'slug': 'adv-classes-kota', 'published': True, 'about': 'Small batches for JEE in Kota since 2015. Doubt desk daily.',
            'highlights': ['<script>alert(1)</script>'], 'course_ids': [c1['id']], 'phone': '', 'email': '', 'address': '', 'timings': '', 'revision': 0}
    r = await a.put(pg, json=good)
    check('P: owner publishes page', r.status_code == 200, r.text[:200])
    pub = await anon.get('/api/public/coaching/adv-classes-kota')
    pj = body(pub)
    check('P: public page has no contact when none typed; no ids/owner fields leak', pub.status_code == 200 and pj['contact'] == {}
          and 'institute_id' not in pub.text and 'updated_by' not in pub.text and 'owner' not in pj, pub.text[:300])
    me = await a.get('/api/auth/me')
    a_phone = (body(me).get('user') or body(me)).get('phone') or ''
    check("P: owner's own phone never appears on the public page", a_phone and a_phone[-8:] not in pub.text, a_phone)
    # phones
    # 0744 240 5555 sits in a range India shares between landlines and mobiles, so it can't be refused without a carrier lookup
    for why, ph, code in (('US number', '+1 415 555 2671', 422), ('Indian landline', '011 2345 6789', 422), ('junk', '12345 67890', 422), ('short', '12345', 422), ('letters', 'abcdefghij', 422)):
        r = await anon.post('/api/public/coaching/adv-classes-kota/enquiries', json={'name': 'TEST Kid', 'phone': ph, 'class_level': '11'})
        check(f'P: enquiry phone {why} -> {code} (spec: Indian mobile)', r.status_code == code, f'{r.status_code} {r.text[:120]}')
    # IP rate limit via a Cloudflare hop (client_ip honours the hop left of Cloudflare)
    hdr = {'X-Forwarded-For': '49.36.10.20, 173.245.48.1'}
    codes = []
    for i in range(8):
        r = await anon.post('/api/public/coaching/adv-classes-kota/enquiries', headers=hdr,
                            json={'name': 'TEST Ip Kid', 'phone': f'98{str(uuid.uuid4().int)[:8]}', 'class_level': '12'})
        codes.append(r.status_code)
    check('P: per-IP limit: 6 accepted then 429', codes[:6] == [200] * 6 and codes[6:] == [429, 429], codes)
    spoof = await anon.post('/api/public/coaching/adv-classes-kota/enquiries', headers={'X-Forwarded-For': '8.8.8.8, 49.36.10.20, 173.245.48.1'},
                            json={'name': 'TEST Spoof', 'phone': f'98{str(uuid.uuid4().int)[:8]}', 'class_level': '12'})
    check('P: typing an extra left XFF hop does not escape the IP limit', spoof.status_code == 429, spoof.status_code)
    # honeypot not counted, nothing stored
    n0 = await PU.enquiries.count_documents({'institute_id': iid})
    hp = await anon.post('/api/public/coaching/adv-classes-kota/enquiries', json={'name': 'TEST Bot', 'phone': '9812345670', 'class_level': '11', 'website': 'x.com'})
    check('P: honeypot -> 200 thanks, nothing stored', hp.status_code == 200 and await PU.enquiries.count_documents({'institute_id': iid}) == n0)
    # extra unknown field rejected? (Payload strictness)
    r = await anon.post('/api/public/coaching/adv-classes-kota/enquiries', json={'name': 'TEST X', 'phone': '9812345671', 'class_level': '11', 'institute_id': bid})
    check('P: unknown field (institute_id) in enquiry refused (422) or ignored', r.status_code in (200, 422), r.status_code)
    if r.status_code == 200:
        check('P: ...and it did not land in institute B', await PU.enquiries.count_documents({'institute_id': bid}) == 0)
    eid = (await PU.enquiries.find_one({'institute_id': iid}))['id']
    # tenant isolation
    bp = await b.patch(f'/api/institutes/{bid}/enquiries/{eid}', json={'status': 'closed', 'note': 'TEST', 'revision': 1})
    ba = await b.patch(f'/api/institutes/{iid}/enquiries/{eid}', json={'status': 'closed', 'note': 'TEST', 'revision': 1})
    bl = await b.get(f'/api/institutes/{bid}/enquiries')
    check("P: owner B cannot change A's enquiry via B (404) or via A (404); B's list is empty",
          bp.status_code == 404 and ba.status_code == 404 and body(bl)['items'] == [], (bp.status_code, ba.status_code))
    for who, c, code in (('teacher', t, 403), ('student', s1, 403), ('accounts', ac, 403), ('outsider', x, 404), ('anonymous', anon, 401)):
        r = await c.get(en)
        check(f'P: {who} cannot list enquiries ({code})', r.status_code == code or (who == 'anonymous' and r.status_code in (401, 403)), r.status_code)
    r = await a.patch(f'{en}/{eid}', json={'status': 'called', 'note': 'TEST', 'next_on': '2026-02-30', 'revision': 1})
    check('P: impossible call date refused (422)', r.status_code == 422, r.status_code)
    r = await a.get(en + '?status=bogus')
    check('P: bad status filter refused (422)', r.status_code == 422)
    # page Off, slug change, paused institute
    p = body(await a.get(pg))['page']
    await a.put(pg, json={**good, 'slug': 'adv-classes-new', 'revision': p['revision']})
    check('P: after a slug change the old address is 404 and the new one 200',
          (await anon.get('/api/public/coaching/adv-classes-kota')).status_code == 404 and (await anon.get('/api/public/coaching/adv-classes-new')).status_code == 200)
    await S.institutes.update_one({'id': iid}, {'$set': {'status': 'suspended'}})
    check('P: paused institute -> public page 404 and form 404', (await anon.get('/api/public/coaching/adv-classes-new')).status_code == 404 and
          (await anon.post('/api/public/coaching/adv-classes-new/enquiries', json={'name': 'TEST K', 'phone': '9812345672', 'class_level': '9'})).status_code == 404)
    await S.institutes.update_one({'id': iid}, {'$set': {'status': 'active'}})
    r = await anon.get('/api/public/coaching/ADV-CLASSES-NEW')
    check('P: upper-case slug in URL refused/404 (no crash)', r.status_code in (404, 422), r.status_code)


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    (a, a_id, _), (b, b_id, _), (t1, t1_id, t1_ph), (t2, t2_id, t2_ph), (mg, mg_id, mg_ph), (fd, _, fd_ph), (ac, _, ac_ph), (s1, s1_id, _), (s2, s2_id, _), (x, _, _) = \
        [await user() for _ in range(10)]
    anon = client()
    iid = body(await a.post('/api/institutes', json={'name': 'Adv Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    bid = body(await b.post('/api/institutes', json={'name': 'Other Adv', 'city': 'Pune', 'exams': ['NEET UG']}))['id']
    su, pe, wl, ca = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'workload', 'calendar'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    hindi = 'सुबह का बैच ' * 8
    mb = body(await a.post(su + '/batches', json={'name': hindi.strip()[:60], 'course_id': course['id']}))['item']
    eb = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    for ph, c in ((t1_ph, t1), (t2_ph, t2)):
        await a.post(pe + '/staff', json={'phone': ph, 'role': 'teacher'}); await c.get('/api/institutes/mine')
    await a.post(pe + '/staff', json={'phone': mg_ph, 'role': 'manager'}); await mg.get('/api/institutes/mine')
    await part(own, 'roles', True)
    for ph, c, role in ((fd_ph, fd, 'front_desk'), (ac_ph, ac, 'accounts')):
        await a.post(pe + '/staff', json={'phone': ph, 'role': role}); await c.get('/api/institutes/mine')
    await s1.post('/api/institutes/join', json={'code': mb['code']})
    await s2.post('/api/institutes/join', json={'code': eb['code']})
    # B: t1 also teaches in B (cross-institute leak check)
    bsu = f'/api/institutes/{bid}/setup'
    bc = body(await b.post(bsu + '/courses', json={'name': 'B course'}))['item']
    bb = body(await b.post(bsu + '/batches', json={'name': 'B batch', 'course_id': bc['id']}))['item']
    bs = body(await b.post(bsu + '/subjects', json={'name': 'Biology'}))['item']
    await b.post(f'/api/institutes/{bid}/people/staff', json={'phone': t1_ph, 'role': 'teacher'}); await t1.get('/api/institutes/mine')
    kb = await cls(bid, day(1), 600, 60, bb['id'], bs['id'], t1_id)

    # ===== pocket 5
    await part(own, 'public', True)
    await public_part(own, a, b, t1, s1, ac, x, anon, iid, bid)
    fdl = await fd.get(f'/api/institutes/{iid}/enquiries')
    check('P: front desk can list enquiries (roles On)', fdl.status_code == 200, fdl.status_code)
    await part(own, 'roles', False)
    check('P: front desk loses enquiries when roles Off (404)', (await fd.get(f'/api/institutes/{iid}/enquiries')).status_code == 404)
    await part(own, 'roles', True)

    # ===== pocket 6 workload
    await part(own, 'workload', True)
    m, p_ = mb['id'], phy['id']
    held_today = await cls(iid, day(0), 0, 1, m, p_, t1_id)            # 00:00-00:01 today: held unless it is exactly midnight
    ahead_today = await cls(iid, day(0), 1438, 1, m, p_, t1_id)        # 23:58-23:59: ahead
    k_sub = await cls(iid, day(-2), 600, 60, m, p_, t1_id, substitute_for=t2_id, absent_teacher_id=t2_id, attendance_at=1)
    k_one_off_holiday = await cls(iid, day(-5), 600, 60, m, p_, t1_id, attendance_at=1)             # one-off on a holiday: counted
    k_series_edit_holiday = await cls(iid, day(-5), 700, 60, m, p_, t1_id, series_id='s9', edited=True, attendance_at=1)  # edited series: counted
    k_series_holiday = await cls(iid, day(-5), 800, 60, m, p_, t1_id, series_id='s9')                # hidden
    k_ev = await cls(iid, day(-1), 600, 120, eb['id'], p_, t2_id)
    k_far = await cls(iid, day(91), 600, 60, m, p_, t1_id)
    k_edge = await cls(iid, day(90), 600, 60, m, p_, t1_id)
    k_old = await cls(iid, day(-15), 600, 60, m, p_, t1_id)
    k_14 = await cls(iid, day(-14), 600, 60, m, p_, t1_id)
    k_del = await cls(iid, day(1), 900, 60, m, p_, t1_id, status='deleted')
    await T.calendar.insert_one({'id': str(uuid.uuid4()), 'institute_id': iid, 'kind': 'holiday', 'status': 'active', 'name': 'Holi', 'start': day(-5), 'end': day(-5)})
    for f, tt, st, cid in ((-3, 3, 'active', None), (-1, 1, 'active', None), (-3, -3, 'withdrawn', None), (-4, -4, 'active', 'some-class')):
        await CV.leaves.insert_one({'id': str(uuid.uuid4()), 'institute_id': iid, 'teacher_id': t1_id, 'from_date': day(f), 'to_date': day(tt), 'class_id': cid, 'status': st})
    q = f'?start={day(-6)}&end={day(0)}'
    d = body(await a.get(wl + q))
    rows = {r['id']: r for r in d['rows']}
    w1, w2 = rows.get(t1_id, {}), rows.get(t2_id, {})
    check('W: t1 held = today-early + sub + one-off-on-holiday + edited-series = 4; ahead today = 1',
          (w1.get('held'), w1.get('ahead')) == (4, 1), {k: w1.get(k) for k in ('held', 'ahead', 'hours', 'unmarked')})
    check('W: t1 took for others 1, t2 covered by others 1', w1.get('took_for_others') == 1 and w2.get('covered_by_others') == 1, (w1.get('took_for_others'), w2.get('covered_by_others')))
    check('W: leave days clipped to period & overlaps merged, withdrawn/per-class ignored -> 4 (day-3..day0)', w1.get('leave_days') == 4, w1.get('leave_days'))
    check('W: unmarked = 1 (held_today without attendance)', w1.get('unmarked') == 1, w1.get('unmarked'))
    check("W: B's class not counted in A (t1 ahead stays 1)", w1.get('ahead') == 1)
    check('W: manager and front desk/accounts/students: 200 all / 403', (await mg.get(wl + q)).status_code == 200 and body(await mg.get(wl + q))['all'] is True and
          all([(await c.get(wl + q)).status_code == 403 for c in (fd, ac, s1)]))
    check('W: manager can download Excel', (await mg.get(wl + '/excel' + q)).status_code == 200)
    check('W: owner B on A workload 404', (await b.get(wl + q)).status_code == 404)
    mo = (TT.ist_now().date().replace(day=1))
    nxt = (mo + timedelta(days=32)).replace(day=1) - timedelta(days=1)
    r = await a.get(f'{wl}?start={mo.isoformat()}&end={nxt.isoformat()}')
    check('W: full month incl. future accepted and end kept', r.status_code == 200 and body(r)['end'] == nxt.isoformat(), r.text[:150])
    r = await a.get(f'{wl}?start={day(-500)}&end={day(0)}')
    check('W: span > 400 days refused 422', r.status_code == 422)
    r = await a.get(f'{wl}?start=2026-13-01&end=2026-13-02')
    check('W: impossible date 422', r.status_code == 422)

    # ===== pocket 6 calendar
    f = (await t1.get(ca + '/file.ics')).content.decode()
    ids = uids(f)
    check('C: window: day-14 and day+90 in, day-15 and day+91 out, deleted out', k_14 in ids and k_edge in ids and k_old not in ids and k_far not in ids and k_del not in ids,
          (k_14 in ids, k_edge in ids, k_old in ids, k_far in ids, k_del in ids))
    check("C: teacher t1's A file has no class from B", kb not in ids)
    check('C: series class hidden by holiday absent; edited one present', k_series_holiday not in ids and k_series_edit_holiday in ids)
    check('C: long Hindi batch name folded: every line <=75 octets, valid UTF-8, unfolds back', all(len(ln.encode()) <= 75 for ln in f.split('\r\n'))
          and hindi.strip()[:60][:20] in f.replace('\r\n ', ''))
    check('C: no bare LF', '\n' not in f.replace('\r\n', ''))
    fs = (await s1.get(ca + '/file.ics')).content.decode()
    check("C: student s1 (Morning) sees no Evening class", k_ev not in uids(fs) and k_sub in uids(fs))
    check('C: accounts role cannot use calendar (403/404)', (await ac.get(ca)).status_code in (403, 404))
    check('C: manager can make an all link', (await mg.post(ca + '/link', json={'scope': 'all'})).status_code == 200)
    pm = body(await mg.post(ca + '/link', json={'scope': 'all'}))['path']
    st = body(await mg.get(ca))
    check('C: state never returns the token or hash', 'token' not in str(st) and pm.split('/')[-1][:-4] not in str(st), st)
    await S.members.update_one({'institute_id': iid, 'user_id': mg_id}, {'$set': {'role': 'teacher'}})
    check("C: manager demoted to teacher -> his 'all' link dies (404)", (await anon.get(pm)).status_code == 404)
    await S.members.update_one({'institute_id': iid, 'user_id': mg_id}, {'$set': {'role': 'manager'}})
    pt = body(await t1.post(ca + '/link', json={'scope': 'mine'}))['path']
    tok = pt.split('/')[-1][:-4]
    raw = str(await CA.feeds.find({}).to_list(100))
    check('C: secret not stored anywhere in feeds collection', tok not in raw)
    r = await anon.get(pt)
    check('C: feed headers text/calendar + no-store', r.status_code == 200 and r.headers['content-type'].startswith('text/calendar') and 'no-store' in r.headers.get('cache-control', ''))
    hd = await anon.head(pt)
    check('C: HEAD on feed (some calendar apps probe) not 5xx', hd.status_code < 500, hd.status_code)
    await S.institutes.update_one({'id': iid}, {'$set': {'status': 'suspended'}})
    check('C: institute paused -> feed 404', (await anon.get(pt)).status_code == 404)
    await S.institutes.update_one({'id': iid}, {'$set': {'status': 'active'}})
    check('C: unpaused -> feed back 200', (await anon.get(pt)).status_code == 200)
    # t1 leaves B: A feed must still work and never had B
    check("C: t1's feed from A has no B class", kb not in uids((await anon.get(pt)).content.decode()))
    # mode test: t1 is not a test account
    await P.mode(own, 'test')
    S._settings.update(at=-1e9)
    r = await anon.get(pt)
    check("C: section in 'test' mode (t1 not a test account) -> feed should stop like the rest of the section", r.status_code == 404, r.status_code)
    await P.mode(own, 'off')
    S._settings.update(at=-1e9)
    check("C: section mode off -> feed 404", (await anon.get(pt)).status_code == 404)
    await P.mode(own, 'all')
    S._settings.update(at=-1e9)
    await anon.aclose()


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        if H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB:
            await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in P.RESULTS if not r[1]]
        print(f'TOTAL {len(P.RESULTS)} PASS {len(P.RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
