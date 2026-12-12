"""V8 Biology pictures (13 Dec) on the PREVIEW server, read-only except guests and sprint sessions:
- every released card is in the bank under its batch, every older NEET card is still there;
- every open-licence picture card names its author and an allowed licence, its picture is served;
- a picture on an older text card (context) is on the card, its earlier state kept in wc_card_versions, its title
  never names one of the card's options;
- offline, a context-picture card is its text (no picture), a picture card is left out;
- a sourced card the latest release no longer carries (factory_out) is never dealt nor in the offline bank.

    cd /app/backend && python3 -m pytest -n 0 tests/test_wc_bio_pictures.py -v
"""
import gzip
import json
import re
import uuid
from pathlib import Path

import requests

from _guest_maker import post_guest
from test_t1_wc_v6p2_cards import BASE_URL, DB, UA, WC  # noqa: F401

SOURCED = json.loads(Path('/app/backend/wc_cards_sourced.json').read_text())
LICENCES = ('Public domain', 'CC0', 'CC BY', 'CC BY-SA')
APPROVED = {b['_id'] for b in DB.wc_factory_batches.find({'approved': True}, {'_id': 1})}


def guest():
    g = post_guest(BASE_URL, UA).json()
    return {**WC, 'Authorization': 'Bearer ' + g['token'], 'X-RF-User': g['user_id']}


def norm(s):
    return re.sub(r'[^a-z0-9]+', ' ', (s or '').lower()).strip()


def test_release_is_in_the_bank_and_old_cards_kept():
    ids = [c['id'] for c in SOURCED['cards']]
    assert len(ids) == len(set(ids)) > 3000
    # every released card is a ready factory item (cards waiting for pictures stay in the database, not in the release)
    assert DB.wc_factory_items.count_documents({'card_id': {'$in': ids}, 'status': 'ready'}) == len(ids)
    assert DB.rf_cards.count_documents({'id': {'$in': ids}, 'exam': 'NEET', 'batch': {'$exists': True}}) == len(ids)
    assert DB.rf_cards.count_documents({'exam': 'NEET', 'batch': {'$exists': False}}) >= 8083
    assert {'pilot-1', 'bio-pictures-1', 'bio-text-1'} <= {c['batch'] for c in SOURCED['cards']}


def test_open_licence_pictures_name_author_and_licence():
    pics = {p['id']: p for p in SOURCED['pictures']}
    commons = [c for c in SOURCED['cards'] if (c.get('source') or {}).get('id') == 'wikimedia-commons']
    assert len(commons) > 1500
    for c in commons:
        d = c['diagram']
        assert d['kind'] == 'picture' and d['picture']['id'] in pics, c['id']
        credit = d['credit']
        assert ' · ' in credit and credit.endswith('Wikimedia Commons') and any(l in credit for l in LICENCES), credit
        assert credit.split(' · ')[0].strip(), credit  # an author
        assert len(set(c['options'])) == 4 and 0 <= c['answer'] < 4
        if d.get('target'):
            assert d['target'] in {m['letter'] for m in d['picture']['marks']}
    for p in list(pics.values())[::97][:8]:
        r = requests.get(f"{BASE_URL}/api/rf/pictures/{p['id']}?v={p['sha']}", timeout=30)
        assert r.status_code == 200 and r.headers['content-type'] == 'image/webp' and len(r.content) > 1000, p['id']


def test_context_pictures_on_text_cards():
    attach = [a for a in SOURCED['attach'] if a['batch'] in APPROVED]
    assert len(attach) > 500
    on = {c['id']: c for c in DB.rf_cards.find({'id': {'$in': [a['card'] for a in attach]}}, {'_id': 0, 'id': 1, 'diagram': 1, 'options': 1, 'batch': 1})}
    for a in attach:
        c = on.get(a['card'])
        if c is None:
            continue  # a factory card that waits (not in this release)
        d = c['diagram']
        assert d and d.get('context') and d['picture']['id'] == a['diagram']['picture']['id'], a['card']
        assert d.get('target') == '' and any(l in d['credit'] for l in LICENCES)
        t = norm(d.get('title'))
        if t:
            assert not any(o and (o in t or t in o) for o in map(norm, c['options'])), (a['card'], d['title'], c['options'])
        if 'batch' not in c:  # an older card: its state before the picture is kept
            assert DB.wc_card_versions.find_one({'card': a['card'], 'why': {'$regex': 'picture'}}), a['card']


def bank_part(h, subject):
    lst = requests.get(BASE_URL + '/api/rf/bank?exam=NEET', headers=h, timeout=60)
    assert lst.status_code == 200, lst.text[:200]
    part = next(p for p in lst.json()['parts'] if p['subject'] == subject)
    r = requests.get(BASE_URL + f'/api/rf/bank/part?exam=NEET&subject={subject}&h={part["hash"]}', headers=h, timeout=120)
    assert r.status_code == 200, r.text[:200]
    raw = r.content
    try:
        raw = gzip.decompress(raw)
    except OSError:
        pass  # the client already undid the gzip
    return json.loads(raw)


def rows_of(body):
    if isinstance(body, dict) and 'cards' in body:
        body = body['cards']
    out = {}
    for row in body:
        if isinstance(row, dict):
            out[row['id']] = row
        else:  # packed rows: the id comes first
            out[row[0]] = row
    return out


def test_offline_bank_context_cards_are_text_and_picture_cards_left_out():
    h = guest()
    ctx = DB.rf_cards.find_one({'exam': 'NEET', 'subject': 'Biology', 'diagram.context': True, 'batch': {'$exists': False}},
                               {'_id': 0, 'id': 1, 'chapter': 1})
    pic = DB.rf_cards.find_one({'exam': 'NEET', 'batch': 'bio-pictures-1', 'factory_out': {'$ne': True}}, {'_id': 0, 'id': 1})
    assert ctx and pic
    seen = {}
    for subject in ('Biology', 'Botany', 'Zoology'):
        try:
            seen.update(rows_of(bank_part(h, subject)))
        except StopIteration:
            continue
    assert seen, 'no Biology parts in the offline bank'
    if ctx['id'] in seen:
        row = seen[ctx['id']]
        assert not (isinstance(row, dict) and row.get('diagram')), ctx['id']
    assert pic['id'] not in seen
    out = [c['id'] for c in DB.rf_cards.find({'factory_out': True}, {'_id': 0, 'id': 1}).limit(200)]
    assert not set(out) & set(seen)


def test_factory_out_cards_are_never_dealt():
    out = DB.rf_cards.find_one({'factory_out': True, 'exam': 'NEET'}, {'_id': 0, 'id': 1, 'subject': 1, 'chapter': 1})
    if not out:
        return  # the latest release carries every sourced card
    from wc_neet import part_of
    subject = part_of('Biology', out['chapter']) or out['subject']
    h = guest()
    for _ in range(3):
        r = requests.post(BASE_URL + '/api/rf/sessions', json={'subject': subject, 'chapter': out['chapter'], 'count': 30, 'exam': 'NEET',
                                                                'request_id': 'TEST_' + uuid.uuid4().hex[:20]}, headers=h, timeout=60)
        assert r.status_code == 200, r.text[:200]
        assert out['id'] not in {c['id'] for c in r.json()['cards']}
