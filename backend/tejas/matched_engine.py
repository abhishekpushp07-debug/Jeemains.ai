"""Matched: the real JEE Main papers and the count. A real paper is a paper of the 2027 Jan Attempt (matched_intake brings it in by
itself) or a website PYQ paper of 2027 or later the owner adds by hand as memory-based or NTA. A PYQ dated before 2027 (2025, 2026)
is part of our database, matched against, never a real paper (owner, 5 Dec). An exam shift is counted once, by its
NTA paper when there is one. A mock's count: for each AITS question the strongest rung it reaches
with any counted real question (the AI grade of a checked pair, else what the tags say: same subtopic, topic or chapter), then the gate
of matched_grade.mock_view. An AITS day after the shift counts like any other. Only tejas_matched_* is written."""
import time

from pymongo import ReturnDocument, UpdateOne

from .exam_profile import nl   # noqa: E402  Matched owner words on NeetLive
from . import matched_grade as G
from . import matched_rubric as R
from . import matched_store as S
from .attempt_papers import ATTEMPTS
from .book_store import identity
from .db import audit, db, now

ORIGINS = ('memory', 'nta')
PAIR_STATES = ('SUGGESTED', 'CONFIRMED', 'REMOVED')
_cache = {'at': 0, 'key': None, 'value': None}
# Papers added by hand (rehearsal). An attempt's own papers (2027 Jan) are not in this list: matched_intake brings them in by itself.
SETS = {'test_kind': 'pyq', 'exam': R.EXAM_KEY, 'is_deleted': {'$ne': True}, 'catalog_section_id': {'$nin': list(ATTEMPTS)}}
FIRST = '2027-01-01'   # the first attempt Matched is for; an older PYQ belongs to the database
IN_DATABASE = ('2025 aur 2026 ke PYQ hamare database ka hissa hain: 2027 ke real papers inse (aur AITS, High Chance, Bloodline, '
               'Wing Fire, Chapter-wise se) milaaye jaate hain. Real paper sirf 2027 aur aage ke attempt ke hote hain.')


def in_database(p):
    """A paper added by hand dated before 2027: a PYQ of our database, not a real paper."""
    return not p.get('auto') and str(p.get('date') or '') < FIRST


def subject_of(q):
    text = G.norm(q.get('subject') or q.get('section'))
    return next((s for s in R.SUBJECTS if text.startswith(s.casefold()[:4])), '')


def paper_view(p):
    site = p.get('site') or {}
    return {'set_id': p['_id'], **{k: p.get(k) for k in ('title', 'date', 'shift', 'origin', 'on', 'questions', 'created_at', 'updated_at')},
            'auto': bool(p.get('auto')), 'site': {'state': site.get('state') or '', 'gone': bool(site.get('gone')), 'why': site.get('why') or ''}}


async def candidates():
    reg = {p['_id']: paper_view(p) async for p in S.col('papers').find({})}
    rows = await db.tejas_sets.find(SETS, {'_id': 0, 'id': 1, 'title': 1, 'display_title': 1, 'pyq_date': 1, 'pyq_shift': 1, 'pyq_year': 1,
                                           'count': {'$size': '$questions'}}).sort([('pyq_date', -1), ('pyq_shift', 1)]).limit(300).to_list(300)
    return [{'set_id': r['id'], 'title': r.get('display_title') or r.get('title') or '', 'date': r.get('pyq_date') or str(r.get('pyq_year') or ''),   # a PYQ with only its year 'shift': r.get('pyq_shift') or 0,
             'count': r['count'], 'registered': reg.get(r['id'])} for r in rows]


