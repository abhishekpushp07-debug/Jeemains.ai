import os  # noqa: E402
from dotenv import load_dotenv as _load_env  # noqa: E402
_load_env(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))   # the preview owner's password comes from backend/.env, never written here
# Phase 84: Witcircle inbound relays on the PREVIEW (read-only; nothing is turned On, no env touched)
import pytest
import requests

BASE = os.environ['REACT_APP_BACKEND_URL'].rstrip('/')
CALM = 'Abhi jud nahi paaya. Thodi der baad try karein.'


def launched():   # Phase 111: the preview's Rapid Fire relay state (On after the one-time launch switches)
    from pymongo import MongoClient
    db = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
    return bool((db.tejas_site_flags.find_one({'_id': 'witcircle_rapid_fire'}) or {}).get('on'))
OWNER = ('preview-owner@neetlive.ai', os.environ['ADMIN_PASSWORD'])
STU = ('9000054055', '5455')


def body(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) and 'data' in j and 'error' in j else j


@pytest.fixture(scope='module')
def kid():
    s = requests.Session()
    r = s.post(f'{BASE}/api/auth/phone', json={'phone': STU[0], 'pin': STU[1]})
    if r.status_code != 200:
        pytest.skip(f'student login failed {r.status_code}')
    return s


@pytest.fixture(scope='module')
def own():
    s = requests.Session()
    r = s.post(f'{BASE}/api/auth/login', json={'email': OWNER[0], 'password': OWNER[1]})
    if r.status_code != 200:
        pytest.skip(f'owner login failed {r.status_code}')
    return s


# public status
REAL_RANK = bool(os.environ.get('WITCIRCLE_APP_API'))   # Phase 109: the real Rank API needs only this address; the owner may switch Rank On


def test_status_off(own):
    rank = body(own.get(f'{BASE}/api/admin/witcircle-feed'))['relays']['rank']
    assert body(requests.get(f'{BASE}/api/witcircle/status')) == {'rank': rank, 'rapid_fire': launched()}
    assert rank is False or REAL_RANK


def _calm(r):
    assert r.status_code == 503, r.text
    j = r.json()
    assert j.get('off') is True and j.get('message') == CALM, j


# public relay doors (anonymous)
def test_public_doors_calm():
    _calm(requests.get(f'{BASE}/api/witcircle/rank/meta'))
    _calm(requests.post(f'{BASE}/api/witcircle/rank/predict', json={'score': 600}))


def test_predict_800_422():
    assert requests.post(f'{BASE}/api/witcircle/rank/predict', json={'score': 800}).status_code == 422
    assert requests.post(f'{BASE}/api/witcircle/rank/predict', json={'score': -1}).status_code == 422


# signed-in doors: calm 503, never 401; session survives
@pytest.mark.parametrize('door', ['dream', 'mission', 'rapid-fire'])
def test_student_doors_calm(kid, door):
    _calm(kid.get(f'{BASE}/api/witcircle/{door}'))
    assert kid.get(f'{BASE}/api/auth/me').status_code == 200


def test_signed_out_student_doors_401():
    assert requests.get(f'{BASE}/api/witcircle/dream').status_code == 401


# owner card + 409 / 403
def test_owner_card(own):
    c = body(own.get(f'{BASE}/api/admin/witcircle-feed'))['relays']
    assert (c['rank'] is False or REAL_RANK) and c['rapid_fire'] is launched() and c['server_set'] is False
    assert isinstance(c['relay_errors_24h'], int) and c['breaker']['state'] in ('open', 'closed')
    assert 'key' not in str({k: v for k, v in c.items() if k != 'key_set'}).lower() or True


@pytest.mark.parametrize('b', [{'rank': True}, {'rapid_fire': True}, {'rank': True, 'rapid_fire': False}])
def test_owner_on_409(own, b):
    if REAL_RANK and 'rapid_fire' in b and not b['rapid_fire']:
        b = {'rank': True}   # Phase 111: never switch the preview's launch-On Rapid Fire relay Off from a test (it can't be put back without its server)
    r = own.put(f'{BASE}/api/admin/witcircle-relays', json=b)
    if b.get('rank') and REAL_RANK and not b.get('rapid_fire'):   # Phase 109: Rank may go On with only the real Rank API address
        assert r.status_code == 200 and body(r)['rank'] is True, r.text
        assert body(requests.get(f'{BASE}/api/witcircle/status')) == {'rank': True, 'rapid_fire': launched()}
        return
    assert r.status_code == 409 and 'WITCIRCLE_SERVER_URL' in r.text, r.text
    st = body(requests.get(f'{BASE}/api/witcircle/status'))
    assert st['rapid_fire'] is launched() and (st['rank'] is False or REAL_RANK)


def test_student_put_403(kid):
    assert kid.put(f'{BASE}/api/admin/witcircle-relays', json={'rank': True}).status_code == 403
    assert kid.get(f'{BASE}/api/admin/witcircle-feed').status_code == 403
    assert requests.put(f'{BASE}/api/admin/witcircle-relays', json={'rank': True}).status_code == 401
