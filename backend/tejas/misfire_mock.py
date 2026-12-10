"""Misfire Mock (JEE Main): a student's own open Misfire questions as one timed private paper (owner switch, default Off).
Made through door C (POST /api/choice/papers, mode "misfire", the app's contract of 28 Nov). The paper lives in
tejas_choice_papers (mode and test_kind 'misfire') beside Student Choice papers and opens through the same owner-only doors
of attempts.py. Its questions are copied at once from the student's own sealed papers, exactly as he saw them."""
import asyncio, copy, hashlib, json, random, uuid
from collections import Counter
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError
from .auth import current
from . import chapter_name as CN
from .canonical import database_now
from .choice import EXAMS, SUBJECTS, days, ist_day, paper_minutes, papers, reserve, settings_of
from .db import attempts, db, now
from .live_series import IST
from .misfire import misfires, sync

router = APIRouter(prefix='/api/my', tags=['Misfire Mock'])
outcomes = db.tejas_misfire_mock_results
from .exam_profile import profile as _p
TOP, POOL_ROWS, TYPES, PAGE = _p()['per_subject'], 5000, ('mcq', 'integer') if _p()['numerical'] else ('mcq',), 20   # up to a subject's share of the paper (JEE 25, NEET 45)
HEAD = {'_id': 0, 'items': 0, 'questions': 0}

EMPTY = 'Chune hue chapters mein abhi koi khula sawaal nahi hai. Doosre chapter chuno.'
RANGE = f'Har subject mein {TOP} tak sawaal chuno, kul kam se kam 1.'
OFF = 'Misfire Mock abhi band hai.'
SAME = 'Yeh mock pehle hi ban chuka hai. Misfire ke Mock tab mein dekho.'
DAILY = 'Aaj ke Misfire Mock poore ho gaye. Kal naya mock banao.'
LOADING = 'Sawaal abhi load nahi ho paaye. Dobara try karo.'


def mock_id(user_id, key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f'jeelive-misfire-mock:{user_id}:{key}'))


