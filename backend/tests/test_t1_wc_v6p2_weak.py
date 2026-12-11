"""T1 (Witcircle v6 Part 2): a NEET guest's Weak Topic Sprint / revision must not deal held cards.
Plays (as a fresh guest) a Plant Kingdom sprint answered all wrong, then asks for the weak-topic and revision decks.

    cd /app/backend && python3 -m pytest -n 0 tests/test_t1_wc_v6p2_weak.py -v -s
"""
import uuid

import requests

from test_t1_wc_v6p2_cards import BASE_URL, DB, HELD, UA, WC  # noqa: F401


def test_weak_topic_and_revision_skip_held():
    g = requests.post(BASE_URL + '/api/rf/guest', json={}, headers=UA, timeout=30).json()
    h = {**WC, 'Authorization': 'Bearer ' + g['token'], 'X-RF-User': g['user_id']}
    held_pk = DB.rf_cards.count_documents({'exam': 'NEET', 'chapter': 'Plant Kingdom', 'id': {'$in': sorted(HELD)}})
    for _ in range(2):
        s = requests.post(BASE_URL + '/api/rf/sessions', json={'subject': 'Botany', 'chapter': 'Plant Kingdom', 'count': 50, 'exam': 'NEET',
                                                               'request_id': 'TEST_' + uuid.uuid4().hex[:20]}, headers=h, timeout=60).json()
        res = [{'card_id': c['id'], 'outcome': 'incorrect', 'choice': (c.get('answer', 0) + 1) % 4 if 'answer' in c else 3, 'ms': 3000} for c in s['cards']]
        done = requests.post(f"{BASE_URL}/api/rf/sessions/{s['id']}/complete", json={'results': res}, headers=h, timeout=60)
        print('complete', done.status_code, done.text[:120] if done.status_code != 200 else '')
    for name, body in (('weak_topics', {'subject': 'Botany', 'weak_topics': True}), ('revision', {'subject': 'Biology', 'chapter': 'Plant Kingdom', 'revision': True})):
        r = requests.post(BASE_URL + '/api/rf/sessions', json={**body, 'count': 100, 'exam': 'NEET', 'request_id': 'TEST_' + uuid.uuid4().hex[:20]}, headers=h, timeout=60)
        ids = {c['id'] for c in r.json().get('cards', [])} if r.status_code == 200 else set()
        print(name, r.status_code, 'dealt', len(ids), 'held dealt', len(ids & HELD), 'held in chapter', held_pk, r.text[:120] if r.status_code != 200 else '')
        assert not (ids & HELD), (name, sorted(ids & HELD))
