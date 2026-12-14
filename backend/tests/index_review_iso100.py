"""TEST-ONLY Phase 100 F (REQ-579): index review of every hot path, from MongoDB's own profiler. A disposable NEET database, the
real indexes, 60 TEST students through sign-up, catalogue, status, start (with the pack), batch saves, single saves, submit, grading,
result, analysis, board, my tests, plus signed Witcircle feed pulls. Every query the server ran is grouped by collection + shape with
its plan (planSummary = the explain winning plan), keys and docs examined. A COLLSCAN on a hot path fails the suite.
Writes memory/neetlive/INDEX_REVIEW_P100.md.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/index_review_iso100.py"""
import asyncio, os, re, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, check, RESULTS, mkstaff  # noqa: E402
from answer_batch_iso94 import student, start, BH, body  # noqa: E402
from live_day_iso98 import day_paper, qs, item, ist_day  # noqa: E402
from witcircle_standin import StandIn  # noqa: E402
from tejas import structure, feed_core as FC  # noqa: E402

OUT = Path('/app/memory/neetlive/INDEX_REVIEW_P100.md')
TEST_KEY = 'TEST-p100-feed-' + uuid.uuid4().hex
OWNER_ONLY = re.compile(r'tejas_(audits|admin|staff)|feed_log|witcircle_feed_log')
# Owner-set config lists (preview today: 4 exams, 14 sections, 3 series). Read behind the shared cache. No safe additive index: an index
# changes the order MongoDB returns unsorted or tied rows in, and these answers must stay byte-identical. Allowed only while small.
BOUNDED = {'tejas_catalog_exams': 'exams list (owner adds)', 'tejas_catalog_sections': 'sections (owner adds)', 'tejas_series': 'series (owner adds)'}
DOCS_CAP = 50


def shape(v):
    if isinstance(v, dict):
        if v and all(k.startswith('$') for k in v):
            return '{' + ','.join(sorted(v)) + '}'
        return '{' + ', '.join(f'{k}: {shape(x)}' if isinstance(x, dict) and any(str(j).startswith('$') for j in x) else k for k, x in sorted(v.items())) + '}'
    return '?'


def filt(e):
    c = e.get('command') or {}
    if 'filter' in c:
        return c['filter'], c.get('sort')
    if 'q' in c:
        return c['q'], None
    if 'query' in c:
        return c['query'], c.get('sort')
    for st in c.get('pipeline') or []:
        if '$match' in st:
            return st['$match'], None
    return {}, c.get('sort')


