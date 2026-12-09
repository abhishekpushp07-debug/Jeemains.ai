"""JLive Command feed, the student's exact Analysis PDF. It is made through the student's own path (tejas/analysis_api: the same
analysis, the same notes, the same kept file in tejas_analysis), so the owner gets the bytes the student gets at that moment.
Every file handed out (to the student or to the dashboard) is remembered by its sha-256 fingerprint; the bytes stay only in the
student's kept copy. States: not_released, being_prepared, not_prepared, ready, failed, not_available."""
import asyncio, hashlib, logging
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, Response
from pymongo.errors import DuplicateKeyError
from .db import db, now
from .ceo_attempt import VERSION, as_student, feed_attempt, open_state
from . import ceo_feed as F

router = APIRouter(prefix='/api/ceo/v1/attempts', tags=['JLive Command feed (read-only)'])
files = db.tejas_report_files
SLOTS = asyncio.Semaphore(2)   # at most two PDFs made at once for the dashboard: live exams and students come first
QUEUE = 20   # at most 20 reports waiting or being made for the dashboard; more answers 429
_waiting = {'n': 0}
STALE = 600


async def gate(a, version):
    st = open_state(a)
    if st == 'being_prepared' and a.get('grading_status') == 'failed':
        return 'failed'
    if not st and version != 'original' and not await db.tejas_score_versions.find_one({'id': version, 'attempt_id': a['id']}, {'_id': 1}):
        return 'not_available'
    return st


async def make(a, p, version, bg):
    """Exactly what GET /api/attempts/{id}/analysis/report.pdf does for the student."""
    from .analysis_api import load, notes_for, stored
    from .analysis_pdf import render, file_name
    u = as_student(p)
    analysis, _, key = await load(a, u, bg, version)
    notes = await notes_for(a, u)
    pdf = await stored(key, 'pdf', lambda: render(analysis, notes))
    return pdf, file_name(analysis) + '.pdf'


async def remember(attempt_id, version, pdf, who):
    """Keep the fingerprint of a file handed out. Never raises: the student's download never waits on this."""
    try:
        sha, t = hashlib.sha256(pdf).hexdigest(), now()
        key = f'{attempt_id}:{version}:{sha}'
        await files.update_one({'_id': key}, {'$setOnInsert': {'attempt_id': attempt_id, 'version': version, 'sha256': sha, 'bytes': len(pdf), 'first_at': t},
                                              '$set': {'last_at': t}, '$inc': {'served.' + who: 1}}, upsert=True)
        return sha
    except Exception:
        logging.getLogger(__name__).warning('Report fingerprint not kept; the file itself was served.')
        return hashlib.sha256(pdf).hexdigest()


def fingerprint(f, newest):
    """current = the file handed out last (worked out on reading, so two files made at once can never both be current)."""
    return {'sha256': f['sha256'], 'bytes': f['bytes'], 'first_at_utc': F.utc(f['first_at']), 'last_at_utc': F.utc(f.get('last_at')),
            'current': f.get('last_at') == newest, 'served_to_student': f.get('served', {}).get('student', 0), 'served_to_dashboard': f.get('served', {}).get('dashboard', 0)}