def token_of(key):
    """One question's id in every Misfire Mock (a UUID, like every question id)."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f'jeelive-misfire-question:{key[0]}:{key[1]}'))


def day_id(user_id, day):
    return f'{user_id}:{day}:misfire'


# ------------------------------------------------------------------ the pool: the student's own open questions

async def pool_of(uid):
    """His open Misfire questions in the home exam's subjects (single-answer MCQ, and numerical on JEE papers), one per question:
    a question listed twice (two attempts of a paper, or a Student Choice copy of a chapter question) is one, with both entries."""
    rows = await misfires.find({'user_id': uid, 'status': 'open', 'subject': {'$in': list(SUBJECTS)}, 'type': {'$in': list(TYPES)}},
                               {'_id': 1, 'attempt_id': 1, 'question_id': 1, 'set_id': 1, 'subject': 1, 'chapter': 1, 'type': 1, 'at': 1, 'number': 1}
                               ).sort([('at', -1), ('number', 1)]).limit(POOL_ROWS).to_list(POOL_ROWS)
    heads = {a['id']: a async for a in attempts.find({'id': {'$in': list({r['attempt_id'] for r in rows})}, 'user_id': uid},
                                                       {'_id': 0, 'id': 1, 'pack_id': 1, 'set_deleted': 1, 'report_allowed': 1, 'version': 1})}
    source = {}
    async for p in papers.find({'id': {'$in': list({r['set_id'] for r in rows})}, 'user_id': uid, 'mode': {'$ne': 'misfire'}},
                               {'_id': 0, 'items.token': 1, 'items.set_id': 1, 'items.question_id': 1}):
        # a Student Choice copy points back to its chapter question; a High chance mock's items name no test (its copies carry source_hc_id)
        source.update({i['token']: (i['set_id'], i['question_id']) for i in p.get('items', []) if i.get('set_id') and i.get('question_id')})
    groups = {}
    for r in rows:
        h = heads.get(r['attempt_id'])
        if not h or h.get('set_deleted') or not h.get('pack_id'):
            continue  # its paper was deleted, or its sealed copy is not readable
        key = source.get(r['question_id']) or (r['set_id'], r['question_id'])
        g = groups.get(key)
        if g is None:
            g = groups[key] = {'key': key, 'subject': r['subject'], 'type': r['type'], 'chapter': CN.plain(r.get('chapter')), 'chapters': set(),
                               'at': r.get('at') or 0, 'number': r.get('number') or 0, 'ids': [], 'pack_id': h['pack_id'], 'question_id': r['question_id'],
                               'attempt_id': r['attempt_id'], 'version': h.get('version') or 1, 'rights': bool(h.get('report_allowed'))}
        g['ids'].append(r['_id'])
        g['chapters'].add(CN.plain(r.get('chapter')))
    return list(groups.values())


def asked_of(data):
    return {s: getattr(data.counts, s) if data.counts else 0 for s in SUBJECTS}


def chosen_of(data, asked):
    out = {}
    for s in SUBJECTS:
        names = getattr(data.chapters, s, None) if data.chapters else None
        if asked[s] and names:
            out[s] = sorted({CN.plain(n) for n in names} - {''})
    return out


def fingerprint(asked, chosen):
    return hashlib.sha256(json.dumps({'counts': asked, 'chapters': chosen}, sort_keys=True).encode()).hexdigest()


def candidates(groups, asked, chosen):
    rng, out = random.SystemRandom(), {}
    for s in SUBJECTS:
        names = set(chosen.get(s) or [])
        mine = [g for g in groups if g['subject'] == s and (not names or g['chapters'] & names)] if asked[s] else []
        rng.shuffle(mine)
        out[s] = mine
    return out


def copy_of(q, g):
    c = copy.deepcopy(q)
    for k in ('ai_solution', 'scoring', 'bonus'):
        c.pop(k, None)
    c.update(id=token_of(g['key']), subject=g['subject'], section=g['subject'], topic=CN.plain(q.get('topic')) or g['chapter'], disposition='standard',
             source_set_id=g['key'][0], source_question_id=g['key'][1], source_number=q.get('source_number') or q.get('number'),
             source_version=q.get('source_version') or g['version'], source_section=q.get('source_section') or q.get('section'))
    return c


async def build(pick, asked):
    """Up to the asked number per subject, each copied from the sealed paper he saw it in; one that cannot be read is passed over."""
    from .packs import question
    chosen, questions = [], []
    for s in SUBJECTS:
        took = 0
        for g in pick[s]:
            if took >= asked[s]:
                break
            q = await question(g['pack_id'], g['question_id'])
            if not q or q.get('type') not in TYPES or q.get('disposition', 'standard') == 'dropped':
                continue
            chosen.append(g)
            questions.append(copy_of(q, g))
            took += 1
    rank = {s: i for i, s in enumerate(SUBJECTS)}
    order = sorted(range(len(chosen)), key=lambda i: (rank[chosen[i]['subject']], 0 if questions[i]['type'] == 'mcq' else 1, chosen[i]['chapter'],
                                                      -chosen[i]['at'], chosen[i]['number'], questions[i]['id']))
    chosen, questions = [chosen[i] for i in order], [questions[i] for i in order]
    for n, q in enumerate(questions, 1):
        q['number'] = n
    return chosen, questions


# ------------------------------------------------------------------ door C, mode "misfire"

def answer(p):
    return {'set_id': p['id'], 'title': p['title'], 'number': p.get('number'), 'asked': p['asked'], 'given': p['counts'], 'minutes': p['rules']['minutes']}


async def numbered(p, saver=False):
    """His own running number, given once by the request that saved the paper (a refused or repeated request never takes one).
    A repeated request reads it; only if the saver never got to it (a crash in between) does it give the number itself."""
    if p.get('number'):
        return p
    if not saver:
        for _ in range(15):
            await asyncio.sleep(0.2)
            again = await papers.find_one({'id': p['id']}, HEAD)
            if again.get('number'):
                return again
    counter = None
    for _ in range(3):
        try:
            counter = await days.find_one_and_update({'_id': f"{p['user_id']}:misfire-number"}, {'$inc': {'n': 1}, '$setOnInsert': {'user_id': p['user_id']}},
                                                     upsert=True, return_document=ReturnDocument.AFTER)
            break
        except DuplicateKeyError:
            continue
    if counter is None:
        raise HTTPException(503, LOADING)
    n = counter['n']
    done = await papers.update_one({'id': p['id'], 'number': {'$exists': False}}, {'$set': {'number': n, 'title': f'Misfire Mock #{n}'}})
    return {**p, 'number': n, 'title': f'Misfire Mock #{n}'} if done.modified_count else await papers.find_one({'id': p['id']}, HEAD)


async def make(data, u):
    asked = asked_of(data)
    chosen = chosen_of(data, asked)
    fp = fingerprint(asked, chosen)
    pid = mock_id(u['id'], data.request_key)
    found = await papers.find_one({'id': pid, 'user_id': u['id']}, HEAD)
    if found:
        if found.get('fingerprint') != fp:
            raise HTTPException(409, SAME)
        return answer(await numbered(found))
    s = await settings_of(data.exam)
    if s['misfire'] is not True:
        raise HTTPException(409, OFF)
    if any(not 0 <= n <= TOP for n in asked.values()) or not sum(asked.values()):
        raise HTTPException(422, RANGE)
    t = await database_now()
    day, limit = ist_day(t), int(s['misfire_daily_limit'])
    today = await days.find_one({'_id': day_id(u['id'], day)}, {'count': 1, 'keys': 1}) or {}
    if today.get('count', 0) >= limit and data.request_key not in today.get('keys', []):
        raise HTTPException(429, DAILY)
    try:
        chosen_groups, questions = await build(candidates(await pool_of(u['id']), asked, chosen), asked)
    except HTTPException:
        raise
    except Exception:  # noqa: BLE001  a passing read problem: the app tries again with the same key
        raise HTTPException(503, LOADING) from None
    if not questions:
        raise HTTPException(422, EMPTY)
    if not await reserve(u['id'], day, data.request_key, limit, scope=':misfire'):
        raise HTTPException(429, DAILY)
    from .content import valid_rules
    given = {x: sum(g['subject'] == x for g in chosen_groups) for x in SUBJECTS}
    count = len(questions)
    doc = {'_id': pid, 'id': pid, 'user_id': u['id'], 'exam': EXAMS[data.exam], 'exam_slug': data.exam, 'mode': 'misfire', 'test_kind': 'misfire',
           'request_key': data.request_key, 'fingerprint': fp, 'title': 'Misfire Mock', 'asked': asked, 'counts': given, 'count': count, 'maximum': count * 4,
           'rules': valid_rules({'minutes': paper_minutes(given, s['minutes']), 'correct': 4, 'wrong': -1, 'skipped': 0}),
           'types': {k: sum(q['type'] == k for q in questions) for k in TYPES},
           'items': [{'token': q['id'], 'subject': g['subject'], 'type': q['type'], 'chapter': g['chapter'], 'misfire_ids': g['ids'],
                      'attempt_id': g['attempt_id'], 'question_id': g['question_id']} for g, q in zip(chosen_groups, questions)],
           'questions': questions, 'rights_report': all(g['rights'] for g in chosen_groups), 'version': 1, 'revision': 1,
           'day': day, 'date': f'{datetime.fromtimestamp(t, IST):%d %b}', 'created_at': t, 'frozen_at': t}
    try:
        await papers.insert_one(doc)
    except DuplicateKeyError:
        found = await papers.find_one({'id': pid, 'user_id': u['id']}, HEAD)
        if not found or found.get('fingerprint') != fp:
            raise HTTPException(409, SAME) from None
        return answer(await numbered(found))
    except Exception:
        # not saved: today's slot goes back, so the retry with the same key is counted once
        await days.update_one({'_id': day_id(u['id'], day), 'keys': data.request_key}, {'$inc': {'count': -1}, '$pull': {'keys': data.request_key}})
        raise
    doc.pop('items'); doc.pop('questions'); doc.pop('_id')
    return answer(await numbered(doc, saver=True))


# ------------------------------------------------------------------ after the result

async def settle(a, questions):
    """A fresh attempt's right answers move his original entries to "Samajh gaya", once per attempt. Wrong or left ones,
    and entries already fixed, are never touched. A retry changes nothing. Returns {understood, total} (questions) or None."""
    if a.get('test_kind') != 'misfire' or a.get('mode') != 'practice' or a.get('parent_attempt'):
        return None
    done = await outcomes.find_one({'_id': a['id']}, {'_id': 0, 'understood': 1, 'total': 1})
    if done:
        return done
    p = await papers.find_one({'id': a['set_id'], 'user_id': a['user_id'], 'mode': 'misfire'}, {'_id': 0, 'items.token': 1, 'items.misfire_ids': 1})
    if not p:
        return None
    entries = {i['token']: i['misfire_ids'] for i in p['items']}
    right = [q['id'] for q in questions if q.get('outcome') == 'correct' and q['id'] in entries]
    ids = [m for t in right for m in entries[t]]
    moved = set()
    if ids:
        await misfires.update_many({'_id': {'$in': ids}, 'user_id': a['user_id'], 'status': 'open'},
                                   {'$set': {'status': 'fixed', 'fixed_at': now(), 'fixed_by': a['id']}})
        moved = {m['_id'] async for m in misfires.find({'_id': {'$in': ids}, 'fixed_by': a['id']}, {'_id': 1})}
    value = {'understood': sum(any(m in moved for m in entries[t]) for t in right), 'total': len(entries)}
    try:
        await outcomes.insert_one({'_id': a['id'], 'user_id': a['user_id'], 'set_id': a['set_id'], **value, 'at': now()})
    except DuplicateKeyError:
        value = await outcomes.find_one({'_id': a['id']}, {'_id': 0, 'understood': 1, 'total': 1})
    return value


async def card(a, questions):
    """The result's "misfire" field; any trouble here leaves it out (the app then shows its plain sentence)."""
    try:
        return await settle(a, questions)
    except Exception:  # noqa: BLE001
        return None


