"""Matched engine, pocket 2: every JEE Main database card's fields from what the website already holds. No AI, no money.
Reads (never writes) the Matched AITS cards with the owner's two workbooks and edits, the readings already paid for (AITS cards and the
asli-paper questions), the High Chance list (the owner's sheet), the Score 200 DNA and each card's own chapter on the website. Writes only
each Yaad card's 'card' and, on a PYQ card still unread, the reading of that same question already paid for. Same inputs, same cards."""
import re

from pymongo import UpdateOne

from . import card_fields as CF
from . import exam_pack as EP
from . import matched_ai as A
from . import matched_cards as MC
from . import matched_grade as G
from . import matched_rubric as R
from . import matched_store as S
from . import yaad_cards as Y
from .db import db, now
from .exam_pack import home

PACK = home()   # the home exam's pack (JeeLive: jee-main)
cards = db.tejas_yaad_cards
SCORE200 = ('Bloodline', 'Wing Fire')


async def topics(subject):
    """Matched's chapter list of the subject (A._topics); while the Engine Pack has none, the home pack's own chapters and topics when it
    carries them (NeetLive: the 82 NCERT chapters). (lines 'family | topic | subtopic', families)."""
    lines, fams = await A._topics(subject)
    if not fams:
        for f in EP.load(PACK).chapters.get('families') or []:
            if f.get('subject') == subject:
                fams.append(f['family'])
                lines += [f"{f['family']} | {t} | " for t in f.get('topics') or []]
    return lines, fams


def _ai(read, src, order):
    if not (read or {}).get('fingerprint'):
        return None
    p = (read.get('paths') or [{}])[0] or {}
    return {'kind': 'ai', 'from': src, 'order': order, 'tags': read['fingerprint'],
            'path': {'chapter': p.get('family'), 'topic': p.get('topic'), 'subtopic': p.get('subtopic_family')}}


async def _aits(keys=None):
    """{(set id, question id): [evidence]}: the owner's edits, the two workbooks (Source B's own Difficulty only where A gives no level)
    and the Matched AI's reading of that AITS question. keys: only these (set id, question id) places (one card's refill)."""
    f = {'link.set_id': {'$nin': [None, '']}, 'link.qid': {'$nin': [None, '']}}
    if keys is not None:
        f = {'$or': [{'link.set_id': s, 'link.qid': q} for s, q in keys]} if keys else {'_id': None}
    rows = [c async for c in S.col('cards').find(f, {'link': 1, 'sources': 1, 'overrides': 1, 'read': 1})]
    vals = await S._values([S._src(c, k) for c in rows for k in ('A', 'B')])
    out = {}
    for c in rows:
        b = vals.get(S._src(c, 'B'))
        fields, where, _, _ = MC.resolve(vals.get(S._src(c, 'A')), b, c.get('overrides'))
        ev = []
        for kind, mine in (('owner', lambda w: str(w or '').startswith('owner')), ('sheet', lambda w: w in ('A', 'B'))):
            got = {f: v for f, v in fields.items() if v is not None and mine(where.get(f))}
            if got:
                ev.append({'kind': kind, 'from': f'{kind}:AITS', 'order': 0, 'scores': got,
                           'path': {'chapter': got.get('path1_chapter'), 'topic': got.get('path1_topic'), 'subtopic': got.get('path1_subtopic')}})
        if (b or {}).get('b_level') is not None:
            ev.append({'kind': 'sheet', 'from': 'sheet:AITS', 'order': 1, 'difficulty': R.score(b['b_level'])})
        ev.append(_ai(c.get('read'), 'ai:AITS', 0))
        out[(c['link']['set_id'], c['link']['qid'])] = [e for e in ev if e]
    return out


async def _reals(keys=None):
    f = {'read.fingerprint': {'$exists': True}}
    if keys is not None:
        f['$or'] = [{'set_id': s, 'qid': q} for s, q in keys] or [{'_id': None}]
    return {(r.get('set_id'), r.get('qid')): r['read'] async for r in S.col('reals').find(f, {'set_id': 1, 'qid': 1, 'read': 1})}


async def _high_chance(ids=None):
    return {i['_id']: {'kind': 'sheet', 'from': 'sheet:High Chance', 'order': 2, 'path': {'chapter': i.get('chapter')}, 'difficulty': i.get('score'),
                       'level': i.get('level')} async for i in db.tejas_hc_items.find({} if ids is None else {'_id': {'$in': list(ids)}},
                                                                                    {'chapter': 1, 'score': 1, 'level': 1})}


async def _score200(pids=None):
    out = {}
    async for p in db.tejas_choice_papers.find({'test_kind': 'score200', 'user_id': None, 'score200.kind': 'original', **({} if pids is None else {'id': {'$in': list(pids)}})},
                                               {'id': 1, 'questions.id': 1, 'questions.source_evidence.score200': 1}):
        for q in p.get('questions') or []:
            d = (q.get('source_evidence') or {}).get('score200') or {}
            pr = d.get('primary') or {}
            out[(p['id'], q.get('id'))] = {'kind': 'sheet', 'from': 'sheet:Score 200 DNA', 'order': 3, 'level': d.get('level'),
                                           'path': {'chapter': pr.get('chapter'), 'topic': pr.get('topic'), 'subtopic': pr.get('subtopic')}}
    return out


