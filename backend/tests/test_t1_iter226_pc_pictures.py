"""T1 iteration 226: NEET Physics + Chemistry pictures (batch pc-pictures-1) on the PREVIEW server. Read-only except
guests and sprint sessions (request_id TEST_...).

    cd /app/backend && python3 -m pytest -n 0 tests/test_t1_iter226_pc_pictures.py -v
"""
import re
import uuid

import pytest
import requests

from _guest_maker import post_guest
from test_t1_wc_v6p2_cards import BASE_URL, DB, UA, WC  # noqa: F401

LICENCES = ('Public domain', 'CC0', 'CC BY', 'CC BY-SA')
SEEN_PICS = {}


def guest():
    g = post_guest(BASE_URL, UA).json()
    return {**WC, 'Authorization': 'Bearer ' + g['token'], 'X-RF-User': g['user_id']}


def norm(s):
    return re.sub(r'[^a-z0-9]+', ' ', (s or '').lower()).strip()


def session(h, subject, chapter, count=10):
    r = requests.post(BASE_URL + '/api/rf/sessions', json={'subject': subject, 'chapter': chapter, 'count': count, 'exam': 'NEET',
                                                           'request_id': 'TEST_' + uuid.uuid4().hex[:20]}, headers=h, timeout=60)
    assert r.status_code == 200, r.text[:300]
    return r.json()


def cards_of(body):
    return body.get('cards') or body.get('session', {}).get('cards') or []


# Catalog: NEET subjects and totals
def test_catalog_neet():
    r = requests.get(BASE_URL + '/api/rf/catalog?exam=NEET', headers=WC, timeout=60)
    assert r.status_code == 200
    subj = {s['name']: s['total'] for s in r.json()['subjects']}
    assert {'Physics', 'Chemistry', 'Botany', 'Zoology'} <= set(subj)
    assert 2600 <= subj['Physics'] <= 2800 and 2300 <= subj['Chemistry'] <= 2450, subj


# Catalog: JEE unchanged (no NEET subjects)
def test_catalog_jee_still_jee():
    r = requests.get(BASE_URL + '/api/rf/catalog?exam=JEE', headers=UA, timeout=60)
    assert r.status_code == 200
    names = {s['name'] for s in r.json()['subjects']}
    assert {'Physics', 'Chemistry', 'Mathematics'} <= names and 'Botany' not in names


# DB (read-only): originals kept, batch present + approved
def test_db_counts():
    assert DB.rf_cards.count_documents({'exam': 'NEET', 'batch': {'$exists': False}}) == 8083
    # cards may be held later (stricter checks put them factory_out, never deleted): a floor on the live ones
    assert DB.rf_cards.count_documents({'batch': 'pc-pictures-1', 'factory_out': {'$ne': True}}) >= 200
    assert (DB.wc_factory_batches.find_one({'_id': 'pc-pictures-1'}) or {}).get('approved') is True


# DB audit: every pc picture card has an allowed licence + Wikimedia Commons, 4 distinct options, picture fields
def test_db_pc_cards_credit_and_options():
    bad = []
    for c in DB.rf_cards.find({'batch': 'pc-pictures-1'}, {'_id': 0}):
        d = c['diagram']; p = d.get('picture') or {}
        if not (d.get('kind') == 'picture' and p.get('id') and p.get('sha') and p.get('w') and p.get('h')):
            bad.append((c['id'], 'picture fields'))
        cr = d.get('credit') or ''
        if not (any(l in cr for l in LICENCES) and 'Wikimedia Commons' in cr):
            bad.append((c['id'], 'credit ' + cr))
        if len({norm(o) for o in c['options']}) != 4:
            bad.append((c['id'], 'options ' + str(c['options'])))
        if d.get('target') and not any(m['letter'] == d['target'] for m in p.get('marks') or []):
            bad.append((c['id'], 'target letter not on picture'))
    assert not bad, bad[:10]


