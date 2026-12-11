"""T1 iteration 212: V8 card factory (pilot-1) - held batch never dealt (4 pilot chapters, catalog, bank, daily),
public pictures, locked owner routes, temporary approval -> sourced cards first with credit/picture/reveal -> restored.
Writes: guests, sprint sessions, pilot-1 approval for ~70 s (always restored in finally). Nothing deleted.

    cd /app/backend && python3 -m pytest -n 0 tests/test_t1_wc_factory_v8_iter212.py -v
"""
import json
import sys
import time
import uuid
from pathlib import Path

import requests

sys.path.insert(0, '/app/backend/tests')
from _guest_maker import post_guest  # noqa: E402
from test_t1_wc_v6p2_cards import BASE_URL, DB, UA, WC  # noqa: E402

SOURCED = json.loads(Path('/app/backend/wc_cards_sourced.json').read_text())
WAIT = 35
PILOT = [('Botany', 'Morphology of Flowering Plants'), ('Zoology', 'Breathing and Exchange of Gases'),
         ('Physics', 'Kinematics'), ('Chemistry', 'Chemical Bonding')]


def guest():
    g = post_guest(BASE_URL, UA).json()
    return {**WC, 'Authorization': 'Bearer ' + g['token'], 'X-RF-User': g['user_id']}


def deal(h, subject, chapter, n=30):
    r = requests.post(BASE_URL + '/api/rf/sessions', json={'subject': subject, 'chapter': chapter, 'count': n, 'exam': 'NEET',
                                                            'request_id': 'TEST_' + uuid.uuid4().hex[:20]}, headers=h, timeout=60)
    assert r.status_code == 200, r.text[:300]
    return r.json()['cards']


def approved():
    return bool((DB.wc_factory_batches.find_one({'_id': 'pilot-1'}) or {}).get('approved'))


# BACKEND 1: data in Mongo
def test_pilot_cards_and_old_cards_present():
    ids = [c['id'] for c in SOURCED['cards']]
    assert len(ids) == 461 and all(i.startswith('wcf-') for i in ids)
    docs = list(DB.rf_cards.find({'id': {'$in': ids}}, {'_id': 0, 'id': 1, 'exam': 1, 'batch': 1, 'source': 1}))
    assert len(docs) == 461
    assert all(d['exam'] == 'NEET' and d['batch'] == 'pilot-1' and d['source']['credit'] for d in docs)
    assert DB.rf_cards.count_documents({'exam': 'NEET', 'batch': {'$exists': False}}) >= 8083
    b = DB.wc_factory_batches.find_one({'_id': 'pilot-1'})
    assert b is not None and b.get('approved') is False


# BACKEND 2: held batch is never dealt
def test_held_never_dealt_in_four_pilot_chapters():
    assert not approved()
    h = guest()
    for subject, chapter in PILOT:
        cards = deal(h, subject, chapter)
        assert cards, (subject, chapter)
        bad = [c['id'] for c in cards if c['id'].startswith('wcf-')]
        assert not bad, (subject, chapter, bad[:5])
        assert all(c.get('chapter', chapter) == chapter for c in cards)


def test_catalog_counts_unchanged():
    r = requests.get(BASE_URL + '/api/rf/catalog', params={'exam': 'NEET'}, headers=guest(), timeout=60)
    assert r.status_code == 200
    subj = {s['name']: s for s in r.json()['subjects']}
    phys = subj['Physics']
    total = phys.get('total', phys.get('count'))
    kin = next(c for c in phys['chapters'] if c['name'] == 'Kinematics')
    print('Physics', total, 'Kinematics', kin.get('count'))
    assert total == 2584 and kin['count'] == 89


def test_bank_and_daily_have_no_sourced_card():
    h = guest()
    r = requests.get(BASE_URL + '/api/rf/bank', params={'exam': 'NEET'}, headers=h, timeout=120)
    assert r.status_code == 200, r.text[:200]
    n = 0
    for p in r.json()['parts']:
        pr = requests.get(BASE_URL + '/api/rf/bank/part', params={'exam': 'NEET', 'subject': p['subject'], 'h': p['hash']}, headers=h, timeout=120)
        assert pr.status_code == 200, (p['subject'], pr.status_code)
        cards = pr.json()['cards']
        n += len(cards)
        assert not [c['id'] for c in cards if c['id'].startswith('wcf-')]
    assert n > 1000
    d = requests.get(BASE_URL + '/api/rf/daily', params={'exam': 'NEET'}, headers=h, timeout=60)
    assert d.status_code == 200, d.text[:200]
    assert 'wcf-' not in d.text


