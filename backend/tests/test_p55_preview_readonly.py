# Phase 55 preview read-only regression: public series days (placeholder), hub words, G5 fixture results/boards.
import os
import requests
import pytest

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL').rstrip('/')


def d(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) else j


def login(phone, pin):
    s = requests.Session()
    r = s.post(f'{BASE_URL}/api/auth/phone', json={'phone': phone, 'pin': pin})
    if r.status_code != 200:
        pytest.skip(f'login {phone} failed {r.status_code}')
    return s


# Series days (public, placeholder)
def test_days_placeholder():
    x = d(requests.get(f'{BASE_URL}/api/series/all-india-neet/days'))
    assert len(x['days']) == 50 and x['days'][0]['date'] == '2027-02-01' and x['days'][-1]['date'] == '2027-03-22'
    assert x['words']['dates'] == '1 Feb – 22 Mar 2027 (dates to be confirmed)'
    assert x['placeholder'] is True and x['last_start'] == '20:59'


def test_hub_matches_days():
    hub = d(requests.get(f'{BASE_URL}/api/series/all-india-neet'))
    days = d(requests.get(f'{BASE_URL}/api/series/all-india-neet/days'))
    assert [s['date'] for s in hub['slots']] == [x['date'] for x in days['days']]
    assert hub['words']['dates'] == days['words']['dates']


def test_editor_requires_owner():
    r = requests.put(f'{BASE_URL}/api/admin/master/series/all-india-neet-2026-27/dates', json={'dates': ['2027-02-01']})
    assert r.status_code in (401, 403)
    s = login('6000000933', '4821')
    r = s.put(f'{BASE_URL}/api/admin/master/series/all-india-neet-2026-27/dates', json={'dates': ['2027-02-01']})
    assert r.status_code in (401, 403)
    r = s.get(f'{BASE_URL}/api/admin/master/series/all-india-neet-2026-27/dates')
    assert r.status_code in (401, 403)


# G5 fixture: 9000054054 completed attempt latest 364 / original 356
def test_g5_9000054054_analysis():
    s = login('9000054054', '5454')
    r = s.get(f'{BASE_URL}/api/attempts/5f3f63cf-0d8c-44eb-990d-3de3bb10acce/analysis')
    assert r.status_code == 200
    txt = r.text
    print(txt[:600])
    assert '364' in txt and '356' in txt


def test_g5_9000054054_board():
    s = login('9000054054', '5454')
    r = s.get(f'{BASE_URL}/api/attempts/5f3f63cf-0d8c-44eb-990d-3de3bb10acce/leaderboard')
    assert r.status_code == 200
    print(r.text[:600])