async def register(set_id, origin, actor):
    s = await db.tejas_sets.find_one({**SETS, 'id': set_id}, {'_id': 0, 'id': 1, 'title': 1, 'display_title': 1, 'pyq_date': 1, 'pyq_shift': 1,
                                                             **{'questions.' + k: 1 for k in ('id', 'subject', 'section', 'type', 'number', 'answer')}})
    if not s:
        raise LookupError(nl('Website par yeh JEE Main PYQ paper nahi mila.') if R.EXAM == 'jee-main' else f'Website par yeh {R.EXAM_KEY} PYQ paper nahi mila.')
    if in_database({'date': s.get('pyq_date')}):
        raise ValueError(IN_DATABASE)
    t, qs = now(), s.get('questions') or []
    old = await S.col('papers').find_one_and_update({'_id': set_id}, {'$set': {'origin': origin, 'on': True, 'updated_at': t, 'by': actor}, '$setOnInsert': {
        'title': s.get('display_title') or s.get('title') or '', 'date': s.get('pyq_date') or '', 'shift': s.get('pyq_shift') or 0, 'questions': len(qs),
        'created_at': t}}, upsert=True)
    ops = [UpdateOne({'_id': identity('matched-real', set_id, q['id'])}, {'$setOnInsert': {
        'paper': set_id, 'set_id': set_id, 'qid': q['id'], 'number': int(str(q.get('number') or i + 1)) if str(q.get('number') or i + 1).isdigit() else i + 1,
        'subject': subject_of(q), 'format': 'mcq' if q.get('type') == 'mcq' else 'numerical', 'answer': q.get('answer'), 'stage': 'queued', 'tries': 0,
        'created_at': t}}, upsert=True) for i, q in enumerate(qs) if q.get('id')]
    if ops:
        await S.col('reals').bulk_write(ops, ordered=False)
    if old and old.get('origin') != origin:
        await regrade(set_id, origin)
    await audit(actor, 'matched.paper', set_id, origin)
    from . import matched_ai
    matched_ai.kick()
    return paper_view(await S.col('papers').find_one({'_id': set_id}))


async def regrade(set_id, origin):
    """A paper's origin changed: the grades follow (an A on a memory-based paper is held at B), from the verdicts already given."""
    ops = []
    async for p in S.col('pairs').find({'paper': set_id, 'model1': {'$exists': True}}, {'model1': 1}):
        m = p['model1']
        score, grade = G.grade(m['verdicts'], m['same_data'], m['transfer'], memory_based=origin == 'memory')
        ops.append(UpdateOne({'_id': p['_id']}, {'$set': {'model1.score': score, 'model1.grade': grade, 'machine_grade': grade}}))
    if ops:
        await S.col('pairs').bulk_write(ops, ordered=False)


async def change_paper(set_id, on, origin, actor):
    p = await S.col('papers').find_one({'_id': set_id})
    if not p:
        raise LookupError('Yeh paper Matched mein nahi hai.')
    if origin and p.get('auto'):
        raise ValueError(nl('Is paper ki kism uski apni row se badalti hai: Master › JEE Main › 2027 Jan Attempt › Pehchaan. Matched khud usi ke saath chalta hai.'))
    if on and in_database(p):
        raise ValueError(IN_DATABASE)
    upd = {'updated_at': now(), 'by': actor, **({'on': on} if on is not None else {}), **({'origin': origin} if origin else {})}
    await S.col('papers').update_one({'_id': set_id}, {'$set': upd})
    if origin and origin != p.get('origin'):
        await regrade(set_id, origin)
    await audit(actor, 'matched.paper_change', set_id, str(upd)[:200])
    if on:
        from . import matched_ai
        matched_ai.kick()
    return paper_view(await S.col('papers').find_one({'_id': set_id}))


async def to_database():
    """Upkeep: a 2025 / 2026 PYQ once added by hand as a real paper is set aside (on False) once; its reads and pairs are kept, nothing
    is deleted, and its questions stay in the database every 2027 paper is matched against. Writes nothing when none is left."""
    r = await S.col('papers').update_many({'auto': {'$ne': True}, 'on': True, '$or': [{'date': {'$lt': FIRST}}, {'date': None}]},
                                          {'$set': {'on': False, 'aside': 'database', 'updated_at': now(), 'by': 'upkeep'}})
    if r.modified_count:
        _cache['at'] = 0
        from . import matched_pairs
        matched_pairs.forget()
        await audit('upkeep', 'matched.pyq_to_database', 'papers', f'{r.modified_count} old PYQ papers set aside: they are our database, not real papers')
    return r.modified_count


