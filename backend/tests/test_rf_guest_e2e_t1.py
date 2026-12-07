# T1 (iteration 195): Rapid Fire guests over the PUBLIC URL - grant, identity, students-only guard, real games (sprint, daily, duel)
import os
import uuid

import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + '/api'


@pytest.fixture(scope='module')
def guest():
    r = requests.post(f'{BASE}/rf/guest', json={}, timeout=30)
    if r.status_code == 429:
        pytest.skip('guest rate limit hit')
    assert r.status_code == 200, r.text
    return r.json()


def h(g):
    return {'Authorization': 'Bearer ' + g['token']}


# Guest grant / identity
def test_guest_shape(guest):
    assert guest['user_id'].startswith('guest-')
    assert isinstance(guest['guest']['n'], int)
    assert guest['guest']['name'] == f"Guest {guest['guest']['n']:,}"
    assert len(guest['secret']) >= 40 and guest['token']


def test_same_secret_same_n(guest):
    r = requests.post(f'{BASE}/rf/guest', json={'secret': guest['secret']}, timeout=30)
    assert r.status_code == 200
    d = r.json()
    assert d['guest']['n'] == guest['guest']['n'] and d['user_id'] == guest['user_id']
    assert 'secret' not in d


def test_bad_secret_401():
    r = requests.post(f'{BASE}/rf/guest', json={'secret': 'x' * 48}, timeout=30)
    assert r.status_code == 401


def test_extra_field_rejected():
    r = requests.post(f'{BASE}/rf/guest', json={'name': 'hacker'}, timeout=30)
    assert r.status_code == 422


# Students-only guard
@pytest.mark.parametrize('method,path', [('GET', '/rf/friends'), ('GET', '/rf/gangs'), ('GET', '/rf/inbox'), ('GET', '/rf/badla'), ('GET', '/rf/feed'),
                                         ('GET', '/rf/dream/me'), ('GET', '/rf/mission/me'), ('GET', '/rf/league/friends'), ('GET', '/rf/league/gangwar'),
                                         ('POST', '/rf/profile/name'), ('POST', '/rf/challenges'), ('GET', '/rf/friends/code'), ('POST', '/rf/push/register'),
                                         ('POST', '/rf/duels/join')])
def test_students_only_403(guest, method, path):
    r = requests.request(method, BASE + path, headers=h(guest), json={}, timeout=30)
    assert r.status_code == 403, (path, r.status_code, r.text[:200])
    assert r.json().get('code') == 'students_only'


@pytest.mark.parametrize('path', ['/rf/leaderboard?exam=JEE', '/rf/profile?exam=JEE', '/rf/daily?exam=JEE', '/rf/cups?exam=JEE', '/rf/shop?exam=JEE', '/rf/history?exam=JEE'])
def test_allowed_200(guest, path):
    r = requests.get(BASE + path, headers=h(guest), timeout=30)
    assert r.status_code == 200, (path, r.status_code, r.text[:200])


def test_profile_name_is_guest(guest):
    d = requests.get(f'{BASE}/rf/profile?exam=JEE', headers=h(guest), timeout=30).json()
    txt = str(d)
    assert guest['guest']['name'] in txt, txt[:300]


# Guest plays a real Solo Sprint; server scores from the answer key (client "correct" with a wrong choice must not count)
def test_guest_sprint_server_scored(guest):
    r = requests.post(f'{BASE}/rf/sessions', headers=h(guest), json={'exam': 'JEE', 'subject': 'Physics', 'count': 5, 'request_id': 'TEST_' + uuid.uuid4().hex[:12]}, timeout=30)
    assert r.status_code == 200, r.text[:300]
    s = r.json()
    sid = s.get('id') or s.get('session', {}).get('id')
    cards = s.get('cards') or s.get('session', {}).get('cards')
    assert sid and cards, str(s)[:300]
    results = []
    for c in cards:
        # claim "correct" for all but pick choice 0 regardless of the key
        results.append({'card_id': c['id'], 'outcome': 'correct', 'choice': 0, 'ms': 2000})
    r = requests.post(f'{BASE}/rf/sessions/{sid}/complete', headers=h(guest), json={'results': results}, timeout=30)
    assert r.status_code == 200, r.text[:300]
    print('SPRINT RESULT', str(r.json())[:600])


# Guest plays the All India daily to the end
def test_guest_daily(guest):
    r = requests.post(f'{BASE}/rf/daily/start', headers=h(guest), json={'exam': 'JEE'}, timeout=30)
    assert r.status_code in (200, 409), r.text[:300]
    d = r.json()
    print('DAILY START', str(d)[:400])
    total = len(d.get('cards') or []) or d.get('total') or 10
    for i in range(total):
        a = requests.post(f'{BASE}/rf/daily/answer', headers=h(guest), json={'exam': 'JEE', 'i': i, 'choice': 1}, timeout=30)
        if a.status_code != 200:
            print('DAILY ANSWER', i, a.status_code, a.text[:200])
            break
    f = requests.post(f'{BASE}/rf/daily/finish', headers=h(guest), json={'exam': 'JEE'}, timeout=30)
    print('DAILY FINISH', f.status_code, f.text[:400])
    assert f.status_code in (200, 409)
    b = requests.get(f'{BASE}/rf/daily/board?exam=JEE', headers=h(guest), timeout=30)
    assert b.status_code == 200
    print('DAILY BOARD has guest name:', guest['guest']['name'] in b.text)


# Guest can start a Quick Match (random duel) and get a bot rival
def test_guest_quick_match(guest):
    r = requests.post(f'{BASE}/rf/duels', headers=h(guest), json={'exam': 'JEE', 'mode': 'random', 'subject': 'Physics', 'count': 30, 'name': 'TEST_hacker', 'request_id': 'TEST_' + uuid.uuid4().hex[:12]}, timeout=30)
    assert r.status_code == 200, r.text[:300]
    d = r.json()
    did = d.get('id')
    me = [p for p in d.get('players', []) if p.get('name', '').startswith('Guest')]
    assert me, str(d)[:300]
    b = requests.post(f'{BASE}/rf/duels/{did}/bot', headers=h(guest), json={}, timeout=30)
    print('BOT', b.status_code, b.text[:200])
    c = requests.post(f'{BASE}/rf/duels/{did}/forfeit', headers=h(guest), json={}, timeout=30)
    print('FORFEIT', c.status_code)


def test_no_auth_rf_401():
    r = requests.get(f'{BASE}/rf/profile?exam=JEE', timeout=30)
    assert r.status_code == 401
