"""TEST-ONLY (T1, 7 Dec 2026) browser bridge for the Fix page storage-retry box: the real app on 127.0.0.1:$BRIDGE_PORT bound to a disposable
isolated DB, Supabase faked at the wire (every read/write works). Seeds a TEST owner + TEST reviewer and, in a new exam > Mock Tests:
  off   held with the storage note, publish_requested False  (exactly as Mock 5/7 on live)
  on    held with the storage note, publish_requested True
  real  held with a real general issue beside the storage note (no retry box)
  ready a ready mock (no retry box)
Writes $BRIDGE_OUT/bridge.json (cookies, 0600). Stopping it (SIGINT or timeout) drops only its own DB.
Run: cd /app/backend && BRIDGE_OUT=/tmp/uibridge_r530 BRIDGE_PORT=8791 python tests/storage_retry_bridge530.py 1200 &"""
import asyncio, json, os, signal, sys, time, types
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from storage_book229 import H, J, BM, DB, S, mkstaff, upload, cut_pdf, finish, pump  # noqa: E402
import httpx, uvicorn  # noqa: E402
from tejas import structure  # noqa: E402
from fake_supabase229 import FakeSupabase  # noqa: E402

OUT, PORT = os.environ['BRIDGE_OUT'], int(os.environ['BRIDGE_PORT'])
NOTE = 'Supabase file unavailable (530). Retry later.'


async def main():
    assert not H.leftover_real_handles()
    await H.tdbmod.indexes(); await structure.seed()
    os.makedirs(OUT, exist_ok=True)
    client = httpx.Client(transport=httpx.MockTransport(FakeSupabase(S.TUS_CHUNK)))
    S._client = lambda: client
    S.STATE.update(down_until=0.0, strikes=0, last_error='', auth=None, bucket=None, failovers=0, last_failover=None, backup_since=None)
    server = None
    try:
        own, _ = await mkstaff('owner', 'ui530'); rev, _ = await mkstaff('reviewer', 'ui530')
        slug = J(await own.post('/api/admin/catalog/exams', json={'name': 'RTRX', 'short': 'RT', 'subjects': ['Physics'], 'color': 'rose'})).get('slug')
        sec = J(await own.post(f'/api/admin/catalog/exams/{slug}/sections', json={'name': 'Mock Tests', 'description': '', 'layout': 'list', 'kind': 'mocks'})).get('id')
        out = {}
        for tag in ('off', 'on', 'real', 'ready'):
            bid = (await upload(own, cut_pdf('U' + tag.upper(), long=True), 'TEST_R530_' + tag, section_id=sec))['id']; await finish(own, bid)
            mk = await BM.find_one({'book_id': bid})
            out[tag] = {'book': bid, 'mock': mk['_id']}
        for tag, req in (('off', False), ('on', True)):
            await BM.update_one({'_id': out[tag]['mock']}, {'$set': {'state': 'held', 'issues': [NOTE], 'publish_hold': NOTE, 'publish_requested': req}})
        await BM.update_one({'_id': out['real']['mock']}, {'$set': {'state': 'held', 'issues': ['Printed instructions or marking rules are missing for this mock.', NOTE], 'publish_hold': NOTE}})
        path = OUT + '/bridge.json'
        with open(path, 'w') as f:
            json.dump({'owner': dict(own.cookies), 'reviewer': dict(rev.cookies), **out}, f)
        os.chmod(path, 0o600)
        print('READY', H.TEST_DB, flush=True)
        server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))

        async def drive():
            # the book worker as the app's lane runs it, so a retry pressed in the browser finishes here
            while True:
                await asyncio.sleep(1)
                try:
                    await DB.tejas_jobs.update_many({'kind': 'book_step', 'status': 'queued'}, {'$set': {'next_run_at': 0}})
                    await pump(30)
                except Exception as e:  # noqa: BLE001
                    print('pump', e, flush=True)
        t = asyncio.create_task(drive())
        try:
            await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
        except asyncio.TimeoutError:
            pass
        t.cancel()
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        try: os.unlink(OUT + '/bridge.json')
        except OSError: pass
        print('dropped', H.TEST_DB, flush=True)

asyncio.run(main())
