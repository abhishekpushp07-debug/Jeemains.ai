"""TEST-ONLY Phase 100 K / U (REQ-578/581, Q-60): the queue adapter on a local redis-server stand-in (disposable, random port, TEST
password) through QUEUE_URL. Jobs whose dispatching request "died" (enqueued with no background run, like the integrity repair) are
started by wake-ups at once instead of waiting for the Mongo sweep's settle time; the stand-in is killed mid-run and the rest are still
graded by the Mongo sweep, with the Infra card in fallback and a Live day alert. Unset: no wake-ups, the sweep alone (today).
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/queue_iso100.py"""
import asyncio, json, os, random, statistics, subprocess, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, check, RESULTS, mkstaff  # noqa: E402
from answer_batch_iso94 import student, start, BH  # noqa: E402
from live_day_iso98 import day_paper, qs, item, ist_day  # noqa: E402
from tejas import structure, exam_site, queue_adapter as QA, attempts as A, grade_sweeper as GS  # noqa: E402

PASS = 'TESTSECRET' + str(random.randint(10 ** 8, 10 ** 9))
REPORT = {}


def redis_up(port):
    p = subprocess.Popen(['redis-server', '--port', str(port), '--requirepass', PASS, '--save', '', '--appendonly', 'no'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.6)
    return p


async def submitted(sid, n):
    out = []
    for _ in range(n):
        c = await student(); a = await start(c, sid)
        await c.post(f"/api/attempts/{a['id']}/answers/batch", json={'batch_id': str(uuid.uuid4()), 'answers': [item(q['id'], q['answer']) for q in qs('Q100')[:20]]}, headers=BH)
        out.append(a['id'])
    return out


async def orphan_grade(ids):
    """Finalize and enqueue with no background run: the request that would have dispatched the job is gone."""
    t = {}
    for aid in ids:
        await A.finalize(aid)
        a = await H.TDB.tejas_attempts.find_one({'id': aid}, {'_id': 0})
        t[aid] = time.time()
        await A.ensure_grade(a, None)
    return t


async def ready_times(t0s, limit=60):
    done = {}
    end = time.time() + limit
    while len(done) < len(t0s) and time.time() < end:
        async for d in H.TDB.tejas_attempts.find({'id': {'$in': [a for a in t0s if a not in done]}, 'grading_status': 'ready'}, {'id': 1, 'score': 1}):
            done[d['id']] = time.time() - t0s[d['id']]
        await asyncio.sleep(0.05)
    return done


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    exam_site.SITE.update({'grade_sweep': True, 'infra_card': True, 'live_day': True})
    own, _ = await mkstaff('owner', 'own100q')
    t = time.time()
    sid = await day_paper(ist_day(t), {'opens_at': t - 3600, 'last_start_at': t + 3000, 'closes_at': t + 6000, 'archive_at': t + 9000}, 'Q100')
    os.environ.pop('QUEUE_URL', None)
    sweeper = asyncio.create_task(GS.sweep_loop())

    ids = await submitted(sid, 20)
    off = await ready_times(await orphan_grade(ids))
    check('today (QUEUE_URL unset): the Mongo sweep grades every orphan job, after its settle time; no wake-up was sent',
          len(off) == 20 and min(off.values()) >= GS.SETTLE - 0.5 and QA.stats['pushed'] == 0, {'n': len(off), 'min_s': round(min(off.values() or [0]), 2)})
    REPORT['off_median_s'] = round(statistics.median(off.values()), 2)

    port = random.randint(20000, 40000); srv = redis_up(port)
    os.environ['QUEUE_URL'] = f'redis://:{PASS}@127.0.0.1:{port}/1'
    await QA.start()
    ids = await submitted(sid, 40)
    on = await ready_times(await orphan_grade(ids))
    REPORT['on_median_s'] = round(statistics.median(on.values()), 2)
    REPORT['on_p95_s'] = round(sorted(on.values())[int(len(on) * 0.95) - 1], 2)
    card = json.loads((await own.get('/api/admin/infra')).text)['data']
    q = next(p for p in card['pieces'] if p['piece'] == 'queue')
    check('U: QUEUE_URL on the stand-in: every orphan job is woken and graded well inside the settle time (median < 2 s); card connected; no secret on it',
          len(on) == 40 and REPORT['on_median_s'] < 2 and QA.stats['pushed'] >= 40 and q['status'] == 'connected' and PASS not in json.dumps(card),
          {**REPORT, 'stats': QA.stats, 'card': q['status']})

    ids = await submitted(sid, 40)
    t0s = {}
    for i, aid in enumerate(ids):
        if i == 15:
            srv.terminate(); srv.wait(5)   # the stand-in dies mid-run
        t0s.update(await orphan_grade([aid]))
    killed = await ready_times(t0s, limit=90)
    card = json.loads((await own.get('/api/admin/infra')).text)['data']
    q = next(p for p in card['pieces'] if p['piece'] == 'queue')
    ld = json.loads((await own.get('/api/admin/live-day')).text)['data']
    failed = await H.TDB.tejas_jobs.count_documents({'kind': 'grade', 'status': 'failed'})
    scores = {json.dumps({k: (d.get('summary') or {}).get(k) for k in ('score', 'max_score', 'correct', 'wrong', 'skipped')}, sort_keys=True) async for d in H.TDB.tejas_attempts.find({'id': {'$in': ids}}, {'summary': 1})}
    check('Q-60 / REQ-581: stand-in killed mid-run → all 40 still graded (Mongo sweep), 0 failed jobs, every score the same; card fallback + Live day alert',
          len(killed) == 40 and failed == 0 and len(scores) == 1 and q['status'] == 'fallback' and any('queue' in a['text'] for a in ld['alerts']),
          {'graded': len(killed), 'failed': failed, 'scores': len(scores), 'card': q['status'], 'errors': QA.stats['errors']})
    REPORT['killed_graded'] = len(killed)
    sweeper.cancel()
    await QA.close(); os.environ.pop('QUEUE_URL')


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        os.environ.pop('QUEUE_URL', None)
        await H.tdbmod.client.drop_database(H.TEST_DB); print('dropped', H.TEST_DB)
    print('QUEUE100', json.dumps(REPORT))
    bad = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
