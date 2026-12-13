"""Durable bounded pilot jobs. No scheduler loop; existing platform cron repairs dispatch gaps.
Separate lanes are NOT independent worker fleets or failure domains.
"""
import os, secrets, asyncio, logging
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Request, Response
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError
from starlette.concurrency import run_in_threadpool
from .db import jobs, sets, files, attempts, db, uid, now, get, audit
from .auth import current
from .safety import JOB_CAPABILITIES, HOLD_MESSAGE, job_held, require_capability
from .runtime import LANE_LIMITS, JOB_ATTEMPTS, JOB_LEASE_SECONDS, INLINE_JOBS, JOB_DRAIN_QUANTUM
from .canonical import EPOCH_NOW, clocked_one
from tejas_core import build_questions, generate_report
from tejas_storage import get_object, put_object, StorageWaiting, STUCK_RETRY
from . import step_guard

router = APIRouter(prefix='/api', tags=['Processing'])
_active = {kind: set() for kind in LANE_LIMITS}
BUSY_WAITS = 90  # 90 waits of 20 s: a PDF's lock (15 min) has surely expired by then
STORAGE_WAIT_MAX = 300


def public_job(j):
    result = {k: v for k, v in j.items() if k not in ('_id', 'path', 'payload', 'lease', 'proposal')}
    if job_held(j.get('kind')) and j.get('status') != 'done':
        result.update({'processing_held': True, 'hold_code': 'capability_held', 'message': HOLD_MESSAGE})
    return result


async def enqueue(kind, user_id, set_id, payload):
    if kind == 'ai_solution':
        from .mock_solutions import require_solving_enabled
        require_solving_enabled()
    if kind in JOB_CAPABILITIES:
        require_capability(JOB_CAPABILITIES[kind])
    if kind == 'report':
        key = payload['attempt_id'] + '-' + payload.get('score_version', 'original')
        if payload.get('template_version'):
            key += '-' + payload['template_version']
    elif kind == 'grade':
        key = payload['attempt_id']
    elif kind == 'extract':
        key = set_id + '-r' + str(payload.get('revision', 0))
    else:
        key = payload.get('key', set_id)
    j = {'id': kind + '-' + key, 'kind': kind, 'user_id': user_id, 'set_id': set_id,
         'payload': payload, 'status': 'queued', 'progress': 0, 'created_at': now(),
         'lease_until': 0, 'error': '', 'attempts': 0, 'next_run_at': 0}
    try:
        await jobs.insert_one(j)
    except DuplicateKeyError:
        existing = await get(jobs, j['id'])
        if existing['user_id'] != user_id and kind not in ('extract', 'regrade', 'cohort', 'class_stats'):
            raise HTTPException(404, 'Job not found.')
        return public_job(existing)
    from . import queue_adapter
    await queue_adapter.notify(j['id'], kind)   # Phase 100 K: a wake-up only where QUEUE_URL is set; otherwise nothing
    return public_job(j)


def lease_for(kind):
    """Phase 95: a site may give grade jobs a short lease (NeetLive 60 s) so a dead worker's job resumes soon; otherwise as before."""
    if kind == 'grade':
        from .exam_site import SITE
        return SITE.get('grade_lease') or JOB_LEASE_SECONDS
    return JOB_LEASE_SECONDS


async def require_lease(j):
    if not await jobs.find_one({'id': j['id'], 'lease': j['lease'], 'status': 'running', '$expr': {'$gt': ['$lease_until', EPOCH_NOW]}}, {'_id': 1}):
        raise RuntimeError('Worker lease lost; output must not be published')


