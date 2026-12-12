"""T1 iteration 205: RETEST of NEET scope leaks (iteration 204).
Turns the PREVIEW server's neet on (logged by 'qa-preview testing agent'), approves Biology|Plant Kingdom only, checks
/api/rf/cards, /api/rf/bank(+part), /api/rf/sessions/offline, /api/rf/leaderboard, then sets everything back (never deletes).

    cd /app/backend && python3 -m pytest -n 0 tests/test_t1_wc205_neet_scope.py -v
"""
import gzip
import json
import os
import time
import uuid
from datetime import datetime, timezone

import pytest
import requests

from _guest_maker import post_guest
from dotenv import dotenv_values, load_dotenv
from pymongo import MongoClient
import sys
sys.path.insert(0, '/app/backend')
import wc_neet  # noqa: E402  (the 84 NEET chapters)

load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
BENV = dotenv_values('/app/backend/.env')
DB = MongoClient(BENV['MONGO_URL'])[BENV['DB_NAME']]
BY = 'qa-preview testing agent'
WC = {'X-WC-Build': '1', 'X-WC-Type': 'neet.12'}
def held_now():
    """The server's held set (wc_neet.held): the reviewed list, the checks' findings, then the holds and releases kept
    in wc_card_holds (Part 2; the one-time repair releases cards there)."""
    out = set(wc_neet.HELD) | set(wc_neet.FINDING_HOLDS)
    for h in DB.wc_card_holds.find({}, {'held': 1}):
        (out.add if h.get('held') else out.discard)(h['_id'])
    return out


def factory_waiting():
    """V8 card factory cards not dealt now (wc_factory.waiting): batch not approved, source off, or not in the latest
    release (factory_out); and the older twins of the sourced cards that are dealt."""
    approved = {b['_id'] for b in DB.wc_factory_batches.find({'approved': True}, {'_id': 1})}
    off = set((DB.wc_settings.find_one({'_id': 'factory_sources'}) or {}).get('off') or [])
    out, live = set(), []
    for c in DB.rf_cards.find({'batch': {'$exists': True}}, {'_id': 0, 'id': 1, 'batch': 1, 'source.id': 1, 'factory_out': 1}):
        if c['batch'] in approved and (c.get('source') or {}).get('id') not in off and not c.get('factory_out'):
            live.append(c['id'])
        else:
            out.add(c['id'])
    out |= {c['id'] for c in DB.rf_cards.find({'twin_of': {'$in': live}}, {'_id': 0, 'id': 1})}
    return out


HELD = held_now() | factory_waiting()
PK = ('Biology', 'Plant Kingdom')
WAIT = 36
STATE = {}


def switch(on):
    DB.wc_settings.update_one({'_id': 'switches'}, {'$set': {'neet': on}}, upsert=True)
    DB.wc_switch_log.insert_one({'changes': {'neet': on}, 'at': datetime.now(timezone.utc), 'by': BY})


def approve(on):
    """on: only Plant Kingdom open (every other NEET chapter closed); off: every chapter closed."""
    now = datetime.now(timezone.utc)
    for s, chs in wc_neet.ORDER.items():
        for ch in chs:
            DB.wc_neet_chapters.update_one({'_id': f'{s}|{ch}'}, {'$set': {'subject': s, 'chapter': ch, 'on': on and (s, ch) == PK, 'by': BY, 'at': now}}, upsert=True)
    DB.wc_neet_chapter_log.insert_one({'changes': [{'subject': PK[0], 'chapter': PK[1], 'on': on}, 'every other chapter closed'], 'by': BY, 'at': now})


def reopen_all():
    """Every NEET chapter open again: the owner's default (11 Dec 2026, everything on)."""
    now = datetime.now(timezone.utc)
    for s, chs in wc_neet.ORDER.items():
        for ch in chs:
            DB.wc_neet_chapters.update_one({'_id': f'{s}|{ch}'}, {'$set': {'subject': s, 'chapter': ch, 'on': True, 'by': BY, 'at': now}}, upsert=True)
    DB.wc_neet_chapter_log.insert_one({'changes': 'every chapter open (default)', 'by': BY, 'at': now})


@pytest.fixture(scope='module')
def auth():
    g = post_guest(BASE_URL).json()
    return {'Authorization': 'Bearer ' + g['token'], 'X-RF-User': g['user_id']}


def cards(params, auth, wc=True):
    return requests.get(BASE_URL + '/api/rf/cards', params=params, headers={**auth, **(WC if wc else {})}, timeout=60)


def all_cards(params, auth):
    out, page = [], 1
    while True:
        r = cards({**params, 'page': page, 'limit': 200}, auth)
        assert r.status_code == 200, r.text
        d = r.json()
        out += d['items']
        if page >= d['pages']:
            return d['total'], out
        page += 1


