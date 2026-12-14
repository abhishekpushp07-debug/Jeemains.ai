"""TEST-ONLY production-safety proof for the December deploy (Phases 89–101): "old" data on a fresh deploy, on a disposable NEET DB.
  1  owner switches on a fresh DB: every one is Off (feeds, Rank, Rapid Fire, PYQ / Google pages, App first, cards, one solution,
     Live day, Choice, High chance, Score 650 pages)
  2  board_live on attempts graded BEFORE the deploy (flag Off then, no board docs, some entries made by old board reads): the first reads
     answer the old way and count the class in the background; then every student's board is byte-identical to the old path
  3  the paper pack is built lazily for a paper that existed before (no pack doc): the first X-NL-Pack start builds it
  4  a student mid-test during the deploy with the old JS bundle: started on the old code (full start, no pack), keeps saving with PUT,
     re-opens the paper and submits after the flags go On; the score is right
  5  the Witcircle pseudonym salt on a fresh DB, 25 workers at once: one salt, the same for all
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/deploy_safety_iso101.py"""
import asyncio, json, os, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, check, RESULTS, mkstaff  # noqa: E402
from answer_batch_iso94 import student, body  # noqa: E402
from live_day_iso98 import day_paper, qs, ist_day  # noqa: E402
from tejas import structure, exam_site, board_live, feed_core as FC  # noqa: E402