async def run_job(id, drain=True):
    """Returns True only when this call claimed and processed the job."""
    if not INLINE_JOBS:
        return False
    header = await jobs.find_one({'id': id}, {'kind': 1})
    if not header or header['kind'] not in _active:
        return
    kind = header['kind']
    if kind == 'ai_solution':
        from .mock_solutions import AI_SOLVING_PAUSED
        if AI_SOLVING_PAUSED:
            return
    if job_held(kind):
        return  # Leave intent durable, without taking a lease or touching outputs.
    lane = _active[kind]
    # No semaphore waiters or per-request thread accumulation. Overflow remains durable.
    if id in lane or len(lane) >= LANE_LIMITS[kind]:
        return
    lane.add(id)
    lease = uid()
    try:
        j = await jobs.find_one_and_update({
            'id': id, '$and': [
                {'$or': [{'status': 'queued'}, {'status': 'running', '$expr': {'$lt': ['$lease_until', EPOCH_NOW]}}]},
                {'$or': [{'attempts': {'$lt': JOB_ATTEMPTS}}, {'attempts': {'$exists': False}}]},
                {'$expr': {'$lte': [{'$ifNull': ['$next_run_at', 0]}, EPOCH_NOW]}},
            ]}, [{'$set': {'status': 'running', 'progress': 10, 'lease': lease,
                           'lease_until': {'$add': [EPOCH_NOW, lease_for(kind)]},
                           'attempts': {'$add': [{'$ifNull': ['$attempts', 0]}, 1]}}}], return_document=ReturnDocument.AFTER)
        if not j:
            return
        try:
            output = {}
            if kind == 'book_step':
                message = await step_guard.guarded(j)  # book_worker.step, let go if it shows no sign of life for 10 minutes
            elif kind == 'ai_solution':
                from .ai_solutions import process
                message = await process(j)
            elif kind in ('smart_prepare','smart_page'):
                from .smart_imports import prepare,extract_page
                message = await (prepare(j) if kind=='smart_prepare' else extract_page(j))
            elif kind == 'cohort':
                from .cohorts import refresh
                message = await refresh(j)
            elif kind == 'class_stats':
                from .class_stats import refresh as refresh_class
                message = await refresh_class(j)
            elif kind == 'grade':
                from .corrections import freeze_ledger
                a = await get(attempts, j['payload']['attempt_id'])
                if a['status'] != 'completed':
                    raise ValueError('Only sealed attempts can be graded')
                await require_lease(j)
                ledger = a.get('ledger') or await freeze_ledger(a)
                await require_lease(j)
                await attempts.update_one({'id': a['id'], 'status': 'completed'}, {'$set': {'summary': ledger['summary'], 'grading_status': 'ready'}})
                from .cohorts import record
                try:
                    await record(a,ledger)
                except Exception:
                    logging.getLogger(__name__).warning('Derived cohort indexing deferred; frozen grade is intact.')
                from . import board_live
                if board_live.on():   # Phase 96 C: the board counts this attempt now (flag off: on its first board read, as before)
                    from .class_stats import record as class_record
                    try:
                        await class_record({**a, 'ledger': ledger, 'summary': ledger['summary'], 'grading_status': 'ready'})
                    except Exception:
                        logging.getLogger(__name__).warning('Board entry deferred to the first board read; frozen grade is intact.')
                message = 'Your sealed answers have been graded.'
            elif kind == 'extract':
                qf = await get(files, j['payload']['qfile'])
                sf = await get(files, j['payload']['sfile'])
                qraw = await run_in_threadpool(get_object, qf['path'])
                sraw = await run_in_threadpool(get_object, sf['path'])
                qs = await run_in_threadpool(build_questions, qraw, sraw, qf['id'], sf['id'], j['payload'].get('known_tejas', False))
                await require_lease(j)
                # Legacy extraction may stage a proposal, never mutate academic content.
                # Completion and proposal visibility share the job document's lease CAS.
                # The unified importer is the supported organisation/publication path.
                from bson import BSON
                output = {'proposal': {'questions': qs, 'source_revision': j['payload']['revision']}}
                if len(BSON.encode(output)) > 6 * 1024 * 1024:
                    raise ValueError('Extraction proposal exceeds the safe size budget')
                message = f'{len(qs)} questions staged privately; no test content was changed.'
            elif kind == 'regrade':
                from .corrections import run_regrade
                await require_lease(j)
                message = await run_regrade(j)
            elif kind == 'report':
                from .corrections import with_grade
                a = await with_grade(await get(attempts, j['payload']['attempt_id']), j['payload'].get('score_version'))
                if not a.get('ledger'):
                    raise ValueError('The frozen grade is not ready')
                ids = {r['file_id'] for q in a['questions'] for r in q.get('q_refs', []) + q.get('s_refs', [])}
                sources = {}
                for fid in ids:
                    f = await get(files, fid)
                    sources[fid] = await run_in_threadpool(get_object, f['path'])
                from .mock_solutions import for_attempt
                from .one_solution import on as one_on, own
                mine = {q['id'] for q in a['questions'] if own(q)} if await one_on() else set()   # "Sirf mera hal dikhao"
                a['ai_solutions'] = {k: v[1] for k, v in (await for_attempt(a)).items() if v[0] == 'ready' and k not in mine}
                await jobs.update_one({'id': id, 'lease': lease}, {'$set': {'progress': 35}})
                pdf = await run_in_threadpool(generate_report, a, lambda fid: sources[fid])
                await require_lease(j)
                # Never overwrite another lease's report bytes. Only the fenced DB pointer wins.
                path = await run_in_threadpool(put_object, f"tejas/reports/{a['user_id']}/{id}/{lease}.pdf", pdf)
                await require_lease(j)
                await jobs.update_one({'id': id, 'lease': lease, 'status': 'running', '$expr': {'$gt': ['$lease_until', EPOCH_NOW]}}, {'$set': {'path': path, 'progress': 80}})
                message = 'Your complete results and matched solutions are ready.'
            else:
                raise ValueError('Unknown job type')
            await require_lease(j)
            completed = await jobs.update_one({'id': id, 'lease': lease, 'status': 'running', '$expr': {'$gt': ['$lease_until', EPOCH_NOW]}}, [{'$set': {'status': 'done', 'progress': 100, 'message': {'$literal': message}, 'finished_at': EPOCH_NOW, 'error': '', 'storage_waits': 0, 'storage_wait_since': '$$REMOVE', 'stuck': False, **{k: {'$literal': v} for k, v in output.items()}}}])
            if completed.modified_count:
                await audit(j['user_id'], kind.title() + ' completed', j['set_id'], message)
        except Exception as exc:
            if isinstance(exc, StorageWaiting):
                # Supabase cannot take or give a file now: the job keeps its tries and runs again by itself (30 s, 1, 2, 4, then every 5 min).
                # A file Supabase keeps returning is another matter: only it waits, 15 minutes at a time, and "Supabase is back" does not wake it.
                stuck = exc.scope == 'stuck'
                delay = STUCK_RETRY if stuck else min(STORAGE_WAIT_MAX, 30 * 2 ** min(j.get('storage_waits', 0), 4))
                logging.getLogger(__name__).warning('%s (kind=%s, job=%s, next in %ss): %s', 'One file is stuck' if stuck else 'Waiting for Supabase', kind, id, delay, str(exc)[:200])
                await jobs.update_one({'id': id, 'lease': lease, 'status': 'running'}, [{'$set': {
                    'status': 'queued', 'progress': 0, 'stuck': stuck, 'next_run_at': {'$add': [EPOCH_NOW, delay]},
                    'error': 'This file is stuck; it is tried again every 15 minutes.' if stuck else 'Waiting for file storage; it carries on by itself.',
                    'storage_waits': {'$add': [{'$ifNull': ['$storage_waits', 0]}, 1]}, 'storage_wait_since': {'$ifNull': ['$storage_wait_since', EPOCH_NOW]},
                    'attempts': {'$max': [0, {'$subtract': [{'$ifNull': ['$attempts', 1]}, 1]}]}}}])
                if stuck and kind == 'book_step':
                    # One stuck file keeps one 15-minute clock: an older waiting job of the same book (left by an earlier Dobara chalao) steps aside.
                    await jobs.update_many({'kind': kind, 'payload.book_id': j['payload']['book_id'], 'status': 'queued', 'stuck': True, 'id': {'$ne': id}},
                                           {'$set': {'status': 'done', 'progress': 100, 'stuck': False, 'error': '', 'message': 'A newer try of this stuck file took over.'}})
                kick_later(kind, delay + 1)
                return True
            if isinstance(exc, step_guard.StepHung):
                # A silent PDF step was let go: the job keeps its tries and runs again from the saved place. From the third silent step
                # in a row only this PDF stops ("Atki hai"): it is then tried once an hour, or at once on Dobara chalao.
                delay = step_guard.HUNG_STUCK_RETRY if exc.stuck else step_guard.HUNG_RETRY
                await step_guard._try(jobs.update_one({'id': id, 'lease': lease, 'status': 'running'}, [{'$set': {
                    'status': 'queued', 'progress': 0, 'stuck': exc.stuck, 'next_run_at': {'$add': [EPOCH_NOW, delay]},
                    'error': 'This PDF step went silent and was let go; it runs again from the saved place.',
                    'attempts': {'$max': [0, {'$subtract': [{'$ifNull': ['$attempts', 1]}, 1]}]}}}]), 'putting the job back')
                if exc.stuck:
                    await step_guard._try(jobs.update_many({'kind': kind, 'payload.book_id': j['payload']['book_id'], 'status': 'queued', 'stuck': True, 'id': {'$ne': id}},
                                                           {'$set': {'status': 'done', 'progress': 100, 'stuck': False, 'error': '', 'message': 'A newer try of this stuck PDF took over.'}}), 'one waiting job only')
                kick_later(kind, delay + 1)
                return True
            if kind == 'book_step' and isinstance(exc, HTTPException) and exc.status_code == 409 and j.get('busy_waits', 0) < BUSY_WAITS:
                # Another worker is on this PDF's batch: the job waits its turn and keeps its tries (not a failure), at most ~30 minutes.
                logging.getLogger(__name__).info('Book busy with another batch; job %s waits', id)
                await jobs.update_one({'id': id, 'lease': lease, 'status': 'running'}, [{'$set': {
                    'status': 'queued', 'progress': 0, 'error': '', 'next_run_at': {'$add': [EPOCH_NOW, 20]},
                    'busy_waits': {'$add': [{'$ifNull': ['$busy_waits', 0]}, 1]},
                    'attempts': {'$max': [0, {'$subtract': [{'$ifNull': ['$attempts', 1]}, 1]}]}}}])
                kick_later(kind, 21)
                return True
            from .scoring import PolicyError
            if isinstance(exc, PolicyError) and kind in ('grade', 'regrade'):
                # A key policy the engine does not know will not change on a retry: stop now, say which question and why.
                logging.getLogger(__name__).warning('Scoring policy refused (kind=%s, job=%s): %s', kind, id, exc)
                await jobs.update_one({'id': id, 'lease': lease, 'status': 'running'}, {'$set': {'status': 'failed', 'progress': 0, 'error': str(exc)}})
                if kind == 'grade':
                    await attempts.update_one({'id': j['payload']['attempt_id'], 'grading_status': {'$ne': 'ready'}}, {'$set': {'grading_status': 'failed'}})
                return True
            logging.getLogger(__name__).exception('Background job failed (kind=%s)', kind)
            retryable = j.get('attempts', 1) < JOB_ATTEMPTS
            await jobs.update_one({'id': id, 'lease': lease, 'status': 'running', '$expr': {'$gt': ['$lease_until', EPOCH_NOW]}}, [{'$set': {
                'status': 'queued' if retryable else 'failed', 'progress': 0,
                'next_run_at': {'$add': [EPOCH_NOW, min(60, 2 ** j.get('attempts', 1))]},
                'error': 'Processing could not finish. Your originals and saved answers are safe.' + (' Retrying shortly.' if retryable else ' Retry after the cause is resolved.'),
            }}])
    finally:
        lane.discard(id)
        if drain:
            await drain_lane(kind)
        # Event-driven stage handoff; never wait for an owner to poll progress.
        if kind == 'smart_prepare':
            await drain_lane('smart_page')
        elif kind == 'smart_page':
            await drain_lane('ai_solution')
    return True


