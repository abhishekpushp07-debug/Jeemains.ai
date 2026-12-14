"""TEST-ONLY (NeetLive Phase 54): the preview's G5 fixtures, through the real API (TEST data only; idempotent by title / phone).
- "TEST NEET G5 corrected mock (fixture)": a Live 180-question TEST mock (written + pasted, key "ABCD"[(n−1) mod 4])
- TEST student "TEST G5 Student" (phone 9000054054, PIN 5454): one COMPLETED attempt on that mock (Q1–Q90 answered, Q50 wrong),
  then the owner's Key sudhaaro (Q2 bonus for all, Q50 dropped) → his result shows the latest key by default, "Original score" one tap away
- the same student: one IN-PROGRESS attempt on TEST_NEET_FIXTURE_MOCK_1 (a few answers saved, not submitted). A paper's timer is 180 minutes:
  when it runs out the server submits it by itself, so a re-run starts a fresh in-progress attempt (MOCK_1 again, else the TEST PYQ 2025)
- the TEST student 6000000933 / PIN 4821: the same (a completed attempt on the G5 mock + a later Q101 bonus; one paper in progress)
- TEST student "TEST G5 Student Done" (phone 9000054055, PIN 5455): one completed attempt, nothing in progress (My Tests opens on Completed)
Run: cd /app/backend && set -a && . ./.env && set +a && python ../scripts/neetlive/seed_preview_g5.py
"""
import os, sys, time
import httpx
from pymongo import MongoClient
sys.path.insert(0, os.path.dirname(__file__))
from seed_preview_g4 import paper, unwrap, BASE  # noqa: E402

DB = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
TITLE, PHONE, PIN, NAME = 'TEST NEET G5 corrected mock (fixture)', '9000054054', '5454', 'TEST G5 Student'


def owner():
    c = httpx.Client(base_url=BASE, timeout=120)
    assert c.post('/api/auth/login', json={'email': os.environ['ADMIN_EMAIL'], 'password': os.environ['ADMIN_PASSWORD']}).status_code == 200
    return c


def mock(o):
    s = DB.tejas_sets.find_one({'title': TITLE, 'archived': {'$ne': True}})
    if not s:
        r = o.post('/api/admin/master/types/neet-ug:mocks/written', json={'title': TITLE}); assert r.status_code == 200, r.text[:300]
        sid = unwrap(r)['id']
        r = o.post(f'/api/admin/master/written/{sid}/paste', json={'text': paper().replace('NEET 2025', 'NEET G5')}); assert r.status_code == 200, r.text[:300]
    else:
        sid = s['id']
    if DB.tejas_sets.find_one({'id': sid})['status'] != 'published':
        r = o.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': sid}], 'to': 'live'}); assert r.status_code == 200, r.text[:300]
        for _ in range(30):
            if DB.tejas_sets.find_one({'id': sid})['status'] == 'published':
                break
            time.sleep(1)
    return sid


def student(phone=PHONE, pin=PIN, name=NAME):
    c = httpx.Client(base_url=BASE, timeout=120)
    r = c.post('/api/auth/phone', json={'phone': phone, 'pin': pin})
    if r.status_code != 200:
        r = c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': pin, 'confirm_pin': pin}); assert r.status_code == 200, r.text[:200]
    if name:
        c.put('/api/profile/display-name', json={'name': name})
    return c, (unwrap(r).get('user') or unwrap(r))['id']


def sit(c, sid, submit, upto):
    c.post(f'/api/sets/{sid}/preflight', json={})
    a = unwrap(c.post(f'/api/sets/{sid}/start', json={'start_key': 'g5fx-' + os.urandom(4).hex(), 'device_checked': True}))
    aid = a['id']
    qs = a.get('questions') or []
    for q in qs[:upto]:
        n = q.get('number') or (qs.index(q) + 1)
        ans = 'ABCD'[n % 4] if n == 50 else 'ABCD'[(n - 1) % 4]
        c.put(f'/api/attempts/{aid}/answers/{q["id"]}', json={'value': ans, 'revision': 1, 'request_id': os.urandom(8).hex()})
    if submit:
        c.post(f'/api/attempts/{aid}/submit', json={'manual': True})
    return aid


