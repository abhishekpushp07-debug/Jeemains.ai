# Phase 37 preview checks (TEST data only, removed via Library archive+delete): key import API, PYQ warnings, paste holds,
# NEET 2027 one paper, PYQ catalogue by year, routes count. Run: pytest tests/test_p37_preview.py -v -p no:xdist
import os, json, pytest, requests
from pathlib import Path


def _env(path, key):
    for line in Path(path).read_text().splitlines():
        if line.startswith(key + '='):
            return line.split('=', 1)[1].strip().strip('"')


BASE = (os.environ.get('REACT_APP_BACKEND_URL') or _env('/app/frontend/.env', 'REACT_APP_BACKEND_URL')).rstrip('/')
CREATED = [x for x in os.environ.get('P37_LEFTOVER', '').split(',') if x]


def J(r):
    j = r.json()
    return j['data'] if isinstance(j, dict) and 'data' in j and 'meta' in j else j


@pytest.fixture(scope='module')
def own():
    s = requests.Session()
    r = s.post(f'{BASE}/api/auth/login', json={'email': _env('/app/backend/.env', 'ADMIN_EMAIL'), 'password': _env('/app/backend/.env', 'ADMIN_PASSWORD')})
    if r.status_code != 200:
        pytest.skip(f'owner login {r.status_code}')
    yield s
    if CREATED:
        a = s.post(f'{BASE}/api/admin/library/archive', json={'ids': CREATED, 'reason': 'TEST cleanup p37'})
        d = s.post(f'{BASE}/api/admin/library/delete', json={'ids': CREATED, 'confirm': 'DELETE'})
        print('CLEANUP', a.status_code, a.text[:120], d.status_code, d.text[:120])


@pytest.fixture(scope='module')
def stu():
    s = requests.Session()
    r = s.post(f'{BASE}/api/auth/phone', json={'phone': '6000000933', 'pin': '4821'})
    if r.status_code != 200:
        pytest.skip(f'student login {r.status_code}')
    return s


def mk(own, sid, **body):
    r = own.post(f'{BASE}/api/admin/master/types/{sid}/written', json=body)
    if r.status_code == 200:
        CREATED.append(J(r)['id'])
    return r


def paper_text(n=4):
    out = []
    for i in range(1, n + 1):
        out += [f'{i}. TEST p37 preview Botany question {i}?', '(A) one', '(B) two', '(C) three', '(D) four', f"Answer: {'ABCD'[i % 4]}"]
    return '\n'.join(out)


def test_routes(own):
    j = J(own.get(f'{BASE}/api/openapi.json'))
    ops = sum(1 for p in j['paths'].values() for m in p if m in ('get', 'post', 'put', 'patch', 'delete'))
    print('paths', len(j['paths']), 'ops', ops)
    assert len(j['paths']) == 495 and ops == 538
    assert '/api/admin/master/written/{id}/key-import' in j['paths'] and '/api/admin/master/written/{id}/key-import/decide' in j['paths']


def test_openapi_signed_out():
    assert requests.get(f'{BASE}/api/openapi.json').status_code == 401


def test_pyq_warnings_and_key_import(own):
    r1 = mk(own, 'neet-ug:pyq', title='TEST p37 preview PYQ 1991', year=1991)
    assert r1.status_code == 200 and J(r1)['warnings'] == [], r1.text
    r2 = mk(own, 'neet-ug:pyq', title='TEST p37 preview PYQ 1991', year=1991)
    kinds = {w['kind'] for w in J(r2).get('warnings', [])}
    assert r2.status_code == 200 and kinds == {'one_a_year', 'duplicate'}, r2.text
    pid = J(r1)['id']
    p = own.post(f'{BASE}/api/admin/master/written/{pid}/paste', json={'text': paper_text(4), 'subject': 'Botany'})
    assert p.status_code == 200, p.text
    # printed keys: 1 B, 2 C, 3 D, 4 A ; import: agree 1, differ 2, E on 3, numeric on 4
    r = own.post(f'{BASE}/api/admin/master/written/{pid}/key-import', json={'text': '1, B\n2, A\n3, E\n4. (1)'})
    rep = J(r)
    print(json.dumps(rep)[:600])
    assert r.status_code == 200 and rep['same'] == 1 and rep['filled'] == []
    assert [(m['number'], m['printed'], m['imported']) for m in rep['mismatches']] == [(2, 'C', 'A')]
    rej = {x.get('number'): x['reason'] for x in rep['rejected']}
    assert "Key 'E' is not A–D" in rej[3]
    w = J(own.get(f'{BASE}/api/admin/master/written/{pid}'))
    assert [q['answer'] for q in w['questions']][:2] == ['B', 'C'], 'auto-picked!'
    bad = own.post(f'{BASE}/api/admin/master/written/{pid}/key-import/decide', json={'choices': [{'number': 1, 'use': 'imported'}]})
    assert bad.status_code == 422, bad.text
    junk = own.post(f'{BASE}/api/admin/master/written/{pid}/key-import/decide', json={'choices': [{'number': 2, 'use': 'other'}]})
    assert junk.status_code == 422
    dup = own.post(f'{BASE}/api/admin/master/written/{pid}/key-import/decide', json={'choices': [{'number': 2, 'use': 'printed'}, {'number': 2, 'use': 'imported'}]})
    print('duplicate choice', dup.status_code, dup.text[:200])
    assert dup.status_code in (409, 422), f'duplicate choice -> {dup.status_code}'