async def drain_for(set_id):
    """Dispatch persisted import work; bounded lane ownership prevents poll fan-out."""
    if not INLINE_JOBS:
        return
    await asyncio.gather(*(drain_lane(kind) for kind in ('smart_prepare', 'smart_page', 'ai_solution')))


_draining = set()


async def drain_lane(kind):
    """Bounded release-triggered dispatch; platform maintenance remains crash recovery."""
    if kind == 'ai_solution':
        from .mock_solutions import AI_SOLVING_PAUSED
        if AI_SOLVING_PAUSED:
            return
    if kind in _draining or job_held(kind) or not INLINE_JOBS:
        return
    _draining.add(kind)
    try:
        for _ in range(JOB_DRAIN_QUANTUM):
            if len(_active[kind]) >= LANE_LIMITS[kind]:
                break
            next_job = await jobs.find_one({'kind': kind, 'status': 'queued',
                '$and': [{'$expr': {'$lte': [{'$ifNull': ['$next_run_at', 0]}, EPOCH_NOW]}},
                         {'$or': [{'attempts': {'$lt': JOB_ATTEMPTS}}, {'attempts': {'$exists': False}}]}]},
                {'id': 1}, sort=[('created_at', 1)])
            if not next_job:
                break
            await run_job(next_job['id'], drain=False)
        else:
            if kind == 'book_step':
                # A book is a chain of one-batch jobs: continue in a fresh task instead of stalling at the quantum.
                task = asyncio.create_task(drain_lane(kind))
                _continuing.add(task)
                task.add_done_callback(_continuing.discard)
    finally:
        _draining.discard(kind)