# BACKEND 3: pictures public
def test_pictures_public_and_cache_headers():
    for p in SOURCED['pictures']:
        r = requests.get(f"{BASE_URL}/api/rf/pictures/{p['id']}?v={p['sha']}", timeout=30)
        assert r.status_code == 200 and r.headers['content-type'] == 'image/webp' and r.content[:4] == b'RIFF', p['id']
    p = SOURCED['pictures'][0]
    loc = requests.get(f"http://localhost:8001/api/rf/pictures/{p['id']}?v={p['sha']}", timeout=30)
    assert loc.headers['cache-control'] == 'public, max-age=31536000, immutable'
    assert requests.get(f"http://localhost:8001/api/rf/pictures/{p['id']}", timeout=30).headers['cache-control'] == 'public, max-age=300'
    assert requests.get(f"http://localhost:8001/api/rf/pictures/{p['id']}?v=wrong", timeout=30).headers['cache-control'] == 'public, max-age=300'
    assert requests.get(f"{BASE_URL}/api/rf/pictures/no-such-picture", timeout=30).status_code == 404


def test_question_figure_pictures_exist():
    """Pictures referenced by cards (incl. per-question '-q' figures) are all served."""
    refs = {}
    for c in SOURCED['cards']:
        for pic in ((c.get('diagram') or {}).get('picture'), c.get('reveal')):
            if pic:
                refs[pic['id']] = pic['sha']
    bad = []
    for pid, sha in refs.items():
        r = requests.get(f"{BASE_URL}/api/rf/pictures/{pid}?v={sha}", timeout=30)
        if r.status_code != 200:
            bad.append((pid, r.status_code))
    assert not bad, bad


# BACKEND 4: owner routes locked
def test_owner_routes_locked():
    assert requests.get(BASE_URL + '/api/owner/witcircle/factory', timeout=30).status_code == 401
    for path, body in (('batch', {'id': 'pilot-1', 'approved': True}), ('source', {'id': 'neet-pyq-examside', 'on': False})):
        for hdr in ({}, {'X-Owner-Panel': '1'}):
            r = requests.post(BASE_URL + '/api/owner/witcircle/factory/' + path, json=body, headers=hdr, timeout=30)
            assert r.status_code in (401, 403), (path, hdr, r.status_code)
    assert not approved()


# BACKEND 5: temporary approval
def test_temporary_approval_then_restore():
    was = approved()
    assert was is False
    try:
        DB.wc_factory_batches.update_one({'_id': 'pilot-1'}, {'$set': {'approved': True}})
        time.sleep(WAIT)
        h = guest()
        cards = deal(h, 'Botany', 'Morphology of Flowering Plants')
        assert len(cards) == 30
        assert all(c['id'].startswith('wcf-') for c in cards), [c['id'] for c in cards]
        assert all(c['source']['credit'] for c in cards)
        pics, reveals = [], []
        for subject, chapter in PILOT[:2]:
            for c in deal(guest(), subject, chapter, 50):
                d = c.get('diagram') or {}
                if d.get('kind') == 'picture':
                    pics.append(c)
                if c.get('reveal'):
                    reveals.append(c)
        print('picture cards', len(pics), 'reveal cards', len(reveals))
        assert pics and reveals
        for c in pics:
            p = c['diagram']['picture']
            assert {'id', 'sha', 'w', 'h', 'marks'} <= set(p)
            if c['diagram'].get('target'):
                assert c['diagram']['target'] in {m['letter'] for m in p['marks']}
        for c in reveals:
            assert {'id', 'sha', 'w', 'h', 'title', 'credit'} <= set(c['reveal'])
    finally:
        DB.wc_factory_batches.update_one({'_id': 'pilot-1'}, {'$set': {'approved': was}})
    time.sleep(WAIT)
    assert not [c['id'] for c in deal(guest(), 'Botany', 'Morphology of Flowering Plants') if c['id'].startswith('wcf-')]