# DB audit: a photo card's visible title must not give away its answer
def test_db_photo_titles_do_not_name_answer():
    leaks = []
    for c in DB.rf_cards.find({'batch': 'pc-pictures-1', 'diagram.target': {'$in': ['', None]}}, {'_id': 0}):
        ans = norm(c['options'][c['answer']]); title = norm(c['diagram'].get('title'))
        if ans and len(ans) > 3 and ans in title:
            leaks.append((c['id'], c['diagram'].get('title'), c['options'][c['answer']]))
    print('photo title leaks', len(leaks), leaks[:15])
    assert not leaks, leaks[:15]


# DB audit: context-picture titles must not name any option (Physics/Chemistry)
def test_db_context_titles_do_not_name_options():
    leaks = []
    for c in DB.rf_cards.find({'exam': 'NEET', 'subject': {'$in': ['Physics', 'Chemistry']}, 'diagram.context': True}, {'_id': 0}):
        title = norm(c['diagram'].get('title'))
        hit = [o for o in c['options'] if len(norm(o)) > 3 and re.search(r'\b' + re.escape(norm(o)) + r'\b', title)]
        if hit:
            leaks.append((c['id'], c['diagram'].get('title'), hit))
    print('context title leaks', len(leaks), leaks[:15])
    assert not leaks, leaks[:15]


@pytest.mark.parametrize('subject,chapter,ctx', [('Chemistry', 'p-Block', False), ('Physics', 'Ray Optics', False),
                                                 ('Chemistry', 'Alcohols Phenols & Ethers', True), ('Physics', 'Magnetism & Matter', True)])
# Sessions: picture / context cards dealt with credit, licence, distinct options
def test_session_deals_picture_cards(subject, chapter, ctx):
    # a context picture sits on some of a chapter's older cards (16 of 89 in Magnetism & Matter): a random 10-card
    # round can miss them all, so up to three rounds are dealt before calling it missing
    for _ in range(3):
        cards = cards_of(session(guest(), subject, chapter))
        assert len(cards) == 10
        pics = [c for c in cards if (c.get('diagram') or {}).get('kind') == 'picture']
        if pics and (not ctx or any(c['diagram'].get('context') for c in pics)):
            break
    assert pics, f'no picture card in {subject}/{chapter}'
    for c in pics:
        d = c['diagram']; p = d['picture']
        assert p['id'] and p['sha'] and p['w'] > 0 and p['h'] > 0
        assert any(l in d['credit'] for l in LICENCES), d['credit']
        # symbols kept: 'T ∝ m' and 'T ∝ √m' are different options (norm() drops them)
        assert len({' '.join(str(o).casefold().split()) for o in c['options']}) == 4, c['options']
        SEEN_PICS[p['id']] = p['sha']
    ids = [c['diagram']['picture']['id'] for c in pics]
    assert len(ids) == len(set(ids)), ids  # one card per picture per round (rapid_deck.card_keys, iteration 227)
    if ctx:
        # a context card may wait for another round when the chapter's photo cards already use its picture
        # (Alcohols: 26 context cards share the 5 molecule pictures), so: any context card shown is a proper one
        assert all(not c['diagram'].get('target') for c in pics if c['diagram'].get('context')), [c['diagram'] for c in pics][:2]
    else:
        assert all('Wikimedia Commons' in c['diagram']['credit'] for c in pics if c.get('batch') == 'pc-pictures-1' or c['prompt'].startswith(('Which of these', 'Which part', 'Which letter')))


# Pictures endpoint serves webp
def test_pictures_served_webp():
    pics = list(SEEN_PICS.items())[:6] or [(c['diagram']['picture']['id'], c['diagram']['picture']['sha'])
                                           for c in DB.rf_cards.find({'batch': 'pc-pictures-1'}, {'diagram.picture': 1}).limit(6)]
    for pid, sha in pics:
        r = requests.get(BASE_URL + f'/api/rf/pictures/{pid}?v={sha}', headers=UA, timeout=60)
        assert r.status_code == 200 and r.headers['content-type'] == 'image/webp' and len(r.content) > 1000, pid


# Pictures endpoint: unknown id -> 404
def test_picture_unknown_404():
    r = requests.get(BASE_URL + '/api/rf/pictures/wm-doesnotexist00?v=0', headers=UA, timeout=30)
    assert r.status_code == 404