def corrected(o, c, uid, sid, extra):
    done = DB.tejas_attempts.find_one({'user_id': uid, 'set_id': sid, 'status': 'completed', 'original_summary.attempted': {'$gt': 0}})
    aid = done['id'] if done else sit(c, sid, True, 90)
    for _ in range(60):
        if (DB.tejas_attempts.find_one({'id': aid}) or {}).get('status') == 'completed':
            break
        time.sleep(1)
    s = DB.tejas_sets.find_one({'id': sid})
    org0 = unwrap(c.get(f'/api/attempts/{aid}/results', params={'score_version': 'original'}))
    if unwrap(c.get(f'/api/attempts/{aid}/results')).get('summary', {}).get('score') == (org0.get('summary') or {}).get('score'):
        first = s.get('version', 1) <= 1
        ch = [{'question_id': s['questions'][1]['id'], 'disposition': 'bonus_all'}, {'question_id': s['questions'][49]['id'], 'disposition': 'dropped'}] if first else [{'question_id': s['questions'][extra - 1]['id'], 'disposition': 'bonus_all'}]
        r = o.post(f'/api/admin/key-corrections/{sid}', json={'changes': ch, 'note': 'TEST fixture: NTA final key — ' + ('Q2 bonus for all, Q50 dropped.' if first else f'Q{extra} bonus for all.')})
        print('key correction', r.status_code, r.text[:160])
        for _ in range(60):
            if unwrap(c.get(f'/api/attempts/{aid}/results')).get('summary', {}).get('score') != (org0.get('summary') or {}).get('score'):
                break
            time.sleep(1)
    return aid


FIXTURE_DAYS = 30


def durable(uid, aid):
    """Phase 97 carry-over: the TEST fixture's in-progress paper gets a 30-day window (TEST-only, this one attempt), and every seed
    run pushes it out again, so it never runs out between checks. Refused unless the owner has marked this student a test account."""
    prof = DB.tejas_phone_profiles.find_one({'id': uid}, {'test_account': 1})
    if not aid or not (prof or {}).get('test_account'):
        return False
    until = time.time() + FIXTURE_DAYS * 86400
    done = DB.tejas_attempts.update_one({'id': aid, 'user_id': uid, 'status': 'active', 'deadline': {'$lt': until - 86400}},
                                        {'$set': {'deadline': until, 'fixture_window': f'TEST fixture: {FIXTURE_DAYS}-day window (seed_preview_g5)'}})
    return bool(done.matched_count) or bool(DB.tejas_attempts.find_one({'id': aid, 'deadline': {'$gte': until - 86400}}))


def in_progress(c, uid, sets):
    live = DB.tejas_attempts.find_one({'user_id': uid, 'status': 'active'})
    if live:
        durable(uid, live['id'])
        return live['id']
    for sid in sets:
        try:
            aid = sit(c, sid, False, 5)
            durable(uid, aid)
            return aid
        except Exception as e:  # noqa: BLE001  (already sat and no retry) → the next TEST paper
            print('cannot start', sid, repr(e)[:120])


def show(c, aid, pid, who):
    lat = unwrap(c.get(f'/api/attempts/{aid}/results')); org = unwrap(c.get(f'/api/attempts/{aid}/results', params={'score_version': 'original'}))
    print(who, {'completed_attempt': aid, 'latest': (lat.get('summary') or {}).get('score'), 'latest_max': (lat.get('summary') or {}).get('maximum'),
                'original': (org.get('summary') or {}).get('score'), 'in_progress_attempt': pid, 'in_progress_status': (DB.tejas_attempts.find_one({'id': pid}) or {}).get('status')})


