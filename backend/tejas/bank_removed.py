"""Owner's "Hataye hue" screen (read only): every match, whole question and whole paper the owner has taken off the students' page and
not put back yet, newest first. Undo uses the doors that already exist (bank remove with on=False, bank hide with on=False)."""
from . import bank_view as BV
from . import matched_grade as G
from . import matched_publish as MPub
from .bank_match import words_of
from .db import db

LIMIT = 500   # newest first; more than this many open removals is not a real case


def _snip(t, n=180):
    t = ' '.join(str(t or '').split())
    return t if len(t) <= n else t[:n - 1] + '…'


def _paper(p):
    return {'set_id': p['_id'], 'title': p.get('title') or p['_id'], 'shift_id': MPub.shift_id(p) or '', 'origin': p.get('origin') or ''}


async def log():
    rows = [x async for x in BV.removed.find({'on': True}, {'paper': 1, 'real': 1, 'card': 1, 'at': 1}).sort('at', -1).limit(LIMIT)]
    hidden = [p async for p in BV.S.col('papers').find({'student_hidden': True}, {'title': 1, 'date': 1, 'shift': 1, 'origin': 1, 'hidden_at': 1})
              .sort('hidden_at', -1).limit(LIMIT)]
    papers = {p['_id']: p async for p in BV.S.col('papers').find({'_id': {'$in': list({x['paper'] for x in rows})}},
                                                                 {'title': 1, 'date': 1, 'shift': 1, 'origin': 1})}
    reals = {r['_id']: r async for r in BV.S.col('reals').find({'_id': {'$in': [x['real'] for x in rows]}}, {'number': 1, 'subject': 1})}
    ids = list({x['card'] for x in rows if x['card'] != '*'})
    cards = {c['_id']: c async for c in db.tejas_yaad_cards.find({'_id': {'$in': ids}}, {'text': 1, 'figure.text': 1, 'read.by': 1, 'locations.label': 1})}
    grades = {(p['real'], p['card']): p.get('grade') async for p in db.tejas_bank_pairs.find(
        {'real': {'$in': [x['real'] for x in rows]}, 'card': {'$in': ids}}, {'real': 1, 'card': 1, 'grade': 1})}
    matches = []
    for x in rows:
        p, r, c = papers.get(x['paper']), reals.get(x['real']) or {}, cards.get(x['card']) or {}
        whole = x['card'] == '*'
        matches.append({**(_paper(p) if p else {'set_id': x['paper'], 'title': x['paper'], 'shift_id': '', 'origin': ''}),
                        'real': x['real'], 'card': x['card'], 'whole_question': whole, 'number': r.get('number'), 'subject': r.get('subject') or '',
                        'text': '' if whole else _snip(words_of(c)), 'sources': [] if whole else [loc.get('label') for loc in c.get('locations') or []][:3],
                        'grade': '' if whole else G.NAMES.get(grades.get((x['real'], x['card'])) or '', ''), 'at': x.get('at')})
    return {'papers': [{**_paper(p), 'at': p.get('hidden_at')} for p in hidden], 'matches': matches,
            'counts': {'papers': len(hidden), 'questions': sum(m['whole_question'] for m in matches),
                       'matches': sum(not m['whole_question'] for m in matches)}}