async def paper_detail(set_id):
    p = await S.col('papers').find_one({'_id': set_id})
    if not p:
        raise LookupError('Yeh paper Matched mein nahi hai.')
    pairs = {}
    async for x in S.col('pairs').find({'paper': set_id}, {'real': 1, 'card': 1, 'machine_grade': 1, 'owner_grade': 1, 'status': 1, 'model1.score': 1,
                                                          'model1.transfer': 1, 'model1.differences': 1, 'why': 1, 'revision': 1, 'pool_rank': 1}):
        x['id'] = x.pop('_id')
        x['grade'] = x.get('owner_grade') or x.get('machine_grade')
        pairs.setdefault(x['real'], []).append(x)
    reals = []
    async for r in S.col('reals').find({'paper': set_id, 'stage': {'$ne': 'gone'}}, {'read.paths': 1, 'read.fingerprint.F1': 1, 'read.key_agrees': 1, 'read.problems': 1, 'number': 1,
                                                          'subject': 1, 'format': 1, 'stage': 1, 'pool': 1, 'shortlist': 1, 'tries': 1}).sort('number', 1):
        mine = sorted(pairs.get(r['_id'], []), key=lambda x: G.GRADES.index(x['grade']) if x['grade'] in G.GRADES else 9)
        reals.append({**{k: r.get(k) for k in ('number', 'subject', 'format', 'stage', 'pool', 'tries')}, 'id': r['_id'],
                      'path': ((r.get('read') or {}).get('paths') or [{}])[0], 'concept': ((r.get('read') or {}).get('fingerprint') or {}).get('F1', ''),
                      'key_agrees': (r.get('read') or {}).get('key_agrees'), 'pairs': mine})
    return {'paper': paper_view(p), 'reals': reals}


async def change_pair(pid, status, owner_grade, note, expected, actor):
    if status not in PAIR_STATES or (owner_grade is not None and owner_grade not in G.GRADES):
        raise ValueError('Status ya grade samajh nahi aaya.')
    p = await S.col('pairs').find_one({'_id': pid}, {'card': 1})
    if p:
        await S.not_held(p['card'])
    r = await S.col('pairs').find_one_and_update({'_id': pid, 'revision': expected}, {'$set': {'status': status, 'owner_grade': owner_grade, 'note': note[:1000],
                                                 'passed_by': actor, 'passed_at': now()}, '$inc': {'revision': 1}}, return_document=ReturnDocument.AFTER)
    if not r:
        if not await S.col('pairs').find_one({'_id': pid}, {'_id': 1}):
            raise LookupError('Jodi nahi mili.')
        raise StateError('Jodi abhi kisi aur ne badli. Dobara kholiye.')
    await S.history(r['card'], 'pair', {'pair': pid, 'status': status, 'owner_grade': owner_grade}, actor)
    _cache['at'] = 0
    return {**r, 'id': r.pop('_id')}


StateError = S.StateError


def card_paths(c, subject, alias):
    fam1 = (c.get('family') or {}).get('family')
    out = []
    for i, (ch, top, sub) in enumerate(c.get('paths') or []):
        fam = fam1 if i == 0 and fam1 else S.family_of(alias, subject, ch) if ch else ''
        out.append((G.norm(fam), G.norm(top), G.norm(sub)))
    if not out and fam1:
        out.append((G.norm(fam1), G.norm(c['family'].get('topic_a')), G.norm(c['family'].get('subtopic_a'))))
    f = c.get('family') or {}
    fam_a = f.get('family_a') or next(iter(f.get('others') or []), '') if f.get('rule') == 'BOOK_LABEL_B' and f.get('topic_a') else ''
    if fam_a:   # Source A and B name different chapters: A's chapter with A's own topic is a path too
        out.append((G.norm(S.family_of(alias, subject, fam_a)), G.norm(f['topic_a']), G.norm(f.get('subtopic_a'))))
    return out


def standing(ps):
    """The papers that count for one exam shift, among those the owner keeps in the count. Papers added by hand: the NTA paper(s), else the
    memory-based one(s). An attempt's own papers: exactly one that is still a test on the website; NTA before memory-based, then the one
    that is Live, then the newest."""
    there = [p for p in ps if p.get('auto') and not (p.get('site') or {}).get('gone')]
    if there:
        return [max(there, key=lambda p: (p.get('origin') == 'nta', (p.get('site') or {}).get('state') == 'live', (p.get('site') or {}).get('at') or 0, p['_id']))]
    hand = [p for p in ps if not p.get('auto')]
    return [x for x in hand if x.get('origin') == 'nta'] or hand


def counted(papers):
    by = {}
    for p in papers:
        if p.get('on'):
            by.setdefault((p.get('date'), p.get('shift')), []).append(p)
    return [p for ps in by.values() for p in standing(ps)]