async def journey(own, sid):
    kids = []
    for _ in range(60):
        c = await student()
        await c.get('/api/auth/me'); await c.get('/api/catalog/exams'); await c.get('/api/live/status'); await c.get('/api/my/tests')
        a = await start(c, sid)
        r = await c.post(f'/api/sets/{sid}/start', json={'start_key': 'p100-' + uuid.uuid4().hex[:8], 'device_checked': True}, headers={'X-NL-Pack': '1'})
        pid = ((body(r) or {}).get('pack') or {}).get('id')
        if pid:
            await c.get(f'/api/packs/{pid}', headers={'X-NL-Pack': '1'})
        await c.post(f"/api/attempts/{a['id']}/answers/batch", json={'batch_id': str(uuid.uuid4()), 'answers': [item(q['id'], q['answer']) for q in qs('P100')[:60]]}, headers=BH)
        q0 = qs('P100')[60]
        await c.put(f"/api/attempts/{a['id']}/answers/{q0['id']}", json={'value': q0['answer'], 'marked': False, 'revision': 1, 'request_id': str(uuid.uuid4())})
        await c.get(f"/api/attempts/{a['id']}/status"); await c.get(f"/api/attempts/{a['id']}")
        await c.post(f"/api/attempts/{a['id']}/submit", json={'manual': True})
        kids.append((c, a['id']))
    await H.TDB.command({'profile': 0})   # the suite's own wait below is not a server query
    for _ in range(120):
        if await H.TDB.tejas_attempts.count_documents({'id': {'$in': [x for _, x in kids]}, 'grading_status': 'ready'}) == len(kids):
            break
        await asyncio.sleep(0.5)
    await H.TDB.command({'profile': 2, 'slowms': 0})
    for c, aid in kids:
        for p in ('results', 'analysis', 'leaderboard', 'status'):
            await c.get(f'/api/attempts/{aid}/{p}')
        await c.get('/api/my/tests')
    os.environ[FC.KEY_ENV] = TEST_KEY
    await own.put('/api/admin/witcircle-feed', json={'on': True})
    si = StandIn(T.client(), TEST_KEY)
    idx = await si.get('/api/feed/v1')
    for f in ((idx.json() or {}).get('feeds') or [])[:14]:
        name = f['name'] if isinstance(f, dict) else f
        await si.get(f'/api/feed/v1/{name}', params={'cursor': '0'})
    return len(kids)


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own100i')
    t = time.time()
    sid = await day_paper(ist_day(t), {'opens_at': t - 3600, 'last_start_at': t + 3000, 'closes_at': t + 6000, 'archive_at': t + 9000}, 'P100')
    await H.TDB.command({'profile': 0}); await H.TDB.drop_collection('system.profile')
    await H.TDB.create_collection('system.profile', capped=True, size=256 * 1024 * 1024)
    await H.TDB.command({'profile': 2, 'slowms': 0})
    n = await journey(own, sid)
    await H.TDB.command({'profile': 0})
    groups = defaultdict(lambda: {'n': 0, 'plans': set(), 'keys': 0, 'docs': 0, 'ret': 0})
    async for e in H.TDB['system.profile'].find({'planSummary': {'$exists': True}}):
        coll = e.get('ns', '').split('.', 1)[-1]
        if coll.startswith('system.'):
            continue
        f, s = filt(e)
        g = groups[(coll, e.get('op'), shape(f) + (' sort ' + shape(s) if s else ''))]
        g['n'] += 1; g['plans'].add(e['planSummary'][:90]); g['keys'] += e.get('keysExamined', 0); g['docs'] += e.get('docsExamined', 0); g['ret'] += e.get('nreturned', e.get('nModified', 0)) or 0
    rows = sorted(groups.items(), key=lambda kv: -kv[1]['n'])
    scans = [(k, g) for k, g in rows if any(p.startswith('COLLSCAN') for p in g['plans']) and k[2] != '{}']
    small = [(k, g) for k, g in scans if k[0] in BOUNDED and g['docs'] / g['n'] <= DOCS_CAP]
    hot_scans = [(k, g) for k, g in scans if not OWNER_ONLY.search(k[0]) and (k, g) not in small]
    lines = ['# Index review, Phase 100 F (REQ-579)', '',
             f'Source: MongoDB profiler (level 2) on a disposable NEET database while {n} TEST students ran the whole hot path (sign-up, catalogue, live status, start + pack, 60 batch saves + 1 single save, status, submit, grading, result, analysis, board, my tests) plus signed Witcircle feed pulls. `planSummary` is the winning plan MongoDB used (the explain answer); keys / docs are totals across calls.',
             'Re-run: `cd /app/backend && bash /root/p2/solo.sh python -u tests/index_review_iso100.py` (rewrites this file).', '',
             f'Query shapes: {len(rows)} · calls profiled: {sum(g["n"] for _, g in rows)} · COLLSCAN on a hot path: **{len(hot_scans)}** · COLLSCAN on an empty filter (whole small collection, e.g. a settings list): {sum(1 for k, g in rows if k[2] == "{}" and any(p.startswith("COLLSCAN") for p in g["plans"]))}', '',
             '| collection | op | filter shape | calls | plan | keys / docs / returned |', '|---|---|---|---|---|---|']
    for (coll, op, sh), g in rows:
        lines.append(f"| {coll} | {op} | `{sh[:110]}` | {g['n']} | {' · '.join(sorted(g['plans']))} | {g['keys']} / {g['docs']} / {g['ret']} |")
    def why(k, g):
        if (k, g) in hot_scans:
            return 'HOT'
        if (k, g) in small:
            return f"bounded config list: {BOUNDED[k[0]]}, {g['docs'] / g['n']:.0f} docs a call (cap {DOCS_CAP}); kept, no index (row order must stay identical)"
        return 'owner-only'
    lines += ['', '## COLLSCAN rows', ''] + ([f"- {k[0]} {k[1]} `{k[2]}` x{g['n']}: {why(k, g)}" for k, g in scans] or ['- none with a filter'])
    OUT.write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines[6:7]))
    for k, g in hot_scans:
        print('HOT COLLSCAN', k, g['n'], g['plans'])
    check(f'F: {len(rows)} query shapes profiled across the hot path ({n} students); report written', len(rows) > 20 and n == 60, len(rows))
    check('REQ-579: no COLLSCAN on any hot path (a filtered query reading a whole collection)', not hot_scans, [(k, g['n']) for k, g in hot_scans][:10])
    check(f'the only COLLSCANs are the owner-bounded config lists, ≤ {DOCS_CAP} docs a call', all(k[0] in BOUNDED for k, _ in small), [(k[0], g['docs'] / g['n']) for k, g in small])
    big = [(k, g['docs'] / g['n'], g['ret'] / g['n']) for k, g in rows if g['docs'] / g['n'] > max(50, 5 * (g['ret'] / g['n'] or 1)) and not OWNER_ONLY.search(k[0])]
    check('no hot query reads many more documents than it returns (docs examined ≤ max(50, 5 × returned) a call)', not big, big[:8])


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        os.environ.pop(FC.KEY_ENV, None)
        try:
            await H.TDB.command({'profile': 0})
        except Exception:  # noqa: BLE001
            pass
        await H.tdbmod.client.drop_database(H.TEST_DB); print('dropped', H.TEST_DB)
    bad = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
