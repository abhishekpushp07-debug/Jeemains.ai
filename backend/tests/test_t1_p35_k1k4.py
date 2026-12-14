import os  # noqa: E402
from dotenv import load_dotenv as _load_env  # noqa: E402
_load_env(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))   # the preview owner's password comes from backend/.env, never written here
# Phase 35 retest (T1, iteration 394): K1 same-answer no-op on legacy question -> 422, nothing written; K4 hold switch timing on the running server.
import os, subprocess, time
import pytest, requests
from pymongo import MongoClient

BASE_URL = os.environ['REACT_APP_BACKEND_URL'].rstrip('/')
FIX = 'TEST_NEET_FIXTURE_MOCK_1'
HOLD = ['python', '/app/scripts/neetlive/content_hold.py']


def _env(k):
    for line in open('/app/backend/.env'):
        if line.startswith(k + '='):
            return line.split('=', 1)[1].strip().strip('"')


DB = MongoClient(_env('MONGO_URL'))[_env('DB_NAME')]


@pytest.fixture(scope='module')
def owner():
    s = requests.Session()
    r = s.post(f'{BASE_URL}/api/auth/login', json={'email': 'preview-owner@neetlive.ai', 'password': os.environ['ADMIN_PASSWORD']})
    if r.status_code != 200:
        pytest.skip('owner login failed')
    return s


def _q(owner, i=0):
    d = owner.get(f'{BASE_URL}/api/admin/key-corrections/{FIX}').json(); d = d.get('data', d)
    return d, d['questions'][i]


# K1: same answer, legacy question (no disposition/accepted_answers stored) -> 422 'Koi key nahi badli', no version / regrade
@pytest.mark.parametrize('i', [0, 1, 99])
def test_same_answer_noop(owner, i):
    stored = DB.tejas_sets.find_one({'id': FIX}, {'_id': 0, 'version': 1, 'questions': 1})
    sq = stored['questions'][i]
    assert 'disposition' not in sq and 'accepted_answers' not in sq
    sv0 = DB.tejas_score_versions.count_documents({})
    d, q = _q(owner, i)
    assert q['id'] == sq['id']
    r = owner.post(f'{BASE_URL}/api/admin/key-corrections/{FIX}', json={'changes': [{'question_id': q['id'], 'disposition': 'standard', 'answer': sq['answer']}]})
    assert r.status_code == 422 and 'Koi key nahi badli' in r.text, r.text[:300]
    time.sleep(1)
    after = DB.tejas_sets.find_one({'id': FIX}, {'_id': 0, 'version': 1})
    assert after['version'] == 1
    assert DB.tejas_score_versions.count_documents({}) == sv0
    assert DB.tejas_set_versions.count_documents({'set_id': FIX}) == 0


# K4: on -> 503 fast for key-corrections and publish; off -> 422 (nothing written). Left OFF.
def test_hold_switch_fast(owner):
    d, q = _q(owner)
    body = {'changes': [{'question_id': q['id'], 'disposition': 'standard', 'answer': 'E'}]}
    try:
        subprocess.run(HOLD + ['on'], check=True)
        t0 = time.time(); got = None
        while time.time() - t0 < 10:
            r = owner.post(f'{BASE_URL}/api/admin/key-corrections/{FIX}', json=body)
            if r.status_code == 503:
                got = r; break
            time.sleep(0.3)
        print('on->503 after', round(time.time() - t0, 2), 's')
        assert got is not None and 'held for safety' in got.text and got.headers.get('Retry-After'), (r.status_code, r.text[:200])
        r2 = owner.post(f'{BASE_URL}/api/studio/sets/{FIX}/publish', json={})
        assert r2.status_code == 503 and 'capability_held' in r2.text, (r2.status_code, r2.text[:200])
    finally:
        subprocess.run(HOLD + ['off'], check=True)
    t0 = time.time()
    while time.time() - t0 < 10:
        r = owner.post(f'{BASE_URL}/api/admin/key-corrections/{FIX}', json=body)
        if r.status_code == 422:
            break
        time.sleep(0.3)
    print('off->422 after', round(time.time() - t0, 2), 's')
    assert r.status_code == 422 and 'A, B, C, D' in r.text
    assert DB.tejas_sets.find_one({'id': FIX}, {'_id': 0, 'version': 1})['version'] == 1