def retire_strays(sid, uids):
    """The first seed run (Phase 54) left one empty completed attempt (no answer saved) for TEST G5 Student: as his first attempt it took his
    place on the board (16 instead of 364). TEST data only: it is moved to tejas_fixture_retired_attempts (kept, not counted) and its derived
    class / compare rows are dropped, so the class is counted again."""
    for a in DB.tejas_attempts.find({'set_id': sid, 'user_id': {'$in': uids}, 'status': 'completed', 'original_summary.attempted': 0}):
        DB.tejas_fixture_retired_attempts.replace_one({'id': a['id']}, {**a, 'retired_at': time.time(), 'why': 'empty TEST seed attempt (Phase 54)'}, upsert=True)
        for coll, key in (('tejas_class_entries', 'cohort_id'), ('tejas_cohort_entries', 'cohort_id')):
            for e in DB[coll].find({'attempt_id': a['id']}):
                DB[coll].delete_one({'_id': e['_id']})
                DB['tejas_class_stats' if coll == 'tejas_class_entries' else 'tejas_cohorts'].update_one({'_id' if coll == 'tejas_class_entries' else 'id': e[key]}, {'$set': {'dirty': True}})
        DB.tejas_attempts.update_many({'set_id': sid, 'user_id': a['user_id'], 'status': 'completed'}, {'$unset': {'class_indexed': '', 'class_skipped': '', 'cohort_indexed': ''}})
        DB.tejas_attempts.delete_one({'id': a['id']})
        print('retired stray TEST attempt', a['id'])


AUDIT = '/app/memory/neetlive/FIXTURE_AUDIT.md'


def state(uid):
    return {'completed': DB.tejas_attempts.count_documents({'user_id': uid, 'status': 'completed'}),
            'in_progress': [a['id'][:8] + ' ' + (a.get('title') or '')[:30] for a in DB.tejas_attempts.find({'user_id': uid, 'status': 'active'}, {'id': 1, 'title': 1})]}


def audit(rows):
    """Phase 95: every seed run leaves a before / after line per fixture student (TEST data only)."""
    new = not os.path.exists(AUDIT)
    with open(AUDIT, 'a') as f:
        if new:
            f.write('# Preview fixture audit (TEST students only; written by seed_preview_g5.py)\n\n| when (UTC) | student | before | after |\n|---|---|---|---|\n')
        for who, b, a in rows:
            f.write(f"| {time.strftime('%Y-%m-%d %H:%M', time.gmtime())} | {who} | {b['completed']} done, in progress {b['in_progress'] or 'none'} | {a['completed']} done, in progress {a['in_progress'] or 'none'} |\n")
    for r in rows:
        print('AUDIT', r[0], 'before', r[1], 'after', r[2])


def main():
    o = owner(); sid = mock(o)
    rows = []
    pyq = (DB.tejas_sets.find_one({'title': 'TEST NEET UG PYQ 2025 (fixture)', 'archived': {'$ne': True}}) or {}).get('id')
    c, uid = student()
    b = state(uid)
    retire_strays(sid, [uid])
    aid = corrected(o, c, uid, sid, 100)
    show(c, aid, in_progress(c, uid, ['TEST_NEET_FIXTURE_MOCK_1', pyq]), NAME)
    rows.append((f'{NAME} {PHONE}', b, state(uid)))
    c3, uid3 = student('6000000933', '4821', None)
    b3 = state(uid3)
    aid3 = corrected(o, c3, uid3, sid, 101)
    show(c3, aid3, in_progress(c3, uid3, ['TEST_NEET_FIXTURE_MOCK_1', pyq]), 'TEST student 6000000933')
    rows.append(('TEST student 6000000933', b3, state(uid3)))
    c2, uid2 = student('9000054055', '5455', 'TEST G5 Student Done')
    d2 = DB.tejas_attempts.find_one({'user_id': uid2, 'set_id': sid, 'status': 'completed'})
    aid2 = d2['id'] if d2 else sit(c2, sid, True, 20)
    print('done-only student', uid2, aid2, 'in progress', DB.tejas_attempts.count_documents({'user_id': uid2, 'status': 'active'}))
    print('set', sid)
    audit(rows)

if __name__ == '__main__':
    main()
