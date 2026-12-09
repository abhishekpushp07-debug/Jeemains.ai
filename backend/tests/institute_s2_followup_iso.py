"""TEST-ONLY: Run Your Institute stage 2 pocket 6 (the follow-up queue) in a disposable DB, storage in memory.
Run: cd /app/backend && python tests/institute_s2_followup_iso.py   (MONGO_URL/DB_NAME untouched; the test DB is dropped at the end).
The past (attendance, missed DPPs, earlier test scores) is written straight into this test DB, because the app itself only accepts
future due times; the queue is then built through the app's own doors (Check now, the nightly cron) and read the way staff read it."""
import asyncio, os, sys, time, uuid
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from institute_p8_iso import MCQ, take  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.db import attempts  # noqa: E402
from tejas.institute import inst_bank as B, inst_followup as FU, inst_papers as PA, inst_store as S  # noqa: E402
from tejas.institute import inst_timetable as TT, inst_today as TD, inst_work as WK  # noqa: E402

SECRET = 'test-cron-secret-followups-0123456789abcdef'
NOW = time.time()
WHO = {}


async def part(own, name, on):
    r = await own.put('/api/admin/institutes/parts', json={'part': name, 'on': on})
    S._settings.update(at=-1e9)
    return r


def day(n):
    return (TT.ist_now().date() + timedelta(days=n)).isoformat()


async def mark(iid, sid, batch, subject, d, status, start=540):
    cid = str(uuid.uuid4())
    await TT.classes.insert_one({'id': cid, 'institute_id': iid, 'series_id': None, 'date': d, 'start': start, 'end': start + 50, 'batch_id': batch,
                                 'subject_id': subject, 'teacher_id': WHO['teacher'], 'room_id': None, 'status': 'scheduled', 'edited': False,
                                 'created_at': NOW, 'by': WHO['teacher'], 'attendance_at': NOW})
    await TD.attendance.insert_one({'class_id': cid, 'user_id': sid, 'status': status, 'at': NOW, 'institute_id': iid, 'batch_id': batch,
                                    'subject_id': subject, 'date': d})


async def past_test(iid, batch, by, title, ago_days, qids):
    rid = str(uuid.uuid4())
    at = NOW - ago_days * 86400
    await WK.releases.insert_one({'id': rid, 'institute_id': iid, 'kind': 'test', 'title': title, 'batch_ids': [batch], 'status': 'active', 'by': by,
                                  'created_at': at - 3600, 'start_at': at - 3600, 'last_start_at': at - 3000, 'end_at': at,
                                  'questions': [{'id': q, 'subject': 'Physics', 'chapter': 'Kinematics', 'type': 'mcq', 'answer': 'A'} for q in qids]})
    return rid, at


async def graded(iid, sid, batch, rid, at, score, rights):
    aid = str(uuid.uuid4())
    await attempts.insert_one({'id': aid, 'user_id': sid, 'start_key': uuid.uuid4().hex, 'institute_id': iid, 'institute_release_id': rid, 'institute_batch_id': batch, 'status': 'completed',
                               'grading_status': 'ready', 'mode': 'exam', 'submitted_at': at, 'summary': {'score': score, 'maximum': 40}})
    await WK.ledgers.insert_one({'id': aid, 'rows': [{'id': q, 'outcome': o} for q, o in rights]})


