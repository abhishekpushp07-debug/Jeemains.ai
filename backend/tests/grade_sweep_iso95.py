"""TEST-ONLY Phase 95 C / D / P / R (REQ-513, REQ-514; JRN-462, JRN-464): grading by the queue sweeper. Isolated NEET DB only.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/grade_sweep_iso95.py [N streams, default 1000]"""
import asyncio, os, random, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, check, RESULTS, mkstaff  # noqa: E402
from structure_iso173 import mkset  # noqa: E402
from neet180_iso23 import paper, RULES  # noqa: E402
from tejas import structure, exam_site, jobs, grade_sweeper as GS  # noqa: E402
from answer_batch_iso94 import student, start, BH  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 200   # the 1,000-stream proof: pass 1000
KEYS = ('score', 'maximum', 'correct', 'incorrect', 'unanswered')


async def answered(c, a, seed):
    rnd = random.Random(seed)
    items = [{'question_id': q['id'], 'value': rnd.choice('ABCD'), 'marked': False, 'revision': 1, 'request_id': str(uuid.uuid4())}
             for q in a['questions'] if rnd.random() < 0.8]
    for i in range(0, len(items), 60):
        r = await c.post(f"/api/attempts/{a['id']}/answers/batch", json={'batch_id': str(uuid.uuid4()), 'answers': items[i:i + 60]}, headers=BH)
        assert r.status_code == 200, r.text


async def summary(aid):
    a = await H.TDB.tejas_attempts.find_one({'id': aid}, {'_id': 0, 'summary': 1, 'grading_status': 1})
    return {k: (a.get('summary') or {}).get(k) for k in KEYS} if a and a.get('grading_status') == 'ready' else None


