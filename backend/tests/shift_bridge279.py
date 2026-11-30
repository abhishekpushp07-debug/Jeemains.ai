"""TEST-ONLY iteration 279 browser bridge (Phase 3, charan 9): the real app on 127.0.0.1:8799 bound to an isolated test DB with two Live
2027 Jan Attempt papers (TEST_S1 memory-based 6 questions, TEST_S2 NTA 75 questions). Storage in memory, no AI. The test DB is kept; its
name is written to /root/p2/kept_test_dbs.txt. Writes /root/p2/uibridge279/bridge.json (owner + student cookies, 0600), good.xlsx and bad.xlsx.
Run: cd /app/backend && python tests/shift_bridge279.py 1200 &
"""
import asyncio, json, os, sys, time, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from shift_iso279 import H, T, book, paper, six, staff, student, structure, uuids, SIX  # noqa: E402
import uvicorn  # noqa: E402

OUT, PORT = '/root/p2/uibridge279', 8799


async def build():
    await structure.seed()
    await T.tejas_sets.insert_many([uuids(paper('TEST_S1', '2027-01-21', 1, 'memory', n=6)), uuids(paper('TEST_S2', '2027-01-22', 2, 'nta', n=75))])
    await structure.visibility(force=True)
    return await staff('owner'), await student('9' + str(uuid.uuid4().int)[:9])


async def main():
    assert not H.leftover_real_handles()
    os.makedirs(OUT, exist_ok=True)
    path = OUT + '/bridge.json'
    try:
        own, riya = await build()
        rows = [{'Question': 1, 'Subject': 'Chemistry', **six(20)}, {'Question': 2, 'Subject': 'Mathematics', **six(45)}, {'Question': 3, 'Subject': 'Physics', **six(55)},
                {'Question': 4, 'Subject': 'Chemistry', **six(80)}, {'Question': 5, 'Difficulty /100': 30}]
        Path(OUT + '/good.xlsx').write_bytes(book(rows))
        Path(OUT + '/bad.xlsx').write_bytes(book([{**rows[0], SIX[0]: 150}]))
        with open(path, 'w') as f:
            json.dump({'owner': dict(own.cookies), 'student': dict(riya.cookies)}, f)
        os.chmod(path, 0o600)
        print('READY', H.TEST_DB, flush=True)
        server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
        try:
            await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
        except (asyncio.TimeoutError, asyncio.CancelledError):
            pass
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} shift_bridge279 {int(time.time())}\n')
        print('TEST DB KEPT:', H.TEST_DB, flush=True)

asyncio.run(main())
