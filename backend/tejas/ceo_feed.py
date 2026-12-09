"""JLive Command feed (contract jeelive.ceo.execution.v1): the website's read-only side for the owner's dashboard project.
Same header as /api/ceo/v1 (X-CEO-Key = CEO_DASHBOARD_KEY). The owner can switch the feed off at once in Super Admin › Dashboard access.
Every call is logged (path, allowed, status code); never a phone, a name, a search term or a PDF. Students see no change."""
import time
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pymongo import ReturnDocument
from .auth import owner
from .ceo import _wrong, ceo_key, cached, client_ip, left_out
from .db import attempts, audit, db, now
from .live_window import answers_sealed
from .request_contracts import Payload
from . import test_accounts

CONTRACT = 'jeelive.ceo.execution.v1'
SOURCE = 'jeelive_website'
PAGE = 100
router = APIRouter(prefix='/api/ceo/v1', tags=['JLive Command feed (read-only)'])
admin = APIRouter(prefix='/api/admin/ceo-feed', tags=['JLive Command feed: owner'])
store, log = db.tejas_ceo_feed, db.tejas_ceo_feed_log
profiles, analysis_cache, jobs = db.tejas_phone_profiles, db.tejas_analysis, db.tejas_report_jobs
PROFILE = {'_id': 0, 'pin_hash': 0, 'pin_version': 0}
LOG_DAYS = 180
# Attempts the feed never shows: owner previews, "Aage ke AITS" TEST copies and Run Your Institute (coaching) tests.
SCOPE = {'mode': {'$ne': 'preview'}, 'test_pass': {'$ne': True}, 'institute_id': {'$exists': False}}
KINDS = {'aits': 'AITS (All India series)', 'mock': 'Full mocks', 'misfire': 'Misfire Mock', 'choice': 'Student Choice', 'high_chance': 'High Chance',
         'pyq': 'PYQ papers', 'chapter': 'Chapter quizzes', 'matched': 'Matched papers', 'shift': 'Shift papers', 'other': 'Other papers'}
_settings = {'at': 0.0, 'doc': None}
_marked = set()