def reused_read(read):
    return {'state': 'done', 'reused': 'pyq', 'fingerprint': read['fingerprint'], 'words': read.get('words') or [], 'visual': read.get('visual') or {},
            'paths': read.get('paths') or [], 'alt_families': list(read.get('alt_families') or [])[:2], 'at': read.get('at'), 'model': read.get('model')}


def evidence(c, aits, reals, hc, s200):
    """Everything known about one card, and the PYQ reading of the same question if there is one."""
    ev, pyq = [], None
    for kind, field, src in (('owner', 'owner_fields', 'owner'), ('sheet', 'sheet_fields', 'sheet:Card sheet'), ('ai', 'ai_fields', 'ai:Yaad')):
        if isinstance(c.get(field), dict):
            ev.append({**c[field], 'kind': kind, 'from': src, 'order': -1})
    for loc in c.get('locations') or []:
        key = (loc.get('set_id'), loc.get('question_id'))
        ev += aits.get(key, [])
        if key in reals:
            ev.append(_ai(reals[key], 'ai:PYQ', 1))
            pyq = pyq or reals[key]
        if loc.get('section') == 'High Chance':
            ev.append(hc.get(loc.get('question_id')))
        elif loc.get('section') in SCORE200:
            ev.append(s200.get(key))
    read = c.get('read') or {}
    if read.get('state') == 'done' and not read.get('reused'):
        ev.append(_ai(read, 'ai:Yaad', 2))
    ev.append({'kind': 'site', 'from': 'website', 'order': 0, 'path': {'chapter': c.get('chapter')}})
    return [e for e in ev if e], pyq


async def fill(pack_id=PACK, ids=None):
    """Brings every card's fields up to date (ids: only these cards, e.g. after the owner's edit or sheet). Writes only what changed;
    returns {cards, changed, reused}."""
    pack = EP.load(pack_id)
    want = {'gone': {'$ne': True}, **({} if ids is None else {'_id': {'$in': list(ids)}})}
    proj = {'locations': 1, 'chapter': 1, 'subject': 1, 'read': 1, 'card': 1, 'owner_fields': 1, 'sheet_fields': 1, 'ai_fields': 1}
    if ids is None:
        aits, reals, hc, s200 = await _aits(), await _reals(), await _high_chance(), await _score200()
    else:
        locs = [x async for c in cards.find(want, {'locations': 1}) for x in c.get('locations') or []]
        keys = {(x.get('set_id'), x.get('question_id')) for x in locs if x.get('set_id')}
        aits, reals = await _aits(keys), await _reals(keys)
        hc = await _high_chance({x.get('question_id') for x in locs if x.get('section') == 'High Chance'})
        s200 = await _score200({x.get('set_id') for x in locs if x.get('section') in SCORE200})
    alias = await S.aliases()
    t, ops, got = now(), [], {'cards': 0, 'changed': 0, 'reused': 0}
    async for c in cards.find(want, proj):
        ev, pyq = evidence(c, aits, reals, hc, s200)
        f = CF.build(pack, ev, lambda ch, s=c.get('subject'): G.norm(S.family_of(alias, s, ch)))
        got['cards'] += 1
        change, state = {}, (c.get('read') or {}).get('state')
        if f != c.get('card'):
            change.update(card=f, card_at=t)
            got['changed'] += 1
        if pyq and state in (None, 'unread', 'failed'):
            change['read'] = reused_read(pyq)
            got['reused'] += 1
        if change:
            ops.append(UpdateOne({'_id': c['_id'], 'gone': {'$ne': True}, 'read.state': state}, {'$set': change}))
    for n in range(0, len(ops), 500):
        await cards.bulk_write(ops[n:n + 500], ordered=False)
    if ids is None:
        await db.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'filled_at': t, 'filled': got}}, upsert=True)
    return got


_SUMS = {'cards': {'$sum': 1}, 'full': {'$sum': {'$cond': [{'$eq': ['$card.state', 'full']}, 1, 0]}},
         'unfilled': {'$sum': {'$cond': [{'$eq': [{'$ifNull': ['$card', None]}, None]}, 1, 0]}},
         **{k: {'$sum': {'$cond': [{'$in': [k, {'$ifNull': ['$card.missing', []]}]}, 1, 0]}} for k in CF.NEEDED}}


