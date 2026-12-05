"""TEST-ONLY (T1, iteration 333): GET /api/my/tests kind_counts + kind=score200, against an ISOLATED bridge only
(tests/analysis_bridge196.py held by runners/t1_332_hold.sh on 127.0.0.1:8783, disposable DB). Never the preview DB.
Run: BRIDGE_OUT=/tmp/uibridge260 BRIDGE_PORT=8783 python -m pytest tests/test_my_tests_kinds_t1_333.py -v -p no:xdist
"""
import json
import os
import pytest
import requests

OUT = os.environ.get('BRIDGE_OUT', '/tmp/uibridge260')
API = 'http://127.0.0.1:' + os.environ.get('BRIDGE_PORT', '8783') + '/api/my/tests'
B = json.load(open(OUT + '/bridge.json'))
FIELDS = {'items', 'total', 'page', 'pages', 'counts', 'kind_counts', 'server_now'}


@pytest.fixture(scope='module')
def s():
    x = requests.Session(); x.cookies.update(B['hero']); return x


class _R:  # the API wraps bodies as {data, error, meta}; tests read the data part
    def __init__(self, r):
        self.status_code, self.text, self._r = r.status_code, r.text, r

    def json(self):
        b = self._r.json()
        return b['data'] if isinstance(b, dict) and set(b) == {'data', 'error', 'meta'} else b


def get(s, **p):
    return _R(s.get(API, params=p, timeout=30))


# kind_counts shape on the two history tabs
@pytest.mark.parametrize('tab', ['completed', 'progress'])
def test_kind_counts_shape(s, tab):
    r = get(s, tab=tab); assert r.status_code == 200, r.text
    d = r.json(); assert FIELDS <= set(d)
    kc = d['kind_counts']; assert isinstance(kc, dict) and 'all' in kc
    assert all(isinstance(v, int) for v in kc.values())
    assert kc['all'] == d['total']
    assert kc['all'] >= sum(v for k, v in kc.items() if k != 'all')
    print(tab, kc, d['counts'])


def test_saved_kind_counts_empty(s):
    d = get(s, tab='saved').json(); assert d['kind_counts'] == {}


def test_score200_accepted(s):
    r = get(s, tab='completed', kind='score200'); assert r.status_code == 200, r.text
    d = r.json(); assert all(i['test_kind'] == 'score200' for i in d['items'])
    assert d['total'] == d['kind_counts'].get('score200', 0)


@pytest.mark.parametrize('kind', ['bogus', 'all', 'SCORE200'])
def test_unknown_kind_422(s, kind):
    assert get(s, tab='completed', kind=kind).status_code == 422


# each kind: counts stay computed without the kind filter; total equals its count
def test_kind_filter_matches_count(s):
    base = get(s, tab='completed').json()['kind_counts']
    for k, n in base.items():
        if k == 'all':
            continue
        r = get(s, tab='completed', kind=k)
        assert r.status_code == 200, f'kind_counts reports {k!r} but kind={k} is rejected: {r.status_code} {r.text[:120]}'
        d = r.json()
        assert d['total'] == n and all(i['test_kind'] == k for i in d['items'])
        assert d['kind_counts'] == base


def test_kind_counts_follow_other_filters(s):
    d = get(s, tab='completed', q='zzz_no_such_title_zzz').json()
    assert d['total'] == 0 and d['kind_counts'] == {'all': 0}
    d = get(s, tab='completed', exam='BITSAT').json(); assert d['kind_counts']['all'] == d['total']
    d = get(s, tab='completed', status='completed').json(); assert d['kind_counts']['all'] == d['total']


def test_unauthenticated(s):
    assert requests.get(API, params={'tab': 'completed'}, timeout=30).status_code == 401


def test_other_validation_unchanged(s):
    assert get(s, tab='completed', exam='NEET').status_code == 422
    assert get(s, tab='progress', status='expired').status_code == 422
