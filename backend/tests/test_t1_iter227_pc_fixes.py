"""T1 iteration 227: retest of the iteration-226 fixes (NEET Physics/Chemistry pictures) on the PREVIEW server.
Read-only except guests and sprint sessions (request_id TEST_...).

    cd /app/backend && python3 -m pytest -n 0 tests/test_t1_iter227_pc_fixes.py -v -s
"""
import asyncio
import io
import re
import sys
import uuid

import pytest
import requests
from PIL import Image

from _guest_maker import post_guest
from test_t1_wc_v6p2_cards import BASE_URL, BENV, DB, UA, WC  # noqa: F401

sys.path.insert(0, '/app/backend')
HELD = None


def held():
    global HELD
    if HELD is None:
        from motor.motor_asyncio import AsyncIOMotorClient
        import wc_neet
        HELD = asyncio.run(wc_neet.held(AsyncIOMotorClient(BENV['MONGO_URL'])[BENV['DB_NAME']]))
    return HELD


def live(q):
    """Cards that can be dealt (not retired, not held)."""
    h = held()
    return [c for c in DB.rf_cards.find({'exam': 'NEET', 'retired': {'$ne': True}, **q}, {'_id': 0}) if c['id'] not in h]


def guest():
    g = post_guest(BASE_URL, UA).json()
    return {**WC, 'Authorization': 'Bearer ' + g['token'], 'X-RF-User': g['user_id']}


def session(h, subject, chapter, count=10):
    return requests.post(BASE_URL + '/api/rf/sessions', json={'subject': subject, 'chapter': chapter, 'count': count, 'exam': 'NEET',
                                                              'request_id': 'TEST_' + uuid.uuid4().hex[:20]}, headers=h, timeout=60)


def pics_of(cards):
    return [c for c in cards if (c.get('diagram') or {}).get('kind') == 'picture']


def full(ids):
    return {c['id']: c for c in DB.rf_cards.find({'id': {'$in': ids}}, {'_id': 0})}


def round_violations(cards):
    """FIX 1 rule: one card per lettered figure; photo cards never share their correct option."""
    db = full([c['id'] for c in cards])
    figs, shows, bad = {}, {}, []
    for c in cards:
        d = c.get('diagram') or {}
        if d.get('kind') != 'picture' or d.get('context'):
            continue
        p = d['picture']
        if p.get('marks'):
            if p['id'] in figs:
                bad.append(('same figure', p['id'], figs[p['id']], c['prompt']))
            figs[p['id']] = c['prompt']
        else:
            full_c = db[c['id']]
            ans = full_c['options'][full_c['answer']]
            key = (c['prompt'].casefold(), ans.casefold())
            if key in shows:
                bad.append(('same photo answer', ans))
            shows[key] = 1
    return bad


# FIX 1: rounds deal several picture cards and never repeat a figure / photo answer
@pytest.mark.parametrize('subject,chapter,minimum', [('Chemistry', 'p-Block', 4), ('Physics', 'Ray Optics', 2),
                                                     ('Botany', 'Biological Classification', 2)])
def test_rounds_deal_several_picture_cards(subject, chapter, minimum):
    counts = []
    for _ in range(3):
        r = session(guest(), subject, chapter)
        assert r.status_code == 200, r.text[:300]
        cards = r.json()['cards']
        assert len(cards) == 10 and len({c['id'] for c in cards}) == 10
        pics = [c for c in pics_of(cards) if not c['diagram'].get('context')]
        counts.append(len(pics))
        assert not round_violations(cards), round_violations(cards)
    print(subject, chapter, 'picture cards per 10-card round', counts)
    assert max(counts) >= minimum, counts


# FIX 1: 30-card rounds: 30 unique cards with no figure/photo repeat, or a clear 400
@pytest.mark.parametrize('subject,chapter', [('Chemistry', 'p-Block'), ('Physics', 'Ray Optics'), ('Physics', 'Thermal Properties'),
                                             ('Botany', 'Biological Classification'), ('Chemistry', 'Alcohols Phenols & Ethers')])
