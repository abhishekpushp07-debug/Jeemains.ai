# T1 iteration 233/234: read-only backend sanity for the picture pocket (counts kept, letter spacing, label text, context letters).
#   cd /app/backend && python3 -m pytest -n 0 tests/test_t1_iter233_pictures_sanity.py -v
# iteration 234: spacing at the real solo picture size at 340 px (248 x 124), context pictures excluded (no letters now),
# context pictures carry no marks (DB + release file), banned label leftovers absent.
import json
import re

from test_t1_wc_v6p2_cards import DB

LIVE = {'exam': 'NEET', 'retired': {'$ne': True}, 'factory_out': {'$ne': True}, 'diagram.kind': 'picture'}
SMALLEST_W, SMALLEST_H, GAP = 248, 124, 13
RELEASE = '/app/backend/wc_cards_sourced.json'


def live_lettered():
    return list(DB.rf_cards.find({**LIVE, 'diagram.context': {'$ne': True}, 'diagram.picture.marks.1': {'$exists': True}},
                                 {'_id': 0, 'id': 1, 'diagram': 1, 'prompt': 1}))


def min_gap(p):
    m = p['marks']
    return min(((a['x'] - b['x']) ** 2 + (a['y'] - b['y']) ** 2) ** 0.5 for i, a in enumerate(m) for b in m[i + 1:])


def live_text():
    cur = DB.rf_cards.find({'exam': 'NEET', 'retired': {'$ne': True}, 'factory_out': {'$ne': True}, 'batch': {'$exists': True}},
                           {'_id': 0, 'id': 1, 'prompt': 1, 'options': 1, 'explain': 1, 'diagram.title': 1, 'diagram.kind': 1, 'diagram.context': 1})
    for c in cur:
        yield c, ' | '.join([c.get('prompt') or '', *(c.get('options') or []), c.get('explain') or '', (c.get('diagram') or {}).get('title') or ''])


# Counts: nothing deleted
def test_neet_counts_kept():
    assert DB.rf_cards.count_documents({'exam': 'NEET', 'batch': {'$exists': False}}) == 8083
    assert DB.rf_cards.count_documents({'exam': 'NEET'}) == 13558


# Letter spacing at the smallest display size (124 px high, 248 px wide = solo paper at 340 px) >= 13 px
def test_live_lettered_spacing_at_smallest_size():
    cards = live_lettered()
    assert len(cards) > 900
    bad = []
    for c in cards:
        p = c['diagram']['picture']
        s = min(SMALLEST_W / p['w'], SMALLEST_H / p['h'])
        g = min_gap(p) * s
        if g < GAP - 0.01:
            bad.append((c['id'], p['id'], round(g, 1)))
    print('live lettered', len(cards), 'crowded', len(bad), bad[:10])
    assert not bad


# Context pictures carry no letters, in the DB and in the served release file
def test_context_pictures_have_no_marks():
    db_bad = [c['id'] for c in DB.rf_cards.find({**LIVE, 'diagram.context': True, 'diagram.picture.marks.0': {'$exists': True}}, {'_id': 0, 'id': 1})]
    rel = json.load(open(RELEASE))
    rel_ctx = [a for a in rel['attach'] if (a.get('diagram') or {}).get('context')]
    rel_bad = [a['card'] for a in rel_ctx if (a['diagram'].get('picture') or {}).get('marks')]
    rel_bad += [c['id'] for c in rel['cards'] if (c.get('diagram') or {}).get('context') and (c['diagram'].get('picture') or {}).get('marks')]
    print('db ctx with marks', len(db_bad), 'release ctx', len(rel_ctx), 'with marks', len(rel_bad))
    assert len(rel_ctx) > 500
    assert not db_bad and not rel_bad, (db_bad[:5], rel_bad[:5])


# The asked letter is drawn on the figure
def test_target_letter_is_on_the_figure():
    bad = [c['id'] for c in live_lettered() if c['diagram'].get('target') and c['diagram']['target'] not in {m['letter'] for m in c['diagram']['picture']['marks']}]
    assert not bad, bad[:10]


# Label text: no "Ell membrane", no Title Case leftovers, no 'CO,' / 'the his bundle'
BANNED = re.compile(r'\bEll membrane|middle Lamella|Middle Lamella|loop of henle|islets of langerhans|Red Blood Cell with antigen|ATP Synthase subunits'
                    r'|Cytochrome Oxidase subunits|Cloacal Aperture|Unaffected Carrier|\bCO, enters|\bthe his bundle')


def test_label_text_clean():
    bad = [(c['id'], txt[:90]) for c, txt in live_text() if BANNED.search(txt)]
    print('banned', len(bad), bad[:5])
    assert not bad


# Event / count / fragment labels not asked as parts on lettered figures
EVENTS = re.compile(r'(?i)^(AV valves close|semilunar valves (open|close)|direction of blood flow|affected 1 in 4 chance|2nd cycle|2 pyruvic acid|spongy|palisade|right bundle)$')


def test_no_event_fragment_labels_on_lettered_cards():
    bad = []
    for c in DB.rf_cards.find({**LIVE, 'diagram.target': {'$nin': ['', None]}}, {'_id': 0, 'id': 1, 'options': 1, 'answer': 1}):
        hit = [o for o in c.get('options') or [] if EVENTS.match(o.strip())]
        if hit:
            bad.append((c['id'], hit))
    print('event labels', len(bad), bad[:8])
    assert not bad
