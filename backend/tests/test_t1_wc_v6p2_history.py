"""T1 (Witcircle v6 Part 2, iteration 207): a NEET guest whose OWN history already holds missed cards that are held now
(missed before the hold) - the revision list, the weak-topic list and every deal road must leave the held cards out.
Writes: one fresh guest, TEST_ learning events for that guest only (ref TEST_t1probe:...), its sprint sessions. Nothing deleted.

    cd /app/backend && python3 -m pytest -n 0 tests/test_t1_wc_v6p2_history.py -v -s
"""
import datetime as dt
import uuid

import pytest
import requests

from test_t1_wc_v6p2_cards import BASE_URL, DB, UA, WC, held_now

HELD = held_now()


def pick_chapter():
    """A NEET chapter that has at least 3 live held cards and 3 live not-held cards."""
    rows = DB.rf_cards.aggregate([{'$match': {'exam': 'NEET', 'retired': {'$ne': True}, 'id': {'$in': sorted(HELD)}}},
                                  {'$group': {'_id': {'s': '$subject', 'c': '$chapter'}, 'n': {'$sum': 1}}}, {'$sort': {'n': -1}}])
    for r in rows:
        if r['n'] < 3:
            break
        s, c = r['_id']['s'], r['_id']['c']
        held = list(DB.rf_cards.find({'exam': 'NEET', 'subject': s, 'chapter': c, 'retired': {'$ne': True}, 'id': {'$in': sorted(HELD)}}, {'_id': 0}).limit(3))
        free = list(DB.rf_cards.find({'exam': 'NEET', 'subject': s, 'chapter': c, 'retired': {'$ne': True}, 'id': {'$nin': sorted(HELD)}}, {'_id': 0}).limit(3))
        if len(free) == 3:
            return s, c, held, free
    pytest.skip('no NEET chapter with 3 live held + 3 live free cards')


def guest_with(cards, rounds=2):
    g = requests.post(BASE_URL + '/api/rf/guest', json={}, headers=UA, timeout=30).json()
    h = {**WC, 'Authorization': 'Bearer ' + g['token'], 'X-RF-User': g['user_id']}
    now = dt.datetime.now(dt.timezone.utc)
    for k in range(rounds):
        DB.rf_learning_events.insert_one({'uid': g['user_id'], 'ref': f'TEST_t1probe:{uuid.uuid4().hex}', 'exam': 'NEET',
                                          'completed_at': now - dt.timedelta(minutes=10 - k),
                                          'results': [{'card_id': c['id'], 'subject': c['subject'], 'chapter': c['chapter'], 'outcome': 'incorrect'} for c in cards]})
    return g, h


def sprint(h, body):
    r = requests.post(BASE_URL + '/api/rf/sessions', json={'exam': 'NEET', 'count': 100, 'request_id': 'TEST_' + uuid.uuid4().hex[:20], **body}, headers=h, timeout=60)
    return r, ({c['id'] for c in r.json().get('cards', [])} if r.status_code == 200 else set())


# Mixed history: 3 held + 3 free missed cards of one chapter
def test_mixed_history_lists_and_deals_no_held():
    s, c, held, free = pick_chapter()
    g, h = guest_with(held + free)
    rev = requests.get(BASE_URL + '/api/rf/revision', params={'exam': 'NEET'}, headers=h, timeout=30)
    assert rev.status_code == 200, rev.text
    body = rev.json()
    print('revision', body.get('remaining'), body.get('items'))
    assert body['remaining'] == 3, ('held cards counted in revision list', body)
    wt = requests.get(BASE_URL + '/api/rf/weak-topics', params={'exam': 'NEET'}, headers=h, timeout=30)
    assert wt.status_code == 200, wt.text
    print('weak-topics', wt.json().get('cards'), wt.json().get('topics'))
    assert sum(t['missed'] for t in wt.json()['topics']) == 3, ('held cards counted as missed in weak topics', wt.json())
    for name, b in (('revision', {'subject': s, 'chapter': c, 'revision': True}), ('weak_topics', {'subject': s, 'weak_topics': True}),
                    ('card_ids', {'subject': s, 'card_ids': [x['id'] for x in held + free]})):
        r, ids = sprint(h, b)
        print(name, r.status_code, len(ids), 'held dealt', len(ids & HELD))
        assert r.status_code == 200, (name, r.text[:200])
        assert not (ids & HELD), (name, sorted(ids & HELD))
        if name in ('revision', 'card_ids'):
            assert ids == {x['id'] for x in free}, (name, ids)


# Only held cards missed: nothing to revise, every revision road answers 404
def test_only_held_history_is_empty():
    s, c, held, _ = pick_chapter()
    g, h = guest_with(held)
    body = requests.get(BASE_URL + '/api/rf/revision', params={'exam': 'NEET'}, headers=h, timeout=30).json()
    print('revision', body)
    assert body['remaining'] == 0 and body['items'] == [], body
    wt = requests.get(BASE_URL + '/api/rf/weak-topics', params={'exam': 'NEET'}, headers=h, timeout=30).json()
    print('weak-topics', wt)
    assert wt['cards'] == 0 and wt['topics'] == [], wt
    for name, b in (('revision', {'subject': s, 'chapter': c, 'revision': True}), ('weak_topics', {'subject': s, 'weak_topics': True}),
                    ('card_ids', {'subject': s, 'card_ids': [x['id'] for x in held]})):
        r, ids = sprint(h, b)
        print(name, r.status_code, r.text[:120])
        assert r.status_code == 404, (name, r.status_code, sorted(ids))
