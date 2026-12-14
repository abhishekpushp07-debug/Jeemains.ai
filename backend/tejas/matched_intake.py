"""Matched: the real papers of an attempt (2027 Jan) come in by themselves. Once such a paper is a test (Live, Scheduled or Off; never a
Draft) it is registered here with its kind and its questions are queued for the AI: each is read once. A question that changed is read
once more, one that left is put aside; a paper that left the website (Library, deleted, a corrected version) is put aside with its reads
kept. Per exam shift one paper stands for the count (matched_engine.standing); the unread questions of the others wait.
Matched's cards are held against the website's Jod again each time that Jod was made anew (Master's "Jod banao").
Reads the website's papers and records; writes only tejas_matched_*. An old PYQ paper is still added by hand (rehearsal) and is never touched here."""
import hashlib
import json
import logging
import time

from pymongo import UpdateOne

from . import matched_ai as A
from . import matched_engine as E
from . import matched_rubric as R
from . import matched_store as S
from . import question_link as L
from .attempt_papers import ATTEMPTS, STATE, of_set
from .book_store import identity
from .canonical import database_now
from .db import audit, db, now, sets

log = logging.getLogger(__name__)
LIGHT = {**STATE, 'revision': 1, 'version': 1, 'is_deleted': 1, 'qa_only': 1}
QUESTION = {'_id': 0, **{'questions.' + k: 1 for k in ('id', 'number', 'type', 'subject', 'section', 'text', 'options', 'answer', 'q_refs.file_id')}}
WORK = ('queued', 'read', 'shortlisted')
_made = {'indexes': False}
_aits = {'at': 0.0, 'value': None}   # the AITS line is asked for on every poll of the page: one server remembers it for 20 seconds


def left(s):
    """'' while the paper is a test on the website, else why it is not."""
    if s is None or s.get('is_deleted'):
        return 'deleted'
    if s.get('archived'):
        return 'library'
    if s.get('status') == 'withdrawn':
        return 'withdrawn'
    return '' if s.get('status') == 'published' and not s.get('qa_only') and of_set(s) else 'draft'


def ckey(q):
    """Changes only when what the AI would read of a question changes."""
    seen = [q.get('type'), q.get('text'), q.get('options'), q.get('answer'), E.subject_of(q), [r.get('file_id') for r in q.get('q_refs') or []]]
    return hashlib.sha1(json.dumps(seen, sort_keys=True, default=str, ensure_ascii=False).encode()).hexdigest()[:20]


async def _indexes():
    if not _made['indexes']:
        await S.col('reals').create_index([('paper', 1), ('stage', 1)])
        await S.col('pairs').create_index([('paper', 1)])
        _made['indexes'] = True


async def _jod_run():
    """The run of the website's Jod that Matched's cards were not held against yet; '' when there is none, or one is being made right now."""
    from . import question_records as QR
    op = await QR.ops().find_one({'_id': QR.OP + R.EXAM}, {'run': 1, 'lease_until': 1}) or {}
    if not op.get('run') or op.get('lease_until', 0) > now():
        return ''
    j = await S.col('settings').find_one({'_id': 'join'}, {'jod_run': 1}) or {}
    return op['run'] if j.get('jod_run') != op['run'] and await S.col('cards').find_one({}, {'_id': 1}) else ''