async def settle_waiting(u):
    """Graded fresh attempts whose result was never opened: settled when the student opens Misfire."""
    from tejas_core import score_attempt
    from .attempts import owned
    rows = await attempts.find({'user_id': u['id'], 'status': 'completed', 'test_kind': 'misfire', 'mode': 'practice', 'parent_attempt': None},
                               {'_id': 0, 'id': 1}).sort('submitted_at', -1).limit(50).to_list(50)
    ids = [r['id'] for r in rows]
    done = {d['_id'] for d in await outcomes.find({'_id': {'$in': ids}}, {'_id': 1}).to_list(len(ids))}
    for aid in [i for i in ids if i not in done][:12]:
        try:
            a = await owned(aid, u)
            if a.get('ledger'):
                await settle(a, score_attempt(a)['questions'])
        except Exception:  # noqa: BLE001  tried again on the next visit
            continue


# ------------------------------------------------------------------ the Mock tab (website and app)

def attempt_of(a, t):
    if not a:
        return None
    expired = a['status'] == 'active' and bool(a.get('deadline')) and a['deadline'] <= t
    active = a['status'] == 'active' and not expired
    status = 'active' if active else 'expired' if expired else 'completed' if a.get('summary') else 'grading'
    s = a.get('summary') if status == 'completed' else None
    return {'id': a['id'], 'status': status, 'resumable': active, 'started_at': a.get('started_at'), 'submitted_at': a.get('submitted_at'),
            'summary': {k: s.get(k) for k in ('score', 'maximum', 'correct', 'incorrect', 'skipped')} if s else None}