def test_thirty_card_round(subject, chapter):
    r = session(guest(), subject, chapter, 30)
    if r.status_code == 400:
        print(subject, chapter, '400', r.json().get('detail'))
        assert 'unique' in r.json().get('detail', '')
        return
    assert r.status_code == 200, r.text[:300]
    cards = r.json()['cards']
    assert len(cards) == 30 and len({c['id'] for c in cards}) == 30
    assert len({' '.join(c['prompt'].casefold().split()) for c in cards if (c.get('diagram') or {}).get('kind') != 'picture'}) == \
        len([c for c in cards if (c.get('diagram') or {}).get('kind') != 'picture'])
    v = round_violations(cards)
    print(subject, chapter, 'pictures', len(pics_of(cards)), 'violations', v)
    assert not v


# FIX 1: whole-subject round (Chemistry) still deals 30 cards
def test_whole_subject_round():
    r = session(guest(), 'Chemistry', None, 30)
    assert r.status_code == 200, r.text[:300]
    assert len(r.json()['cards']) == 30 and not round_violations(r.json()['cards'])


# FIX 1: weak-topic + revision decks still work for a guest who missed p-Block cards
def test_weak_topic_and_revision_decks():
    h = guest()
    for _ in range(2):
        s = session(h, 'Chemistry', 'p-Block', 30)
        if s.status_code != 200:
            s = session(h, 'Chemistry', 'p-Block', 10)
        s = s.json()
        db = full([c['id'] for c in s['cards']])
        res = [{'card_id': c['id'], 'outcome': 'incorrect', 'choice': (db[c['id']]['answer'] + 1) % 4, 'ms': 3000} for c in s['cards']]
        done = requests.post(f"{BASE_URL}/api/rf/sessions/{s['id']}/complete", json={'results': res}, headers=h, timeout=60)
        assert done.status_code == 200, done.text[:200]
    wt = requests.get(BASE_URL + '/api/rf/weak-topics?exam=NEET', headers=h, timeout=60)
    assert wt.status_code == 200, wt.text[:200]
    print('weak topics', wt.json()['cards'], len(wt.json()['topics']))
    for name, body in (('weak_topics', {'subject': 'Chemistry', 'weak_topics': True}),
                       ('revision', {'subject': 'Chemistry', 'chapter': 'p-Block', 'revision': True})):
        r = requests.post(BASE_URL + '/api/rf/sessions', json={**body, 'count': 30, 'exam': 'NEET', 'request_id': 'TEST_' + uuid.uuid4().hex[:20]},
                          headers=h, timeout=60)
        print(name, r.status_code, r.text[:150] if r.status_code != 200 else len(r.json()['cards']))
        assert r.status_code == 200, (name, r.text[:200])
        cards = r.json()['cards']
        assert cards and not (set(c['id'] for c in cards) & held())
        if name == 'weak_topics':
            assert not round_violations(cards), round_violations(cards)


# FIX 2: molecular model pictures used by Chemistry cards have no black background blocks
def test_molecular_models_white_background():
    cards = live({'subject': 'Chemistry', 'diagram.kind': 'picture'})
    ids = {c['diagram']['picture']['id']: c['diagram']['picture']['sha'] for c in cards}
    srcs = {p['_id']: p for p in DB.wc_pictures.find({'_id': {'$in': list(ids)}}, {'_id': 1, 'title': 1, 'path': 1})}
    models = {c['diagram']['picture']['id'] for c in cards
              if re.search(r'3D|ball|vdW|stick|model', (c.get('source') or {}).get('url', '') + ' ' + c['diagram'].get('title', ''), re.I)}
    print('chemistry pictures', len(ids), 'molecular-model pictures', len(models))
    assert models
    dark = []
    for pid in sorted(models):
        r = requests.get(BASE_URL + f'/api/rf/pictures/{pid}?v={ids[pid]}', headers=UA, timeout=60)
        assert r.status_code == 200 and r.headers['content-type'] == 'image/webp', pid
        im = Image.open(io.BytesIO(r.content)).convert('L')
        w, h = im.size
        px = im.load()
        corners = [px[x, y] for x, y in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3))]
        black = sum(1 for v in im.getdata() if v < 15) / (w * h)
        if min(corners) < 40 or black > 0.25:
            dark.append((pid, srcs.get(pid, {}).get('title'), corners, round(black, 2)))
    print('dark', dark)
    assert not dark, dark