async def _questions(sid, questions):
    """One built paper's questions against its Matched records. (newly queued, questions it has now)."""
    have = {}
    async for r in S.col('reals').find({'paper': sid}, {'qid': 1, 'ckey': 1, 'stage': 1, 'back': 1, 'number': 1}):
        have.setdefault(r['qid'], []).append(r)
    ops, queued, live, t = [], 0, set(), now()
    for i, q in enumerate(questions):
        if not q.get('id'):
            continue
        key, mine, n = ckey(q), have.get(q['id'], []), str(q.get('number') or i + 1)
        facts = {'number': int(n) if n.isdigit() else i + 1, 'subject': E.subject_of(q), 'format': 'mcq' if q.get('type') == 'mcq' else 'numerical', 'answer': q.get('answer')}
        hit = next((r for r in mine if r.get('ckey') == key), None) or next((r for r in mine if not r.get('ckey') and r['stage'] != 'gone'), None)
        if hit:
            live.add(hit['_id'])
            if hit['stage'] == 'gone':   # the question is as it was once before: what was read of it then comes back, nothing is read again
                stage = hit.get('back') or 'queued'
                queued += stage in WORK
                ops.append(UpdateOne({'_id': hit['_id']}, {'$set': {**facts, 'ckey': key, 'stage': stage, 'updated_at': t}, '$unset': {'back': ''}}))
            elif not hit.get('ckey') or hit.get('number') != facts['number']:   # a paper added by hand before, or a question that moved up the paper
                ops.append(UpdateOne({'_id': hit['_id']}, {'$set': {'ckey': key, 'number': facts['number']}}))
            continue
        rid = identity('matched-real', sid, q['id'], key) if mine else identity('matched-real', sid, q['id'])
        stage = 'queued' if facts['subject'] else 'held'   # held: the AI needs the subject to read it
        ops.append(UpdateOne({'_id': rid}, {'$setOnInsert': {'paper': sid, 'set_id': sid, 'qid': q['id'], **facts, 'ckey': key, 'stage': stage, 'tries': 0, 'created_at': t}}, upsert=True))
        live.add(rid)
        queued += stage == 'queued'
    for r in (r for rs in have.values() for r in rs):
        if r['_id'] not in live and r['stage'] != 'gone':   # changed or taken out of the paper: kept, out of the count and of the AI's line
            back = (r.get('back') or 'queued') if r['stage'] == 'parked' else r['stage']
            ops.append(UpdateOne({'_id': r['_id']}, {'$set': {'stage': 'gone', 'back': back, 'updated_at': t}}))
    for i in range(0, len(ops), 500):
        await S.col('reals').bulk_write(ops[i:i + 500], ordered=False)
    return queued, len(live)


async def _take(s, state, mark, old):
    sid, p, t = s['id'], of_set(s), now()
    full = await sets.find_one({'id': sid}, QUESTION) or {}
    queued, count = await _questions(sid, full.get('questions') or [])
    title = s.get('display_title') or s.get('title') or ''
    site = {'state': state, 'gone': False, 'why': '', 'at': s.get('start_at') or s.get('created_at') or 0, 'mark': mark, 'seen': t}
    await S.col('papers').update_one({'_id': sid}, {'$set': {'auto': True, 'origin': p['origin'], 'title': title, 'date': p['date'], 'shift': p['shift'], 'questions': count,
                                                               'site': site, 'updated_at': t}, '$setOnInsert': {'on': True, 'created_at': t, 'by': 'intake'}}, upsert=True)
    if old and old.get('origin') != p['origin']:
        await E.regrade(sid, p['origin'])
    if not old or not old.get('auto') or old.get('origin') != p['origin'] or (old.get('site') or {}).get('gone'):
        await audit('intake', 'matched.intake', sid, f"{title}: {count} questions, {p['origin']}")
    return queued


async def _left(sid, why):
    await S.col('papers').update_one({'_id': sid}, {'$set': {'auto': True, 'site.gone': True, 'site.why': why, 'site.state': 'gone', 'site.mark': '', 'updated_at': now()}})
    await audit('intake', 'matched.intake', sid, 'left the website: ' + why)
    return 0


async def _parking():
    """(papers whose unread questions must wait, papers whose waiting questions go on): only the paper that stands for its shift is read."""
    papers = [p async for p in S.col('papers').find({'auto': True}, {'auto': 1, 'on': 1, 'origin': 1, 'date': 1, 'shift': 1, 'site': 1})]
    if not papers:
        return [], []
    ids, stands = [p['_id'] for p in papers], {p['_id'] for p in E.counted(papers)}
    busy = await S.col('reals').distinct('paper', {'paper': {'$in': ids}, 'stage': {'$in': list(WORK)}})
    parked = await S.col('reals').distinct('paper', {'paper': {'$in': ids}, 'stage': 'parked'})
    return [i for i in busy if i not in stands], [i for i in parked if i in stands]