_continuing = set()
_later = set()


def run_later(fn, *args, seconds=60):
    """Runs fn(*args) on this server after a wait (busy PDF, Supabase away), not only at the 15-minute check."""
    async def go():
        await asyncio.sleep(seconds)
        await fn(*args)
    task = asyncio.create_task(go())
    _later.add(task)
    task.add_done_callback(_later.discard)


def kick_later(kind, seconds):
    run_later(drain_lane, kind, seconds=seconds)


async def wake_uploads(stuck=False):
    """Studio imports and chapter books that waited for Supabase run again now (also after a server restart).
    One whose own file is stuck keeps its 15 minutes: the scheduled check (stuck=True) runs it only once those are over (its own timer
    was lost in a restart); Retry runs it at once."""
    from .imports import imports, process_import
    from .chapter_books import books, process_book
    n = 0
    due = [{'stuck': {'$ne': True}}] + ([{'storage_wait': {'$lte': now() - STUCK_RETRY + 120}}] if stuck else [])
    where = {'status': 'queued', 'storage_wait': {'$exists': True}, '$or': due}
    for col, fn in ((imports, process_import), (books, process_book)):
        for r in await col.find(where, {'id': 1}).sort('storage_wait', 1).limit(20).to_list(20):
            run_later(fn, r['id'], seconds=0)
            n += 1
    return n


