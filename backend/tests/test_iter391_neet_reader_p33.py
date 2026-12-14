# Iteration 391: Phase 33 NEET reader API contract on the public preview (JRN-269/270/272/274/276), publish hold, fixture regression.
import hashlib, json, sys, time
import pytest, requests

sys.path.insert(0, '/app/backend/tests')
from neet_pdf_maker33 import make  # noqa: E402

BASE = open('/app/frontend/.env').read().split('REACT_APP_BACKEND_URL=')[1].split()[0].rstrip('/')
CREDS = open('/app/memory/test_credentials.md').read()
OWNER_EMAIL = CREDS.split('- Email: `')[1].split('`')[0]
OWNER_PW = CREDS.split('- Password: `')[1].split('`')[0]
FIX = 'TEST_NEET_FIXTURE_MOCK_1'
S = {'created': []}


def d(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) else j


@pytest.fixture(scope='module')
def owner():
    s = requests.Session()
    r = s.post(f"{BASE}/api/auth/login", json={"email": OWNER_EMAIL, "password": OWNER_PW})
    if r.status_code != 200:
        pytest.skip(f'owner login {r.status_code}')
    yield s
    # cleanup: delete only the books this run created
    for bid in S['created']:
        r = s.post(f"{BASE}/api/admin/master/uploads/book/{bid}/delete", json={"confirm": "DELETE"})
        print('DELETE', bid, r.status_code, r.text[:160])


def new_book(owner, raw, title, edition):
    sha = hashlib.sha256(raw).hexdigest()
    r = owner.post(f"{BASE}/api/admin/books", json={'filename': f'{title}.pdf', 'title': title, 'sha256': sha, 'size': len(raw),
                                                   'rights_confirmed': True, 'section_id': 'neet-ug:mocks', 'edition': edition})
    assert r.status_code == 200, r.text[:300]
    b = d(r); S['created'].append(b['id'])
    return b, sha


# --- JRN-269 upload contract ---
def test_signed_out_401():
    assert requests.get(f"{BASE}/api/admin/books").status_code == 401
    body = {'filename': 'TEST.pdf', 'title': 'TEST', 'sha256': 'a'*64, 'size': 10, 'rights_confirmed': True, 'section_id': 'neet-ug:mocks'}
    assert requests.post(f"{BASE}/api/admin/books", json=body).status_code == 401


def test_chunk_size_bad_sha_missing_part(owner):
    raw = make('base')[0] + b'%TEST-iter391-a'
    b, sha = new_book(owner, raw, 'TEST_iter391 contract', 'TEST391a')
    assert b['chunk_size'] == 6291456
    assert b['state'] == 'uploading'
    r = owner.put(f"{BASE}/api/admin/books/{b['id']}/parts/0?sha256={'0'*64}", data=raw, headers={'Content-Type': 'application/octet-stream'})
    assert r.status_code == 422, r.text[:200]
    g = d(owner.get(f"{BASE}/api/admin/books/{b['id']}"))
    assert g['received_parts'] == []
    r = owner.post(f"{BASE}/api/admin/books/{b['id']}/complete")
    assert r.status_code == 409, r.text[:200]
    txt = json.dumps(g)
    assert 'source_path' not in txt and 'original.pdf' not in txt


# --- JRN-270/272 full read of a small TEST base book on preview ---
def test_base_book_read(owner):
    raw, truth = make('base')
    raw += b'%TEST-iter391-b'
    b, sha = new_book(owner, raw, 'TEST_iter391 base', 'TEST391b')
    r = owner.put(f"{BASE}/api/admin/books/{b['id']}/parts/0?sha256={hashlib.sha256(raw).hexdigest()}", data=raw, headers={'Content-Type': 'application/octet-stream'})
    assert r.status_code == 200, r.text[:200]
    r = owner.post(f"{BASE}/api/admin/books/{b['id']}/complete")
    assert r.status_code in (200, 202), r.text[:200]
    for _ in range(90):
        g = d(owner.get(f"{BASE}/api/admin/books/{b['id']}"))
        if g['state'] in ('ready', 'attention_needed', 'failed', 'published'):
            break
        time.sleep(2)
    print('STATE', g['state'], g.get('message'), 'rv', g.get('reader_version'))
    S['base'] = (b['id'], g, truth)
    assert g['state'] in ('ready', 'attention_needed'), g.get('message')
    assert g['reader_version'] == 7
    txt = json.dumps(g)
    assert 'source_path' not in txt and 'original.pdf' not in txt
    mocks = g.get('mocks') or []
    print('MOCKS', [(m.get('state'), m.get('question_count'), m.get('issues', [])[:2] if isinstance(m.get('issues'), list) else '') for m in mocks][:3])


def test_base_book_pages(owner):
    if 'base' not in S:
        pytest.skip('no base')
    bid = S['base'][0]
    pages, n = [], 1
    while True:
        r = owner.get(f"{BASE}/api/admin/books/{bid}/pages?page={n}")
        assert r.status_code == 200
        j = d(r); pages += j['items']
        if len(pages) >= j['total'] or not j['items']:
            break
        n += 1
    assert len(pages) == S['base'][2]['pages']
    cls = [p.get('classification') for p in pages]
    print('CLASSES', cls)
    assert 'answer_key' in cls and 'solutions' in cls and 'questions' in cls
    assert all((p.get('provenance') or {}).get('reader') for p in pages)


# --- publish hold + fixture regression ---
def test_publish_hold(owner):
    sets = d(owner.get(f"{BASE}/api/studio/sets"))
    items = sets.get('items', sets) if isinstance(sets, dict) else sets
    t = [x for x in items if str(x.get('title', '')).startswith('TEST iter390 neet')]
    assert t, 'no TEST studio set to reuse'
    r = owner.post(f"{BASE}/api/studio/sets/{t[0]['id']}/publish", json={})
    assert r.status_code == 503 and 'capability_held' in r.text
    assert owner.post(f"{BASE}/api/studio/sets", json={"title": "TEST_iter391 bad", "exam": "JEE Main"}).status_code == 422


def test_fixture_live_180():
    s = requests.Session()
    r = s.post(f"{BASE}/api/auth/phone", json={"phone": "6000000933", "pin": "4821"})
    assert r.status_code == 200
    r = s.get(f"{BASE}/api/sets/{FIX}")
    assert r.status_code == 200, r.text[:200]
    j = d(r); print('FIX', {k: j.get(k) for k in ('status', 'question_count', 'exam', 'state')})
    assert j['count'] == 180 and j['status'] == 'published' and j['exam'] == 'NEET UG'
