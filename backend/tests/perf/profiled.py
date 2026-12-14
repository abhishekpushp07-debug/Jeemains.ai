"""TEST-ONLY (speed plan, Phase 1): run ONE isolated suite unchanged with the MongoDB profiler on its own throw-away tejas_isolated_* DB,
after building the app's real indexes there (the harness has no lifespan), and just before that DB is dropped (or at exit) write a
summary of every query shape to /root/p2/perf/profile/<suite>.json: collection, operation, filter/sort shape, plan (COLLSCAN or the
index used), count, total ms, keys/docs examined vs returned. Reads and writes only the isolated DB; never the real one.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/perf/profiled.py tests/attempt_iso264.py
"""
import asyncio
import atexit
import json
import os
import runpy
import sys
from pathlib import Path

TESTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TESTS))
SUITE = sys.argv[1]
sys.argv = sys.argv[1:]
import iso_harness_book170 as H  # noqa: E402  (must come first: rebinds every DB handle to the isolated DB)
from pymongo import MongoClient  # noqa: E402
from tejas import db as tdbmod  # noqa: E402

assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
PDB = MongoClient(os.environ['MONGO_URL'])[H.TEST_DB]
PDB.command('profile', 0)
if 'system.profile' in PDB.list_collection_names():
    PDB['system.profile'].drop()
PDB.create_collection('system.profile', capped=True, size=512 * 1024 * 1024)
PDB.command('profile', 2, slowms=0)
OUT = Path('/root/p2/perf/profile')
OUT.mkdir(parents=True, exist_ok=True)


def shape(v):
    if isinstance(v, dict):
        return {k: shape(x) for k, x in sorted(v.items())}
    if isinstance(v, list):
        return [shape(x) for x in v] if v and isinstance(v[0], dict) else 'list'
    return 1


def where(c):
    if 'find' in c:
        return c['find'], 'find', c.get('filter', {}), c.get('sort', {})
    if 'aggregate' in c:
        first = (c.get('pipeline') or [{}])[0]
        return c['aggregate'], 'aggregate', first.get('$match', {}), {}
    if 'findAndModify' in c:
        return c['findAndModify'], 'findAndModify', c.get('query', {}), c.get('sort', {})
    if 'update' in c:
        return c['update'], 'update', c.get('q', (c.get('updates') or [{}])[0].get('q', {})), {}
    if 'delete' in c:
        return c['delete'], 'delete', c.get('q', (c.get('deletes') or [{}])[0].get('q', {})), {}
    if 'count' in c:
        return c['count'], 'count', c.get('query', {}), {}
    if 'distinct' in c:
        return c['distinct'], 'distinct', c.get('query', {}), {}
    return None


DONE = []


def summarise():
    if DONE:
        return
    DONE.append(1)
    PDB.command('profile', 0)
    rows = {}
    for d in PDB['system.profile'].find({}, {'command': 1, 'op': 1, 'ns': 1, 'planSummary': 1, 'millis': 1, 'docsExamined': 1, 'keysExamined': 1, 'nreturned': 1, 'nMatched': 1}):
        if d.get('op') == 'insert' or d.get('ns', '').split('.', 1)[-1].startswith('system.'):
            continue
        w = where(d.get('command') or {})
        if not w:
            continue
        coll, op, filt, sort = w
        key = (coll, op, json.dumps(shape(filt), sort_keys=True), json.dumps(shape(sort), sort_keys=True), d.get('planSummary', ''))
        r = rows.setdefault(key, {'coll': coll, 'op': op, 'filter': key[2], 'sort': key[3], 'plan': key[4], 'n': 0, 'ms': 0, 'docs': 0, 'keys': 0, 'returned': 0})
        r['n'] += 1
        r['ms'] += d.get('millis', 0)
        r['docs'] += d.get('docsExamined', 0)
        r['keys'] += d.get('keysExamined', 0)
        r['returned'] += d.get('nreturned', d.get('nMatched', 0)) or 0
    out = sorted(rows.values(), key=lambda r: (not r['plan'].startswith('COLLSCAN'), -r['docs']))
    path = OUT / (Path(SUITE).stem + '.json')
    path.write_text(json.dumps(out, indent=1))
    print(f'PROFILE {len(out)} query shapes ({sum(r["plan"].startswith("COLLSCAN") for r in out)} COLLSCAN) -> {path}', flush=True)


_drop = H.tdbmod.client.drop_database


async def drop_after_summary(name, *a, **k):
    if name == H.TEST_DB:
        summarise()
    return await _drop(name, *a, **k)


H.tdbmod.client.drop_database = drop_after_summary
atexit.register(summarise)
_run = asyncio.run


def run_with_indexes(coro, **kw):
    async def both():
        await tdbmod.indexes()
        return await coro
    asyncio.run = _run
    return _run(both(), **kw)


asyncio.run = run_with_indexes
runpy.run_path(SUITE, run_name='__main__')