async def sync():
    """Brings Matched in line with the website's attempt papers. Writes nothing when nothing changed; None when another server is at it."""
    from .structure import test_state
    t = await database_now()
    rows = {s['id']: s async for s in sets.find({'catalog_section_id': {'$in': list(ATTEMPTS)}}, LIGHT).limit(2000)}
    have = {p['_id']: p async for p in S.col('papers').find({'$or': [{'auto': True}, {'_id': {'$in': list(rows)}}]})}
    plan = []
    for sid in sorted({*rows, *have}):
        s, old = rows.get(sid), have.get(sid)
        why = left(s)
        if why:
            if old and not (old.get('site') or {}).get('gone'):
                plan.append((sid, None, why, ''))
            continue
        state = test_state(s, t)
        mark = hashlib.sha1(repr((state, sorted((k, repr(v)) for k, v in s.items()))).encode()).hexdigest()
        if not old or not old.get('auto') or (old.get('site') or {}).get('mark') != mark:
            plan.append((sid, s, state, mark))
    join = await _jod_run()
    if not plan and not join and not any(await _parking()):
        return {'papers': 0, 'queued': 0}
    token = await S.take('intake', 120)
    if not token:
        return None
    try:
        await _indexes()
        queued = 0
        for sid, s, x, mark in plan:
            queued += await (_take(s, x, mark, have.get(sid)) if s else _left(sid, x))
        park, unpark = await _parking()
        for i in park:
            await S.col('reals').update_many({'paper': i, 'stage': {'$in': list(WORK)}}, [{'$set': {'back': '$stage', 'stage': 'parked'}}])
        for i in unpark:
            await S.col('reals').update_many({'paper': i, 'stage': 'parked'}, [{'$set': {'stage': {'$ifNull': ['$back', 'queued']}}}, {'$unset': 'back'}])
        E._cache['at'] = 0
        if join:
            await S.join('intake')
            await S.col('settings').update_one({'_id': 'join'}, {'$set': {'jod_run': join}})
            _aits['value'] = None
        if queued or unpark:
            A.kick()
        return {'papers': len(plan), 'queued': queued, 'parked': len(park), 'resumed': len(unpark), 'joined': bool(join)}
    finally:
        await S.release('intake', token)


async def safe_sync():
    """For a page or the 15-minute run: a fault here is logged and never stops them (False). None: another server is at it right now."""
    try:
        return await sync()
    except Exception:
        log.exception('matched intake')
        return False


async def routine():
    """The 15-minute run: the papers come in, and a real question left standing (a server that restarted mid-paper) is picked up again.
    Writes nothing when nothing waits; never raises."""
    await safe_sync()
    try:
        if (await S.settings())['ai_on'] and (await A._real_next())[0]:
            A.kick()
    except Exception:
        log.exception('matched intake: wake')


def _reach(stage, back, failed):
    """How far one question got: (read, shortlisted, checked, stopped)."""
    s = back if stage == 'parked' else stage
    if s in ('failed', 'held'):
        return failed in ('read', 'shortlisted'), failed == 'shortlisted', False, True
    return s in ('read', 'shortlisted', 'done'), s in ('shortlisted', 'done'), s == 'done', False


