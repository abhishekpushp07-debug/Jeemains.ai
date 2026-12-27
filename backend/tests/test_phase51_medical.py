# Phase 51: medical names (no backtick), Updates section (NEET/MCC + state quota), new imports, engineering untouched
import os, re, json, sys
sys.path.insert(0, "/app/backend")  # features.* imports work from any cwd
import pytest, requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE = 'http://localhost:8001/api'  # P116 triage (env): its bulk loop (hundreds of GETs) tripped the public edge's bot check / 429 in parallel runs; same server


@pytest.fixture(scope='module')
def med_index():
    r = requests.get(f'{BASE}/colleges/index', params={'stream': 'medical'}, timeout=30)
    assert r.status_code == 200
    return r.json()['colleges']


def get(cid):
    r = requests.get(f'{BASE}/colleges/{cid}', timeout=30)
    assert r.status_code == 200, cid
    return r.json()


def updates_tabs(d):
    s = next((s for s in d.get('stories', []) if s['key'] == 'updates'), None)
    if not s or s.get('status') != 'published':
        return None
    data = s.get('data') or {}
    return data.get('presented') or data.get('tabs') or s.get('tabs') or []


# Names
def test_no_backtick_in_medical_index(med_index):
    bad = [c['id'] for c in med_index if '`' in c['name'] or '`' in c['short']]
    assert not bad, bad


def test_kgmu_and_soa_curly(med_index):
    by = {c['id']: c for c in med_index}
    assert by['king-george-s-medical-university-lucknow']['name'] == 'King George’s Medical University'
    assert by['siksha-o-anusandhan-bhubaneswar-medical']['short'] == 'Siksha ‘O’ Anusandhan'
    d = get('king-george-s-medical-university-lucknow')
    assert '`' not in d['name'] + d['short']
    assert '`' not in json.dumps(d.get('medical'), ensure_ascii=False)


# Updates section (medical only)
def test_every_medical_has_updates_with_nta_mcc(med_index):
    # Phase 51 rule (iteration_65): Updates only for a college tied to the MCC dataset that has a section of its own
    from features.rank.neet import rows_for_college as neet_for
    missing, extra = [], []
    for c in med_index:
        if c['id'] == 'test-medical' or not c.get('has_content'):
            continue
        d = get(c['id'])
        up = next((s for s in d['stories'] if s['key'] == 'updates' and s['status'] == 'published'), None)
        own = any(s['status'] == 'published' and s['key'] not in ('updates', 'admission') for s in d['stories'])
        from features.rank.neet import copy as tpl
        own_page = tpl().get('own_admissions', {}).get(c['id'])
        mcc = bool(neet_for(c['id']))
        state_url = tpl()['state_quota']['links'].get(d.get('state') or '')
        want = own and (mcc or bool(own_page) or bool(state_url))  # Phase 52: non-MCC: NTA + own admissions page and/or state counselling
        txt = json.dumps(up or {}, ensure_ascii=False)
        if want and ('neet.nta.nic.in' not in txt or ('mcc.nic.in' not in txt if mcc else (own_page or {}).get('url', state_url) not in txt)):
            missing.append(c['id'])
        if up and not want:
            extra.append(c['id'])
    assert not missing and not extra, (missing, extra)


def test_new_imports_open(med_index):
    ids = [c['id'] for c in med_index]
    assert 'christian-medical-college-vellore' in ids
    assert any(i.startswith('institute-of-post-graduate-medical-education') for i in ids)
    for cid in ['christian-medical-college-vellore', 'institute-of-post-graduate-medical-education-and-research-ko']:
        d = get(cid)
        assert d['stream'] == 'medical'
        assert any(s['key'] == 'admission' for s in d['stories'])


# Engineering untouched
def test_engineering_no_medical_parts():
    d = get('iiit-trichy')  # Phase 56/57: 1-50 are engineering v2 (Updates published, JoSAA / JEE links); IIIT Trichy is outside 1-50
    assert d.get('stream') != 'medical'
    assert 'medical' not in d and 'medical' not in get('iit-delhi')
    # a non-pilot engineering college keeps its pre-existing "coming soon" Updates ring; no NEET/MCC content on it
    up = next((s for s in d.get('stories', []) if s['key'] == 'updates'), None)
    if up:
        assert up['status'] == 'coming soon'
        t = json.dumps(up).lower()
        assert 'neet' not in t and 'mcc.nic.in' not in t
