"""JLive Command feed, one attempt in full: the official grading record (the frozen ledger, or a re-grade version), loaded in parts
so a list never builds an analysis: summary (default), chapters, review (answers and solutions, once the student can see them) and
analysis (the student's own Analysis 2.0, made through the student's path). The student's private notes are never returned here."""
from typing import Literal
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from .db import attempts, db
from .live_window import answers_sealed
from . import ceo_feed as F

router = APIRouter(prefix='/api/ceo/v1/attempts', tags=['JLive Command feed (read-only)'])
VERSION = r'^[A-Za-z0-9_-]{1,100}$'


async def feed_attempt(id):
    """(attempt with its ledger and questions, the student's profile); 404 for anything the feed leaves out."""
    head = await attempts.find_one({'id': id, **F.SCOPE}, {'_id': 0, 'user_id': 1})
    if not head or head['user_id'] in set(await F.outside()):
        raise HTTPException(404, 'This attempt is not in the feed.')
    p = await F.profiles.find_one({'id': head['user_id']}, F.PROFILE)
    if not p:
        raise HTTPException(404, 'This attempt is not in the feed.')
    from .attempts import owned
    return await owned(id, {'id': head['user_id']}), p


def as_student(p):
    """The same identity the student's own session gives (tejas/auth.identity)."""
    return {**p, 'role': 'student', 'access_type': 'unverified_phone'}


async def versions(a):
    rows = await db.tejas_score_versions.find({'attempt_id': a['id'], 'user_id': a['user_id']}, {'_id': 0, 'id': 1, 'note': 1, 'created_at': 1, 'key_version': 1}) \
        .sort('created_at', 1).to_list(50)
    return [{'version': 'original', 'label': 'Original grade'}] + [{'version': r['id'], 'label': r.get('note') or 'Re-grade',
                                                                    'created_at_utc': F.utc(r.get('created_at')), 'key_version': r.get('key_version')} for r in rows]


async def graded(a, version):
    if version == 'original':
        return a
    from .corrections import with_grade
    return await with_grade(a, version)


def open_state(a):
    if a.get('set_deleted'):
        return 'not_available'
    if a['status'] != 'completed' or answers_sealed(a, a['_database_now']):
        return 'not_released'
    return None if a.get('ledger') else 'being_prepared'


def groups(summary, key):
    out = []
    for name, g in (summary.get(key) or {}).items():
        tried, right = g.get('attempted', 0), g.get('correct', 0)
        out.append({'name': name, 'questions': g.get('count', 0), 'attempted': tried, 'correct': right, 'wrong': tried - right,
                    'left': g.get('count', 0) - tried, 'score': g.get('score'), 'accuracy': round(100 * right / tried, 1) if tried else None})
    return out


SUMMARY = ('score', 'maximum', 'percentage', 'correct', 'incorrect', 'skipped', 'dropped', 'bonus', 'attempted', 'eligible_count',
           'attempt_rate', 'accuracy', 'penalties', 'total_seconds')


@router.get('/{id}')
async def attempt_detail(id: str, bg: BackgroundTasks, part: Literal['summary', 'chapters', 'review', 'analysis'] = 'summary',
                         version: str = Query('original', pattern=VERSION), _=Depends(F.feed)):
    a, p = await feed_attempt(id)
    out = {'attempt_id': id, 'part': part, 'version': version}
    if part == 'summary':
        (r,) = await F.rows_for([a])
        led = (a.get('ledger') or {}).get('summary') if version == 'original' else ((await graded(a, version)).get('ledger') or {}).get('summary')
        return F.envelope({**out, **r, 'grading_versions': await versions(a), 'minutes_allowed': (a.get('rules') or {}).get('minutes'),
                           'official': {k: (led or {}).get(k) for k in SUMMARY} if led else None,
                           'official_source': 'frozen grading ledger' if led else 'not graded yet'})
    state = open_state(a)
    if state:
        return F.envelope({**out, 'state': state}, state='unavailable')
    g = await graded(a, version)
    if part == 'chapters':
        s = g['ledger']['summary']
        return F.envelope({**out, 'state': 'ready', 'subjects': groups(s, 'subjects'), 'chapters': groups(s, 'topics')})
    if part == 'review':
        from tejas_core import score_attempt
        result = score_attempt(g)
        rows = [{'number': i + 1, 'id': q['id'], 'subject': q.get('subject'), 'chapter': q.get('topic'), 'type': q.get('type'), 'section': q.get('section'),
                 'text': q.get('text') or q.get('accessible_text') or '', 'has_pictures': bool(q.get('asset_count') or q.get('assets')),
                 'options': q.get('options') or None, 'response': q.get('response'), 'accepted_answers': q.get('accepted_answers'),
                 'outcome': q.get('outcome'), 'marks': q.get('marks'), 'marked_for_review': bool(q.get('marked')),
                 'solution': q.get('solution') or q.get('solution_text') or ''} for i, q in enumerate(result['questions'])]
        return F.envelope({**out, 'state': 'ready', 'questions': rows})
    from .analysis_api import load
    analysis, _, _ = await load(a, as_student(p), bg, version)
    return F.envelope({**out, 'state': 'ready', 'analysis': analysis})


CONTRACTS = {'ceo_attempt.attempt_detail': F._R}
