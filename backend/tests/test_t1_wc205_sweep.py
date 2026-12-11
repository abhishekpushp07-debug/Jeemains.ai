"""T1 iteration 205 (RETEST 3): jobs.sweep() and late NEET matches, against an ISOLATED scratch DB (<DB_NAME>_t1wc205_sweep),
never the preview DB. The scratch DB is dropped at the end (it is ours only).

    cd /app/backend && python3 -m pytest -n 0 tests/test_t1_wc205_sweep.py -v
"""
import asyncio
import contextvars
import sys
import time
import uuid
from types import SimpleNamespace

from dotenv import dotenv_values
from pymongo import AsyncMongoClient

sys.path.insert(0, '/app/backend')
ENV = dotenv_values('/app/backend/.env')
NAME = ENV['DB_NAME'] + '_t1wc205_sweep'

import jobs  # noqa: E402
import witcircle as wc  # noqa: E402


async def _run(neet_on: bool, marked):
    """marked=None: the context sweep_loop really runs in (a startup task: the build mark never set)."""
    client = AsyncMongoClient(ENV['MONGO_URL'])
    db = client[NAME]
    settled = []

    async def settle(d):
        settled.append(d['id'])
        await db.rf_duels.update_one({'id': d['id']}, {'$set': {'status': 'finished'}})

    async def noop():
        return None
    try:
        await db.rf_duels.drop()
        mid = 'TEST_' + uuid.uuid4().hex[:12]
        await db.rf_duels.insert_one({'id': mid, 'exam': 'NEET', 'subject': 'Biology', 'status': 'ready', 'ends_at': time.time() - 600, 'created_ts': time.time() - 900})
        jid = 'TEST_' + uuid.uuid4().hex[:12]
        await db.rf_duels.insert_one({'id': jid, 'exam': 'JEE', 'subject': 'Physics', 'status': 'ready', 'ends_at': time.time() - 600, 'created_ts': time.time() - 900})
        wc._cache.update(at=time.monotonic(), value={**wc.DEFAULTS, 'neet': neet_on})  # owner's switches as last read
        if marked is not None:
            wc._marked.set(marked)
        await jobs.sweep(db, settle, SimpleNamespace(resume_payouts=noop))
        d = await db.rf_duels.find_one({'id': mid})
        j = await db.rf_duels.find_one({'id': jid})
        return d['status'], mid in settled, j['status'], await db.rf_duels.count_documents({})
    finally:
        await client.drop_database(NAME)
        await client.close()


def run(neet_on, marked):
    return contextvars.Context().run(asyncio.run, _run(neet_on, marked))  # a fresh context, like a startup task


def test_neet_off_archived_not_deleted():
    status, settled, jee, n = run(False, None)
    assert status == 'archived' and not settled and jee == 'finished' and n == 2


def test_neet_on_marked_context_settled():
    status, settled, jee, n = run(True, True)
    assert settled and status == 'finished' and n == 2


def test_neet_on_real_background_context_settled():
    """What sweep_loop sees: NEET on, no request (the build mark ContextVar stays at its default False)."""
    status, settled, jee, n = run(True, None)
    assert settled and status == 'finished', f'late NEET match was {status} (settled={settled}) while NEET is on'
