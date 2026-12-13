"""Phase 95 C / D / P (NeetLive only, site `grade_sweep`): resumable grading workers inside the existing app processes.
- Every app process sweeps the MongoDB job queue for grade jobs: queued ones, and running ones whose lease has run out (a worker that died
  mid-grade). It runs them through the existing run_job, whose atomic claim lets only one process take a job, within the grade lane's
  per-process limit.
- In a storm it takes the lane's width at a time (batch mode), and it keeps going without waiting for a student to poll.
- A grade lease is `grade_lease` seconds here (60), not 900, so a dead worker's job is picked up within about a minute.
Grading itself is unchanged: the frozen ledger (corrections.freeze_ledger) is written once, so a resumed job gives the identical score.
Elsewhere (JeeLive) the loop returns at once and nothing changes."""
import asyncio
from .canonical import EPOCH_NOW

STATS = {'swept': 0, 'resumed': 0, 'rounds': 0}
SETTLE = 5   # seconds a queued job waits for its own dispatch before the sweeper takes it


async def sweep_once():
    from .jobs import jobs, run_job
    from .runtime import JOB_ATTEMPTS, LANE_LIMITS
    import time
    settled = time.time() - SETTLE   # jobs.created_at is epoch seconds (db.now)
    q = {'kind': 'grade', '$and': [   # a fresh job is left to the submit / result request that dispatched it; the sweeper is the safety net
        {'$or': [{'status': 'queued', 'created_at': {'$lt': settled}}, {'status': 'running', '$expr': {'$lt': ['$lease_until', EPOCH_NOW]}}]},
        {'$or': [{'attempts': {'$lt': JOB_ATTEMPTS}}, {'attempts': {'$exists': False}}]},
        {'$expr': {'$lte': [{'$ifNull': ['$next_run_at', 0]}, EPOCH_NOW]}}]}
    width = LANE_LIMITS['grade']
    found = [j async for j in jobs.find(q, {'_id': 0, 'id': 1, 'status': 1}).sort('created_at', 1).limit(width * 8)]
    ran = 0
    for i in range(0, len(found), width):
        chunk = found[i:i + width]
        done = await asyncio.gather(*[run_job(j['id'], drain=False) for j in chunk], return_exceptions=True)
        for j, d in zip(chunk, done):
            if d is True:
                ran += 1
                STATS['resumed'] += j['status'] == 'running'
    STATS['swept'] += ran; STATS['rounds'] += 1
    return ran


async def sweep_loop():
    from .exam_site import SITE
    if not SITE.get('grade_sweep'):
        return
    while True:
        try:
            n = await sweep_once()
        except Exception:  # noqa: BLE001  a bad round never stops grading; the next round tries again
            n = 0
        from . import queue_adapter
        from .jobs import run_job
        await queue_adapter.wait(0.2 if n else 1.0, run_job)   # Phase 100 K: asyncio.sleep unless QUEUE_URL is set
