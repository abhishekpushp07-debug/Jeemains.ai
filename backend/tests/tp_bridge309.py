"""TEST-ONLY iteration 309 browser bridge (test pass): the real app on 127.0.0.1:8809 bound to a disposable isolated DB; storage in memory;
no AI. Mock 06 of the owner's AITS book is given an upcoming day; a phone student is the owner's test account with "Aage ke AITS".
Writes /tmp/uibridge309/bridge.json (owner + student cookies, 0600). Stop with SIGINT: its finally drops only its own tejas_isolated_* DB.
Run: cd /app/backend && python tests/tp_bridge309.py 900 &
"""
import asyncio
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import uvicorn  # noqa: E402
from question_records_iso254 import H, mkstaff  # noqa: E402
from source_hidden248 import student  # noqa: E402
from test_pass309 import me, setup  # noqa: E402

from tejas import structure  # noqa: E402

OUT, PORT = '/tmp/uibridge309', 8809


async def main():
    assert not H.leftover_real_handles()
    await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'b309')
    day, sid = await setup(own)
    tester = await student()
    u = await me(tester)
    await own.post(f"/api/admin/students/{u['id']}/test-account")
    await own.post(f"/api/admin/students/{u['id']}/test-pass")
    os.makedirs(OUT, exist_ok=True)
    path = OUT + '/bridge.json'
    with open(path, 'w') as f:
        json.dump({'owner': dict(own.cookies), 'student': dict(tester.cookies), 'f': {'day': day, 'set_id': sid, 'phone': u['phone'], 'at': time.time()}}, f)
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