async def wake_local():
    """Another server found Supabase well and woke the waiting jobs in the database: this server's lanes look at them now too."""
    for kind in await jobs.distinct('kind', {'status': 'queued', 'storage_waits': {'$gt': 0}, 'stuck': {'$ne': True}}):
        if kind in _active:
            kick_later(kind, 0)


async def wake_storage():
    """Supabase answers again: every job waiting for it runs now instead of at its next try."""
    waiting = {'status': 'queued', 'storage_waits': {'$gt': 0}, 'next_run_at': {'$gt': 0}, 'stuck': {'$ne': True}}
    kinds = [k for k in await jobs.distinct('kind', waiting) if k in _active]
    woke = (await jobs.update_many(waiting, {'$set': {'next_run_at': 0}})).modified_count
    for kind in kinds:
        kick_later(kind, 0)
    from .storage_move import resume
    await resume()
    from .book_delete import resume as finish_deletes
    await finish_deletes()
    from .source_repaint import resume as repaint_on
    await repaint_on()
    return woke + await wake_uploads()


@router.get('/jobs/{id}')
async def status(id: str, bg: BackgroundTasks, u=Depends(current)):
    j = await get(jobs, id)
    if j['user_id'] != u['id'] and not (j['kind'] == 'extract' and u['role'] in ['owner', 'reviewer']):
        raise HTTPException(404, 'Job not found.')
    if j['status'] in ('queued', 'running'):
        bg.add_task(run_job, id)
    return public_job(j)


