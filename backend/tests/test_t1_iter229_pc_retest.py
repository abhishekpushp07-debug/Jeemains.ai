"""T1 iteration 229: retest of iteration-228 findings 4 (revision deck repeats pictures) and 5 (lost degree sign).
Read-only except guests and sprint sessions (request_id TEST_...). Run serially:

    cd /app/backend && python3 -m pytest -n 0 tests/test_t1_iter229_pc_retest.py -v -s
"""
import re

import requests

from test_t1_iter227_pc_fixes import BASE_URL, full, guest, live, pics_of, session  # noqa: F401
from test_t1_iter228_pc_retest import round_problems

DEG = re.compile(r'\d\s?o\s?C\b')


# RETEST 5: no live card prompt has a lost degree sign ('25o C'); the Mucor card reads '25 °C' and '5 °C'
def test_no_lost_degree_sign():
    cards = live({})
    bad = [(c['id'], DEG.search(c.get('prompt') or '').group(0)) for c in cards if DEG.search(c.get('prompt') or '')]
    print('live NEET cards', len(cards), 'bad', bad[:10])
    assert not bad
    mucor = [c for c in cards if 'Mucor' in (c.get('prompt') or '') and '°C' in (c.get('prompt') or '')]
    print('Mucor °C cards', [(c['id'], c['prompt'][:200]) for c in mucor])
    assert any('25 °C' in c['prompt'] and '5 °C' in c['prompt'] for c in mucor)


# RETEST 5 extra: option and explanation text also free of the lost degree sign (info + assert on options)
def test_no_lost_degree_sign_in_options():
    cards = live({})
    bad = [(c['id'], o) for c in cards for o in (c.get('options') or []) if DEG.search(str(o))]
    expl = [c['id'] for c in cards if DEG.search(str(c.get('explanation') or ''))]
    print('options bad', bad[:10], 'explanations bad (info)', len(expl), expl[:10])
    assert not bad


# RETEST 4: chapter revision deck (Biology > Biological Classification) after missing picture cards: no picture twice,
# no two photo cards with the same answer; tried with three different guests
def test_revision_deck_no_repeat_pictures():
    results = []
    for g in range(3):
        h = guest()
        for _ in range(2):
            s = session(h, 'Botany', 'Biological Classification', 30).json()
            db = full([c['id'] for c in s['cards']])
            res = [{'card_id': c['id'], 'outcome': 'incorrect', 'choice': (db[c['id']]['answer'] + 1) % 4, 'ms': 3000} for c in s['cards']]
            assert requests.post(f"{BASE_URL}/api/rf/sessions/{s['id']}/complete", json={'results': res}, headers=h, timeout=60).status_code == 200
        for name, body in (('weak_topics', {'subject': 'Botany', 'weak_topics': True}),
                           ('revision', {'subject': 'Biology', 'chapter': 'Biological Classification', 'revision': True})):
            for k in range(2):
                r = requests.post(BASE_URL + '/api/rf/sessions', json={**body, 'count': 30, 'exam': 'NEET', 'request_id': f'TEST_rev229_{name}_{g}_{k}'},
                                  headers=h, timeout=60)
                assert r.status_code == 200, (name, r.text[:200])
                cards = r.json()['cards']
                ids = [c['id'] for c in cards]
                probs = round_problems(cards)
                print(name, g, k, len(cards), 'pics', len(pics_of(cards)), 'dup ids', len(ids) - len(set(ids)), 'problems', probs)
                results.append((name, g, k, len(cards), len(pics_of(cards)), probs, len(ids) - len(set(ids))))
    assert all(r[3] > 0 for r in results)
    assert not [r for r in results if r[5] or r[6]], [r for r in results if r[5] or r[6]]
