"""T1 (Witcircle v6 Part 3 + held-card repair fix-2026-12-11), on the PREVIEW server (public URL).
DB read-only checks of the one-time repair, decks never dealing still-held / retired cards, repaired cards served with
corrected content, /api/rf/cards 200, owner review locked, old-app JEE regression. Writes: guest passes + sprint sessions.
    cd /app/backend && python3 -m pytest -n 0 tests/test_t1_wc_v6p3_repair.py -v
"""
import asyncio
import gzip
import json
import os
import sys
import uuid
from pathlib import Path

import pytest
import requests

from _guest_maker import post_guest
from test_t1_wc_v6p2_cards import factory_waiting
from dotenv import dotenv_values, load_dotenv
from pymongo import MongoClient

sys.path.insert(0, '/app/backend')
load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
BENV = dotenv_values('/app/backend/.env')
DB = MongoClient(BENV['MONGO_URL'])[BENV['DB_NAME']]
UA = {'User-Agent': 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'}
WC = {**UA, 'X-WC-Build': '1', 'X-WC-Type': 'neet.12'}
B = Path('/app/backend')
FIX = json.loads((B / 'wc_card_fixes.json').read_text())
REF = FIX['ref']
FIXED = {c['id']: c for c in FIX['cards'] if c['action'] == 'fixed'}
KEPT = {c['id'] for c in FIX['cards'] if c['action'] == 'kept'}
RETIRED = {c['id'] for c in FIX['cards'] if c['action'] == 'retired'}
FINDINGS = json.loads((B / 'wc_card_findings.json').read_text())['cards']
FILE_HELD = {c['id'] for c in json.loads((B / 'wc_neet_held.json').read_text())['cards']}


def held_now():
    out = set(FILE_HELD) | {k for k, fs in FINDINGS.items() if any(f['check'] != 'formula' for f in fs)}
    for h in DB.wc_card_holds.find({}, {'held': 1}):
        (out.add if h.get('held') else out.discard)(h['_id'])
    return out | factory_waiting()  # V8: sourced cards wait for their batch's approval


HELD = held_now()
HELD_NEET = {c['id'] for c in DB.rf_cards.find({'exam': 'NEET', 'id': {'$in': sorted(HELD)}, 'retired': {'$ne': True}}, {'id': 1})}


def held_live():
    return {c['id'] for c in DB.rf_cards.find({'exam': 'NEET', 'id': {'$in': sorted(held_now())}, 'retired': {'$ne': True}}, {'id': 1})}


def guest_headers(extra=WC):
    r = post_guest(BASE_URL, UA)
    if r.status_code != 200:
        pytest.skip(f'guest pass failed {r.status_code}')
    g = r.json()
    return {**extra, 'Authorization': 'Bearer ' + g['token'], 'X-RF-User': g['user_id']}


@pytest.fixture(scope='module')
def guest():
    return guest_headers()


# --- DB state after the one-time repair ---
def test_01_db_counts():
    total = DB.rf_cards.count_documents({'exam': 'NEET'})
    live = DB.rf_cards.count_documents({'exam': 'NEET', 'retired': {'$ne': True}})
    print('NEET total', total, 'live', live, 'held live', len(HELD_NEET))
    assert DB.rf_cards.count_documents({'exam': 'NEET', 'batch': {'$exists': False}}) == 8083  # the older bank, every card kept
    assert total == 8083 + DB.rf_cards.count_documents({'exam': 'NEET', 'batch': {'$exists': True}}), total  # + V8 sourced cards
    # Later one-time files (the NCERT third check, the figure check on the new pictures) release, retire or hold more,
    # so the counts are read, not fixed: every card is still here, only retired ones are out of play.
    assert live == total - DB.rf_cards.count_documents({'exam': 'NEET', 'retired': True}), live
    assert len(HELD_NEET - factory_waiting()) <= 30, len(HELD_NEET)


def test_02_versions_and_fields():
    assert DB.wc_card_versions.count_documents({'_id': {'$regex': f':{REF}$'}}) == 366
    assert DB.rf_cards.count_documents({'$or': [{'fix_ref': REF}, {'fix_refs': REF}]}) == 366
    assert DB.rf_cards.count_documents({'fixed_at': {'$type': 'date'}}) == 0
    assert DB.rf_cards.count_documents({'id': {'$in': sorted(RETIRED)}, 'retired': True}) == len(RETIRED) == 57
    # repaired + kept are released, none of them held now (except a figure card a later file held: wc_card_fixes_art.json)
    later = {c['id'] for c in json.loads((B / 'wc_card_fixes_art.json').read_text())['cards'] if c['action'] == 'held'} if (B / 'wc_card_fixes_art.json').exists() else set()
    assert not ((set(FIXED) | KEPT | RETIRED) & HELD_NEET - later)
    # every fixed card carries its new fields
    bad = []
    for c in DB.rf_cards.find({'id': {'$in': sorted(FIXED)}}, {'_id': 0}):
        for k, v in (FIXED[c['id']].get('set') or {}).items():
            if c.get(k) != v:
                bad.append((c['id'], k))
    assert not bad, bad[:5]


def test_03_second_apply_is_noop():
    from motor.motor_asyncio import AsyncIOMotorClient
    import wc_cards

    async def run():
        db = AsyncIOMotorClient(BENV['MONGO_URL'])[BENV['DB_NAME']]
        return await wc_cards.apply_fixes(db)
    assert asyncio.run(run()) == 0
    assert DB.wc_card_versions.count_documents({'_id': {'$regex': f':{REF}$'}}) == 366


# --- Catalog ---
def test_04_catalog_total():
    r = requests.get(BASE_URL + '/api/rf/catalog', params={'exam': 'NEET'}, headers=WC, timeout=60)
    assert r.status_code == 200, r.text[:200]
    total = sum(s['total'] for s in r.json()['subjects'])
    live = DB.rf_cards.count_documents({'exam': 'NEET', 'retired': {'$ne': True}})
    assert total == live - len(held_live()), total
    j = requests.get(BASE_URL + '/api/rf/catalog', headers=UA, timeout=60)
    assert j.status_code == 200 and j.json()['exam'] == 'JEE'


# --- Decks ---
def fixed_by_chapter():
    out = {}
    for c in DB.rf_cards.find({'id': {'$in': sorted(FIXED)}}, {'_id': 0, 'id': 1, 'subject': 1, 'chapter': 1}):
        out.setdefault((c['subject'], c['chapter']), []).append(c['id'])
    return sorted(out.items(), key=lambda kv: -len(kv[1]))


def shown(subject, chapter):
    import wc_neet
    return wc_neet.part_of(subject, chapter) or subject


def test_05_sprints_deal_repaired_never_held(guest):
    seen_fixed, checked = set(), 0
    for (subject, chapter), ids in fixed_by_chapter()[:4]:
        for _ in range(2):
            body = {'subject': shown(subject, chapter), 'chapter': chapter, 'count': 50, 'exam': 'NEET', 'request_id': 'TEST_' + uuid.uuid4().hex[:20]}
            r = requests.post(BASE_URL + '/api/rf/sessions', json=body, headers=guest, timeout=60)
            assert r.status_code == 200, (r.status_code, r.text[:200])
            cards = r.json().get('cards', [])
            got = {c['id'] for c in cards}
            assert not (got & HELD_NEET), sorted(got & HELD_NEET)
            assert not (got & RETIRED), sorted(got & RETIRED)
            for c in cards:
                if c['id'] in FIXED:
                    seen_fixed.add(c['id'])
                    s = FIXED[c['id']].get('set') or {}
                    for k in ('prompt', 'options', 'explain'):
                        if k in s and k in c:
                            assert c[k] == s[k], (c['id'], k)
                            checked += 1
    print('repaired dealt', len(seen_fixed), 'fields checked', checked)
    assert seen_fixed, 'no repaired card dealt in sprints'


def test_06_repeat_missed_filters_held_and_retired(guest):
    held = sorted(HELD_NEET)
    held_cards = list(DB.rf_cards.find({'id': {'$in': held}}, {'_id': 0, 'id': 1, 'subject': 1, 'chapter': 1}))
    subject = held_cards[0]['subject']
    fx = [c['id'] for c in DB.rf_cards.find({'id': {'$in': sorted(FIXED)}, 'subject': subject}, {'id': 1}).limit(5)]
    rt = [c['id'] for c in DB.rf_cards.find({'id': {'$in': sorted(RETIRED)}, 'subject': subject}, {'id': 1}).limit(5)]
    hd = [c['id'] for c in held_cards if c['subject'] == subject][:5]
    body = {'subject': subject, 'card_ids': fx + rt + hd, 'count': 15, 'exam': 'NEET', 'request_id': 'TEST_' + uuid.uuid4().hex[:20]}
    r = requests.post(BASE_URL + '/api/rf/sessions', json=body, headers=guest, timeout=60)
    print('repeat', subject, r.status_code, r.text[:160] if r.status_code != 200 else '')
    assert r.status_code == 200, r.text[:200]
    got = {c['id'] for c in r.json()['cards']}
    assert got == set(fx), (len(got), len(fx), sorted(got - set(fx))[:3])
    for c in r.json()['cards']:
        s = FIXED[c['id']].get('set') or {}
        if 'prompt' in s:
            assert c['prompt'] == s['prompt']


def test_07_daily_no_held(guest):
    from daily import ist_day
    r = requests.get(BASE_URL + '/api/rf/daily', params={'exam': 'NEET'}, headers=guest, timeout=60)
    assert r.status_code == 200, r.text[:200]
    ids = set(DB.rf_daily.find_one({'_id': f'NEET:{ist_day()}'})['card_ids'])
    assert not (ids & (HELD_NEET | RETIRED))
    m = requests.get(BASE_URL + '/api/rf/daily/misses', params={'exam': 'NEET'}, headers=guest, timeout=60)
    assert m.status_code in (200, 404), (m.status_code, m.text[:200])


def test_08_offline_bank(guest):
    r = requests.get(BASE_URL + '/api/rf/bank', params={'exam': 'NEET'}, headers=guest, timeout=90)
    assert r.status_code == 200, r.text[:200]
    allc = {}
    for p in r.json()['parts']:
        raw = requests.get(BASE_URL + '/api/rf/bank/part', params={'exam': 'NEET', 'subject': p['subject'], 'h': p['hash']}, headers=guest, timeout=90)
        assert raw.status_code == 200, (p['subject'], raw.status_code, raw.text[:100])
        try:
            body = json.loads(raw.content)
        except Exception:
            body = json.loads(gzip.decompress(raw.content))
        allc.update({c['id']: c for c in body['cards']})
    live = DB.rf_cards.count_documents({'exam': 'NEET', 'retired': {'$ne': True}})
    assert len(allc) == live - len(held_live()), f'bank {len(allc)} != playable'  # iteration 209: bio figures now dealt, catalog == bank
    assert not (set(allc) & (held_live() | RETIRED))
    bad = [(cid, k) for cid, f in FIXED.items() if cid in allc for k, v in (f.get('set') or {}).items() if k in allc[cid] and allc[cid][k] != v]
    assert not bad, bad[:5]
    assert len(set(FIXED) & set(allc)) == len(FIXED)


def test_09_cards_route_no_500(guest):
    r = requests.get(BASE_URL + '/api/rf/cards', params={'exam': 'NEET', 'subject': 'Botany', 'chapter': 'Plant Kingdom'}, headers=guest, timeout=60)
    assert r.status_code == 200, (r.status_code, r.text[:200])
    d = r.json()
    cards = d.get('items', [])
    assert d['total'] > 0
    ids = {c['id'] for c in cards}
    print('cards route', len(ids), 'held among', len(ids & HELD_NEET), 'retired among', len(ids & RETIRED))
    assert not (ids & RETIRED)
    assert not any(set(c) & {'fix_ref', 'fixed_at', 'fixed_by', 'retired_why', 'answer', 'explain', 'formula'} for c in cards)  # iteration 209


def test_10_owner_review_locked():
    r = requests.get(BASE_URL + '/api/owner/witcircle/cards/review', params={'what': 'held'}, headers=WC, timeout=30)
    assert r.status_code == 401, r.status_code


# --- Part 3 per-exam: Cup Night, leagues, old app ---
def test_11_cup_night_per_exam(guest):
    j = requests.get(BASE_URL + '/api/rf/cups/night', headers=guest, timeout=30).json()
    n = requests.get(BASE_URL + '/api/rf/cups/night', params={'exam': 'NEET'}, headers=guest, timeout=30).json()
    print('JEE night', json.dumps(j)[:200]); print('NEET night', json.dumps(n)[:200])
    s = json.dumps(j); t = json.dumps(n)
    assert 'PCM Mixed' in s and 'PCB Mixed' in t and 'NEET-' in t
    plain = {k: v for k, v in guest.items() if not k.startswith('X-WC')}
    old = requests.get(BASE_URL + '/api/rf/cups/night', params={'exam': 'NEET'}, headers=plain, timeout=30)
    assert old.status_code == 410, old.status_code


def test_12_leagues_per_exam(guest):
    # guests get 403 students_only on friends/gang leagues (signed-in league checks: tests/test_wc_v6_part3.py)
    r = requests.get(BASE_URL + '/api/rf/league/friends', params={'exam': 'NEET'}, headers=guest, timeout=30)
    assert r.status_code == 403, (r.status_code, r.text[:200])
    c = requests.get(BASE_URL + '/api/rf/cups/champions', params={'exam': 'NEET'}, headers=guest, timeout=30)
    assert c.status_code == 200, c.status_code
    cups = requests.get(BASE_URL + '/api/rf/cups', params={'exam': 'NEET'}, headers=guest, timeout=30)
    assert cups.status_code == 200
    d = cups.json()
    rows = d if isinstance(d, list) else d.get('cups', [])
    assert all((x.get('exam') or 'JEE') == 'NEET' for x in rows), [x.get('exam') for x in rows][:5]


# --- Part 3 cups / challenges edge cases (TEST rf_access players from test_wc_v6_part3; cancelled/left, nothing deleted) ---
@pytest.fixture(scope='module')
def people():
    import test_wc_v6_part3 as p3
    return asyncio.run(p3._make())


def test_13_neet_cup_mixed_picks_rejected(people):
    host, friend = people[0], people[1]
    r = requests.post(BASE_URL + '/api/rf/cups', json={'kind': 'private', 'size': 4, 'picks': [{'subject': 'Botany', 'chapter': None}, {'subject': 'Mathematics', 'chapter': None}],
                      'pids': [friend['pid']], 'exam': 'NEET'}, headers={**host['h'], 'X-WC-Build': '1', 'X-WC-Type': 'neet.12'}, timeout=30)
    print('NEET cup with Maths pick:', r.status_code, r.text[:160])
    if r.status_code == 200:
        requests.post(BASE_URL + f"/api/rf/cups/{r.json()['id']}/leave", headers={**host['h'], 'X-WC-Build': '1'}, timeout=30)
    assert r.status_code in (400, 422), r.status_code


def test_14_old_app_cannot_make_or_join_neet(people):
    host, friend = people[0], people[1]
    NEETH = {'X-WC-Build': '1', 'X-WC-Type': 'neet.12'}
    old = requests.post(BASE_URL + '/api/rf/cups', json={'kind': 'private', 'size': 4, 'picks': [{'subject': 'Botany', 'chapter': None}], 'pids': [friend['pid']], 'exam': 'NEET'}, headers=host['h'], timeout=30)
    assert old.status_code == 410, (old.status_code, old.text[:120])
    made = requests.post(BASE_URL + '/api/rf/cups', json={'kind': 'private', 'size': 4, 'picks': [{'subject': 'Botany', 'chapter': None}], 'pids': [friend['pid']], 'exam': 'NEET'}, headers={**host['h'], **NEETH}, timeout=30)
    assert made.status_code == 200, made.text[:200]
    cid = made.json()['id']
    try:
        j = requests.post(BASE_URL + f'/api/rf/cups/{cid}/join', params={'exam': 'NEET'}, headers=friend['h'], timeout=30)  # no X-WC-Build
        print('old app join with ?exam=NEET:', j.status_code, j.text[:120])
        assert j.status_code == 410, j.status_code  # iteration 209: require_active_exam first
    finally:
        for u in (friend, host):
            requests.post(BASE_URL + f'/api/rf/cups/{cid}/leave', headers={**u['h'], **NEETH}, timeout=30)


def test_15_old_app_challenge_accept_with_neet_param(people):
    host, friend = people[2], people[3]
    NEETH = {'X-WC-Build': '1', 'X-WC-Type': 'neet.12'}
    made = requests.post(BASE_URL + '/api/rf/challenges', json={'pids': [friend['pid']], 'picks': [{'subject': 'Zoology', 'chapter': None}], 'exam': 'NEET'}, headers={**host['h'], **NEETH}, timeout=30)
    assert made.status_code == 200, made.text[:200]
    cid = made.json()['id']
    try:
        a = requests.post(BASE_URL + f'/api/rf/challenges/{cid}/accept', params={'exam': 'NEET'}, headers=friend['h'], timeout=30)
        print('old app accept with ?exam=NEET:', a.status_code, a.text[:120])
        assert a.status_code == 410, a.status_code  # iteration 209: require_active_exam first
    finally:
        requests.post(BASE_URL + f'/api/rf/challenges/{cid}/cancel', headers={**host['h'], **NEETH}, timeout=30)


def test_16_owner_numbers_locked():
    for path in ('/api/owner/rapid/data', '/api/ceo/rapid/guests', '/api/owner/witcircle/cards/review'):
        r = requests.get(BASE_URL + path, headers=WC, timeout=30)
        print(path, r.status_code)
        assert r.status_code in (401, 403), r.status_code
