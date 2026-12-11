"""T1 retest of iteration_208 findings (Witcircle v6 Part 3 + held-card repair), on the PREVIEW server (public URL).
Catalog == offline bank == dealable (bio figures), cups join / challenge accept exam gate, /api/rf/cards fields,
a newly held card leaves the offline bank (3 TEST student reports, then released again with history; nothing deleted).
    cd /app/backend && python3 -m pytest -n 0 tests/test_t1_wc_v6p3_retest.py -v -s
"""
import asyncio
import gzip
import json
import os
import sys
import time
import uuid
from collections import Counter
from datetime import datetime, timezone

import pytest
import requests

from _guest_maker import post_guest
from dotenv import dotenv_values, load_dotenv
from pymongo import MongoClient

sys.path.insert(0, '/app/backend')
sys.path.insert(0, '/app/backend/tests')
load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
BENV = dotenv_values('/app/backend/.env')
os.environ.setdefault('MONGO_URL', BENV['MONGO_URL'])
os.environ.setdefault('DB_NAME', BENV['DB_NAME'])
DB = MongoClient(BENV['MONGO_URL'])[BENV['DB_NAME']]
UA = {'User-Agent': 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'}
WC = {**UA, 'X-WC-Build': '1', 'X-WC-Type': 'neet.12'}
NEETH = {'X-WC-Build': '1', 'X-WC-Type': 'neet.12'}
FIGURE_CHAPTERS = {'Body Fluids and Circulation': ('Zoology', 'heart'), 'Excretory Products and their Elimination': ('Zoology', 'nephron'),
                   'Morphology of Flowering Plants': ('Botany', 'flower')}


def guest_headers(extra=WC):
    r = post_guest(BASE_URL, UA)
    if r.status_code != 200:
        pytest.skip(f'guest pass failed {r.status_code}')
    g = r.json()
    return {**extra, 'Authorization': 'Bearer ' + g['token'], 'X-RF-User': g['user_id']}


@pytest.fixture(scope='module')
def guest():
    return guest_headers()


@pytest.fixture(scope='module')
def people():
    import test_wc_v6_part3 as p3
    return asyncio.run(p3._make())


def bank_cards(h):
    r = requests.get(BASE_URL + '/api/rf/bank', params={'exam': 'NEET'}, headers=h, timeout=90)
    assert r.status_code == 200, r.text[:200]
    parts, allc = r.json()['parts'], {}
    for p in parts:
        raw = requests.get(BASE_URL + '/api/rf/bank/part', params={'exam': 'NEET', 'subject': p['subject'], 'h': p['hash']}, headers=h, timeout=90)
        assert raw.status_code == 200, (p['subject'], raw.status_code)
        try:
            body = json.loads(raw.content)
        except Exception:
            body = json.loads(gzip.decompress(raw.content))
        allc.update({c['id']: c for c in body['cards']})
    return parts, allc


# --- HIGH: catalog == offline bank == dealable ---
def test_01_catalog_equals_bank(guest):
    cat = requests.get(BASE_URL + '/api/rf/catalog', params={'exam': 'NEET'}, headers=WC, timeout=60).json()
    parts, allc = bank_cards(guest)
    total = sum(s['total'] for s in cat['subjects'])
    print('catalog', total, 'bank parts', sum(p['cards'] for p in parts), 'bank cards', len(allc), 'diagram_count', cat['diagram_count'])
    assert total == len(allc) == sum(p['cards'] for p in parts)
    live = DB.rf_cards.count_documents({'exam': 'NEET', 'retired': {'$ne': True}})
    held = requests.get(BASE_URL + '/api/rf/catalog', params={'exam': 'NEET'}, headers=WC, timeout=60)  # same answer again
    assert held.status_code == 200 and total <= live  # later one-time files release or hold more: read, not fixed
    cat_ch = Counter()
    for s in cat['subjects']:
        for c in s['chapters']:
            cat_ch[c['name']] += c['count']
    bank_ch = Counter(c['chapter'] for c in allc.values())
    diff = {k: (cat_ch.get(k), bank_ch.get(k)) for k in set(cat_ch) | set(bank_ch) if cat_ch.get(k, 0) != bank_ch.get(k, 0)}
    assert not diff, diff
    for ch in FIGURE_CHAPTERS:
        print(ch, cat_ch[ch], bank_ch[ch])
    figs = [c for c in allc.values() if c.get('diagram')]
    assert len(figs) == cat['diagram_count'], (len(figs), cat['diagram_count'])
    assert {c['diagram']['kind'] for c in figs} == {'heart', 'nephron', 'flower'}


def test_02_jee_catalog_unchanged():
    j = requests.get(BASE_URL + '/api/rf/catalog', headers=UA, timeout=60).json()
    assert j['exam'] == 'JEE' and sum(s['total'] for s in j['subjects']) == 16158 and j['diagram_count'] == 14


@pytest.mark.parametrize('chapter', sorted(FIGURE_CHAPTERS))
def test_03_sprint_deals_figure_cards(guest, chapter):
    subject, kind = FIGURE_CHAPTERS[chapter]
    seen = set()
    for _ in range(3):
        body = {'subject': subject, 'chapter': chapter, 'count': 50, 'exam': 'NEET', 'request_id': 'TEST_' + uuid.uuid4().hex[:20]}
        r = requests.post(BASE_URL + '/api/rf/sessions', json=body, headers=guest, timeout=60)
        assert r.status_code == 200, (r.status_code, r.text[:200])
        seen |= {c['id'] for c in r.json()['cards'] if (c.get('diagram') or {}).get('kind') == kind}
    print(chapter, 'figure cards dealt', sorted(seen))
    assert seen, f'no {kind} card dealt in {chapter}'


# --- minor: cups join / challenge accept exam gate ---
def test_04_cup_join_gate(people):
    host, friend = people[0], people[1]
    made = requests.post(BASE_URL + '/api/rf/cups', json={'kind': 'private', 'size': 4, 'picks': [{'subject': 'Botany', 'chapter': None}], 'pids': [friend['pid']], 'exam': 'NEET'},
                         headers={**host['h'], **NEETH}, timeout=30)
    assert made.status_code == 200, made.text[:200]
    cid = made.json()['id']
    try:
        old = requests.post(BASE_URL + f'/api/rf/cups/{cid}/join', params={'exam': 'NEET'}, headers=friend['h'], timeout=30)
        jee = requests.post(BASE_URL + f'/api/rf/cups/{cid}/join', headers={**friend['h'], **NEETH}, timeout=30)  # exam JEE vs NEET cup
        ok = requests.post(BASE_URL + f'/api/rf/cups/{cid}/join', params={'exam': 'NEET'}, headers={**friend['h'], **NEETH}, timeout=30)
        print('cup join old/mismatch/ok', old.status_code, jee.status_code, ok.status_code, ok.text[:100] if ok.status_code != 200 else '')
        assert (old.status_code, jee.status_code, ok.status_code) == (410, 409, 200)
    finally:
        for u in (friend, host):
            requests.post(BASE_URL + f'/api/rf/cups/{cid}/leave', headers={**u['h'], **NEETH}, timeout=30)


def test_05_challenge_accept_gate(people):
    host, friend = people[2], people[3]
    made = requests.post(BASE_URL + '/api/rf/challenges', json={'pids': [friend['pid']], 'picks': [{'subject': 'Zoology', 'chapter': None}], 'exam': 'NEET'},
                         headers={**host['h'], **NEETH}, timeout=30)
    assert made.status_code == 200, made.text[:200]
    cid = made.json()['id']
    try:
        old = requests.post(BASE_URL + f'/api/rf/challenges/{cid}/accept', params={'exam': 'NEET'}, headers=friend['h'], timeout=30)
        jee = requests.post(BASE_URL + f'/api/rf/challenges/{cid}/accept', headers={**friend['h'], **NEETH}, timeout=30)
        ok = requests.post(BASE_URL + f'/api/rf/challenges/{cid}/accept', params={'exam': 'NEET'}, headers={**friend['h'], **NEETH}, timeout=30)
        print('challenge accept old/mismatch/ok', old.status_code, jee.status_code, ok.status_code, ok.text[:100] if ok.status_code != 200 else '')
        assert (old.status_code, jee.status_code, ok.status_code) == (410, 409, 200)
    finally:
        requests.post(BASE_URL + f'/api/rf/challenges/{cid}/cancel', headers={**host['h'], **NEETH}, timeout=30)


# --- minor: /api/rf/cards public fields ---
def test_06_cards_route_fields(guest):
    fixed_ch = Counter((c['subject'], c['chapter']) for c in DB.rf_cards.find({'exam': 'NEET', 'fix_ref': {'$exists': True}, 'retired': {'$ne': True}}, {'subject': 1, 'chapter': 1}))
    leaked, n = set(), 0
    for (subject, chapter), _ in fixed_ch.most_common(3):
        r = requests.get(BASE_URL + '/api/rf/cards', params={'exam': 'NEET', 'subject': subject, 'chapter': chapter, 'limit': 100}, headers=guest, timeout=60)
        assert r.status_code == 200, (r.status_code, r.text[:200])
        for c in r.json()['items']:
            n += 1
            leaked |= set(c) & {'fix_ref', 'fixed_at', 'fixed_by', 'retired_why', 'answer', 'explain', 'formula'}
    print('cards checked', n, 'leaked', leaked)
    assert n and not leaked


# --- minor: a newly held card leaves the offline bank (3 TEST students report it), then released with history ---
def test_07_new_hold_leaves_bank(guest, people):
    import wc_neet
    parts, allc = bank_cards(guest)
    holds = {h['_id'] for h in DB.wc_card_holds.find({}, {'_id': 1})}
    cid = next(c['id'] for c in sorted(allc.values(), key=lambda c: c['id']) if c['chapter'] == 'The Living World'
               and c['id'] not in holds and c['id'] not in wc_neet.FINDINGS and not c.get('diagram'))
    print('card to hold', cid)
    try:
        for u in people[:3]:
            r = requests.post(BASE_URL + '/api/rf/cards/report', json={'card_id': cid, 'reason': 'unclear', 'note': 'TEST_ T1 hold-path check'}, headers=u['h'], timeout=30)
            assert r.status_code == 200, r.text[:200]
        h = DB.wc_card_holds.find_one({'_id': cid})
        assert h and h['held'] is True, h
        _, after = bank_cards(guest)
        print('in bank after hold:', cid in after, 'bank size', len(after))
        assert cid not in after and len(after) == len(allc) - 1
        cat = requests.get(BASE_URL + '/api/rf/catalog', params={'exam': 'NEET'}, headers=WC, timeout=60).json()
        assert sum(s['total'] for s in cat['subjects']) == len(allc) - 1
    finally:  # release again, with history (never delete); another-server path: mark changes, bank rebuilt within ~60-90 s
        now = datetime.now(timezone.utc)
        DB.wc_card_holds.update_one({'_id': cid}, {'$set': {'held': False, 'at': now, 'by': 'T1 test restore'},
                                                    '$push': {'history': {'held': False, 'why': 'T1 test restore (hold-path check)', 'by': 'T1 test restore', 'at': now}}})
        DB.wc_card_log.insert_one({'card': cid, 'did': 'released', 'why': 'T1 test restore (hold-path check)', 'by': 'T1 test restore', 'at': now})
    back = False
    for _ in range(14):
        time.sleep(10)
        _, again = bank_cards(guest)
        if cid in again:
            back = True
            break
    print('back in bank after release (other-server path):', back)
    assert back and len(again) == len(allc)