# --- Phase 0: neet off (set for this phase; the owner's default is on) ---
def test_00_off_gates(auth):
    switch(False)
    STATE['on'] = True  # put back on at the end
    time.sleep(WAIT)
    assert cards({'exam': 'NEET'}, auth).status_code == 410
    assert requests.get(BASE_URL + '/api/rf/leaderboard', params={'exam': 'NEET'}, headers={**auth, **WC}).status_code == 410
    j = cards({'exam': 'JEE', 'limit': 50}, auth)
    assert j.status_code == 200 and j.json()['total'] == 16158
    assert all('answer' not in c and 'explain' not in c for c in j.json()['items'])
    assert requests.get(BASE_URL + '/api/rf/leaderboard', params={'exam': 'JEE'}, headers=auth).status_code == 200


# --- Phase A: neet on, 0 chapters open ---
def test_10_neet_on_zero_approved(auth):
    switch(True)
    approve(False)
    STATE['on'] = True
    STATE['pk'] = True  # reopen every chapter at the end
    time.sleep(WAIT)
    for p in ({'exam': 'NEET'}, {'exam': 'NEET', 'subject': 'Biology'}, {'exam': 'NEET', 'subject': 'Botany'},
              {'exam': 'NEET', 'subject': 'Zoology'}, {'exam': 'NEET', 'subject': 'Physics'}, {'subject': 'Biology'}):
        r = cards(p, auth)
        assert r.status_code == 200, (p, r.text)
        assert r.json()['total'] == 0 and r.json()['items'] == [], (p, r.json()['total'])


def test_11_leaderboard_on(auth):
    r = requests.get(BASE_URL + '/api/rf/leaderboard', params={'exam': 'NEET'}, headers={**auth, **WC})
    assert r.status_code == 200, r.text
    assert requests.get(BASE_URL + '/api/rf/leaderboard', params={'exam': 'JEE'}, headers=auth).status_code == 200


def test_12_bank_zero(auth):
    r = requests.get(BASE_URL + '/api/rf/bank', params={'exam': 'NEET'}, headers={**auth, **WC})
    assert r.status_code == 200, r.text
    assert r.json()['parts'] == [], r.json()['parts']


def test_13_offline_zero_404(auth):
    some = [c['id'] for c in DB.rf_cards.find({'exam': 'NEET', 'subject': 'Biology', 'chapter': 'Plant Kingdom', 'id': {'$nin': list(HELD)}}, {'id': 1}).limit(3)]
    body = {'request_id': 'TEST_' + uuid.uuid4().hex[:20], 'exam': 'NEET', 'card_ids': some, 'results': [{'card_id': i, 'outcome': 'skipped'} for i in some]}
    r = requests.post(BASE_URL + '/api/rf/sessions/offline', json=body, headers={**auth, **WC})
    assert r.status_code == 404 and 'no longer in the bank' in r.text, (r.status_code, r.text)


# --- Phase B: only Biology|Plant Kingdom approved ---
def test_20_cards_only_plant_kingdom(auth):
    approve(True)
    STATE['pk'] = True
    time.sleep(WAIT)
    expect = {c['id'] for c in DB.rf_cards.find({'exam': 'NEET', 'subject': 'Biology', 'chapter': 'Plant Kingdom', 'retired': {'$ne': True}}, {'id': 1})} - HELD
    total, items = all_cards({'exam': 'NEET'}, auth)
    STATE['pk_ids'] = expect
    assert total == len(expect) == len(items), (total, len(expect), len(items))
    assert {c['id'] for c in items} == expect
    assert all(c['subject'] == 'Biology' and c['chapter'] == 'Plant Kingdom' for c in items)
    assert all('answer' not in c and 'explain' not in c and 'formula' not in c for c in items)
    assert not ({c['id'] for c in items} & HELD)


@pytest.mark.parametrize('subject,expect_pk', [('Biology', True), ('Botany', True), ('Zoology', False), ('Physics', False), ('Chemistry', False)])
def test_21_subject_filters(auth, subject, expect_pk):
    total, items = all_cards({'exam': 'NEET', 'subject': subject}, auth)
    if expect_pk:
        assert {c['id'] for c in items} == STATE['pk_ids'], (subject, total)
    else:
        assert total == 0 and items == [], (subject, total)


def test_22_unapproved_chapter_filter(auth):
    for ch in ('Animal Kingdom', 'Kinematics'):
        r = cards({'exam': 'NEET', 'chapter': ch}, auth)
        assert r.status_code == 200 and r.json()['total'] == 0, (ch, r.json()['total'])


