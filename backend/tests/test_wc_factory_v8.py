"""V8 card factory (Parts 4-6) on the PREVIEW server: the pilot's sourced cards are loaded and held until the owner
approves their batch, their pictures are public and kept a year, the owner's factory routes are locked, sourced cards
are dealt before the older cards once approved (the batch is put back as it was), picture cards stay out of the
offline bank. Writes: guests, sprint sessions, the batch's approval for about a minute (restored). Nothing deleted.

    cd /app/backend && python3 -m pytest -n 0 tests/test_wc_factory_v8.py -v
"""
import json
import sys
import time
import uuid
from pathlib import Path

import requests

from _guest_maker import post_guest
from test_t1_wc_v6p2_cards import BASE_URL, DB, UA, WC  # noqa: F401

sys.path.insert(0, '/app/backend')
import rapid_deck  # noqa: E402
from card_bank import Card, public_card  # noqa: E402

SOURCED = json.loads(Path('/app/backend/wc_cards_sourced.json').read_text())
CHAPTER = 'Morphology of Flowering Plants'
WAIT = 34  # the server reads held cards (and so the batch's approval) again within 30 s


def guest():
    g = post_guest(BASE_URL, UA).json()
    return {**WC, 'Authorization': 'Bearer ' + g['token'], 'X-RF-User': g['user_id']}


def deal(h, n=30):
    r = requests.post(BASE_URL + '/api/rf/sessions', json={'subject': 'Botany', 'chapter': CHAPTER, 'count': n, 'exam': 'NEET',
                                                            'request_id': 'TEST_' + uuid.uuid4().hex[:20]}, headers=h, timeout=60)
    assert r.status_code == 200, r.text[:200]
    return r.json()['cards']


def test_pilot_cards_loaded_with_their_source():
    ids = [c['id'] for c in SOURCED['cards']]
    assert len(ids) == len(set(ids)) > 400
    batches = {c['batch'] for c in SOURCED['cards']}  # pilot-1 and, since 13 Dec, the Biology batches
    assert 'pilot-1' in batches
    assert DB.rf_cards.count_documents({'id': {'$in': ids}, 'exam': 'NEET', 'batch': {'$in': sorted(batches)}}) == len(ids)
    assert DB.rf_cards.count_documents({'exam': 'NEET', 'batch': {'$exists': False}}) >= 8083  # every older card kept
    for c in DB.rf_cards.find({'id': {'$in': ids[:40]}}, {'_id': 0}):
        assert c['source']['credit'] and c['options'] and len(set(c['options'])) == 4 and 0 <= c['answer'] < 4
        d = public_card(Card(**c))
        assert d['source']['credit'] == c['source']['credit']
    old = DB.rf_cards.find_one({'exam': 'NEET', 'batch': {'$exists': False}}, {'_id': 0})
    assert not {'source', 'reveal', 'year'} & set(public_card(Card(**old)))


def test_not_approved_batch_is_never_dealt():
    if (DB.wc_factory_batches.find_one({'_id': 'pilot-1'}) or {}).get('approved'):
        return  # the owner approved the pilot: nothing to hold
    cards = deal(guest())
    assert not [c['id'] for c in cards if c['id'].startswith('wcf-')]


def test_pictures_are_public_and_kept():
    p = next(p for p in SOURCED['pictures'] if p['id'].endswith('fig-5-10'))
    r = requests.get(f"{BASE_URL}/api/rf/pictures/{p['id']}?v={p['sha']}", timeout=30)
    assert r.status_code == 200 and r.headers['content-type'] == 'image/webp' and len(r.content) > 1000
    local = requests.get(f"http://localhost:8001/api/rf/pictures/{p['id']}?v={p['sha']}", timeout=30)
    assert 'immutable' in local.headers['cache-control']
    assert 'immutable' not in requests.get(f"http://localhost:8001/api/rf/pictures/{p['id']}", timeout=30).headers['cache-control']
    assert requests.get(f"{BASE_URL}/api/rf/pictures/no-such-picture", timeout=30).status_code == 404


def test_owner_factory_routes_are_locked():
    assert requests.get(BASE_URL + '/api/owner/witcircle/factory', timeout=30).status_code == 401
    for path, body in (('batch', {'id': 'pilot-1', 'approved': True}), ('source', {'id': 'neet-pyq-examside', 'on': False})):
        r = requests.post(BASE_URL + '/api/owner/witcircle/factory/' + path, json=body, headers={'X-Owner-Panel': '1'}, timeout=30)
        assert r.status_code in (401, 403), (path, r.status_code)


def test_sourced_cards_come_first_in_a_chapter():
    pools = {'Botany': {'X': [['old1', 'a'], ['new1', 'b', 1], ['old2', 'c'], ['new2', 'd', 1]]}}
    for _ in range(20):
        got = rapid_deck.choose(pools, [{'subject': 'Botany', 'chapter': 'X'}], 2)
        assert set(got) == {'new1', 'new2'}
    got = rapid_deck.choose(pools, [{'subject': 'Botany', 'chapter': 'X'}], 3, avoid={'new1'})
    assert got[0] == 'new2' and set(got[1:]) <= {'old1', 'old2'}


def test_approved_batch_is_dealt_first_then_held_again():
    was = (DB.wc_factory_batches.find_one({'_id': 'pilot-1'}) or {}).get('approved', False)
    try:
        DB.wc_factory_batches.update_one({'_id': 'pilot-1'}, {'$set': {'approved': True}})
        time.sleep(WAIT)
        cards = deal(guest())
        sourced = [c for c in cards if c['id'].startswith('wcf-')]
        assert len(sourced) == len(cards), [c['id'] for c in cards]
        assert all(c.get('source', {}).get('credit') for c in sourced)
        pics = [c for c in deal(guest(), 50) if (c.get('diagram') or {}).get('kind') == 'picture']
        assert all(c['diagram']['picture']['sha'] for c in pics)
    finally:
        DB.wc_factory_batches.update_one({'_id': 'pilot-1'}, {'$set': {'approved': was}})
    if not was:
        time.sleep(WAIT)
        assert not [c['id'] for c in deal(guest()) if c['id'].startswith('wcf-')]
