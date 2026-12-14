# Phase 32 follow-up (iteration 389): Studio exam list from site profile, publish hold, preferences,
# phone signup exam, and full 180-question NEET fixture paper scoring on the public preview URL.
import csv, json, random, time, uuid
import pytest, requests

BASE = open('/app/frontend/.env').read().split('REACT_APP_BACKEND_URL=')[1].split()[0].rstrip('/')
CREDS = open('/app/memory/test_credentials.md').read()
OWNER_EMAIL = CREDS.split('- Email: `')[1].split('`')[0]
OWNER_PW = CREDS.split('- Password: `')[1].split('`')[0]
FIX = 'TEST_NEET_FIXTURE_MOCK_1'
KEY = list(csv.DictReader(open('/app/memory/neetlive/TEST_FIXTURE_NEET_MOCK_KEY.csv')))
STATE = {}


def d(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) else j


def err(r):
    j = r.json()
    return json.dumps(j.get('error') or j.get('detail') or j)[:300]


@pytest.fixture(scope='module')
def owner():
    s = requests.Session()
    r = s.post(f"{BASE}/api/auth/login", json={"email": OWNER_EMAIL, "password": OWNER_PW})
    if r.status_code != 200:
        pytest.skip(f'owner login {r.status_code}')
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
    return s


# --- Studio sets: exam list follows site profile (NEET UG only) ---
class TestStudioExams:
    def test_create_neet_ug(self, owner):
        r = owner.post(f"{BASE}/api/studio/sets", json={"title": "TEST iter389 neet", "exam": "NEET UG"})
        assert r.status_code == 200, err(r)
        assert d(r)['exam'] == 'NEET UG' and d(r)['status'] == 'draft'
        STATE['set_id'] = d(r)['id']
        STATE['set'] = d(r)

    def test_create_default_exam(self, owner):
        r = owner.post(f"{BASE}/api/studio/sets", json={"title": "TEST iter389 default"})
        assert r.status_code == 200, err(r)
        assert d(r)['exam'] == 'NEET UG'
        STATE['set_id2'] = d(r)['id']

    @pytest.mark.parametrize('exam', ['JEE Main', 'BITSAT', 'COMEDK'])
    def test_create_other_exam_refused(self, owner, exam):
        r = owner.post(f"{BASE}/api/studio/sets", json={"title": "TEST iter389 bad", "exam": exam})
        assert r.status_code == 422, (r.status_code, r.text[:300])
        assert 'validation' in r.text.lower()

    def test_put_neet_ok_jee_refused(self, owner):
        sid = STATE['set_id']
        body = {"title": "TEST iter389 neet edited", "exam": "NEET UG"}
        r = owner.put(f"{BASE}/api/studio/sets/{sid}", json=body)
        assert r.status_code == 200, err(r)
        r = owner.put(f"{BASE}/api/studio/sets/{sid}", json={**body, "exam": "JEE Main"})
        assert r.status_code == 422, (r.status_code, r.text[:300])
        g = d(owner.get(f"{BASE}/api/studio/sets/{sid}"))
        assert g['exam'] == 'NEET UG' and g['title'] == 'TEST iter389 neet edited'

    def test_publish_hold(self, owner):
        r = owner.post(f"{BASE}/api/studio/sets/{STATE['set_id']}/publish", json={})
        assert r.status_code == 503, (r.status_code, r.text[:300])
        assert 'capability_held' in r.text


# --- Preferences + phone signup exam ---
class TestStudentExam:
    def test_signup_and_prefs(self):
        s = requests.Session()
        phone = '60000' + str(random.randint(10000, 99999))
        r = s.post(f"{BASE}/api/auth/phone/signup", json={"phone": phone, "pin": "4821", "confirm_pin": "4821"})
        assert r.status_code == 200, (r.status_code, r.text[:300])
        u = d(r)
        print('SIGNUP', phone, u.get('exam'), u.get('id'))
        assert u.get('exam') == 'NEET UG', u
        me = s.get(f"{BASE}/api/auth/me")
        if me.status_code == 200:
            assert d(me).get('exam') == 'NEET UG'
        r = s.patch(f"{BASE}/api/auth/preferences", json={"exam": "NEET UG"})
        assert r.status_code == 200, (r.status_code, r.text[:300])
        r = s.patch(f"{BASE}/api/auth/preferences", json={"exam": "BITSAT"})
        assert r.status_code == 422, (r.status_code, r.text[:300])
        r = s.post(f"{BASE}/api/auth/phone", json={"phone": phone, "pin": "4821"})
        assert d(r).get('exam') == 'NEET UG'


# --- Fixture NEET mock: catalogue + full paper scoring ---
class TestFixturePaper:
    def test_catalogue(self, student):
        r = student.get(f"{BASE}/api/exam-navigation/neet-ug/catalogue", params={"kind": "mocks"})
        items = {i['id']: i for i in d(r)['items']}
        assert FIX in items
        it = items[FIX]
        assert it['title'] == 'TEST NEET UG Full Mock (fixture)' and it['count'] == 180 and it['maximum'] == 720

    def test_full_paper(self, student):
        r = student.post(f"{BASE}/api/sets/{FIX}/start", json={"start_key": str(uuid.uuid4()), "device_checked": True})
        assert r.status_code == 200, (r.status_code, r.text[:400])
        a = d(r)
        qs = a['questions']
        print('ATTEMPT', a['id'], 'q keys', sorted(qs[0].keys()))
        assert len(qs) == 180
        subj = [q.get('subject') for q in qs]
        assert subj == [k['subject'] for k in KEY], 'subject order mismatch'
        # pattern: n%3==1 correct, n%3==2 wrong, n%3==0 skip
        exp = {}
        for i, q in enumerate(qs):
            n = i + 1
            ans = 'ABCD'[(n - 1) % 4]
            if n % 3 == 0:
                continue
            val = ans if n % 3 == 1 else 'ABCD'[n % 4]
            r = student.put(f"{BASE}/api/attempts/{a['id']}/answers/{q['id']}",
                            json={"value": val, "revision": 1, "request_id": str(uuid.uuid4())})
            assert r.status_code == 200, (n, r.status_code, r.text[:300])
            e = exp.setdefault(subj[i], [0, 0])
            e[0 if n % 3 == 1 else 1] += 1
        r = student.post(f"{BASE}/api/attempts/{a['id']}/submit", json={"manual": True})
        assert r.status_code in (200, 202), r.text[:300]
        for _ in range(15):
            res = student.get(f"{BASE}/api/attempts/{a['id']}/results")
            if res.status_code == 200 and d(res).get('summary'):
                break
            time.sleep(2)
        R = d(res)
        STATE['attempt'] = a['id']
        summ = R['summary']
        print('SUMMARY', json.dumps(summ)[:1500])
        c = sum(v[0] for v in exp.values()); w = sum(v[1] for v in exp.values())
        print('EXPECTED', exp, 'total', 4 * c - w)
        assert summ.get('score') == 4 * c - w
        assert summ.get('maximum', summ.get('max')) == 720
        open('/tmp/iter389_attempt.txt', 'w').write(a['id'] + '\n' + json.dumps(exp))


@pytest.fixture(scope='module', autouse=True)
def cleanup():
    yield
    print('Drafts left (TEST-titled):', STATE.get('set_id'), STATE.get('set_id2'))