async def drain(ids, limit=600):
    t0 = time.time()
    while time.time() - t0 < limit:
        left = [i for i in ids if await summary(i) is None]
        if not left:
            return time.time() - t0
        if not await GS.sweep_once():
            await asyncio.sleep(0.2)
    return None


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    for k, v in (('start_limit', None), ('batch_limit', None), ('batch_save', True)):
        exam_site.SITE[k] = v
    await mkstaff('owner', 'own95')
    sid = await mkset('P95 TEST grading', exam='NEET UG', catalog_section_id='neet-ug:neet-2027', test_kind='mock', full_length=True, questions=paper(),
                      rules=dict(RULES), live_enabled=True, catalog_order=1)

    exam_site.SITE['grade_sweep'] = False
    t0 = time.time(); out = await asyncio.wait_for(GS.sweep_loop(), 2)
    check('flag Off (JeeLive): the sweeper returns at once', out is None and time.time() - t0 < 1)
    exam_site.SITE['grade_sweep'] = True; exam_site.SITE['grade_lease'] = 60
    check('grade lease: 60 s where the site says so, 900 s otherwise; other kinds unchanged', jobs.lease_for('grade') == 60 and jobs.lease_for('report') == jobs.JOB_LEASE_SECONDS)

    # P / REQ-514: a worker dies mid-grade (job running, lease run out; before and after the ledger froze) -> the sweeper resumes it, same score
    c = await student(); a = await start(c, sid); await answered(c, a, 7)
    jobs.INLINE_JOBS = False   # this process does not grade at submit: the job waits in the queue, as if its worker were gone
    await c.post(f"/api/attempts/{a['id']}/submit", json={'manual': True})
    await H.TDB.tejas_jobs.update_one({'id': 'grade-' + a['id']}, {'$set': {'status': 'running', 'lease': 'dead-worker', 'lease_until': 1.0, 'attempts': 1}})
    jobs.INLINE_JOBS = True
    await GS.sweep_once()
    s1 = await summary(a['id'])
    c2 = await student(); a2 = await start(c2, sid); await answered(c2, a2, 7)
    await c2.post(f"/api/attempts/{a2['id']}/submit", json={'manual': True})
    await drain([a2['id']])
    s2 = await summary(a2['id'])
    check('P: a job left running by a dead worker is resumed by the sweeper; the score equals the same answers graded normally', s1 is not None and s1 == s2 and GS.STATS['resumed'] >= 1, (s1, s2, GS.STATS))
    # the worker died after the ledger froze but before the summary was written -> the frozen ledger is reused, the same score
    led = await H.TDB.tejas_ledgers.find_one({'id': a['id']}, {'_id': 0})
    await H.TDB.tejas_attempts.update_one({'id': a['id']}, {'$unset': {'summary': 1}, '$set': {'grading_status': 'running'}})
    await H.TDB.tejas_jobs.update_one({'id': 'grade-' + a['id']}, {'$set': {'status': 'running', 'lease': 'dead-worker', 'lease_until': 1.0, 'attempts': 1}})
    await GS.sweep_once()
    led2 = await H.TDB.tejas_ledgers.find_one({'id': a['id']}, {'_id': 0})
    nled = await H.TDB.tejas_ledgers.count_documents({'id': a['id']})
    check('REQ-513: graded again -> the same frozen ledger, the same stored score', await summary(a['id']) == s1 and led is not None and led2 == led and nled == 1, (led is not None, nled))

    # E / F (REQ-516, REQ-510): the summary first, opt-in; without the header the same URL gives the full result, as before
    exam_site.SITE['result_split'] = True
    full = await c.get(f"/api/attempts/{a['id']}/results")
    plain = await c.get(f"/api/attempts/{a['id']}/results?view=summary")
    sm = await c.get(f"/api/attempts/{a['id']}/results?view=summary", headers={'X-NL-Result': '1'})
    fj, sj = full.json(), sm.json()
    fj, sj = fj.get('data', fj), sj.get('data', sj)
    full2 = (await c.get(f"/api/attempts/{a['id']}/results")).json(); full2 = full2.get('data', full2)
    varies = [k for k in fj if fj[k] != full2.get(k)]   # fields that differ between two identical full reads (time-based)
    print('NATURAL95', varies, [k for k in fj['analytics'] if fj['analytics'][k] != full2['analytics'].get(k)][:6])
    strip = lambda j: {k: v for k, v in j.items() if k not in varies}  # noqa: E731
    pj = plain.json(); pj = pj.get('data', pj)
    check('REQ-510: without the header, view=summary is ignored: the full result, as before', strip(pj) == strip(fj) and 'questions' in pj, [k for k in fj if fj[k] != pj.get(k)])
    check('REQ-516: the summary has the same score + subjects as the full result, in ≤ 60 kB (full: kB below)',
          sm.status_code == 200 and sj['summary'] == fj['summary'] and len(sm.content) <= 60 * 1024 and 'questions' not in sj,
          {'summary_kB': round(len(sm.content) / 1024, 1), 'full_kB': round(len(full.content) / 1024, 1)})
    c3 = await student(); a3 = await start(c3, sid)
    act = await c3.get(f"/api/attempts/{a3['id']}/results?view=summary", headers={'X-NL-Result': '1'})
    act0 = await c3.get(f"/api/attempts/{a3['id']}/results")
    check('an open (not submitted) attempt gets no summary: the same refusal as before', act.status_code == act0.status_code == 403, (act.status_code, act0.status_code))

    exam_site.SITE['result_split'] = False
    off = await c.get(f"/api/attempts/{a['id']}/results?view=summary", headers={'X-NL-Result': '1'})
    oj = off.json(); oj = oj.get('data', oj)
    check('flag Off (JeeLive): the header changes nothing', 'questions' in oj)
    print('RESULT95', {'summary_kB': round(len(sm.content) / 1024, 1), 'full_kB': round(len(full.content) / 1024, 1)})

    # H: the report PDF, at most 5 a minute per student (NeetLive); the 6th -> 429 + Retry-After, calm words; built once and kept per attempt + version
    exam_site.SITE['pdf_limit'] = 5
    codes = [(await c.get(f"/api/attempts/{a['id']}/analysis/report.pdf")) for _ in range(6)]
    check('H: 5 PDFs a minute, the 6th -> 429 with Retry-After and calm words; the 5 come from the per-analysis cache (≤ 2 builds: the analysis may finish once in the background)',
          [r.status_code for r in codes] == [200] * 5 + [429] and codes[5].headers.get('retry-after') and 'PDF ban raha hai' in codes[5].text
          and len({r.content for r in codes[:5]}) <= 2, ([r.status_code for r in codes], codes[5].headers.get('retry-after'), codes[5].text[:120], len({r.content for r in codes[:5]})))
    exam_site.SITE['pdf_limit'] = None
    check('pdf_limit None (JeeLive): no limit', (await c.get(f"/api/attempts/{a['id']}/analysis/report.pdf")).status_code == 200)

    # M: the device sends Submit twice (a retry) -> one submission, the same receipt, one grade job
    cm = await student(); am = await start(cm, sid); await answered(cm, am, 11)
    r1 = await cm.post(f"/api/attempts/{am['id']}/submit", json={'manual': True})
    r2 = await cm.post(f"/api/attempts/{am['id']}/submit", json={'manual': True})
    j1, j2 = r1.json(), r2.json(); j1, j2 = j1.get('data', j1), j2.get('data', j2)
    njobs = await H.TDB.tejas_jobs.count_documents({'id': 'grade-' + am['id']})
    check('M: Submit sent twice -> the same receipt, one job, no second attempt', r1.status_code < 300 and r2.status_code < 300
          and j1.get('receipt') and j1.get('receipt') == j2.get('receipt') and njobs == 1, (r1.status_code, r2.status_code, njobs, str(j1.get('receipt'))[:80]))

    # J: a regrade in the background shows the owner its progress (NeetLive); students keep their result until each new version is written
    exam_site.SITE['regrade_progress'] = True
    from tejas.corrections import run_regrade
    snap = await H.TDB.tejas_sets.find_one({'id': sid}, {'_id': 0})
    snap['version'] = snap.get('version', 1) + 1; snap['note'] = 'P95 TEST regrade (no key change)'
    jid = 'regrade-p95-' + uuid.uuid4().hex[:6]
    await H.TDB.tejas_jobs.insert_one({'id': jid, 'kind': 'regrade', 'user_id': 'owner', 'set_id': sid, 'payload': {'set_snapshot': snap, 'note': 'P95 TEST regrade (no key change)'}, 'status': 'running',
                                       'lease': 'L95', 'lease_until': time.time() + 600, 'attempts': 1, 'next_run_at': 0, 'created_at': time.time(), 'progress': 0})
    try:
        msg = await run_regrade({'id': jid, 'lease': 'L95', 'payload': {'set_snapshot': snap, 'note': 'P95 TEST regrade (no key change)'}})
        pj = (await H.TDB.tejas_jobs.find_one({'id': jid})).get('regrade')
        check('J: regrade progress job.regrade {done, total, created, skipped}: done == total when it ends (job.progress stays the shared number)', isinstance(pj, dict) and pj['done'] == pj['total'] > 0, (pj, msg[:80]))
    except Exception as e:  # noqa: BLE001
        check('J: regrade progress', False, repr(e)[:200])
    check('K: the summary students see is unchanged by the regrade (same key, same answers)', await summary(a['id']) == s1)
    # E after a key change: the summary view of each version is that version's (the full result's) summary; "original" stays the original
    exam_site.SITE['result_split'] = True
    snap2 = await H.TDB.tejas_sets.find_one({'id': sid}, {'_id': 0})
    q0 = snap2['questions'][0]; mine = ((await H.TDB.tejas_attempts.find_one({'id': a['id']}))['answers'].get(q0['id']) or {}).get('value')
    q0['answer'] = mine if mine and mine != q0['answer'] else next(x for x in 'ABCD' if x != q0['answer'])
    snap2['version'] = snap['version'] + 1
    jid2 = 'regrade-p95-' + uuid.uuid4().hex[:6]
    await H.TDB.tejas_jobs.insert_one({'id': jid2, 'kind': 'regrade', 'user_id': 'owner', 'set_id': sid, 'payload': {'set_snapshot': snap2, 'note': 'P95 TEST key change'}, 'status': 'running',
                                       'lease': 'L95', 'lease_until': time.time() + 600, 'attempts': 1, 'next_run_at': 0, 'created_at': time.time(), 'progress': 0})
    await run_regrade({'id': jid2, 'lease': 'L95', 'payload': {'set_snapshot': snap2, 'note': 'P95 TEST key change'}})
    views = {}
    for ver in ('', 'original'):
        q = f'?score_version={ver}' if ver else ''
        fv = (await c.get(f"/api/attempts/{a['id']}/results{q}")).json(); fv = fv.get('data', fv)
        sv = (await c.get(f"/api/attempts/{a['id']}/results{q}{'&' if q else '?'}view=summary", headers={'X-NL-Result': '1'})).json(); sv = sv.get('data', sv)
        views[ver or 'latest'] = (fv['summary']['score'], sv['summary']['score'], fv.get('score_version'), sv.get('score_version'))
    check('E: after a key change the summary view matches the full result for the latest key AND for "original" (they differ)',
          all(v[0] == v[1] and v[2] == v[3] for v in views.values()) and views['latest'][0] != views['original'][0], views)
    exam_site.SITE['result_split'] = False

    # R / JRN-464 + D: N attempts graded at submit (old) vs the same answers graded by the sweeper in batches (new) -> 0 differences
    sem = asyncio.Semaphore(40)

    async def one(seed, queue_only):
        async with sem:
            c = await student(); a = await start(c, sid); await answered(c, a, seed)
            if queue_only:
                jobs.INLINE_JOBS = False
            r = await c.post(f"/api/attempts/{a['id']}/submit", json={'manual': True})
            assert r.status_code < 300, r.text
            return a['id']
    old = await asyncio.gather(*[one(1000 + i, False) for i in range(N)])
    t_old = await drain(old)
    jobs.INLINE_JOBS = False
    new = await asyncio.gather(*[one(1000 + i, True) for i in range(N)])
    queued = await H.TDB.tejas_jobs.count_documents({'id': {'$in': ['grade-' + x for x in new]}, 'status': 'queued'})
    jobs.INLINE_JOBS = True
    t_new = await drain(new)
    so = [await summary(x) for x in old]; sn = [await summary(x) for x in new]
    diff = [i for i in range(N) if so[i] != sn[i] or so[i] is None]
    check(f'R / JRN-464: {N} attempts graded at submit vs by the sweeper -> 0 score differences', not diff, diff[:3])
    check(f'D: the sweeper graded all {N} queued jobs on its own (no polling)', queued == N and t_new is not None, (queued, t_new))
    twice = await H.TDB.tejas_jobs.count_documents({'id': {'$in': ['grade-' + x for x in new]}, 'attempts': {'$gt': 1}})
    check('no job was run twice', twice == 0, twice)
    print('GRADE95', {'streams': N, 'old_drain_s': round(t_old or -1, 1), 'sweeper_drain_s': round(t_new or -1, 1), 'stats': GS.STATS,
                      'answers_graded': sum((x or {}).get('correct', 0) + (x or {}).get('incorrect', 0) for x in sn)})


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('suite ran to the end', False, repr(e))
    f = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
