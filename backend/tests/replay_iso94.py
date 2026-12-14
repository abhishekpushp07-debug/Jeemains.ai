"""TEST-ONLY Phase 94 Q-34 / Q-36 (JRN-454, JRN-455 writes): 1,000 TEST answer streams replayed through the one-answer save (today's device: a
350 ms debounce, one PUT per question) and through the batch save (the new device: a 1.5 s window, flushed on question change). Same final
answers -> 0 score differences allowed. DB reads / writes on tejas_attempts are counted by the profiler for each save phase.
Isolated NEET DB only. Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/replay_iso94.py [N]"""
import asyncio, json, os, random, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
from datetime import datetime, timezone
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, check, RESULTS, mkstaff, client  # noqa: E402
from structure_iso173 import mkset  # noqa: E402
from neet180_iso23 import paper, RULES  # noqa: E402
from tejas import structure, exam_site  # noqa: E402
from answer_batch_iso94 import student, start, result, ops, BH  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
AT_ONCE = 40


def stream(seed, qids):
    """A student's edits in time order: (t seconds, qid, value, marked). Realistic: answer most, change some, mark some, revisit a few, clear a few."""
    rnd = random.Random(seed)
    t, ev = 0.0, []
    for qid in rnd.sample(qids, rnd.randint(40, 180)):
        t += rnd.lognormvariate(3.2, 0.8)   # dwell before answering (median ≈ 25 s)
        v = rnd.choice('ABCD'); m = False
        ev.append((t, qid, v, m))
        if rnd.random() < 0.12:   # marks it right after answering
            m = True; ev.append((t + rnd.uniform(0.3, 1.2), qid, v, m))
        if rnd.random() < 0.2:    # changes the answer while still on it
            v = rnd.choice('ABCD'.replace(v, '')); ev.append((t + rnd.uniform(1, 12), qid, v, m))
        t = ev[-1][0]
    for qid in rnd.sample(sorted({e[1] for e in ev}), max(1, len(ev) // 12)):   # revisits near the end: change, unmark or clear
        t += rnd.uniform(3, 30)
        ev.append((t, qid, rnd.choice(['', 'A', 'B', 'C', 'D']), False))
    return ev


def old_requests(ev):
    """Today's device: each change waits 350 ms; a newer change to the same question inside that time replaces it."""
    out = []
    for i, e in enumerate(ev):
        nxt = ev[i + 1] if i + 1 < len(ev) else None
        if nxt and nxt[1] == e[1] and nxt[0] - e[0] < 0.35:
            continue
        out.append(e)
    return out


def new_batches(ev):
    """The new device: a 1.5 s window from the first change; a move to another question sends at once; one answer per question per batch."""
    batches, cur, opened = [], {}, None
    for t, qid, v, m in ev:
        if cur and (t - opened >= 1.5 or qid not in cur):
            batches.append(cur); cur = {}
        if not cur:
            opened = t
        cur[qid] = (v, m)
    if cur:
        batches.append(cur)
    return batches


async def run_old(c, aid, ev):
    rev = {}
    for _, qid, v, m in old_requests(ev):
        rev[qid] = rev.get(qid, 0) + 1
        r = await c.put(f'/api/attempts/{aid}/answers/{qid}', json={'value': v, 'marked': m, 'revision': rev[qid], 'request_id': str(uuid.uuid4())})
        assert r.status_code == 200, r.text
    return len(old_requests(ev))


async def run_new(c, aid, ev):
    rev = {}
    bs = new_batches(ev)
    for b in bs:
        items = []
        for qid, (v, m) in b.items():
            rev[qid] = rev.get(qid, 0) + 1
            items.append({'question_id': qid, 'value': v, 'marked': m, 'revision': rev[qid], 'request_id': str(uuid.uuid4())})
        r = await c.post(f'/api/attempts/{aid}/answers/batch', json={'batch_id': str(uuid.uuid4()), 'answers': items}, headers=BH)
        assert r.status_code == 200 and len(r.json().get('data', r.json())['applied']) == len(items), r.text
    return len(bs)


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    exam_site.SITE['start_limit'] = None; exam_site.SITE['batch_save'] = True; exam_site.SITE['batch_limit'] = None   # time is compressed here
    await mkstaff('owner', 'own94r')
    sid = await mkset('P94 TEST replay', exam='NEET UG', catalog_section_id='neet-ug:neet-2027', test_kind='mock', full_length=True, questions=paper(),
                      rules=dict(RULES), live_enabled=True, catalog_order=1)
    sem = asyncio.Semaphore(AT_ONCE)

    async def setup(i):
        async with sem:
            c = await student(); a = await start(c, sid)
            return c, a['id'], [q['id'] for q in a['questions']]
    t0 = time.time()
    olds = await asyncio.gather(*[setup(i) for i in range(N)])
    news = await asyncio.gather(*[setup(i) for i in range(N)])
    SEED = int(os.environ.get('REPLAY_SEED', '1000'))
    streams = [stream(SEED + i, olds[i][2]) for i in range(N)]
    print('setup', round(time.time() - t0, 1), 's', flush=True)
    db = H.TDB
    await db.command('profile', 0); await db.drop_collection('system.profile')
    await db.create_collection('system.profile', capped=True, size=1024 * 1024 * 1024)
    out = {}
    for name, rows, fn in (('old', olds, run_old), ('new', news, run_new)):
        # the new path's questions are the same paper (same ids): the stream is replayed on the same question ids
        SAMPLE = min(N, 100)   # the profiler counts the first 100 streams (a 1 GB profile would wrap on all 1,000); the rest run unprofiled

        async def one(i):
            async with sem:
                return await fn(rows[i][0], rows[i][1], streams[i])
        t1 = time.time()
        await db.command('profile', 2); since = datetime.now(timezone.utc)
        reqs = await asyncio.gather(*[one(i) for i in range(SAMPLE)])
        await db.command('profile', 0)
        rd, wr = await ops(since)
        sample_reqs = sum(reqs)
        reqs += await asyncio.gather(*[one(i) for i in range(SAMPLE, N)])
        wall = time.time() - t1
        out[name] = {'requests': sum(reqs), 'requests_per_paper': round(sum(reqs) / N, 1), 'db_reads_per_paper': round(rd / SAMPLE, 1),
                     'db_writes_per_paper': round(wr / SAMPLE, 1), 'profiled_streams': SAMPLE, 'profiled_requests': sample_reqs, 'wall_s': round(wall, 1)}
        print(name, out[name], flush=True)
        await db.drop_collection('system.profile'); await db.create_collection('system.profile', capped=True, size=1024 * 1024 * 1024)

    async def grade(c, aid):
        async with sem:
            r = await c.post(f'/api/attempts/{aid}/submit', json={'manual': True})
            assert r.status_code < 300, r.text
        from tejas.jobs import run_job
        for k in range(int(os.environ.get('REPLAY_POLLS', '900'))):   # 2,000 papers grade in the background: wait for each one's result
            if k and k % 10 == 0:   # an overflowing in-process lane leaves the job durable with no runner here: run it
                await run_job('grade-' + aid)
            r = await c.get(f'/api/attempts/{aid}/results')
            j = r.json() if r.status_code == 200 else {}
            sm = (j.get('data', j) if isinstance(j, dict) and 'meta' in j else j).get('summary') if r.status_code == 200 else None
            if sm:
                return {**sm, 'attempted': (sm.get('correct') or 0) + (sm.get('incorrect') or 0)}
            await asyncio.sleep(0.5)
        j = await H.TDB.tejas_jobs.find_one({'id': 'grade-' + aid}, {'_id': 0, 'status': 1, 'error': 1, 'attempts': 1, 'lease_until': 1, 'next_run_at': 1})
        a = await H.TDB.tejas_attempts.find_one({'id': aid}, {'_id': 0, 'status': 1, 'grading_status': 1, 'summary.score': 1})
        raise AssertionError(f'no result after 450 s: {aid} job={j} attempt={a} last={r.status_code} {r.text[:200]}')
    go = await asyncio.gather(*[grade(c, a) for c, a, _ in olds])
    gn = await asyncio.gather(*[grade(c, a) for c, a, _ in news])
    keys = ('score', 'maximum', 'correct', 'incorrect', 'attempted')
    diff = [i for i in range(N) if any(go[i].get(k) != gn[i].get(k) for k in keys)]
    final_diff = 0
    for i in range(N):
        ao = (await db.tejas_attempts.find_one({'id': olds[i][1]}, {'answers': 1}))['answers']
        an = (await db.tejas_attempts.find_one({'id': news[i][1]}, {'answers': 1}))['answers']
        if {k: (v['normalized_value'], v['marked']) for k, v in ao.items()} != {k: (v['normalized_value'], v['marked']) for k, v in an.items()}:
            final_diff += 1
    out['streams'] = N
    out['score_differences'] = len(diff)
    out['final_answer_differences'] = final_diff
    out['answers_graded'] = sum(g['attempted'] for g in go)
    check(f'Q-36 / JRN-454: {N} TEST streams, old vs new -> 0 score differences', not diff and N >= 1, diff[:5])
    check('the stored final answers + marks are identical for every stream', final_diff == 0, final_diff)
    check('Q-34: DB writes per paper ≤ before', out['new']['db_writes_per_paper'] <= out['old']['db_writes_per_paper'], (out['old'], out['new']))
    check('REQ-500: no attempt read before a batch write (≤ 1 read per paper: the fixed facts, once per attempt per process)', out['new']['db_reads_per_paper'] <= 1.0, out['new'])
    o, n = out['old'], out['new']
    out['change'] = {k: f"{(n[k] - o[k]) / o[k] * 100:+.0f}%" for k in ('requests_per_paper', 'db_reads_per_paper', 'db_writes_per_paper') if o[k]}
    out['db_ops_change'] = f"{((n['db_reads_per_paper'] + n['db_writes_per_paper']) - (o['db_reads_per_paper'] + o['db_writes_per_paper'])) / (o['db_reads_per_paper'] + o['db_writes_per_paper']) * 100:+.0f}%"
    print('REPLAY94', json.dumps(out))
    json.dump(out, open(f'/tmp/replay94_{SEED}.json', 'w'), indent=1)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('suite ran to the end', False, repr(e))
    f = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
