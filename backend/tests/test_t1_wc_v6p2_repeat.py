"""T1 (Witcircle v6 Part 2): 'repeat missed' / revision NEET Solo Sprints must not deal held cards either.

    cd /app/backend && python3 -m pytest -n 0 tests/test_t1_wc_v6p2_repeat.py -v -s
"""
import uuid

import requests

from test_t1_wc_v6p2_cards import BASE_URL, DB, HELD, UA, WC  # noqa: F401


def test_repeat_missed_neet_skips_held():
    g = requests.post(BASE_URL + '/api/rf/guest', json={}, headers=UA, timeout=30).json()
    h = {**WC, 'Authorization': 'Bearer ' + g['token'], 'X-RF-User': g['user_id']}
    for subject in ('Physics', 'Chemistry', 'Biology', 'Botany'):
        q = {'exam': 'NEET', 'id': {'$in': sorted(HELD)}, 'retired': {'$ne': True}, 'subject': 'Biology' if subject == 'Botany' else subject}
        ids = [c['id'] for c in DB.rf_cards.find(q, {'id': 1}).limit(3)]
        body = {'subject': subject, 'exam': 'NEET', 'card_ids': ids, 'request_id': 'TEST_' + uuid.uuid4().hex[:20]}
        r = requests.post(BASE_URL + '/api/rf/sessions', json=body, headers=h, timeout=30)
        dealt = [c['id'] for c in r.json().get('cards', [])] if r.status_code == 200 else []
        print(subject, 'sent held', len(ids), '->', r.status_code, 'dealt held', len(set(dealt) & HELD), r.text[:100] if r.status_code != 200 else '')
        assert not (set(dealt) & HELD), (subject, 'held cards dealt in repeat_missed', dealt)