def test_23_bank_only_plant_kingdom(auth):
    deadline = time.time() + 75  # bank re-checks every 60 s
    while True:
        r = requests.get(BASE_URL + '/api/rf/bank', params={'exam': 'NEET'}, headers={**auth, **WC})
        parts = r.json()['parts']
        if parts or time.time() > deadline:
            break
        time.sleep(10)
    assert [p['subject'] for p in parts] == ['Biology'], parts
    p = parts[0]
    # offline: a V8 picture card needs the network (left out); a text card with a context picture stays, as its text
    pics = {c['id'] for c in DB.rf_cards.find({'id': {'$in': sorted(STATE['pk_ids'])}, 'diagram.kind': 'picture', 'diagram.context': {'$ne': True}}, {'_id': 0, 'id': 1})}
    STATE['pk_ids'] = STATE['pk_ids'] - pics
    assert p['cards'] == len(STATE['pk_ids'])
    assert {c['name'] for c in p['chapters'] if c['count']} == {'Plant Kingdom'}
    raw = requests.get(BASE_URL + '/api/rf/bank/part', params={'exam': 'NEET', 'subject': 'Biology', 'h': p['hash']}, headers={**auth, **WC})
    assert raw.status_code == 200
    try:
        body = json.loads(raw.content)
    except Exception:
        body = json.loads(gzip.decompress(raw.content))
    ids = {c['id'] for c in body['cards']}
    assert ids == STATE['pk_ids'] and not (ids & HELD)
    assert {c['chapter'] for c in body['cards']} == {'Plant Kingdom'}


def test_24_offline_filters_unapproved_and_held(auth):
    good = sorted(STATE['pk_ids'])[:2]
    held_pk = [c['id'] for c in DB.rf_cards.find({'id': {'$in': list(HELD)}, 'chapter': 'Plant Kingdom'}, {'id': 1}).limit(3)]  # a few: a round sends at most 100
    ak = [c['id'] for c in DB.rf_cards.find({'exam': 'NEET', 'chapter': 'Animal Kingdom', 'id': {'$nin': list(HELD)}}, {'id': 1}).limit(2)]
    ids = good + held_pk + ak
    body = {'request_id': 'TEST_' + uuid.uuid4().hex[:20], 'exam': 'NEET', 'card_ids': ids, 'results': [{'card_id': i, 'outcome': 'skipped'} for i in ids]}
    r = requests.post(BASE_URL + '/api/rf/sessions/offline', json=body, headers={**auth, **WC})
    assert r.status_code == 200, r.text
    s = DB.rf_sessions.find_one({'request_id': body['request_id']}, {'_id': 0, 'card_ids': 1, 'exam': 1})
    assert s and s['card_ids'] == good, s
    only_bad = held_pk + ak
    body2 = {'request_id': 'TEST_' + uuid.uuid4().hex[:20], 'exam': 'NEET', 'card_ids': only_bad, 'results': [{'card_id': i, 'outcome': 'skipped'} for i in only_bad]}
    r2 = requests.post(BASE_URL + '/api/rf/sessions/offline', json=body2, headers={**auth, **WC})
    assert r2.status_code == 404 and 'no longer in the bank' in r2.text, r2.text


def test_25_daily_deck_respects_approvals(auth):
    """Today's NEET All India Rapid deck (rf_daily, kept once dealt) must hold only approved, non-held chapters."""
    import sys
    sys.path.insert(0, '/app/backend')
    from daily import ist_day  # noqa
    # An unplayed NEET day is dealt again (in place) the next time it is asked for, as the lobby asks (daily.deal).
    requests.get(BASE_URL + '/api/rf/daily', params={'exam': 'NEET'}, headers={**auth, **WC}, timeout=30)
    d = DB.rf_daily.find_one({'_id': f'NEET:{ist_day()}'})
    if not d:
        pytest.skip('no NEET daily dealt today')
    if DB.rf_daily_plays.find_one({'exam': 'NEET', 'day': ist_day()}, {'_id': 1}):
        # daily.deal: a day keeps the deck it was first played with (every student plays the same cards)
        pytest.skip("today's NEET daily has been played: it keeps its deck")
    got = {(c['subject'], c['chapter']) for c in DB.rf_cards.find({'id': {'$in': d['card_ids']}}, {'subject': 1, 'chapter': 1})}
    assert not (set(d['card_ids']) & HELD)
    assert got <= {PK}, f'daily deck has unapproved chapters: {sorted(got - {PK})}'


# --- Phase C: back to the owner's default (NEET on, every chapter open) ---
def test_90_back_off(auth):
    reopen_all()
    STATE['pk'] = False
    switch(True)
    STATE['on'] = False
    time.sleep(WAIT)
    r = cards({'exam': 'NEET'}, auth)
    assert r.status_code == 200 and r.json()['total'] > 0
    assert requests.get(BASE_URL + '/api/rf/leaderboard', params={'exam': 'NEET'}, headers={**auth, **WC}).status_code == 200
    assert requests.get(BASE_URL + '/api/rf/leaderboard', params={'exam': 'JEE'}, headers=auth).status_code == 200


@pytest.fixture(scope='module', autouse=True)
def restore():
    yield
    if STATE.get('pk'):
        reopen_all()
    if STATE.get('on'):
        switch(True)