@router.get('/misfire/mocks')
async def mocks(page: int = Query(1, ge=1, le=1000), u=Depends(current)):
    """Every Misfire Mock he made, newest first, 20 a page, with its newest fresh attempt (null = not started yet)."""
    where = {'user_id': u['id'], 'mode': 'misfire'}
    total = await papers.count_documents(where)
    rows = await papers.find(where, HEAD).sort([('number', -1), ('created_at', -1), ('id', -1)]).skip((page - 1) * PAGE).limit(PAGE).to_list(PAGE)
    t = await database_now()
    rows = [await numbered(p, saver=True) if not p.get('number') and t - p['created_at'] > 30 else p for p in rows]
    latest = {}
    if rows:
        async for r in attempts.aggregate([
                {'$match': {'user_id': u['id'], 'set_id': {'$in': [p['id'] for p in rows]}, 'mode': 'practice'}},
                {'$sort': {'started_at': -1, 'id': -1}},
                {'$group': {'_id': '$set_id', 'a': {'$first': {'id': '$id', 'status': '$status', 'deadline': '$deadline', 'started_at': '$started_at',
                                                               'submitted_at': '$submitted_at', 'summary': '$summary'}}}}]):
            latest[r['_id']] = r['a']
    return {'items': [{'set_id': p['id'], 'title': p['title'], 'number': p.get('number'), 'created_at': p['created_at'], 'asked': p['asked'],
                       'given': p['counts'], 'minutes': p['rules']['minutes'], 'attempt': attempt_of(latest.get(p['id']), t)} for p in rows],
            'page': page, 'pages': max(1, -(-total // PAGE)), 'total': total}


@router.get('/misfire/mock-home')
async def mock_home(u=Depends(current)):
    """The website's Mock tab in one read: closed, or his open questions per subject and chapter and today's count."""
    from .exam_profile import slug as _home
    s = await settings_of(_home())
    if s['misfire'] is not True:
        return {'on': False}
    await sync(u)
    t = await database_now()
    groups = await pool_of(u['id'])
    today = await days.find_one({'_id': day_id(u['id'], ist_day(t))}, {'count': 1}) or {}
    subjects = []
    for name in SUBJECTS:
        mine = [g for g in groups if g['subject'] == name]
        chapters = Counter(c for g in mine for c in g['chapters'] if c)
        subjects.append({'name': name, 'open': len(mine), 'chapters': [{'name': c, 'count': n} for c, n in sorted(chapters.items(), key=lambda x: (-x[1], x[0]))]})
    return {'on': True, 'daily_limit': int(s['misfire_daily_limit']), 'made_today': int(today.get('count', 0)), 'top': TOP,
            'minutes_per_question': dict(s['minutes']), 'subjects': subjects, 'server_now': t}