@router.post('/jobs/{id}/retry')
async def retry_job(id: str, bg: BackgroundTasks, u=Depends(current)):
    j = await status(id, bg, u)
    if j['status'] == 'done':
        return j
    if j['kind'] == 'ai_solution':
        from .mock_solutions import require_solving_enabled
        require_solving_enabled()
    if j['kind'] in JOB_CAPABILITIES:
        require_capability(JOB_CAPABILITIES[j['kind']])
    if j['status'] != 'failed':
        raise HTTPException(409, 'This job is already queued or processing.', headers={'Retry-After': '3'})
    updated = await jobs.find_one_and_update({'id': id, 'status': 'failed'}, {'$set': {'status': 'queued', 'error': '', 'attempts': 0, 'next_run_at': 0}, '$unset': {'storage_wait_since': ''}}, return_document=ReturnDocument.AFTER)
    if not updated:
        raise HTTPException(409, 'Another retry already queued this job.')
    bg.add_task(run_job, id)
    return public_job(updated)


@router.get('/jobs/{id}/download')
async def download(id: str, u=Depends(current)):
    j = await get(jobs, id)
    if j['kind'] != 'report' or j['user_id'] != u['id']:
        raise HTTPException(404, 'Report not found.')
    attempt = await clocked_one(attempts, {'id': j['payload']['attempt_id'], 'user_id': u['id']}, {'_id':0, 'competition_end':1, 'series_id':1})
    if not attempt:
        raise HTTPException(404, 'Attempt not found.')
    from .live_window import answers_sealed
    if answers_sealed(attempt, attempt['_database_now']):
        raise HTTPException(403, 'Reports unlock when the competition window closes.')
    if j['status'] != 'done':
        raise HTTPException(409, 'The report is not ready yet.', headers={'Retry-After': '3'})
    return Response(await run_in_threadpool(get_object, j['path']), media_type='application/pdf', headers={'Content-Disposition': 'attachment; filename="neetlive-results.pdf"', 'Cache-Control': 'private, no-store'})


async def drain_grades(stop):
    """Mass-submit backlog: keep every grade lane slot busy until no queued grade remains or time runs out."""
    import time
    done = 0

    async def worker():
        nonlocal done
        while time.monotonic() < stop:
            j = await jobs.find_one({'kind': 'grade', 'status': 'queued', '$and': [
                {'$expr': {'$lte': [{'$ifNull': ['$next_run_at', 0]}, EPOCH_NOW]}},
                {'$or': [{'attempts': {'$lt': JOB_ATTEMPTS}}, {'attempts': {'$exists': False}}]}]},
                {'id': 1}, sort=[('created_at', 1)])
            if not j:
                return
            if await run_job(j['id'], drain=False):
                done += 1
            else:
                await asyncio.sleep(0.05)
    await asyncio.gather(*(worker() for _ in range(LANE_LIMITS['grade'])))
    return done


async def _receipt(rid, result):
    if rid:  # the run's own receipt says what came of it (never a secret)
        await db.tejas_cron_receipts.update_one({'_id': rid}, {'$set': {'result': result, 'done_at': now()}})


async def maintenance(rid=None):
    import time
    from .attempts import finalize, ensure_grade
    from .content import archive_publication
    t = now()
    try:
        await db.tejas_operations.update_one({'_id': 'maintenance-lock', 'until': {'$lt': t}}, {'$set': {'until': t + 840}}, upsert=True)
    except DuplicateKeyError:
        return await _receipt(rid, 'skipped')  # the previous run is still working through a backlog
    stop = time.monotonic() + 780
    try:
        await maintain(stop, finalize, ensure_grade, archive_publication)
        from .account_delete import purge_due
        await purge_due()   # accounts whose 30 days after a delete request are over
    except Exception as exc:  # noqa: BLE001  a failed run is shown on the Machine screen and Final check, then the next run tries
        logging.getLogger(__name__).warning('Maintenance run failed (%s); the next run tries.', type(exc).__name__, exc_info=True)
        await db.tejas_operations.update_one({'id': 'maintenance'}, {'$set': {'last_failed': now(), 'last_error': type(exc).__name__}}, upsert=True)
        await _receipt(rid, 'failed')
    else:
        await db.tejas_operations.update_one({'id': 'maintenance'}, {'$set': {'last_ok': now()}, '$unset': {'last_failed': '', 'last_error': ''}}, upsert=True)
        await _receipt(rid, 'ran')
    finally:
        await db.tejas_operations.update_one({'_id': 'maintenance-lock'}, {'$set': {'until': 0}})


