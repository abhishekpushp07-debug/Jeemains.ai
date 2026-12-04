"""TEST-ONLY iteration 328 browser bridge: the real app on 127.0.0.1:8806 bound to an isolated test DB with a machine-cut High Chance
Physics book (every question has its solution page picture), an owner, a normal student and a TEST account (both marks). Solution switch
"Student Choice + High Chance" on test accounts, High Chance chapter-wise on test account. Storage in memory, no AI. The test DB is kept.
Writes /root/p2/uibridge328/bridge.json (cookies, 0600). Run: cd /app/backend && python tests/sol_bridge328.py 1500 &
"""
import asyncio
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, drain, mkstaff, upload  # noqa: E402
from hc_label_book324 import book_pdf  # noqa: E402
from solution326 import ADMIN, DB, J, signup, switch  # noqa: E402
from tejas import hc_ai_read as R  # noqa: E402
from tejas import structure  # noqa: E402
import uvicorn  # noqa: E402

OUT, PORT = '/root/p2/uibridge328', 8806


async def build():
    async def no_ai(*a, **k):
        raise AssertionError('no AI here')
    R.ASK[0] = no_ai
    await structure.seed()
    own, _ = await mkstaff('owner', 'ui328')
    b = await upload(own, book_pdf(), 'TEST_UI328 book', section_id='jee-main:mocks', high_chance='Physics', hc_whole=True, hc_reader='machine')
    await own.post(f"/api/admin/books/{b['id']}/complete")
    for _ in range(60):
        await drain(100000)
        if (await DB.tejas_books.find_one({'_id': b['id']}))['state'] in ('published', 'failed'):
            break
    await own.put(ADMIN + '/settings', json={'open': {'Physics': True, 'Chemistry': False, 'Mathematics': False}, 'expected_revision': J(await own.get(ADMIN))['revision']})
    stu, _ = await signup('student')
    tst, tid = await signup('test account')
    await own.post(f'/api/admin/students/{tid}/test-account')
    await own.post(f'/api/admin/students/{tid}/test-pass')
    await switch(own, choice='test')
    await own.put(ADMIN + '/chapterwise', json={'state': 'test', 'expected_revision': J(await own.get(ADMIN))['revision']})
    return own, stu, tst


async def main():
    assert not H.leftover_real_handles()
    os.makedirs(OUT, exist_ok=True)
    path = OUT + '/bridge.json'
    try:
        own, stu, tst = await build()
        with open(path, 'w') as f:
            json.dump({'owner': dict(own.cookies), 'student': dict(stu.cookies), 'test': dict(tst.cookies)}, f)
        os.chmod(path, 0o600)
        print('READY', H.TEST_DB, flush=True)

        async def pump():   # the bridge has no worker: grading and other jobs run here
            while True:
                try:
                    await drain(1000)
                except Exception as e:  # noqa: BLE001
                    print('pump', repr(e)[:200], flush=True)
                await asyncio.sleep(1)
        job = asyncio.create_task(pump())
        server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
        try:
            await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
        except asyncio.TimeoutError:
            pass
        job.cancel()
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} sol_bridge328 {int(time.time())}\n')


if __name__ == '__main__':
    asyncio.run(main())