def utc(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') if ts else None


def envelope(data, *, as_of=None, coverage=None, state='live'):
    t = now()
    return {'contract_version': CONTRACT, 'source': SOURCE, 'generated_at_utc': utc(t), 'data_as_of_utc': utc(as_of or t),
            'coverage_start': coverage, 'evidence_state': state, 'data': data}


async def settings():
    if _settings['doc'] is not None and _settings['at'] > time.monotonic():
        return _settings['doc']
    doc = await store.find_one_and_update({'_id': 'settings'}, {'$setOnInsert': {'on': True, 'created_at': now()}}, upsert=True,
                                          projection={'_id': 0}, return_document=ReturnDocument.AFTER)
    _settings.update(at=time.monotonic() + 10, doc=doc)
    return doc


async def mark_coverage(field, t):
    """The first moment a new kind of record (signup or attempt source) was written; once per process, never on the student's path twice."""
    if field in _marked:
        return
    try:
        await store.update_one({'_id': 'settings'}, {'$min': {field: t}}, upsert=True)
        _marked.add(field)
    except Exception:
        pass


async def _log(request, allowed, code):
    t = now()
    try:
        await log.insert_one({'at': t, 'method': request.method, 'path': request.url.path[:200], 'allowed': allowed, 'code': code,
                              'expires_at': datetime.now(timezone.utc) + timedelta(days=LOG_DAYS)})
    except Exception:
        pass


async def feed(request: Request, response: Response):
    try:
        await ceo_key(request, response)
    except HTTPException as e:
        if e.status_code != 429 or (_wrong.get(client_ip(request)) or (0, 0))[1] == 21:   # a lock-out: one row per address per 10 min
            await _log(request, False, e.status_code)
        raise
    if not (await settings()).get('on', True):
        await _log(request, False, 503)
        raise HTTPException(503, 'The JLive Command feed is switched off in Super Admin › Dashboard access.')
    await _log(request, True, 200)


def name_of(p):
    n = ((p or {}).get('display_name') or '').strip() or ((p or {}).get('name') or '').strip()
    return n if n and n != 'Learner' else None


def student(p):
    n = name_of(p)
    return {'id': (p or {}).get('id'), 'name': n or 'Name not provided', 'name_provided': bool(n), 'phone': (p or {}).get('phone')}


def signup_source(p):
    return {'web': 'web', 'app': 'android'}.get((p or {}).get('signup_channel'), 'unknown')


def kind_of(a):
    return 'aits' if a.get('series_id') else a.get('test_kind') if a.get('test_kind') in KINDS else 'other'


def status_of(a):
    if a.get('status') != 'completed':
        return 'in_progress'
    g = a.get('grading_status')
    return 'graded' if g == 'ready' or (a.get('summary') and g is None) else 'grading_failed' if g == 'failed' else 'submitted'


def splits(summary):
    s = summary or {}
    out = []
    for name, g in (s.get('subjects') or {}).items():
        out.append({'name': name, 'score': g.get('score'), 'attempted': g.get('attempted'), 'correct': g.get('correct'),
                    'wrong': g.get('attempted', 0) - g.get('correct', 0), 'left': g.get('count', 0) - g.get('attempted', 0)})
    return out


def row(a, p, rank=None, report=None):
    s = a.get('summary') if status_of(a) == 'graded' else None
    return {'attempt_id': a['id'], 'student': student(p), 'status': status_of(a),
            'paper': {'set_id': a.get('set_id'), 'title': a.get('title'), 'exam': a.get('exam'), 'kind': kind_of(a), 'kind_label': KINDS[kind_of(a)],
                      'series_date': a.get('series_date'), 'live_day': a.get('mode') == 'series_live'},
            'started_at_utc': utc(a.get('started_at')), 'submitted_at_utc': utc(a.get('submitted_at')) if a.get('status') == 'completed' else None,
            'start_source': a.get('start_source') or 'unknown', 'submit_source': a.get('submit_source') or 'unknown',
            'score': (s or {}).get('score'), 'maximum': (s or {}).get('maximum'), 'attempted': (s or {}).get('attempted'),
            'correct': (s or {}).get('correct'), 'wrong': (s or {}).get('incorrect'), 'left': (s or {}).get('skipped'),
            'subjects': splits(s), 'rank': rank or {'value': None, 'ranked_total': None, 'state': 'no_rank',
                                                    'reason': 'Only All India (AITS) live papers carry a rank in this feed.'},
            'report_state': report or 'not_available'}


ROW = {'_id': 0, 'id': 1, 'user_id': 1, 'set_id': 1, 'title': 1, 'exam': 1, 'mode': 1, 'test_kind': 1, 'series_id': 1, 'series_date': 1, 'status': 1,
       'grading_status': 1, 'started_at': 1, 'submitted_at': 1, 'start_source': 1, 'submit_source': 1, 'competition_end': 1, 'set_deleted': 1,
       'summary.score': 1, 'summary.maximum': 1, 'summary.attempted': 1, 'summary.correct': 1, 'summary.incorrect': 1, 'summary.skipped': 1,
       'summary.subjects': 1}


async def people(ids):
    return {p['id']: p async for p in profiles.find({'id': {'$in': list(set(ids))}}, PROFILE)}


def ranks_from(groups):
    """[(score, how many)] -> {score: rank}: equal scores share a rank and the next rank skips (130, 130, 125 -> 1, 1, 3)."""
    table, above = {}, 0
    for score, n in sorted(groups, key=lambda g: -g[0]):
        table[score] = above + 1
        above += n
    return table, above


async def rank_table(set_id):
    """The day's All India rank exactly as students see it (tejas/live_series.series_rank): graded live attempts of this paper,
    the owner's test accounts left out, rank = 1 + how many scored more."""
    async def build():
        hidden = sorted(await test_accounts.ids())
        q = {'set_id': set_id, 'mode': 'series_live', 'status': 'completed', 'grading_status': 'ready', **({'user_id': {'$nin': hidden}} if hidden else {})}
        groups = [(g['_id'], g['n']) async for g in attempts.aggregate([{'$match': q}, {'$group': {'_id': '$summary.score', 'n': {'$sum': 1}}}])
                  if isinstance(g['_id'], (int, float))]
        return ranks_from(groups)
    return await cached('feed_rank:' + set_id, build, 20)


async def settled(set_id, closes_at):
    """Final once the day has closed and no live attempt of the paper is still open or waiting for its grade."""
    if not closes_at or now() < closes_at:
        return False
    async def build():
        return not await attempts.count_documents({'set_id': set_id, 'mode': 'series_live', '$or': [
            {'status': 'active'}, {'status': 'completed', 'grading_status': {'$ne': 'ready'}}]}, limit=1)
    return await cached('feed_settled:' + set_id, build, 20)


async def rank_of(a, hidden=frozenset()):
    if a.get('mode') != 'series_live':
        return None
    table, total = await rank_table(a['set_id'])
    graded = status_of(a) == 'graded' and a['user_id'] not in hidden
    value = table.get((a.get('summary') or {}).get('score')) if graded else None
    final = await settled(a['set_id'], a.get('competition_end'))
    return {'value': value, 'ranked_total': total, 'state': ('final' if final else 'provisional') if value else 'not_ranked',
            **({} if value else {'reason': 'Ranked once the attempt is submitted and graded.'})}


async def report_states(rows):
    """Cheap per-row report state for lists: no analysis and no PDF is made here."""
    ids = [a['id'] for a in rows if status_of(a) == 'graded']
    kept = {d['attempt_id'] async for d in analysis_cache.find({'_id': {'$in': [i + ':original' for i in ids]}, 'pdf': {'$exists': True}}, {'_id': 0, 'attempt_id': 1})} if ids else set()
    queue = {d['_id'].rsplit(':', 1)[0]: d['state'] async for d in jobs.find({'_id': {'$in': [i + ':original' for i in ids]}}, {'_id': 1, 'state': 1})} if ids else {}
    t, out = now(), {}
    for a in rows:
        st = status_of(a)
        if st == 'in_progress':
            out[a['id']] = 'not_released'
        elif st == 'grading_failed':
            out[a['id']] = 'failed'
        elif st == 'submitted':
            out[a['id']] = 'being_prepared'
        elif a.get('set_deleted'):
            out[a['id']] = 'not_available'
        elif answers_sealed(a, t):
            out[a['id']] = 'not_released'
        elif a['id'] in kept:
            out[a['id']] = 'ready'
        else:
            out[a['id']] = {'preparing': 'being_prepared', 'failed': 'failed'}.get(queue.get(a['id']), 'not_prepared')
    return out


async def rows_for(found):
    """Feed rows for a page of attempts: one profile read, one rank table per paper, one report-state read."""
    ps, reports, hidden = await people([a['user_id'] for a in found]), await report_states(found), await test_accounts.ids()
    return [row(a, ps.get(a['user_id']), await rank_of(a, hidden), reports[a['id']]) for a in found]


async def outside():
    return (await left_out())['all']


@router.get('/feed/health')
async def health(_=Depends(feed)):
    s = await settings()
    first = await profiles.find_one({'signup_channel': {'$in': ['web', 'app']}}, {'_id': 0, 'created_at': 1}, sort=[('created_at', 1)])
    oldest = await profiles.find_one({}, {'_id': 0, 'created_at': 1}, sort=[('created_at', 1)])
    from .live_series import FIRST
    parts = {'aits': {'state': 'live', 'coverage_start': FIRST.isoformat()},
             'attempts': {'state': 'live', 'coverage_start': None},
             'reports': {'state': 'live', 'note': 'The student\'s own Analysis PDF, made through the student\'s path.'},
             'registrations': {'state': 'live', 'coverage_start': utc((oldest or {}).get('created_at'))},
             'signup_source': {'state': 'partial', 'coverage_start': utc((first or {}).get('created_at')),
                               'note': 'Earlier signups show "unknown"; web or Android is recorded only where the website can be sure.'},
             'attempt_source': {'state': 'partial', 'coverage_start': utc(s.get('attempt_source_from')),
                                'note': 'Attempts before this date show "unknown".'},
             'finished_papers': {'state': 'live', 'coverage_start': None}}
    return envelope({'switch': 'on', 'parts': parts, 'page_size': PAGE})


class FeedSwitch(Payload):
    on: bool


@admin.get('')
async def admin_view(u=Depends(owner)):
    import os
    s = await settings()
    t = now()
    rows = await log.find({}, {'_id': 0, 'expires_at': 0}).sort('at', -1).limit(100).to_list(100)
    last = await log.find_one({'allowed': True}, {'_id': 0, 'at': 1}, sort=[('at', -1)])
    day = await log.count_documents({'at': {'$gte': t - 86400}})
    refused = await log.count_documents({'at': {'$gte': t - 86400}, 'allowed': False})
    return {'on': s.get('on', True), 'contract_version': CONTRACT, 'key_set': len(os.environ.get('CEO_DASHBOARD_KEY', '')) >= 24,
            'last_used_at': (last or {}).get('at'), 'calls_24h': day, 'refused_24h': refused, 'log': rows, 'keep_days': LOG_DAYS}


@admin.put('')
async def admin_switch(data: FeedSwitch, u=Depends(owner)):
    await store.update_one({'_id': 'settings'}, {'$set': {'on': data.on, 'changed_at': now(), 'changed_by': u['id']}}, upsert=True)
    _settings.update(at=0.0)
    await audit(u['id'], 'ceo_feed_' + ('on' if data.on else 'off'), 'ceo_feed')
    return {'on': data.on}


ROUTERS = (router, admin)
_R = ('ceo_dashboard_key_owner_feed', 'normal', 'read')
CONTRACTS = {'ceo_feed.health': _R, 'ceo_feed.admin_view': ('owner_ceo_feed_view', 'normal', 'read'),
             'ceo_feed.admin_switch': ('owner_ceo_feed_switch', 'control', 'idempotent_set_audited')}
MODELS = {'ceo_feed.admin_switch': FeedSwitch}