@router.get('/{id}/report-state')
async def report_state(id: str, version: str = Query('original', pattern=VERSION), _=Depends(F.feed)):
    a, p = await feed_attempt(id)
    out = {'attempt_id': id, 'version': version, 'report': 'analysis_pdf', 'media_type': 'application/pdf'}
    st = await gate(a, version)
    kept = await files.find({'attempt_id': id, 'version': version}, {'_id': 0}).sort('first_at', -1).limit(20).to_list(20)
    newest = max((f.get('last_at') or 0 for f in kept), default=None)
    history = [fingerprint(f, newest) for f in kept]
    if st:
        return F.envelope({**out, 'state': st, 'history': history})
    hit = await F.analysis_cache.find_one({'_id': f'{id}:{version}', 'user_id': p['id'], 'pdf': {'$exists': True}}, {'_id': 0, 'pdf': 1})
    if hit:
        pdf = bytes(hit['pdf'])
        return F.envelope({**out, 'state': 'ready', 'sha256': hashlib.sha256(pdf).hexdigest(), 'bytes': len(pdf), 'history': history,
                           'note': 'The kept file the student downloads now. report-content returns it, or a newer one if the analysis has changed since.'})
    job = await F.jobs.find_one({'_id': f'{id}:{version}'}, {'_id': 0}) or {}
    st = 'being_prepared' if job.get('state') == 'preparing' and job.get('at', 0) > now() - STALE else 'failed' if job.get('state') == 'failed' else 'not_prepared'
    return F.envelope({**out, 'state': st, 'history': history, **({'error': job.get('error')} if st == 'failed' else {})})


async def _prepare(a, p, version):
    jid = f"{a['id']}:{version}"
    async with SLOTS:
        later = BackgroundTasks()
        try:
            pdf, _ = await make(a, p, version, later)
            await remember(a['id'], version, pdf, 'dashboard_prepare')
            await F.jobs.update_one({'_id': jid}, {'$set': {'state': 'ready', 'done_at': now()}})
        except Exception as e:
            await F.jobs.update_one({'_id': jid}, {'$set': {'state': 'failed', 'error': (str(e) or type(e).__name__)[:200], 'done_at': now()}})
        await later()


@router.post('/{id}/report-prepare')
async def report_prepare(id: str, bg: BackgroundTasks, version: str = Query('original', pattern=VERSION), _=Depends(F.feed)):
    a, p = await feed_attempt(id)
    st = await gate(a, version)
    if st:
        return F.envelope({'attempt_id': id, 'version': version, 'state': st})
    jid, t = f'{id}:{version}', now()
    if await F.jobs.count_documents({'state': 'preparing', 'at': {'$gt': t - STALE}, '_id': {'$ne': jid}}, limit=QUEUE) >= QUEUE:
        raise HTTPException(429, f'{QUEUE} reports are already being prepared. Try again in a minute.')
    try:
        await F.jobs.update_one({'_id': jid, '$or': [{'state': {'$ne': 'preparing'}}, {'at': {'$lt': t - STALE}}]},
                                {'$set': {'state': 'preparing', 'at': t, 'attempt_id': id, 'version': version}, '$unset': {'error': ''}}, upsert=True)
    except DuplicateKeyError:
        return F.envelope({'attempt_id': id, 'version': version, 'state': 'being_prepared', 'queued': False})
    bg.add_task(_prepare, a, p, version)
    return F.envelope({'attempt_id': id, 'version': version, 'state': 'being_prepared', 'queued': True})


@router.get('/{id}/report-content')
async def report_content(id: str, bg: BackgroundTasks, version: str = Query('original', pattern=VERSION), _=Depends(F.feed)):
    a, p = await feed_attempt(id)
    st = await gate(a, version)
    if st:
        raise HTTPException(409, f'The report is {st.replace("_", " ")}.')
    if _waiting['n'] >= QUEUE:
        raise HTTPException(429, f'{QUEUE} reports are already being made. Try again in a minute.')
    _waiting['n'] += 1
    try:
        async with SLOTS:
            pdf, name = await make(a, p, version, bg)
    finally:
        _waiting['n'] -= 1
    sha = await remember(id, version, pdf, 'dashboard')
    return Response(pdf, media_type='application/pdf', headers={'Content-Disposition': f'attachment; filename="{name}"', 'Cache-Control': 'private, no-store',
                                                                 'X-Report-SHA256': sha, 'X-Report-Version': version, 'X-Contract-Version': F.CONTRACT})


CONTRACTS = {'ceo_report.report_state': F._R, 'ceo_report.report_content': F._R,
             'ceo_report.report_prepare': ('ceo_dashboard_key_owner_feed', 'normal', 'idempotent_queue_by_attempt_version')}
