"""T1 iteration 228: retest of the iteration-227 fixes (one card per picture per round; no clashing options).
Read-only except guests and sprint sessions (request_id TEST_...). Run serially:

    cd /app/backend && python3 -m pytest -n 0 tests/test_t1_iter228_pc_retest.py -v -s
"""
import collections
import re

import pytest
import requests

from test_t1_iter227_pc_fixes import BASE_URL, DB, full, guest, held, live, pics_of, session  # noqa: F401

CHAPTERS = [('Chemistry', 'Alcohols Phenols & Ethers'), ('Chemistry', 'p-Block'), ('Physics', 'Ray Optics'),
            ('Botany', 'Biological Classification'), ('Chemistry', None)]
STATS = {}


def round_problems(cards):
    """RETEST 3 rule: no picture id on two cards (photo, figure or context); no two photo cards share a correct option."""
    db = full([c['id'] for c in cards])
    pics, answers, bad = collections.Counter(), collections.Counter(), []
    for c in pics_of(cards):
        pics[c['diagram']['picture']['id']] += 1
        d = c['diagram']
        if not d.get('context') and not d['picture'].get('marks'):
            f = db[c['id']]
            answers[f['options'][f['answer']].casefold().strip()] += 1
    bad += [('picture twice', p, n) for p, n in pics.items() if n > 1]
    bad += [('photo answer twice', a, n) for a, n in answers.items() if n > 1]
    return bad


def leaks(cards):
    """Info: a card (text or context) whose prompt names a photo card's answer, dealt BEFORE that photo card."""
    db = full([c['id'] for c in cards])
    out = []
    for i, c in enumerate(cards):
        d = c.get('diagram') or {}
        if d.get('kind') == 'picture' and not d.get('context') and not d['picture'].get('marks'):
            ans = db[c['id']]['options'][db[c['id']]['answer']]
            for e in cards[:i]:
                if len(ans) > 3 and re.search(r'\b' + re.escape(ans) + r'\b', e['prompt'], re.I):
                    out.append((ans, e['prompt'][:80]))
    return out


# RETEST 3: 10- and 30-card rounds: unique cards, no picture twice, no photo answer twice
@pytest.mark.parametrize('count', [10, 30])
@pytest.mark.parametrize('subject,chapter', CHAPTERS)
def test_round_one_card_per_picture(subject, chapter, count):
    probs, info = [], []
    for _ in range(4):
        r = session(guest(), subject, chapter, count)
        if r.status_code == 400:
            assert 'unique' in r.json().get('detail', ''), r.text[:200]
            info.append(('400', r.json()['detail'][:90]))
            continue
        assert r.status_code == 200, r.text[:300]
        cards = r.json()['cards']
        assert len(cards) == count and len({c['id'] for c in cards}) == count
        p = pics_of(cards)
        info.append((len(p), len({c['diagram']['picture']['id'] for c in p}), sum(1 for c in p if c['diagram'].get('context')),
                     len(leaks(cards))))
        probs += round_problems(cards)
    print(subject, chapter, count, '(picture cards, distinct pictures, context cards, name-leaks-before-photo) per round:', info)
    STATS[(subject, chapter, count)] = info
    assert not probs, probs[:10]


# RETEST 3: the main agent saw p-Block 10/10 and Biological Classification 23/23 picture cards
def test_rounds_still_deal_picture_cards():
    for subject, chapter, count, floor in (('Chemistry', 'p-Block', 10, 5), ('Botany', 'Biological Classification', 30, 12)):
        n = []
        for _ in range(3):
            r = session(guest(), subject, chapter, count)
            assert r.status_code == 200, r.text[:200]
            n.append(len(pics_of(r.json()['cards'])))
        print(subject, chapter, count, 'picture cards per round', n)
        assert min(n) >= floor, n


# RETEST 4: no live pc-pictures-1 card has two clashing options
def test_no_clashing_options():
    clash = [{"distillation", "fractional distillation"}, {"optical fibre", "total internal reflection"}, {"standing waves", "organ pipe"},
             {"standing waves", "ripples"}, {"dispersion", "rainbow"}, {"transformer", "inductor"}, {"capacitor", "parallel plate capacitor"},
             {"electroscope", "van de graaff generator"}, {"galvanometer", "moving coil galvanometer"}, {"methane", "ethane"}]
    cards = live({'batch': 'pc-pictures-1'})
    bad = [(c['id'], c['options']) for c in cards if any(s <= {o.casefold().strip() for o in c['options']} for s in clash)]
    print('live pc-pictures-1 cards', len(cards), 'clashing', len(bad), bad[:6])
    assert not bad, bad[:6]


# Regression: every live picture card shows a credit with a licence
def test_every_picture_card_has_credit_and_licence():
    lic = re.compile(r'CC[ -]BY|CC0|Public domain|©|GFDL|licen|NCERT', re.I)
    cards = live({'diagram.kind': 'picture'})
    no = [c['id'] for c in cards if not (c['diagram'].get('credit') or '').strip()]
    nolic = [(c['id'], c['diagram'].get('credit')) for c in cards if (c['diagram'].get('credit') or '').strip() and not lic.search(c['diagram']['credit'])]
    print('live picture cards', len(cards), 'no credit', len(no), 'credit without licence', len(nolic), nolic[:5])
    assert not no and not nolic


# Regression: JEE student unchanged (JEE rounds deal no NEET picture cards and still return 30)
def test_jee_round_unchanged():
    h = guest()
    r = requests.post(BASE_URL + '/api/rf/sessions', json={'subject': 'Physics', 'chapter': None, 'count': 30, 'exam': 'JEE',
                                                           'request_id': 'TEST_jee_iter228'}, headers=h, timeout=60)
    assert r.status_code == 200, r.text[:200]
    cards = r.json()['cards']
    assert len(cards) == 30 and not pics_of(cards), [c['id'] for c in pics_of(cards)]


# Regression + RETEST 3: revision and weak-topic decks keep one card per picture (guest who missed Biological Classification cards)
def test_revision_and_weak_topic_one_card_per_picture():
    h = guest()
    for _ in range(2):
        s = session(h, 'Botany', 'Biological Classification', 30).json()
        db = full([c['id'] for c in s['cards']])
        res = [{'card_id': c['id'], 'outcome': 'incorrect', 'choice': (db[c['id']]['answer'] + 1) % 4, 'ms': 3000} for c in s['cards']]
        assert requests.post(f"{BASE_URL}/api/rf/sessions/{s['id']}/complete", json={'results': res}, headers=h, timeout=60).status_code == 200
    for name, body in (('weak_topics', {'subject': 'Botany', 'weak_topics': True}),
                       ('revision', {'subject': 'Biology', 'chapter': 'Biological Classification', 'revision': True})):
        r = requests.post(BASE_URL + '/api/rf/sessions', json={**body, 'count': 30, 'exam': 'NEET', 'request_id': 'TEST_rev_' + name},
                          headers=h, timeout=60)
        assert r.status_code == 200, (name, r.text[:200])
        cards = r.json()['cards']
        print(name, len(cards), 'picture cards', len(pics_of(cards)), 'problems', round_problems(cards))
        assert cards and not round_problems(cards)
