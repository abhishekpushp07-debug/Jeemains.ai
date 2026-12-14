# Iteration 390 retest: UUID fixture answers + scoring, leaderboard no 500, TEST student exam NEET UG, studio regression.
import csv, json, time, uuid
import pytest, requests

BASE = open('/app/frontend/.env').read().split('REACT_APP_BACKEND_URL=')[1].split()[0].rstrip('/')
CREDS = open('/app/memory/test_credentials.md').read()
OWNER_EMAIL = CREDS.split('- Email: `')[1].split('`')[0]
OWNER_PW = CREDS.split('- Password: `')[1].split('`')[0]
FIX = 'TEST_NEET_FIXTURE_MOCK_1'
KEY = list(csv.DictReader(open('/app/memory/neetlive/TEST_FIXTURE_NEET_MOCK_KEY.csv')))
S = {}

def d(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) else j

@pytest.fixture(scope='module')
def owner():
    s = requests.Session()
    r = s.post(f"{BASE}/api/auth/login", json={"email": OWNER_EMAIL, "password": OWNER_PW})
    if r.status_code != 200: pytest.skip(f'owner login {r.status_code}')
    return s

@pytest.fixture(scope='module')
def student(owner):
    # Phase 95 fixture fix: a fresh disposable TEST student, never 6000000933 (starting a paper resumes the fixture's in-progress attempt)
    import random
    s = requests.Session()
    for _ in range(5):
        r = s.post(f"{BASE}/api/auth/phone/signup", json={"phone": "60002" + str(random.randint(10000, 99999)), "pin": "4821", "confirm_pin": "4821"})
        if r.status_code == 200: break
    assert r.status_code == 200, r.text[:300]
    assert owner.post(f"{BASE}/api/admin/students/{d(r)['id']}/test-account").status_code == 200
    S['login'] = d(r)
    return s

# --- TEST student exam ---
def test_student_signin_exam(student):
    u = S['login']; u = u.get('user', u)
    print('LOGIN exam', u.get('exam'))
    assert u.get('exam') == 'NEET UG'

# --- key uses UUIDs ---
def test_key_uuids():
    assert len(KEY) == 180
    for k in KEY: uuid.UUID(k['question_id'])

# --- full paper scoring ---
def test_full_paper(student):
    r = student.post(f"{BASE}/api/sets/{FIX}/start", json={"start_key": str(uuid.uuid4()), "device_checked": True})
    assert r.status_code == 200, r.text[:400]
    a = d(r); qs = a['questions']; aid = a['id']; S['aid'] = aid
    assert len(qs) == 180
    assert [q['id'] for q in qs] == [k['question_id'] for k in KEY], 'qid order mismatch vs key'
    # visit endpoint
    rv = student.post(f"{BASE}/api/attempts/{aid}/visit", json={"question_id": qs[0]['id']})
    print('VISIT', rv.status_code, rv.text[:200])
    exp = {}
    for i, q in enumerate(qs):
        n = i + 1; ans = KEY[i]['answer']
        if n % 3 == 0: continue
        val = ans if n % 3 == 1 else 'ABCD'[('ABCD'.index(ans) + 1) % 4]
        r = student.put(f"{BASE}/api/attempts/{aid}/answers/{q['id']}", json={"value": val, "revision": 1, "request_id": str(uuid.uuid4())})
        assert r.status_code == 200, (n, r.status_code, r.text[:300])
        e = exp.setdefault(KEY[i]['subject'], [0, 0]); e[0 if n % 3 == 1 else 1] += 1
    r = student.post(f"{BASE}/api/attempts/{aid}/submit", json={"manual": True})
    assert r.status_code in (200, 202), r.text[:300]
    for _ in range(20):
        res = student.get(f"{BASE}/api/attempts/{aid}/results")
        if res.status_code == 200 and d(res).get('summary'): break
        time.sleep(2)
    R = d(res); summ = R['summary']
    c = sum(v[0] for v in exp.values()); w = sum(v[1] for v in exp.values())
    print('EXP', exp, c, w, 4*c-w); print('SUMMARY', json.dumps(summ)[:2000])
    S['R'] = R; S['exp'] = exp
    open('/tmp/iter390.json', 'w').write(json.dumps({'aid': aid, 'exp': exp, 'R': R})[:200000])
    assert summ.get('score') == 4*c - w == 180
    assert summ.get('maximum', summ.get('max')) == 720

def test_leaderboard(student):
    if 'aid' not in S: pytest.skip('no attempt')
    r = student.get(f"{BASE}/api/attempts/{S['aid']}/leaderboard")
    print('LB', r.status_code, r.text[:800])
    assert r.status_code == 200

# --- studio regression ---
def test_studio(owner):
    r = owner.post(f"{BASE}/api/studio/sets", json={"title": "TEST iter390 neet", "exam": "NEET UG"})
    assert r.status_code == 200 and d(r)['exam'] == 'NEET UG'
    sid = d(r)['id']; print('SET', sid)
    r2 = owner.post(f"{BASE}/api/studio/sets", json={"title": "TEST iter390 bad", "exam": "JEE Main"})
    assert r2.status_code == 422
    r3 = owner.post(f"{BASE}/api/studio/sets/{sid}/publish", json={})
    # Phase 35 lifted the publish hold on NeetLive (switchable): held → 503 capability_held; lifted → the empty set is refused 422, never a 500
    assert (r3.status_code == 503 and 'capability_held' in r3.text) or r3.status_code == 422, (r3.status_code, r3.text[:200])
