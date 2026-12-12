"""T1 (Witcircle v6 Part 2): NEET cards a student can trust, on the PREVIEW server (public URL).
Switches default, NEET catalog without held cards, Solo Sprint / daily / offline bank never deal a held card,
report-a-card validation, owner card routes locked. Reads Mongo read-only; writes: guests, sprint sessions and at most
2 card reports (one guest, one JEE card, note TEST_). Nothing deleted.

    cd /app/backend && python3 -m pytest -n 0 tests/test_t1_wc_v6p2_cards.py -v
"""
import gzip
import json
import os
import sys
import uuid
from pathlib import Path

import pytest
import requests

from _guest_maker import post_guest
from dotenv import dotenv_values, load_dotenv
from pymongo import MongoClient

sys.path.insert(0, '/app/backend')
import wc_neet  # noqa: E402

load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
BENV = dotenv_values('/app/backend/.env')
DB = MongoClient(BENV['MONGO_URL'])[BENV['DB_NAME']]
UA = {'User-Agent': 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'}
WC = {**UA, 'X-WC-Build': '1', 'X-WC-Type': 'neet.12'}
B = Path('/app/backend')
FINDINGS = json.loads((B / 'wc_card_findings.json').read_text())['cards']
FILE_HELD = {c['id'] for c in json.loads((B / 'wc_neet_held.json').read_text())['cards']}


def factory_waiting():
    """V8 card factory: sourced cards of a batch not approved (or a source switched off), and older twins of dealt ones."""
    approved = {b['_id'] for b in DB.wc_factory_batches.find({'approved': True}, {'_id': 1})}
    off = set((DB.wc_settings.find_one({'_id': 'factory_sources'}) or {}).get('off') or [])
    out, live = set(), []
    for c in DB.rf_cards.find({'batch': {'$exists': True}}, {'_id': 0, 'id': 1, 'batch': 1, 'source.id': 1, 'factory_out': 1}):
        (live.append if c['batch'] in approved and (c.get('source') or {}).get('id') not in off and not c.get('factory_out') else out.add)(c['id'])
    return out | {c['id'] for c in DB.rf_cards.find({'twin_of': {'$in': live}}, {'_id': 0, 'id': 1})}


def held_now():
    out = set(FILE_HELD) | {k for k, fs in FINDINGS.items() if any(f['check'] != 'formula' for f in fs)}
    for h in DB.wc_card_holds.find({}, {'held': 1}):
        (out.add if h.get('held') else out.discard)(h['_id'])
    return out | factory_waiting()


HELD = held_now()


@pytest.fixture(scope='module')
def guest():
    r = post_guest(BASE_URL, UA)
    if r.status_code != 200:
        pytest.skip(f'guest pass failed {r.status_code} {r.text[:120]}')
    g = r.json()
    return {**WC, 'Authorization': 'Bearer ' + g['token'], 'X-RF-User': g['user_id']}


# --- Switches (Part 1 defaults, old store app compatibility) ---
def test_01_switches_witcircle_build():
    r = requests.get(BASE_URL + '/api/app/switches', headers=WC, timeout=30)
    assert r.status_code == 200, r.text
    assert r.json()['witcircle'] == {'safe': False, 'neet': True, 'choose': True, 'confirm': True, 'brand': True}, r.json()


def test_02_switches_old_app_plain_jee():
    r = requests.get(BASE_URL + '/api/app/switches', headers=UA, timeout=30)
    assert r.status_code == 200, r.text
    wc = r.json().get('witcircle') or {}
    print('old-app witcircle:', wc)
    # the old JEELIVE build never reads "witcircle"; the server itself keeps it plain JEE (NEET answers 410)
    c = requests.get(BASE_URL + '/api/rf/catalog', params={'exam': 'NEET'}, headers=UA, timeout=30)
    print('old-app NEET catalog:', c.status_code, c.text[:120])
    assert c.status_code == 410, c.status_code
    j = requests.get(BASE_URL + '/api/rf/catalog', headers=UA, timeout=30)
    assert j.status_code == 200 and j.json()['exam'] == 'JEE'


# --- NEET catalog: honest counts without held cards ---
def test_03_neet_catalog_excludes_held():
    r = requests.get(BASE_URL + '/api/rf/catalog', params={'exam': 'NEET'}, headers=WC, timeout=60)
    assert r.status_code == 200, r.text
    d = r.json()
    assert [s['name'] for s in d['subjects']] == ['Physics', 'Chemistry', 'Botany', 'Zoology'], [s['name'] for s in d['subjects']]
    total = sum(s['total'] for s in d['subjects'])
    print('NEET catalog total', total, {s['name']: s['total'] for s in d['subjects']})
    # the older live NEET cards less the held ones (about 7,500), plus the V8 factory's dealt cards
    assert 7000 <= total <= DB.rf_cards.count_documents({'exam': 'NEET', 'retired': {'$ne': True}}), total
    expect = {}
    for c in DB.rf_cards.find({'exam': 'NEET', 'retired': {'$ne': True}, 'id': {'$nin': sorted(HELD)}}, {'_id': 0, 'subject': 1, 'chapter': 1}):
        expect[c['chapter'], wc_neet.part_of(c['subject'], c['chapter']) or c['subject']] = expect.get((c['chapter'], wc_neet.part_of(c['subject'], c['chapter']) or c['subject']), 0) + 1
    bad = [(s['name'], ch['name'], ch['count'], expect.get((ch['name'], s['name']), 0)) for s in d['subjects'] for ch in s['chapters']
           if ch['count'] != expect.get((ch['name'], s['name']), 0)]
    assert not bad, bad[:10]
    assert total == sum(expect.values())


# --- Solo Sprint decks never deal a held card ---
CHAPTERS = [('Botany', 'Plant Kingdom'), ('Botany', 'Photosynthesis in Higher Plants'), ('Zoology', 'Animal Kingdom'), ('Zoology', 'Human Reproduction'),
            ('Physics', 'Kinematics'), ('Physics', 'Electromagnetic Induction'), ('Chemistry', 'Chemical Bonding'), ('Chemistry', 'Biomolecules')]
HELD_CHAPTERS = {}
for _c in DB.rf_cards.find({'exam': 'NEET', 'id': {'$in': sorted(HELD)}}, {'_id': 0, 'chapter': 1}):
    HELD_CHAPTERS[_c['chapter']] = HELD_CHAPTERS.get(_c['chapter'], 0) + 1


@pytest.mark.parametrize('subject,chapter', CHAPTERS)
def test_04_neet_sprint_no_held(guest, subject, chapter):
    body = {'subject': subject, 'chapter': chapter, 'count': 50, 'exam': 'NEET', 'request_id': 'TEST_' + uuid.uuid4().hex[:20]}
    r = requests.post(BASE_URL + '/api/rf/sessions', json=body, headers=guest, timeout=60)
    assert r.status_code == 200, (r.status_code, r.text[:200])
    d = r.json()
    cards = d.get('cards') or d.get('deck') or []
    ids = {c['id'] for c in cards}
    print(subject, chapter, 'dealt', len(ids), 'held in chapter', HELD_CHAPTERS.get(chapter, 0))
    assert ids and {c.get('chapter') for c in cards} == {chapter}
    assert not (ids & HELD), sorted(ids & HELD)[:5]


def test_05_neet_sprint_whole_subject_picks(guest):
    for part in ('Botany', 'Zoology'):
        body = {'subject': part, 'count': 100, 'exam': 'NEET', 'request_id': 'TEST_' + uuid.uuid4().hex[:20]}
        r = requests.post(BASE_URL + '/api/rf/sessions', json=body, headers=guest, timeout=60)
        assert r.status_code == 200, (part, r.status_code, r.text[:200])
        ids = {c['id'] for c in r.json().get('cards', [])}
        assert ids and not (ids & HELD), (part, len(ids), sorted(ids & HELD)[:5])


# --- NEET daily: 45 cards, 11/11/12/11, none held ---
def test_06_neet_daily_no_held(guest):
    sys.path.insert(0, '/app/backend')
    from daily import ist_day
    r = requests.get(BASE_URL + '/api/rf/daily', params={'exam': 'NEET'}, headers=guest, timeout=60)
    assert r.status_code == 200, r.text[:200]
    assert r.json()['total'] == 45, r.json()
    doc = DB.rf_daily.find_one({'_id': f'NEET:{ist_day()}'})
    assert doc, 'no NEET daily doc'
    ids = doc['card_ids']
    cards = list(DB.rf_cards.find({'id': {'$in': ids}}, {'_id': 0, 'id': 1, 'subject': 1, 'chapter': 1}))
    split = {}
    for c in cards:
        k = wc_neet.part_of(c['subject'], c['chapter']) or c['subject']
        split[k] = split.get(k, 0) + 1
    print('daily split', split, 'played?', bool(DB.rf_daily_plays.find_one({'exam': 'NEET', 'day': ist_day()}, {'_id': 1})))
    assert len(ids) == 45 and split == {'Physics': 11, 'Chemistry': 11, 'Botany': 12, 'Zoology': 11}, split
    held = HELD
    if DB.rf_daily_plays.find_one({'exam': 'NEET', 'day': ist_day()}, {'_id': 1}):
        # daily.deal: a played day keeps its deck, so a card that left the factory release after it was dealt stays in it
        held = HELD - {c['id'] for c in DB.rf_cards.find({'id': {'$in': ids}, 'factory_out': True}, {'_id': 0, 'id': 1})}
    assert not (set(ids) & held), sorted(set(ids) & held)


# --- Offline bank: no held card in any part ---
def test_07_neet_offline_bank_no_held(guest):
    r = requests.get(BASE_URL + '/api/rf/bank', params={'exam': 'NEET'}, headers=guest, timeout=60)
    assert r.status_code == 200, r.text[:200]
    parts = r.json()['parts']
    assert parts
    n = 0
    for p in parts:
        raw = requests.get(BASE_URL + '/api/rf/bank/part', params={'exam': 'NEET', 'subject': p['subject'], 'h': p['hash']}, headers=guest, timeout=60)
        assert raw.status_code == 200, (p['subject'], raw.status_code)
        try:
            body = json.loads(raw.content)
        except Exception:
            body = json.loads(gzip.decompress(raw.content))
        ids = {c['id'] for c in body['cards']}
        n += len(ids)
        assert not (ids & HELD), (p['subject'], sorted(ids & HELD)[:5])
    print('offline bank cards', n, [p['subject'] for p in parts])
    # the older cards (about 7,500 playable) plus the V8 factory's dealt text cards; never more than the bank holds
    assert 7000 <= n <= DB.rf_cards.count_documents({'exam': 'NEET', 'retired': {'$ne': True}}), n


# --- Report this card: validation + one real JEE report (same guest twice = one doc) ---
def jee_card():
    return DB.rf_cards.find_one({'exam': 'JEE', 'retired': {'$ne': True}}, {'_id': 0, 'id': 1})['id']


def test_08_report_needs_pass():
    r = requests.post(BASE_URL + '/api/rf/cards/report', json={'card_id': jee_card(), 'reason': 'typo'}, headers=WC, timeout=30)
    assert r.status_code == 401, (r.status_code, r.text[:200])


def test_09_report_validation(guest):
    url = BASE_URL + '/api/rf/cards/report'
    r = requests.post(url, json={'card_id': 'TEST_no_such_card_xyz', 'reason': 'typo'}, headers=guest, timeout=30)
    assert r.status_code == 404, (r.status_code, r.text[:200])
    r = requests.post(url, json={'card_id': jee_card(), 'reason': 'boring'}, headers=guest, timeout=30)
    assert r.status_code == 422, r.status_code
    r = requests.post(url, json={'card_id': jee_card(), 'reason': 'typo', 'extra': 1}, headers=guest, timeout=30)
    assert r.status_code == 422, r.status_code
    r = requests.post(url, json={'card_id': jee_card(), 'reason': 'typo', 'note': 'x' * 301}, headers=guest, timeout=30)
    assert r.status_code == 422, r.status_code


def test_10_report_one_per_student(guest):
    cid, uid = jee_card(), guest['X-RF-User']
    url = BASE_URL + '/api/rf/cards/report'
    r1 = requests.post(url, json={'card_id': cid, 'reason': 'typo', 'note': 'TEST_ t1 report'}, headers=guest, timeout=30)
    assert r1.status_code == 200 and r1.json() == {'ok': True}, r1.text
    r2 = requests.post(url, json={'card_id': cid, 'reason': 'unclear', 'note': 'TEST_ t1 report again'}, headers=guest, timeout=30)
    assert r2.status_code == 200, r2.text
    docs = list(DB.wc_card_reports.find({'card': cid, 'uid': uid}, {'_id': 0}))
    print('TEST report kept:', cid, uid, docs)
    assert len(docs) == 1 and docs[0]['reason'] == 'unclear' and docs[0]['note'] == 'TEST_ t1 report again' and docs[0]['exam'] == 'JEE'
    assert not DB.wc_card_holds.find_one({'_id': cid}), 'a JEE report must not hold a card'


# --- Owner card routes stay locked ---
OWNER_GETS = ['/api/owner/witcircle/cards/review?what=held', '/api/owner/witcircle/cards/review?what=reported', '/api/owner/witcircle/cards/review?what=check',
              '/api/owner/witcircle/cards/health', '/api/owner/witcircle/cards/sample?subject=Biology&chapter=Plant%20Kingdom']


@pytest.mark.parametrize('path', OWNER_GETS)
def test_11_owner_gets_401(guest, path):
    for h in (UA, guest):
        r = requests.get(BASE_URL + path, headers=h, timeout=30)
        assert r.status_code == 401, (path, r.status_code, r.text[:120])
        assert 'cards' not in r.text[:200]


@pytest.mark.parametrize('what', ['release', 'hold', 'fix'])
def test_12_owner_posts_locked(guest, what):
    cid = next(iter(sorted(HELD)))  # a card held now (most of the first held list was repaired and released on 11 Dec)
    body = {'why': 'TEST_ t1'} if what != 'fix' else {'why': 'TEST_ t1', 'answer': 1}
    url = f'{BASE_URL}/api/owner/witcircle/cards/{cid}/{what}'
    r = requests.post(url, json=body, headers=guest, timeout=30)
    assert r.status_code in (401, 403), (what, r.status_code, r.text[:120])
    r = requests.post(url, json=body, headers={**UA, 'Origin': BASE_URL}, timeout=30)
    assert r.status_code == 403, ('no panel header', what, r.status_code, r.text[:120])
    r = requests.post(url, json=body, headers={**guest, 'X-Owner-Panel': '1', 'Origin': BASE_URL}, timeout=30)
    assert r.status_code == 401, ('panel header, no cookie', what, r.status_code, r.text[:120])
    assert cid in held_now()