async def summary(pack_id=PACK):
    """Per section and in all: cards, full, which field is still empty, and where the filled ones came from. No AI."""
    pack = EP.load(pack_id)
    live = {'gone': {'$ne': True}}
    rows = {s: {'section': s, **{k: 0 for k in _SUMS}} for s in Y.SECTIONS}
    async for r in cards.aggregate([{'$match': live}, {'$unwind': '$sections'}, {'$group': {'_id': '$sections', **_SUMS}}]):
        if r['_id'] in rows:
            rows[r['_id']].update({k: r[k] for k in _SUMS})
    total = {k: 0 for k in _SUMS}
    async for r in cards.aggregate([{'$match': live}, {'$group': {'_id': None, **_SUMS}}]):
        total.update({k: r[k] for k in _SUMS})
    sources = {}
    for f, at in (('tags', '$card.tags.from'), ('level', '$card.level.from'), ('chapter', '$card.path.from.chapter')):
        sources[f] = {str(r['_id']): r['n'] async for r in cards.aggregate([{'$match': {**live, 'card': {'$exists': True}}},
                                                                             {'$group': {'_id': {'$ifNull': [at, 'khaali']}, 'n': {'$sum': 1}}}])}
    st = await db.tejas_yaad_settings.find_one({'_id': 'yaad'}, {'filled_at': 1, 'synced_at': 1}) or {}
    return {'pack': {'id': pack.id, 'name': pack.name, 'version': pack.version}, 'filled_at': st.get('filled_at'), 'synced_at': st.get('synced_at'),
            'total': total, 'sections': [rows[s] for s in Y.SECTIONS], 'sources': sources}


PAGE = 20
_ROW = {'subject': 1, 'type': 1, 'sections': 1, 'text': 1, 'card.state': 1, 'card.missing': 1, 'card.level.value': 1, 'card.path.value.chapter': 1,
        'ai_read.state': 1, 'review.ok': 1}


async def listing(section='', state='', q='', page=1, only='', subject='', level=''):
    """Pocket 3: one page of cards for the owner (section, full / still to fill, words or a Yaad id), in the reading order. Pocket 4: only
    the last sample, or the cards the AI has read, or put aside."""
    f = {'gone': {'$ne': True}}
    if section in Y.SECTIONS:
        f['sections'] = section
    if state:
        f['card.state'] = state
    if subject in Y.SUBJECTS:
        f['subject'] = subject
    if level:
        f['card.level.value'] = level
    if only == 'sample':
        last = await db.tejas_yaad_runs.find_one({'kind': 'sample'}, {'ids': 1}, sort=[('started_at', -1)]) or {}
        f['_id'] = {'$in': last.get('ids') or []}
    elif only in ('done', 'failed', 'held'):
        f['ai_read.state'] = only
    if q.strip():
        f['$or'] = [{'_id': q.strip()}, {'text': {'$regex': re.escape(q.strip()[:80]), '$options': 'i'}}]
    total = await cards.count_documents(f)
    rows = [{'id': c['_id'], 'subject': c.get('subject'), 'type': c.get('type'), 'sections': c.get('sections') or [], 'text': ' '.join(str(c.get('text') or '').split())[:140],
             'state': (c.get('card') or {}).get('state'), 'missing': (c.get('card') or {}).get('missing') or [], 'level': ((c.get('card') or {}).get('level') or {}).get('value'),
             'chapter': (((c.get('card') or {}).get('path') or {}).get('value') or {}).get('chapter') or '', 'ai': (c.get('ai_read') or {}).get('state'),
             'review': (c.get('review') or {}).get('ok')}
            async for c in cards.find(f, _ROW).sort([('order', 1), ('_id', 1)]).skip((page - 1) * PAGE).limit(PAGE)]
    return {'items': rows, 'total': total, 'page': page, 'pages': max(1, -(-total // PAGE))}


async def one(yid, pack_id=PACK):
    """Pocket 3: one card as the owner sees it: the paper's facts, every field with where it came from, and every place it sits."""
    c = await cards.find_one({'_id': yid}, {'subject': 1, 'type': 1, 'text': 1, 'options': 1, 'answer': 1, 'pictures': 1, 'locations': 1, 'sections': 1,
                                           'gone': 1, 'read.state': 1, 'read.reused': 1, 'card': 1, 'card_at': 1, 'ai_read': 1, 'review': 1})
    if not c:
        return None
    pack = EP.load(pack_id)
    return {'id': c['_id'], 'facts': {'subject': c.get('subject'), 'type': c.get('type'), 'answer': c.get('answer') or [], 'pictures': bool(c.get('pictures'))},
            'text': str(c.get('text') or '')[:3000], 'options': c.get('options') or [], 'gone': bool(c.get('gone')),
            'locations': [{k: x.get(k) for k in ('section', 'label', 'visible_from')} for x in c.get('locations') or []],
            'read': {'state': (c.get('read') or {}).get('state'), 'reused': (c.get('read') or {}).get('reused')}, 'card': c.get('card'), 'card_at': c.get('card_at'),
            'ai_read': c.get('ai_read'), 'review': {k: (c.get('review') or {}).get(k) for k in ('ok', 'note', 'at')} if c.get('review') else None,
            'names': {'tags': {f['id']: f.get('name') or f['id'] for f in pack.data['tags']['fields']}, 'levels': pack.level_names,
                      'scores': list(pack.score_fields)}}
