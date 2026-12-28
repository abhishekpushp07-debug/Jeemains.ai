# T1 iteration 111: Phase 127 (MH later rounds, West Bengal, Gujarat) state-quota API checks (preview /tmp marker ON)
import gzip
import json
import os
import re

import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + '/api/rank/neet/state'
DATA = '/app/backend/data/rank/neet_state'


def get(**p):
    r = requests.get(BASE, params=p, timeout=30)
    assert r.status_code == 200, r.text
    return r.json()


def gz_size(**p):
    r = requests.get(BASE, params=p, timeout=30)
    return len(gzip.compress(r.content))


# JRN-12701: MH round switch + default + BDS-only strays
def test_mh_rounds_mbbs():
    d = get(state='MH', course='MBBS')
    labels = [r['label'] for r in d['rounds']]
    assert labels == ['CAP Round 1', 'CAP Round 2', 'CAP Round 3', 'Stray Round 1', 'Stray Round 2 (Govt.)', 'Stray Round 3 (Govt.)'], labels
    fr = next(r for r in d['rounds'] if r['key'] == d['final_round'])
    assert fr['label'] == 'Stray Round 1'
    assert {r[4] for r in d['rows']} == {d['final_round']}


def test_mh_bds_has_special_strays():
    d = get(state='MH', course='BDS')
    labels = [r['label'] for r in d['rounds']]
    assert [l for l in labels if 'BDS Special' in l] == ['BDS Special Stray 1', 'BDS Special Stray 2', 'BDS Special Stray 3'], labels


# JRN-12701: CAP R1 equal to the previous phase file
def test_mh_r1_equal_previous_phase():
    old = json.loads(gzip.open(f'{DATA}/MH.json.gz', 'rt').read())
    want = sorted(tuple(r) for r in old['rows'] if r[1] == 'MBBS' and r[3] == 'OPEN' and r[4] == 'R1')
    d = get(state='MH', course='MBBS', category='OPEN', round='R1')
    got = sorted(tuple(r) for r in d['rows'])
    assert got == want and len(got) > 0
    d2 = get(state='MH', course='MBBS', category='OPEN')
    assert sorted(tuple(r) for r in d2['rows'] if r[4] == 'R1') == want
    for k in {r[0] for r in got}:
        assert d['colleges'][k] == old['colleges'][k]


# JRN-12702: WB rounds/default/labels
def test_wb_on_and_labels():
    d = get(state='WB', course='MBBS')
    assert [r['label'] for r in d['rounds']] == ['Round 1', 'Round 2', 'Round 3']
    assert d['final_round'] == 'R3' and d['close_label'] == 'Last rank allotted'
    for r in d['rounds']:
        n = r['label'].split()[-1]
        assert r['line'] == f'Last rank allotted · Round {n} · official allotment list'
        assert r['title'] == f'WBMCC · Round {n} · 2025 · Provisional Seat Allotment Result'
    assert set(d['quotas']) == {'State Quota', 'Private Management Quota', 'NRI Quota'}
    assert 'UR' in d['categories'] and 'OBC-A (Non-Creamy Layer)' in d['categories']
    assert d['domicile']['text'] == '' and d['domicile']['source'].startswith('https://wbmcc.nic.in')


# JRN-12703: empty combination -> not published, never a number
def test_wb_empty_category_and_round():
    d = get(state='WB', course='MBBS', category='ST PwD')  # not a WBMCC seat type at all -> not_published + link
    assert d['status'] == 'not_published' and d['link'].startswith('https://')
    d = get(state='WB', course='BDS', category='SC PwD')  # a WB seat type with no BDS seats -> ok + rows [] (per-round Not published in the UI)
    assert d['status'] == 'ok' and d['rows'] == [] and 'SC PwD' not in d['categories']
    d = get(state='WB', course='MBBS', round='R9')
    assert d['status'] == 'not_published'


# JRN-12704: Gujarat not published with Last Rank reason
def test_gj_not_published():
    m = requests.get(BASE + '/meta', timeout=30).json()
    g = next(s for s in m['states'] if s['code'] == 'GJ')
    assert g['on'] is False and 'Last Rank' in g['reason'] and g['link'].startswith('https://www.medadmgujarat.org')
    d = get(state='GJ', course='MBBS')
    assert d['status'] == 'andaza' and d['andaza'] and d['note']  # P130/130b (JRN-13051/13052/13056 supersede): RJ ON from its board site, UP/GJ/KA = labelled andaza


# JRN-12706: every row's round carries line/title; privacy
@pytest.mark.parametrize('state', ['WB', 'MH'])
@pytest.mark.parametrize('rnd', [None, 'R1', 'R2', 'R3'])
def test_rows_source_and_privacy(state, rnd):
    p = dict(state=state, course='MBBS')
    if rnd:
        p['round'] = rnd
    d = get(**p)
    assert d['status'] == 'ok' and d['rows']
    rk = {r['key']: r for r in d['rounds']}
    for row in d['rows']:
        assert len(row) == 8
        assert rk[row[4]].get('title')  # MH R1 has no 'line' (reported)
    blob = json.dumps(d['rows']) + json.dumps(d['colleges'])
    assert not re.search(r'\d{9,}', blob)


# JRN-12708: size budget
@pytest.mark.parametrize('p', [dict(state='MH', course='MBBS'), dict(state='MH', course='MBBS', category='OPEN'), dict(state='WB', course='MBBS'), dict(state='MH', course='BDS')])
def test_size_budget(p):
    assert gz_size(**p) <= 60_000