async def maintain(stop, finalize, ensure_grade, archive_publication):
    import time
    pending = await sets.find({'publication_pending': {'$exists': True}}, {'id': 1, 'publication_pending': 1}).limit(50).to_list(50)
    for s in pending:
        await archive_publication(s)
    # Everyone-at-once exams: close every timed-out attempt, not just the first batch.
    expired = 0
    while time.monotonic() < stop:
        batch = await attempts.find({'status': 'active', 'deadline': {'$gt': 0}, '$expr': {'$lte': ['$deadline', EPOCH_NOW]}}, {'id': 1}).sort('deadline', 1).limit(500).to_list(500)
        if not batch:
            break
        for a in batch:
            await finalize(a['id'], 'time_limit', projection={'_id': 0, 'id': 1})
        expired += len(batch)
    # Recover a crash after durable close but before enqueue, including pre-upgrade submissions.
    outbox = 0
    async for a in attempts.find({'status': 'completed', 'grading_status': {'$nin': ['ready', 'failed']}}, {'id': 1, 'user_id': 1, 'set_id': 1, 'status': 1}).sort('submitted_at', 1):
        if time.monotonic() >= stop:
            break
        await ensure_grade(a)
        outbox += 1
    # Exhausted crashed workers must become visibly failed, not running forever.
    await jobs.update_many({'kind': {'$ne': 'ai_solution'}, 'status': 'running', '$expr': {'$lt': ['$lease_until', EPOCH_NOW]}, 'attempts': {'$gte': JOB_ATTEMPTS}}, {'$set': {'status': 'failed', 'error': 'Worker recovery budget exhausted. Saved data is safe; retry after resolving the cause.'}})
    from .book_worker import recover
    await recover()
    from .book_delete import resume as finish_deletes
    await finish_deletes()  # an upload the owner deleted for good: an unfinished clean-up carries on from where it stopped
    try:
        from .picture_hold import resume as prove_again
        await prove_again()  # tests that wait for their pictures to be proven: each is tried again by itself, beside this run
    except Exception:  # noqa: BLE001  a proof round must never stop the rest of this run
        logging.getLogger(__name__).warning('The picture proofs could not be started again; the next run tries.', exc_info=True)
    from .matched_intake import routine as matched_intake
    await matched_intake()  # a built real paper of an attempt reaches Matched by itself, a question left unread is picked up; writes nothing when nothing changed, never raises
    try:
        from .matched_engine import to_database
        await to_database()  # a 2025 / 2026 PYQ once added by hand as a real paper goes back to being database only (set aside, nothing deleted)
    except Exception:  # noqa: BLE001  fenced: the rest of this run always goes on
        logging.getLogger(__name__).warning('Old PYQ papers could not be set aside; the next run tries.', exc_info=True)
    try:
        from .bank_match import resume as yaad_on
        await yaad_on()  # Yaad reading / whole-database matching left standing by a restart carries on, only while the owner's Yaad switch is On
    except Exception:  # noqa: BLE001  fenced: closing papers, grading and PDF jobs below always run
        logging.getLogger(__name__).warning('Yaad could not be started again; the next run tries.', exc_info=True)
    try:
        from .abhyaas import resume as abhyaas_on
        await abhyaas_on()  # an Abhyaas run the owner started carries on after a restart or a stop for the limit (never starts one by itself)
    except Exception:  # noqa: BLE001  fenced like the line above
        logging.getLogger(__name__).warning('Abhyaas could not be started again; the next run tries.', exc_info=True)
    try:
        from .yaad_padhai import resume as yaad_db_on
        await yaad_db_on()  # a database reading the owner started carries on after a stop for the daily limit (never starts one by itself)
    except Exception:  # noqa: BLE001  fenced like the line above
        logging.getLogger(__name__).warning('The Yaad database reading could not be started again; the next run tries.', exc_info=True)
    from .bank_api import auto_round
    await auto_round()  # "Naya Matched students ko": nothing at all while the owner keeps it Off (never raises)
    try:
        from .t200_store import fill_tags
        run_later(fill_tags, seconds=0)  # beside this run: a Score 200 bank applied before 1 Dec gets its type / skill tags from its own DNA file, once (no AI)
    except Exception:  # noqa: BLE001  fenced like the line above
        logging.getLogger(__name__).warning('Score 200 type / skill fill could not be started; the next run tries.', exc_info=True)
    try:
        from .yaad_sync import nightly as yaad_night
        run_later(yaad_night, seconds=0)  # beside this run: once a night at about 2:30 AM India time Yaad takes in new questions (no AI)
    except Exception:  # noqa: BLE001  fenced like the line above
        logging.getLogger(__name__).warning('The Yaad nightly refresh could not be started; the next run tries.', exc_info=True)
    from .storage_health import routine
    run_later(routine, seconds=0)  # beside this run, never holding it up: the storage record stays fresh, the big-file route is tried when due
    import tejas_storage
    if tejas_storage.supabase_on():
        await wake_uploads(stuck=True)
        from .storage_move import resume
        await resume()
    from .source_repaint import resume as repaint_on
    await repaint_on()  # older pictures having their printed 'Source' line painted out: carries on after a restart (never raises)
    selected = []
    for kind, capacity in LANE_LIMITS.items():
        if kind == 'ai_solution':
            continue  # Maintenance must never discover or restart solution generation.
        rows = await jobs.find({'kind': kind, '$and': [
            {'$or': [{'status': 'queued'}, {'status': 'running', '$expr': {'$lt': ['$lease_until', EPOCH_NOW]}}]},
            {'$expr': {'$lte': [{'$ifNull': ['$next_run_at', 0]}, EPOCH_NOW]}},
        ]}, {'id': 1}).sort('created_at', 1).limit(capacity).to_list(capacity)
        selected.extend(rows)
    await asyncio.gather(*(run_job(j['id']) for j in selected))
    graded = await drain_grades(stop)
    from .manual_solutions import dispatch_manual
    await dispatch_manual()  # Recovery only: processes existing owner-click consent, never discovers content.
    from .integrity import launch
    launch()  # nightly data check + safe repairs, single-flight under its own lock
    await db.tejas_operations.update_one({'id': 'maintenance'}, {'$set': {'last_run': now(), 'expired': expired, 'outbox_checked': outbox, 'recovered_jobs': len(selected), 'graded': graded}}, upsert=True)


@router.post('/cron/maintenance')
async def cron(request: Request, bg: BackgroundTasks):
    # Cron endpoints must ack 2xx immediately; enqueue/background the actual work.
    expected = os.environ.get('WEBHOOK_CRON_SECRET', '')
    if not expected or not secrets.compare_digest(request.headers.get('authorization', ''), 'Bearer ' + expected):
        raise HTTPException(401, 'Unauthorized')
    try:
        body = await request.json()
        if not isinstance(body, dict):
            raise ValueError()
        rid = request.headers.get('x-webhook-id') or body.get('run_id')
        if body.get('event') != 'schedule.triggered' or not isinstance(rid, str) or not 1 <= len(rid) <= 200 or rid.startswith('indexnow:'):
            raise ValueError()  # 'indexnow:' ids belong to the IndexNow cron's receipts
    except Exception:
        raise HTTPException(400, 'Invalid schedule envelope')
    try:
        await db.tejas_cron_receipts.insert_one({'_id': rid, 'at': now()})
    except DuplicateKeyError:
        return {'accepted': True, 'duplicate': True}
    bg.add_task(maintenance, rid)
    return {'accepted': True}
