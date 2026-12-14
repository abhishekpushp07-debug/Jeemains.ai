"""TEST-ONLY iteration 277 browser bridge (Phase 3, charan 7): the real app on 127.0.0.1:8797 bound to an isolated test DB with
High chance lists (Physics 12, Chemistry 8, Maths 10 from Excel uploads through the importer), a Physics tags sheet, Physics open only,
daily limit 50. Storage in memory, no AI. The test DB is kept; its name is written to /root/p2/kept_test_dbs.txt.
Writes /root/p2/uibridge277/bridge.json (owner and student cookies, 0600). Run: cd /app/backend && python tests/hc_bridge277.py 1200 &
"""
import asyncio, json, os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from high_chance_iso277 import H, ADMIN, SCORES, A, HC, choice, excel, no_ai, opened, page, ready, sheet, staff, structure, student, tags, upload  # noqa: E402
import uvicorn  # noqa: E402

OUT, PORT = '/root/p2/uibridge277', 8797


async def build():
    A.call_model = no_ai
    from tejas import hc_ai_read as R

    async def read(system, text, images, schema):  # TEST-ONLY stand-in AI for a "poori" PDF: 3 MCQs with keys, chapter Kinematics
        if schema is R.Units:
            return {'units': [2] * len(text.splitlines())}
        return {'kind': 'questions', 'heading': 'Kinematics', 'continued_box': None, 'keys': [], 'solutions': [],
                'questions': [{'number': n, 'type': 'mcq', 'text': f'TEST bridge question {n}', 'options': ['1', '2', '3', '4'],
                               'box': [.1, .05 + .25 * (n - 1), .9, .25 + .25 * (n - 1)], 'continues': False, 'answer': 'B'} for n in (1, 2, 3)]}
    R.ASK[0] = read
    choice.reset(); HC.forget()
    await structure.seed()
    own, riya, other = await staff('owner'), await student('9811127801'), await student('9811127802')
    for subject, n, ints, tag in (('Physics', 12, 2, 'uiphy'), ('Chemistry', 8, 2, 'uichem'), ('Mathematics', 10, 2, 'uimaths')):
        r = await upload(own, subject, {'questions': (f'TEST_hc_{tag}.xlsx', await excel(own, subject, n, ints, tag), 'application/octet-stream')}, 'xlsx')
        assert r.status_code == 202, r.text[:300]
        v = await ready(own, r.json()['id'])
        assert v.get('status') == 'ready' and v.get('count') == n, v
        r = await own.post(f'{ADMIN}/{subject}/add', json={'import_id': v['id'], 'expected_revision': (await page(own))['revision']})
        assert r.status_code == 200, r.text[:300]
    rows = [(n, None, 'TEST Kinematics' if n <= 4 else 'TEST Optics', f'TEST tag {n}', SCORES[n - 1]) for n in range(1, 9)]
    r = await tags(own, 'Physics', sheet(rows))
    assert r.status_code == 200, r.text[:300]
    r = await opened(own, P=True, limit=50)
    assert r.status_code == 200, r.text[:300]
    return own, riya, other


async def main():
    assert not H.leftover_real_handles()
    os.makedirs(OUT, exist_ok=True)
    path = OUT + '/bridge.json'
    try:
        own, riya, other = await build()
        with open(path, 'w') as f:
            json.dump({'owner': dict(own.cookies), 'student': dict(riya.cookies), 'other': dict(other.cookies)}, f)
        os.chmod(path, 0o600)
        print('READY', H.TEST_DB, flush=True)
        server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
        try:
            await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
        except asyncio.TimeoutError:
            pass
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} hc_bridge277 {int(time.time())}\n')
        Path(path).unlink(missing_ok=True)
        print('TEST DB KEPT:', H.TEST_DB, flush=True)

asyncio.run(main())
