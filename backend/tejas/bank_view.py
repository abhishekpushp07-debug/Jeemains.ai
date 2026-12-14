"""Matched from the whole database (Phase 3, pocket 4): one shift as the owner and the publication see it. Reads only.
Each real question: its nearest 4 database questions (AI-checked pairs with the server's grade; else what the chapter tags share, with the
code's likeness), closest first, never "Not a match", never a pair the owner took away, never a source the students did not see before the
shift. Then the shift's 38–51 choice and its five checks ("Pakki jaanch")."""
from pymongo.errors import DuplicateKeyError

from . import bank_pick as P
from . import bank_routes as BR
from . import matched_grade as G
from . import matched_store as S
from .bank_match import cards, eligible, pairs, reals, shift_start, summaries
from .db import db, now

removed = db.tejas_bank_removed
REAL = {'number': 1, 'subject': 1, 'format': 1, 'set_id': 1, 'qid': 1, 'read.paths': 1, 'read.fingerprint.F3': 1, 'read.fingerprint.F10': 1}
SUMMARY = ('set_id', 'title', 'date', 'shift', 'origin', 'asked', 'read', 'checked', 'matched', 'red', 'green', 'checks')


async def limits():
    st = await db.tejas_yaad_settings.find_one({'_id': 'yaad'}, {'low': 1, 'high': 1}) or {}
    return int(st.get('low') or P.LOW), int(st.get('high') or P.HIGH), (await S.settings()).get('gate') or P.GATE


def match(card, rung, score, real, c, start, paper, extra):
    places = eligible(c, paper, start)
    rfp, cfp = (real.get('read') or {}).get('fingerprint') or {}, (c.get('read') or {}).get('fingerprint') or {}
    fmt = 'integer' if real.get('format') == 'numerical' else 'mcq'
    return {'card': card, 'rung': rung, 'name': G.NAMES[rung], 'score': round(float(score or 0), 1), 'visible_from': places[0]['visible_from'],
            'same_form': bool(rfp.get('F3')) and rfp.get('F3') == cfp.get('F3') and rfp.get('F10') == cfp.get('F10'),
            'same_format': c.get('type') == fmt, 'sources': [x['label'] for x in places], 'locations': places, **extra}


async def view(set_id):
    paper = await S.col('papers').find_one({'_id': set_id})
    if not paper:
        raise LookupError('Yeh paper Matched mein nahi hai.')
    ver = ((await summaries.find_one({'_id': set_id}, {'ver': 1})) or {}).get('ver', 0)   # read before building: a change meanwhile shows
    done = await cards.count_documents({'read.state': 'done'})   # a card read since can change the tag matches
    rs = [r async for r in S.col('reals').find({'paper': set_id}, REAL).sort('number', 1)]
    bs = {b['_id']: b async for b in reals.find({'paper': set_id})}
    gone = {(x['real'], x['card']) async for x in removed.find({'paper': set_id, 'on': True}, {'real': 1, 'card': 1})}
    ps = {}
    async for p in pairs.find({'paper': set_id}):
        ps.setdefault(p['real'], []).append(p)
    out = await build(paper, rs, bs, ps, gone)
    try:
        await summaries.update_one({'_id': set_id}, {'$set': {'summary': {k: out[k] for k in SUMMARY}, 'built': ver, 'yaad_read': done, 'at': now()}}, upsert=True)
    except DuplicateKeyError:   # two builds at once: the other one saved it
        pass
    return out


async def build(paper, rs, bs, ps, gone):
    """The shift's nearest matches, its 38–51 choice and its five checks: a real shift (view above) or an Abhyaas run (plan 1C.4)."""
    start, (low, high, gate) = shift_start(paper), await limits()
    keys = {p['card'] for v in ps.values() for p in v} | {c['card'] for b in bs.values() for c in b.get('candidates') or []}
    cs = {c['_id']: c async for c in cards.find({'_id': {'$in': list(keys)}}, {'locations': 1, 'read.paths': 1, 'read.fingerprint.F3': 1,
                                                                             'read.fingerprint.F10': 1, 'type': 1})}
    rows = []
    for r in rs:
        ms, checked = [], set()
        for p in ps.get(r['_id'], []):
            c = cs.get(p['card'])
            if p.get('grade') not in P.LADDER:
                continue   # the AI's "Not a match" is never shown; what the tags share still may be, by its own name
            checked.add(p['card'])
            if not c or not eligible(c, paper, start):
                continue
            ms.append(match(p['card'], p['grade'], p.get('score'), r, c, start, paper,
                            {'transfer': p.get('transfer'), 'agree': p.get('agree') or '', 'why': p.get('why') or '', 'by': 'ai',
                             'removed': (r['_id'], p['card']) in gone}))
        for x in (bs.get(r['_id']) or {}).get('candidates') or []:
            c = cs.get(x['card'])
            if x['card'] in checked or not c or not eligible(c, paper, start):
                continue
            rung = BR.tag_rung((r.get('read') or {}).get('paths'), (c.get('read') or {}).get('paths'))
            if rung:
                ms.append(match(x['card'], rung, x['score'] * 100, r, c, start, paper, {'transfer': None, 'agree': '', 'why': '', 'by': 'tags',
                                                                                         'removed': (r['_id'], x['card']) in gone}))
        b = bs.get(r['_id']) or {}
        near, all_gone = P.nearest(ms), (r['_id'], '*') in gone
        # a match the owner took away leaves its place empty: the next one never moves up into it (pocket 7)
        rows.append({'real': r['_id'], 'number': r.get('number'), 'subject': r.get('subject'), 'stage': b.get('stage') or 'waiting',
                     'read': bool((r.get('read') or {}).get('paths')), 'nearest': [] if all_gone else [m for m in near if not m['removed']],
                     'removed': [m for m in near if m['removed']], 'all_removed': all_gone})
    best = [(x['real'], x['nearest'][0]) for x in rows if x['nearest']]
    pick = P.choose(best, low, high, gate)
    again = P.signature(P.choose(list(reversed(best)), low, high, gate)['chosen'])
    chosen = {rid for rid, _ in pick['chosen']}
    for x in rows:
        x['chosen'] = x['real'] in chosen
    asked = paper.get('questions') if isinstance(paper.get('questions'), int) and paper['questions'] > 0 else len(rs)
    read = sum(1 for x in rows if x['read'])
    checked = sum(1 for x in rows if x['stage'] == 'done')
    marks = P.checks(asked, read, checked, pick, start, low, high, again)
    stuck = sum(1 for x in rows if x['stage'] == 'failed')
    return {'set_id': paper['_id'], 'title': paper.get('title') or '', 'date': paper.get('date'), 'shift': paper.get('shift'), 'origin': paper.get('origin'),
            'asked': asked, 'read': read, 'checked': checked, 'matched': len(pick['chosen']), 'more_firm': len(pick['more_firm']), 'filled': pick['filled'],
            'red': pick['red'], 'checks': marks, 'green': all(m['ok'] for m in marks), 'rows': rows, 'limits': {'low': low, 'high': high, 'gate': gate},
            'signature': P.signature(pick['chosen']), 'stuck': stuck, 'one_ai': bool(paper.get('one_ai')), 'student_hidden': bool(paper.get('student_hidden'))}