def find(items, sid, kind):
    return [i for i in items if i['student']['id'] == sid and i['kind'] == kind]


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    os.environ['WEBHOOK_CRON_SECRET'] = SECRET
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    a, a_id, _ = await user()
    (t, t_id, t_ph), (s1, s1_id, _), (s2, s2_id, _), (s3, s3_id, _), (s4, s4_id, _), (x, _, _) = [await user() for _ in range(6)]
    WHO['teacher'] = t_id
    for c, n in ((s1, 'TEST Riya'), (s2, 'TEST Aman'), (s3, 'TEST Kabir'), (s4, 'TEST Late Joiner'), (t, 'TEST Teacher')):
        await c.put('/api/profile/display-name', json={'name': n})
    iid = body(await a.post('/api/institutes', json={'name': 'Follow Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, pa, rel, fu = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'papers', 'releases', 'followups'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    eb = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    await a.post(pe + '/staff', json={'phone': t_ph, 'role': 'teacher'}); await t.get('/api/institutes/mine')
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [t_id]})
    for c in (s1, s2, s3):
        await c.post('/api/institutes/join', json={'code': mb['code']})
    await s3.post('/api/institutes/join', json={'code': eb['code']})
    # ---- the switch
    check('follow-ups Off: queue refused (404)', (await a.get(fu)).status_code == 404)
    check('follow-ups Off: Check now refused (404)', (await a.post(fu + '/refresh')).status_code == 404)
    check('follow-ups Off: no line on Today', 'followups' not in body(await a.get(f'/api/institutes/{iid}/today')))
    check('Super Admin turns follow-ups On', body(await part(own, 'followup', True))['settings']['parts']['followup'] is True)
    check('a student cannot read the queue (403)', (await s1.get(fu)).status_code == 403)
    check('an outsider sees nothing (404)', (await x.get(fu)).status_code == 404)
    check('a teacher cannot run Check now (403)', (await t.post(fu + '/refresh')).status_code == 403)
    e = body(await a.get(fu))
    check('empty queue before the first check', e['items'] == [] and e['last_run'] is None and e['can_refresh'] and '75%' in e['rules'], e)
    # ---- the past: attendance, a missed DPP, test scores
    for n, st in ((-3, 'present'), (-2, 'absent'), (-1, 'absent')):
        await mark(iid, s1_id, mb['id'], phy['id'], day(n), st)
    for n, st in enumerate(('present', 'absent', 'present', 'absent', 'present', 'absent', 'present', 'excused', 'present')):
        await mark(iid, s2_id, mb['id'], phy['id'], day(-10 + n), st)
    pid = body(await a.post(pa, json={'title': 'Kinematics DPP', 'subject': 'Physics'}))['item']['id']
    await a.post(f'{pa}/{pid}/questions', json={**MCQ, 'revision': 1})
    dpp = body(await t.post(rel, json={'kind': 'dpp', 'title': 'Kinematics DPP 1', 'batch_ids': [mb['id']], 'paper_id': pid, 'due_at': int(NOW) + 7200,
                                       'solutions': 'after_submit'}))['item']['id']
    await take(s1, dpp, ['B'])
    await WK.releases.update_one({'id': dpp}, {'$set': {'due_at': int(time.time()) - 3600}})
    from tejas.institute import inst_people as PE
    await PE.enrol.update_many({'institute_id': iid, 'user_id': {'$in': [s1_id, s2_id, s3_id]}}, {'$set': {'from_at': NOW - 30 * 86400}})  # they joined last month
    await s4.post('/api/institutes/join', json={'code': mb['code']})
    q = [str(uuid.uuid4()) for _ in range(4)]
    for i, (score, ago) in enumerate(((32, 20), (32, 15), (32, 10), (12, 2))):
        r_id, at = await past_test(iid, eb['id'], t_id, f'Weekly test {i + 1}', ago, q)
        await graded(iid, s3_id, eb['id'], r_id, at, score, [(q[0], 'correct' if i < 3 else 'incorrect'), (q[1], 'incorrect'), (q[2], 'skipped'), (q[3], 'incorrect')])
    # ---- the first check
    r = await a.post(fu + '/refresh')
    check('owner runs Check now: 6 new follow-ups', r.status_code == 200 and body(r)['new'] == 6 and body(r)['updated'] == 0, r.text[:300])
    check('Check now again within 10 minutes is refused (429)', (await a.post(fu + '/refresh')).status_code == 429)
    v = body(await a.get(fu))
    items = v['items']
    ab = find(items, s1_id, 'absent')
    check("Riya: absent 2 classes in a row, owned by the batch's Physics teacher", len(ab) == 1 and ab[0]['title'] == 'Absent 2 classes in a row'
          and ab[0]['owner'] == 'TEST Teacher' and 'Physics' in ab[0]['lines'][0], ab)
    lo = find(items, s2_id, 'attendance')
    check('Aman: attendance 62% in 30 days (excused left out), for the managers', len(lo) == 1 and lo[0]['title'] == 'Attendance 62% in the last 30 days'
          and lo[0]['owner'] == 'Managers' and not lo[0]['mine'], lo)
    check('Aman is not "absent in a row" (he came to the last class)', not find(items, s2_id, 'absent'))
    mw = find(items, s2_id, 'missed_work') + find(items, s3_id, 'missed_work')
    check('Aman and Kabir: 1 DPP missed, owned by the teacher who gave it', len(mw) == 2 and all(i['title'] == '1 DPP missed' and i['owner'] == 'TEST Teacher' for i in mw), mw)
    check('Riya did the DPP: nothing missed for her', not find(items, s1_id, 'missed_work'))
    check('a student who joined after the due time is not listed', not [i for i in items if i['student']['id'] == s4_id])
    dr = find(items, s3_id, 'drop')
    check('Kabir: score fell (30% against about 80%)', len(dr) == 1 and dr[0]['title'] == 'Score fell in 1 test' and '30%' in dr[0]['lines'][0] and '80%' in dr[0]['lines'][0], dr)
    wk = find(items, s3_id, 'weak')
    check('Kabir: weak chapter Kinematics (3 of 16 right), owned by the Physics teacher', len(wk) == 1 and wk[0]['title'] == 'Weak chapter: Kinematics'
          and '3 of 16' in wk[0]['lines'][0] and wk[0]['owner'] == 'TEST Teacher', wk)
    check('every new item is open and due, with a JeeLive history line', all(i['status'] == 'open' and i['due'] and i['history'][0]['by'] == 'JeeLive' for i in items))
    check('the queue says when it was last checked', v['last_run'] and v['due'] == 6)
    tv = body(await t.get(fu))
    check("the teacher sees only his 5 items (not the managers' attendance one)", len(tv['items']) == 5 and not any(i['kind'] == 'attendance' for i in tv['items'])
          and not tv['can_refresh'], [i['kind'] for i in tv['items']])
    check("Today: owner sees 6 due, the teacher 5, a student nothing", body(await a.get(f'/api/institutes/{iid}/today'))['followups']['due'] == 6
          and body(await t.get(f'/api/institutes/{iid}/today'))['followups']['due'] == 5 and 'followups' not in body(await s1.get(f'/api/institutes/{iid}/today')))
    # ---- nothing listed twice; new events join the open item
    r = await FU.build(iid)
    check('building again finds nothing new (each event listed once)', r == {'new': 0, 'updated': 0}, r)
    await WK.releases.insert_one({'id': str(uuid.uuid4()), 'institute_id': iid, 'kind': 'dpp', 'title': 'Kinematics DPP 2', 'batch_ids': [mb['id']], 'status': 'active',
                                  'by': t_id, 'created_at': NOW - 7200, 'due_at': int(time.time()) - 1800, 'questions': []})
    r = await FU.build(iid)
    check('a second missed DPP: Riya gets a new item, Aman and Kabir an updated one', r == {'new': 1, 'updated': 2}, r)
    items = body(await a.get(fu))['items']
    am = find(items, s2_id, 'missed_work')[0]
    check('Aman now reads "2 DPPs missed", both DPPs listed', am['title'] == '2 DPPs missed' and len(am['lines']) == 2, am)
    # ---- working an item
    it = find(items, s1_id, 'absent')[0]
    r = await t.post(f"{fu}/{it['id']}", json={'action': 'call_parent', 'review_on': day(1), 'revision': it['revision']})
    check('teacher picks "Call the parent" and a review date tomorrow', r.status_code == 200 and body(r)['message'] == 'Saved.', r.text[:200])
    it2 = find(body(await t.get(fu))['items'], s1_id, 'absent')[0]
    check('the item is no longer due today; history keeps both steps', not it2['due'] and it2['action'] == 'call_parent' and it2['review_on'] == day(1)
          and {h['what'] for h in it2['history'][:2]} == {'Next action: Call the parent', f"Review on {date.fromisoformat(day(1)).day} {date.fromisoformat(day(1)):%b}"}
          and it2['history'][0]['by'] == 'TEST Teacher', it2['history'][:3])
    check("the teacher's Today count drops by one", body(await t.get(f'/api/institutes/{iid}/today'))['followups']['due'] == 5)
    check('a stale screen is refused (409)', (await t.post(f"{fu}/{it['id']}", json={'note': 'x', 'revision': it['revision']})).status_code == 409)
    check('a review date beyond 90 days is refused (422)', (await t.post(f"{fu}/{it['id']}", json={'review_on': day(120), 'revision': it2['revision']})).status_code == 422)
    check('"Other" needs a note (422)', (await t.post(f"{fu}/{it['id']}", json={'action': 'other', 'revision': it2['revision']})).status_code == 422)
    check('closing needs a note (422)', (await t.post(f"{fu}/{it['id']}", json={'status': 'done', 'revision': it2['revision']})).status_code == 422)
    lo = find(items, s2_id, 'attendance')[0]
    check("a teacher cannot open the managers' item (404)", (await t.post(f"{fu}/{lo['id']}", json={'note': 'x', 'revision': lo['revision']})).status_code == 404)
    r = await t.post(f"{fu}/{it['id']}", json={'status': 'done', 'note': 'Spoke to her mother; she was ill.', 'revision': it2['revision']})
    check('teacher marks it done with a note', r.status_code == 200 and body(r)['message'] == 'Marked done.', r.text[:200])
    closed = body(await t.get(fu + '?show=closed'))['items']
    check('it moves to Done and dismissed, with the note kept', [c['id'] for c in closed] == [it['id']] and closed[0]['note'] == 'Spoke to her mother; she was ill.'
          and closed[0]['history'][0]['what'].startswith('Marked done: Spoke'))
    check('the closed absence is not listed again', (await FU.build(iid)) == {'new': 0, 'updated': 0})
    await mark(iid, s1_id, mb['id'], phy['id'], day(0), 'present', 420)
    await mark(iid, s1_id, mb['id'], phy['id'], day(0), 'absent', 480)
    await mark(iid, s1_id, mb['id'], phy['id'], day(0), 'absent', 510)
    r = await FU.build(iid)
    check('a new absence streak after she came back makes a new item (and her 2 of 6 classes, 33%, a low-attendance one)',
          r['new'] == 2 and len(find(body(await a.get(fu))['items'], s1_id, 'absent')) == 1 and len(find(body(await a.get(fu))['items'], s1_id, 'attendance')) == 1, r)
    r = await a.post(f"{fu}/{it['id']}", json={'status': 'open', 'revision': closed[0]['revision']})
    check('reopening while a newer item for the same thing is open is refused (409)', r.status_code == 409, r.text[:200])
    r = await a.post(f"{fu}/{lo['id']}", json={'status': 'dismissed', 'note': 'Family wedding, informed earlier.', 'revision': lo['revision']})
    check('owner dismisses the attendance item with a note', r.status_code == 200 and body(r)['message'] == 'Dismissed.')
    lo2 = next(c for c in body(await a.get(fu + '?show=closed'))['items'] if c['id'] == lo['id'])
    r = await a.post(f"{fu}/{lo['id']}", json={'status': 'open', 'revision': lo2['revision']})
    check('owner opens it again', r.status_code == 200 and body(r)['message'] == 'Opened again.', r.text[:200])
    # ---- extra practice
    weak = find(body(await t.get(fu))['items'], s3_id, 'weak')[0]
    check('practice needs the JeeLive questions switch: hidden and refused while it is Off', not weak['can_practice']
          and (await t.post(f"{fu}/{weak['id']}/practice")).status_code == 404)
    await part(own, 'bank', True)
    template = (await PA.papers.find_one({'id': pid}))['questions'][0]
    cat = B._Cat()
    for n in range(12):
        cat.add('chapters', 'ch:kin', 'Kinematics', 'Physics', 'mcq', n + 1, 'chap-kin', f'kq{n}', order=1)
    cat.add('chapters', 'ch:thermo', 'Thermodynamics', 'Physics', 'mcq', 1, 'chap-th', 'tq0', order=2)
    real = (B.catalog, B.source_question)

    async def fake_catalog():
        return cat

    async def fake_source(r):
        return {**{k: v for k, v in template.items() if k not in ('id', 'number', 'solution_number')}, 'id': r['b']}
    B.catalog, B.source_question = fake_catalog, fake_source
    try:
        weak = find(body(await t.get(fu))['items'], s3_id, 'weak')[0]
        papers_before = await PA.papers.count_documents({'institute_id': iid, 'status': 'active'})
        r = await t.post(f"{fu}/{weak['id']}/practice")
        made = body(r)
        p = await PA.papers.find_one({'id': made.get('paper_id')})
        check('one tap: a 10-question practice paper from JeeLive on Kinematics, by the teacher', r.status_code == 200 and p and len(p['questions']) == 10
              and all(qq.get('jeelive') for qq in p['questions']) and p['by'] == t_id and p['title'] == 'Extra practice \u00b7 Kinematics', r.text[:300])
        w2 = find(body(await t.get(fu))['items'], s3_id, 'weak')[0]
        check('the item links the paper, sets the action and notes it', w2['practice_paper_id'] == made['paper_id'] and w2['action'] == 'extra_practice'
              and w2['history'][0]['what'] == 'Extra practice made: 10 questions')
        r = await t.post(f"{fu}/{weak['id']}/practice")
        check('a second tap opens the same paper (no second paper)', body(r)['paper_id'] == made['paper_id']
              and await PA.papers.count_documents({'institute_id': iid, 'status': 'active'}) == papers_before + 1)
        check('practice is only for weak chapters (422)', (await t.post(f"{fu}/{find(body(await t.get(fu))['items'], s3_id, 'drop')[0]['id']}/practice")).status_code == 422)
        fake = {**{k: v for k, v in (await FU.items.find_one({'id': weak['id']}, {'_id': 0})).items()}, 'id': str(uuid.uuid4()), 'key': 'weak:physics:optics',
                'chapter': 'Optics', 'practice_paper_id': None, 'refs': ['weak:physics:optics:x'], 'revision': 1}
        await FU.items.insert_one(fake)
        r = await t.post(f"{fu}/{fake['id']}/practice")
        check('no JeeLive questions on the chapter: told so (409), no empty paper left', r.status_code == 409
              and await PA.papers.count_documents({'institute_id': iid, 'status': 'active'}) == papers_before + 1, r.text[:200])
    finally:
        B.catalog, B.source_question = real
    # ---- the nightly cron
    cron = '/api/cron/followups'
    env = {'event': 'schedule.triggered', 'run_id': 'night-1', 'dispatch_time': 'x', 'data': None}
    check('cron without the secret: 401, nothing done', (await x.post(cron, json=env, headers={'Authorization': ''})).status_code == 401)
    check('cron with a wrong secret: 401', (await x.post(cron, json=env, headers={'Authorization': 'Bearer nope'})).status_code == 401)
    check('cron with a bad envelope: 400', (await x.post(cron, json={'event': 'other'}, headers={'Authorization': 'Bearer ' + SECRET})).status_code == 400)
    total = await FU.items.count_documents({'institute_id': iid})
    r = await x.post(cron, json=env, headers={'Authorization': 'Bearer ' + SECRET, 'X-Webhook-Id': 'night-1'})
    check('cron accepted at once (2xx)', r.status_code == 200 and body(r)['accepted'] is True, r.text[:200])
    await asyncio.sleep(1.0)
    night = await FU.runs.find_one({'_id': f'{iid}:{day(0)}'})
    check("the nightly run covered this institute tonight (nothing new to add)", night is not None and await FU.items.count_documents({'institute_id': iid}) == total)
    r = await x.post(cron, json=env, headers={'Authorization': 'Bearer ' + SECRET, 'X-Webhook-Id': 'night-1'})
    check('the same delivery again is a duplicate, not a second run', r.status_code == 200 and body(r).get('duplicate') is True)
    last = (await FU.runs.find_one({'_id': f'{iid}:last'}))['at']
    await x.post(cron, json={**env, 'run_id': 'night-2'}, headers={'Authorization': 'Bearer ' + SECRET, 'X-Webhook-Id': 'night-2'})
    await asyncio.sleep(1.0)
    check('a second night run on the same day skips the institute', (await FU.runs.find_one({'_id': f'{iid}:last'}))['at'] == last)
    b2 = body(await a.post('/api/institutes', json={'name': 'Second Classes', 'city': 'Pune', 'exams': ['JEE Main']}))['id']
    await part(own, 'followup', False)
    await FU.nightly()
    check('switch Off: the nightly run does nothing', await FU.runs.find_one({'_id': f'{b2}:{day(0)}'}) is None)
    await part(own, 'followup', True)
    await FU.nightly()
    check('switch On: the nightly run reaches every active institute', await FU.runs.find_one({'_id': f'{b2}:{day(0)}'}) is not None)
    # ---- leaving, privacy, nothing deleted
    r = await a.post(f'{pe}/members/{s2_id}/remove')
    v = body(await a.get(fu))
    check("a student who left drops out of the queue and Today's count", r.status_code == 200 and not [i for i in v['items'] if i['student']['id'] == s2_id]
          and body(await a.get(f'/api/institutes/{iid}/today'))['followups']['due'] == v['due'], r.text[:200])
    check('nothing is ever deleted: every item is kept', await FU.items.count_documents({'institute_id': iid}) == total)
    check('a student never sees follow-ups in his work or Today', 'follow' not in (await s3.get(f'/api/institutes/{iid}/work')).text.lower()
          and 'followups' not in body(await s3.get(f'/api/institutes/{iid}/today')))
    check('audit keeps Check now', await S.logbook.count_documents({'institute_id': iid, 'what': 'Follow-ups checked now'}) == 1)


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