# Content: explanations of live Physics/Chemistry picture cards carry no PDF junk
def test_pc_explanations_clean():
    junk = re.compile(r'(?i:Reprint|https?://|www\.|\.pdf)|FIGURE|Fig\.\s*\d|\uFFFD|\s[=+]\s*$|\(\s*\)')
    bad = [(c['id'], c['explain'][:120]) for c in live({'subject': {'$in': ['Physics', 'Chemistry']}, 'diagram.kind': 'picture',
                                                        'diagram.context': {'$ne': True}}) if junk.search(c.get('explain') or '')]
    print('junk explanations', len(bad), bad[:8])
    assert not bad, bad[:8]


# Content: titles fixed; no 'Context', PSF, CRUK, Pituiary on any live card
def test_titles_clean():
    bad = [(c['id'], c['diagram'].get('title')) for c in live({'diagram.kind': 'picture'})
           if re.search(r'^\s*context\s*$|\(PSF\)|CRUK|Pituiary|\bCF$', c['diagram'].get('title') or '', re.I)]
    empty = [c['id'] for c in live({'diagram.kind': 'picture'}) if not (c['diagram'].get('title') or '').strip()]
    print('empty titles (heading hidden in the app; minor)', len(empty))
    import collections
    print('bad titles', len(bad), bad[:10], collections.Counter((DB.rf_cards.find_one({'id': i})['subject'], bool(DB.rf_cards.find_one({'id': i})['diagram'].get('context'))) for i, _ in bad))
    assert not bad, bad[:10]


# Content: thermometer figure, lead battery credit, mica capacitor photo held; ambiguous option pairs gone
def test_held_and_option_pairs():
    therm = [c['id'] for c in live({'diagram.kind': 'picture', '$or': [{'diagram.title': {'$regex': 'hermomet'}},
                                                                     {'source.url': {'$regex': 'hermomet'}}]})]
    lead = [c['id'] for c in live({'$or': [{'diagram.credit': {'$regex': 'Lead storage', '$options': 'i'}},
                                           {'source.credit': {'$regex': 'Lead storage', '$options': 'i'}}]})]
    mica = [c['id'] for c in live({'source.url': {'$regex': 'mica_capacitor', '$options': 'i'}})]
    pairs = [('distillation', 'fractional distillation'), ('optical fibre', 'total internal reflection'),
             ('standing waves', 'organ pipe'), ('standing waves', 'ripples')]
    amb, amb_distractors = [], []
    for c in live({'diagram.kind': 'picture'}):
        o = {x.casefold().strip() for x in c['options']}
        for a, b in pairs:
            if any(a == x or x.startswith(a) for x in o) and any(b in x for x in o) and a != b:
                if a == 'distillation' and not ('distillation' in o and 'fractional distillation' in o):
                    continue
                ans = c['options'][c['answer']].casefold().strip()
                (amb if ans.startswith(a) or b in ans else amb_distractors).append((c['id'], c['options']))
    print('thermometer', therm, 'lead', lead, 'mica', mica, 'ambiguous (answer in pair)', amb[:5], 'pair only among distractors (minor)', amb_distractors)
    assert not therm and not lead and not mica and not amb


# Finding (iteration 227): one picture repeats across many cards of one round (a photo card + context cards that show
# the same picture and name its answer in their prompt). Expected: a picture at most 3 times per 30-card round.
def test_same_picture_repeats_in_round():
    import collections
    worst = 0
    for _ in range(3):
        cards = session(guest(), 'Chemistry', 'Alcohols Phenols & Ethers', 30).json()['cards']
        by = collections.Counter(c['diagram']['picture']['id'] for c in pics_of(cards))
        worst = max([worst] + list(by.values()))
    print('max times one picture is shown in a 30-card Alcohols round', worst)
    assert worst <= 3, worst