async def rows():
    """The attempt papers Matched took in, newest date first: where the AI stands on each, what stopped, which paper counts for its shift."""
    papers = [p async for p in S.col('papers').find({'auto': True})]
    if not papers:
        return []
    ids = [p['_id'] for p in papers]
    work = {i: dict.fromkeys(('total', 'read', 'shortlisted', 'checked', 'stopped', 'failed'), 0) for i in ids}
    async for g in S.col('reals').aggregate([{'$match': {'paper': {'$in': ids}, 'stage': {'$ne': 'gone'}}},
                                             {'$group': {'_id': {'p': '$paper', 's': '$stage', 'b': '$back', 'f': '$failed_stage'}, 'n': {'$sum': 1}}}]):
        k, w = g['_id'], work[g['_id']['p']]
        w['total'] += g['n']
        w['failed'] += g['n'] if k.get('s') == 'failed' else 0   # these go on with "Dobara"; one held for its subject needs the paper's Fix
        for name, yes in zip(('read', 'shortlisted', 'checked', 'stopped'), _reach(k.get('s'), k.get('b'), k.get('f'))):
            w[name] += g['n'] if yes else 0
    stopped = {i: [] for i in ids}
    async for r in S.col('reals').find({'paper': {'$in': ids}, 'stage': {'$in': ['failed', 'held']}}, {'paper': 1, 'number': 1, 'stage': 1, 'failed_stage': 1}).sort([('paper', 1), ('number', 1)]).limit(600):
        if len(stopped[r['paper']]) < 8:
            stopped[r['paper']].append({'id': r['_id'], 'number': r.get('number'), 'where': 'subject' if r['stage'] == 'held' else r.get('failed_stage') or 'queued'})
    gone = await S.col('reals').distinct('_id', {'paper': {'$in': ids}, 'stage': 'gone'})
    pairs = {x['_id']: x['n'] async for x in S.col('pairs').aggregate([{'$match': {'paper': {'$in': ids}, 'real': {'$nin': gone}}}, {'$group': {'_id': '$paper', 'n': {'$sum': 1}}}])}
    st, ai, lock = await S.settings(), await S.col('settings').find_one({'_id': 'ai'}) or {}, await S.col('locks').find_one({'_id': 'ai'}) or {}
    running = lock.get('until', 0) > now()
    # What keeps the AI from a waiting question: the owner's switch, or what the last run said when it stopped (daily allowance, the provider away).
    blocked = 'switch' if not st['ai_on'] else '' if running else ai.get('note') or ''
    stand = {(p.get('date'), p.get('shift')): p for p in E.counted(papers)}
    out = []
    for p in sorted(papers, key=lambda p: (p.get('date') or '', -(p.get('shift') or 0), p.get('origin') == 'nta', p['_id']), reverse=True):
        w, top = work[p['_id']], stand.get((p.get('date'), p.get('shift')))
        counted = bool(top) and top['_id'] == p['_id']
        waiting = w['total'] - w['checked'] - w['stopped']
        mine = bool(counted and waiting)   # only the paper that stands for its shift is read
        out.append({**E.paper_view(p), 'counted': counted, 'stand_in': '' if counted or not top else top.get('title') or '', 'work': {**w, 'waiting': waiting},
                    'stopped': stopped[p['_id']], 'pairs': pairs.get(p['_id'], 0), 'busy': mine and running and not blocked, 'why': blocked if mine else ''})
    return out


async def retry(set_id, actor):
    """"Dobara" on a paper: its stopped questions go on from the step that stopped; what was read is not read again."""
    if not await S.col('papers').find_one({'_id': set_id}, {'_id': 1}):
        raise LookupError('Yeh paper Matched mein nahi hai.')
    r = await S.col('reals').update_many({'paper': set_id, 'stage': 'failed'}, [{'$set': {'stage': {'$ifNull': ['$failed_stage', 'queued']}, 'tries': 0, 'updated_at': now()}},
                                                                             {'$unset': 'failed_stage'}])
    await audit(actor, 'matched.retry', set_id, str(r.modified_count))
    await safe_sync()
    A.kick()
    return {'queued': r.modified_count}


async def aits_line():
    """Matched's first page: how many AITS mocks the website's Jod holds, whether that Jod is as new as the uploads, and when the cards
    were last held against it. Read only."""
    from . import question_records as QR
    if not _aits['value'] or time.monotonic() - _aits['at'] >= 20:
        op = await QR.ops().find_one({'_id': QR.OP + R.EXAM}, {'ran_at': 1, 'signature': 1, 'lease_until': 1}) or {}
        books = await QR.sources(R.EXAM)
        mocks = set()   # the same records matched_store.paper_records joins the cards to
        async for g in db.tejas_question_records.aggregate([{'$match': {'exam_slug': R.EXAM, 'has_paper': True}}, {'$group': {'_id': {'s': '$series', 'm': '$mock'}}}]):
            if L.letters(g['_id'].get('s') or '') == 'aitsmock' and R.in_scope(g['_id'].get('m'), 1):
                mocks.add(g['_id']['m'])
        _aits.update(at=time.monotonic(), value={
            'mocks_site': len(mocks), 'mocks_total': R.MOCKS, 'sources': len(books),
            'jod': {'made': bool(op.get('ran_at')), 'ran_at': op.get('ran_at'), 'running': op.get('lease_until', 0) > now(),
                    'fresh': bool(op.get('signature')) and op['signature'] == await QR.signature(books)}})
    j = await S.col('settings').find_one({'_id': 'join'}, {'at': 1}) or {}
    return {**_aits['value'], 'joined_at': j.get('at')}
