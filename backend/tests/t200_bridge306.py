"""TEST-ONLY iteration 306 browser bridge (Score 200): the real app on 127.0.0.1:8806 bound to a disposable isolated DB; storage in memory;
no AI. Runs the real Bloodline pipeline on the supplied PDF (upload, dry run, Lagao, crop job), passes the crop check on all 24 mocks,
puts mocks 1-3 Live, makes the 5 samples, opens the series and its fresh paper. The student has a graded attempt on Mock 1 and a running
one on Mock 2. Wing Fire stays unpublished ("Coming soon"). Writes /tmp/uibridge306/bridge.json (owner + student cookies, 0600).
Stop with SIGINT: its finally drops only its own tejas_isolated_* database.
Run: cd /app/backend && python tests/t200_bridge306.py 900 &
"""
import asyncio
import json
import os
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import uvicorn  # noqa: E402
from t200_iso306 import A, SRC, H, T, results, save, staff, student, upload, wait  # noqa: E402

OUT, PORT = '/tmp/uibridge306', 8806


async def main():
    assert not H.leftover_real_handles()
    await H.tdbmod.indexes()
    from tejas import structure
    await structure.seed()
    own = await staff('owner')
    riya = await student('9' + str(uuid.uuid4().int)[:9])
    pdf, _ = await upload(own, 'bloodline', 'pdf', SRC / 'Bloodline_Question_Bank.pdf')
    iid = (await own.post(A + '/imports', json={'series': 'bloodline', 'pdf': pdf})).json()['id']
    await wait(lambda: own.get(f'{A}/imports/{iid}'), lambda r: r.json()['state'] in ('ready', 'failed'), 240)
    assert (await own.post(f'{A}/imports/{iid}/apply')).status_code == 200
    await wait(lambda: own.get(A), lambda r: (r.json()['series']['bloodline']['crop'] or {}).get('state') in ('done', 'failed'), 280, 3)
    for m in range(1, 25):
        await own.post(f'{A}/bloodline/mocks/{m}/crop-check', json={'ok': True, 'note': 'TEST'})
    pids = [(await own.post(f'{A}/bloodline/mocks/{m}/live', json={'on': True})).json()['paper_id'] for m in (1, 2, 3)]
    await own.post(f'{A}/bloodline/mocks/1/samples')
    await own.put(f'{A}/bloodline/switches', json={'live': True, 'weightage_on': True})
    st = (await riya.post(f'/api/sets/{pids[0]}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})).json()
    p = await T.tejas_choice_papers.find_one({'id': pids[0]})
    for q in p['questions'][:40]:
        await save(riya, st['id'], q['id'], q['answer'])
    await riya.post(f"/api/attempts/{st['id']}/submit")
    await results(riya, st['id'])
    await riya.post(f'/api/sets/{pids[1]}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    os.makedirs(OUT, exist_ok=True)
    path = OUT + '/bridge.json'
    with open(path, 'w') as f:
        json.dump({'owner': dict(own.cookies), 'student': dict(riya.cookies), 'f': {'graded': st['id'], 'papers': pids, 'at': time.time()}}, f)
    os.chmod(path, 0o600)
    print('READY', H.TEST_DB, flush=True)
    server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
    try:
        await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
    except TimeoutError:
        pass
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # this run's throw-away DB only
        Path(path).unlink(missing_ok=True)
        print('dropped', H.TEST_DB, flush=True)

asyncio.run(main())