def test_decide_imported(own):
    r = mk(own, 'neet-ug:mocks', title='TEST p37 preview mock key')
    wid = J(r)['id']
    own.post(f'{BASE}/api/admin/master/written/{wid}/paste', json={'text': paper_text(2), 'subject': 'Botany'})
    rep = J(own.post(f'{BASE}/api/admin/master/written/{wid}/key-import', json={'text': '1, D\n2, C'}))
    assert [m['number'] for m in rep['mismatches']] == [1]
    d = own.post(f'{BASE}/api/admin/master/written/{wid}/key-import/decide', json={'choices': [{'number': 1, 'use': 'imported'}]})
    assert d.status_code == 200 and J(d)['mismatches'] == []
    w = J(own.get(f'{BASE}/api/admin/master/written/{wid}'))
    assert w['questions'][0]['answer'] == 'D'
    again = own.post(f'{BASE}/api/admin/master/written/{wid}/key-import/decide', json={'choices': [{'number': 1, 'use': 'printed'}]})
    assert again.status_code == 422


def test_paste_holds(own):
    r = mk(own, 'neet-ug:mocks', title='TEST p37 preview paste holds')
    wid = J(r)['id']
    txt = ('1. TEST two sets?\n(A) a\n(B) b\n(C) c\n(D) d\n(A) a2\n(B) b2\nAnswer: A\n'
           '2. TEST three only?\n(A) a\n(B) b\n(C) c\nAnswer: B')
    p = own.post(f'{BASE}/api/admin/master/written/{wid}/paste', json={'text': txt, 'subject': 'Botany'})
    assert p.status_code == 200, p.text
    qs = J(own.get(f'{BASE}/api/admin/master/written/{wid}'))['questions']
    flags = [q.get('flag') for q in qs]
    print(flags)
    assert flags[0].startswith('Two sets of options') and 'four options' in flags[1]


def test_live_key_import_409(own):
    fx = own.post(f'{BASE}/api/admin/master/written/TEST_NEET_FIXTURE_MOCK_1/key-import', json={'text': '1, A'})
    print('fixture key-import', fx.status_code, fx.text[:200])
    assert fx.status_code in (404, 409)
    if fx.status_code == 409:
        assert 'Key sudhaaro' in fx.text


def test_neet2027(own, stu):
    ap = stu.get(f'{BASE}/api/attempt-papers/neet-2027')
    sp = stu.get(f'{BASE}/api/shift-papers')
    print('attempt-papers', ap.status_code, ap.text[:300]); print('shift-papers', sp.status_code, sp.text[:300])
    assert ap.status_code == 200 and sp.status_code == 200
    assert 'shift' not in json.dumps(J(ap)).lower() or J(ap).get('total') == 0
    r = mk(own, 'neet-ug:neet-2027', title='TEST p37 preview 2027', exam_date='2027-05-02', shift=1, origin='nta')
    print('2027 create', r.status_code, r.text[:300])
    assert r.status_code in (200, 409)
    if r.status_code == 200:
        r2 = mk(own, 'neet-ug:neet-2027', title='TEST p37 preview 2027 two', exam_date='2027-05-03', shift=1, origin='memory')
        assert r2.status_code == 409 and 'ek hi paper aata hai' in r2.text
        bk = own.post(f'{BASE}/api/admin/books', json={'filename': 'p.pdf', 'title': 'TEST p37 2027 pdf', 'sha256': 'b' * 64, 'size': 1000, 'rights_confirmed': True,
                                                       'section_id': 'neet-ug:neet-2027', 'paper': {'date': '2027-05-04', 'shift': 1, 'origin': 'memory'}})
        print('pdf', bk.status_code, bk.text[:200])
        assert bk.status_code == 409 and 'ek hi paper aata hai' in bk.text
        d = J(own.get(f"{BASE}/api/admin/master/written/{J(r)['id']}"))
        assert 'Shift' not in (d.get('display_title') or '') and 'Shift' not in d.get('title', '')


def test_catalogue(stu):
    c = J(stu.get(f'{BASE}/api/exam-navigation/neet-ug/catalogue', params={'section': 'pyq'}))
    ys = [i.get('pyq_year') for i in c['items']]
    print('years', c.get('years'), ys)
    assert 'years' in c and ys == sorted(ys, reverse=True)
    f = J(stu.get(f'{BASE}/api/exam-navigation/neet-ug/catalogue', params={'section': 'pyq', 'year': 2025}))
    assert all(i.get('pyq_year') == 2025 for i in f['items'])
    assert stu.get(f'{BASE}/api/exam-navigation/neet-ug/catalogue', params={'section': 'pyq', 'year': 1800}).status_code == 422
    m = J(stu.get(f'{BASE}/api/exam-navigation/neet-ug/catalogue', params={'section': 'mocks'}))
    fx = [i for i in m['items'] if i['id'] == 'TEST_NEET_FIXTURE_MOCK_1']
    assert fx, 'fixture not Live in mocks'
    print('fixture', {k: fx[0].get(k) for k in ('question_count', 'questions', 'status')})