async def counted_papers():
    """One paper per exam shift: see standing()."""
    return counted([p async for p in S.col('papers').find({'on': True})])


async def ladder(fresh=False):
    st = await S.settings()
    marks = sorted([(p['_id'], p.get('on'), p.get('origin'), p.get('date'), p.get('shift'), repr(p.get('site')))
                    async for p in S.col('papers').find({}, {'on': 1, 'origin': 1, 'date': 1, 'shift': 1, 'site.gone': 1, 'site.mark': 1})])
    key = (st['revision'], tuple(marks), await S.col('pairs').estimated_document_count(), await S.col('reals').estimated_document_count())
    if not fresh and _cache['key'] == key and time.monotonic() - _cache['at'] < 15:
        return _cache['value']
    papers = await counted_papers()
    ids, alias = [p['_id'] for p in papers], await S.aliases()
    keys = {s: {'S': set(), 'T': set(), 'F': set()} for s in R.SUBJECTS}
    reals = {}
    # 'gone': a question that changed or left its paper since it was read (matched_intake); its read and its pairs are kept but not counted
    async for r in S.col('reals').find({'paper': {'$in': ids}, 'read.paths': {'$exists': True}, 'stage': {'$ne': 'gone'}}, {'subject': 1, 'read.paths': 1, 'paper': 1}):
        reals[r['_id']] = r
        k = keys.get(r['subject'])
        for p in r['read']['paths'] if k else []:
            fam, top, sub = G.norm(p.get('family')), G.norm(p.get('topic')), G.norm(p.get('subtopic_family'))
            if fam:
                k['F'].add(fam)
                if top:
                    k['T'].add((fam, top))
                    if sub:
                        k['S'].add((fam, top, sub))
    best, real_best = {}, {}
    async for p in S.col('pairs').find({'paper': {'$in': ids}, 'status': {'$ne': 'REMOVED'}}, {'card': 1, 'machine_grade': 1, 'owner_grade': 1, 'real': 1}):
        g = p.get('owner_grade') or p.get('machine_grade')
        if g in G.LADDER and p['real'] in reals:
            best[p['card']] = G.better(best.get(p['card']), g)
            real_best[p['real']] = G.better(real_best.get(p['real']), g)
    tiers = {m: {} for m in range(1, R.MOCKS + 1)}
    meta = {m: {'cards': 0, 'attached': 0, 'read': 0} for m in tiers}
    async for c in S.col('cards').find({}, {'mock': 1, 'q': 1, 'brief.subject': 1, 'paths': 1, 'family': 1, 'link.state': 1, 'read.state': 1}):
        if c.get('mock') not in tiers:
            continue
        subject = (c.get('brief') or {}).get('subject') or (c.get('family') or {}).get('subject')
        held = (c.get('link') or {}).get('state') == S.HELD   # its address holds another question now
        tier = None if held else best.get(c['_id'])
        if subject in keys and not held:
            tier = G.better(tier, G.tag_tier(card_paths(c, subject, alias), keys[subject]))
        tiers[c['mock']][c['q']] = tier
        m = meta[c['mock']]
        m['cards'] += 1
        m['attached'] += (c.get('link') or {}).get('state') == 'attached'
        m['read'] += (c.get('read') or {}).get('state') == 'done'
    mocks = [{'mock': m, **meta[m], **G.mock_view(tiers[m], st['aim'], st['floor'], st['gate'])} for m in tiers]
    shifts = []
    for p in papers:
        mine = [rid for rid, r in reals.items() if r['paper'] == p['_id']]
        each = {t: sum(1 for rid in mine if real_best.get(rid) == t) for t in G.LADDER[:5]}
        upto = sum(each[t] for t in G.LADDER[:G.LADDER.index(st['gate']) + 1] if t in each)
        shifts.append({**paper_view(p), 'read': len(mine), 'each': each, 'hits': upto})
    value = {'mocks': mocks, 'shifts': shifts, 'settings': {k: st[k] for k in ('aim', 'floor', 'gate')}, 'names': G.NAMES, 'ladder': list(G.LADDER),
             'papers_counted': len(papers), 'reals_read': len(reals), 'at': now()}
    _cache.update(at=time.monotonic(), key=key, value=value)
    return value