def any_on(x, path=''):
    """Every switch-like True in an owner answer (keys on / *_on / open / enabled)."""
    out = []
    if isinstance(x, dict):
        for k, v in x.items():
            if v is True and (k in ('on', 'open', 'enabled') or k.endswith('_on')):
                out.append(path + '.' + k)
            out += any_on(v, path + '.' + str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            out += any_on(v, f'{path}[{i}]')
    return out


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own101d')

    # 1 switches on a fresh DB
    from tejas import app_first, feed_ping, rapid_fire_link, seo_pyq, card_student, one_solution, witcircle_relay
    fn = {'feed': FC.is_on, 'feed_ping': feed_ping.is_on, 'rapid_fire_link': rapid_fire_link.is_on, 'seo_pyq (PYQ / Google pages)': seo_pyq.is_on,
          'app_first': app_first.is_on, 'card_student (Matched cards)': card_student.on, 'one_solution': one_solution.on}
    got = {k: await f() for k, f in fn.items()}
    got.update({f'witcircle {k}': await witcircle_relay.switch(k) for k in witcircle_relay.SWITCHES})
    check('fresh DB: every owner switch function is Off', not any(got.values()), got)
    pages = {}
    for p in ('/api/admin/live-day', '/api/admin/witcircle-feed', '/api/admin/seo', '/api/admin/choice/neet-ug', '/api/admin/high-chance/neet-ug', '/api/admin/score200'):
        r = await own.get(p)
        pages[p] = (r.status_code, any_on(r.json()) if r.status_code == 200 else None)
    ld = json.loads((await own.get('/api/admin/live-day')).text)['data']
    check('fresh DB: Live day switches all Off, no banner', not any(ld['switches'].values()) and not ld['banner'], ld['switches'])
    bad = {p: v for p, v in pages.items() if v[0] == 200 and v[1]}
    check('fresh DB: no owner card shows a switch On (Live day, Witcircle feed, SEO pages, Choice, High chance, Score 650)', not bad and all(v[0] in (200, 404) for v in pages.values()), pages)

    # 2..4 old data: made with every new flag Off (the old code), then the deploy turns them On
    new_flags = {k: exam_site.SITE.get(k) for k in ('board_live', 'split_pack', 'batch_save', 'result_split', 'grade_sweep', 'read_wait', 'regrade_progress', 'unique_pictures')}
    for k in new_flags:
        exam_site.SITE[k] = False
    t = time.time()
    sid = await day_paper(ist_day(t), {'opens_at': t - 3600, 'last_start_at': t + 3000, 'closes_at': t + 6000, 'archive_at': t + 9000}, 'DS')
    Q = qs('DS')
    kids, aids = [], []
    for i in range(30):
        c = await student()
        await c.post(f'/api/sets/{sid}/preflight', json={})
        r = await c.post(f'/api/sets/{sid}/start', json={'start_key': 'ds-' + uuid.uuid4().hex[:8], 'device_checked': True})
        assert r.status_code == 200, (r.status_code, r.text[:300])
        a = body(r)
        for k, q in enumerate(Q[:40 + i]):
            v = q['answer'] if (k + i) % 3 else ('B' if q['answer'] != 'B' else 'C')
            await c.put(f"/api/attempts/{a['id']}/answers/{q['id']}", json={'value': v, 'marked': False, 'revision': 1, 'request_id': str(uuid.uuid4())})
        kids.append(c); aids.append(a['id'])
    mid = await student()   # 4: this one is mid-test during the deploy
    await mid.post(f'/api/sets/{sid}/preflight', json={})
    am = body(await mid.post(f'/api/sets/{sid}/start', json={'start_key': 'ds-mid-00001', 'device_checked': True}))
    for q in Q[:30]:
        await mid.put(f"/api/attempts/{am['id']}/answers/{q['id']}", json={'value': q['answer'], 'marked': False, 'revision': 1, 'request_id': str(uuid.uuid4())})
    for c, aid in zip(kids, aids):
        await c.post(f'/api/attempts/{aid}/submit', json={'manual': True})
    for _ in range(120):
        if await H.TDB.tejas_attempts.count_documents({'id': {'$in': aids}, 'grading_status': 'ready'}) == len(aids):
            break
        await asyncio.sleep(0.25)
    tc = time.time() - 1   # the window closes: boards open
    await H.TDB.tejas_sets.update_one({'id': sid}, {'$set': {'series_window.closes_at': tc + 7200, 'end_at': tc + 7200}})
    await H.TDB.tejas_attempts.update_many({'id': {'$in': aids}}, {'$set': {'competition_end': tc}})
    for c, aid in list(zip(kids, aids))[:10]:   # some students looked at the board before the deploy (old path: entries made on read)
        await c.get(f'/api/attempts/{aid}/leaderboard')
    pre = {'counts': await board_live.counts.count_documents({}), 'meta': await board_live.meta.count_documents({}), 'packs': await H.TDB.tejas_student_packs.count_documents({})}
    check('before the deploy: no board counts / meta, no paper pack (old data shape)', pre == {'counts': 0, 'meta': 0, 'packs': 0}, pre)
    old = {aid: (await c.get(f'/api/attempts/{aid}/leaderboard')).json() for c, aid in zip(kids, aids)}

    for k, v in new_flags.items():   # the deploy
        exam_site.SITE[k] = v
    board_live._snap.clear(); board_live._building.clear()
    first = [(await c.get(f'/api/attempts/{aid}/leaderboard')) for c, aid in zip(kids, aids)]
    check('deploy, first reads: every board answers 200 (the old way while the class is counted in the background)', all(r.status_code == 200 for r in first), [r.status_code for r in first])
    for _ in range(80):
        m = await board_live.meta.find_one({}, {'_id': 0, 'ready': 1})
        if m and m.get('ready'):
            break
        await asyncio.sleep(0.25)
    board_live._snap.clear()
    new = {aid: (await c.get(f'/api/attempts/{aid}/leaderboard')).json() for c, aid in zip(kids, aids)}
    diff = [aid for aid in aids if json.dumps(new[aid], sort_keys=True) != json.dumps(old[aid], sort_keys=True)]
    check(f'board_live on pre-deploy attempts: the class was counted lazily (meta ready, no manual step) and all 30 boards are byte-identical to the old path',
          bool(m and m.get('ready')) and not diff and (old[aids[0]].get('data') or old[aids[0]]).get('state') == 'ready', {'ready': m, 'diff': diff[:3], 'state': (old[aids[0]].get('data') or old[aids[0]]).get('state'), 'keys': list(old[aids[0]])[:6]})

    # 3 pack built lazily for the existing paper
    c = await student()
    await c.post(f'/api/sets/{sid}/preflight', json={})
    st = body(await c.post(f'/api/sets/{sid}/start', json={'start_key': 'ds-pack-0001', 'device_checked': True}, headers={'X-NL-Pack': '1'}))
    pk = st.get('pack') or {}
    r = await c.get('/api' + pk.get('url', '/packs/none'), headers={'X-NL-Pack': '1'})
    check('split_pack on an existing paper: the first X-NL-Pack start builds the pack lazily; it serves 200 with the questions',
          bool(pk.get('id')) and r.status_code == 200 and len(body(r).get('questions') or []) == len(Q) and await H.TDB.tejas_student_packs.count_documents({}) == 1, (pk, r.status_code))

    # 4 the mid-test student on the old bundle: PUT saves, re-open, submit
    for q in Q[30:60]:
        rr = await mid.put(f"/api/attempts/{am['id']}/answers/{q['id']}", json={'value': q['answer'], 'marked': False, 'revision': 1, 'request_id': str(uuid.uuid4())})
    op = await mid.get(f"/api/attempts/{am['id']}")
    sb = await mid.post(f"/api/attempts/{am['id']}/submit", json={'manual': True})
    for _ in range(80):
        x = await H.TDB.tejas_attempts.find_one({'id': am['id']}, {'_id': 0, 'grading_status': 1, 'summary': 1})
        if x.get('grading_status') == 'ready':
            break
        await asyncio.sleep(0.25)
    check('mid-test across the deploy (old bundle: full start, PUT saves, no headers): saves 200, re-open 200 with its 60 answers, submit, score 240',
          rr.status_code == 200 and op.status_code == 200 and len(body(op).get('answers') or {}) == 60 and sb.status_code in (200, 202)
          and (x.get('summary') or {}).get('score') == 240, (rr.status_code, op.status_code, sb.status_code, (x.get('summary') or {}).get('score')))

    # 5 the pseudonym salt, many workers at once on a fresh DB
    await FC.META.delete_many({'_id': 'pseudonym_salt'})
    salts = []

    async def one():
        FC._ready.clear()
        await FC.ensure()
        salts.append(FC._ready['salt'])
    await asyncio.gather(*[one() for _ in range(25)])
    n = await FC.META.count_documents({'_id': 'pseudonym_salt'})
    check('pseudonym salt: 25 at once on a fresh DB → one salt document, every worker the same value', n == 1 and len(set(salts)) == 1, (n, len(set(salts))))


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB); print('dropped', H.TEST_DB)
    bad = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
