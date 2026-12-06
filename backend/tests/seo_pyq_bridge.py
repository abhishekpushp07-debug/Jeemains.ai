"""TEST-ONLY bridge (6 Dec 2026), SEO Phase 1 pocket 3: the real app on 127.0.0.1:$BRIDGE_PORT bound to a disposable test DB with two real
PYQ papers (copied read-only from the preview DB, with their file records), scripted Matched readings (no AI) for 7 questions of
22 Jan 2025 Shift 1 (MCQ, numerical, display maths, a hostile '<script>' stem) and the SEO switches On. For a production-like build
(REACT_APP_BACKEND_URL=http://127.0.0.1:$BRIDGE_PORT yarn build) and browser walks. Stopping it (SIGINT or its lifetime) drops only its own DB.
Run: cd /app/backend && BRIDGE_PORT=8791 python tests/seo_pyq_bridge.py 900 &"""
import asyncio, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H  # noqa: E402  (isolated DB first)
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402
import uvicorn  # noqa: E402

PORT = int(os.environ['BRIDGE_PORT'])
TITLES = ['JEE Main PYQ · 22 Jan 2025 · Shift 1', 'JEE Main PYQ · 21 Jan 2026 · Shift 2']
STEMS = ['Let $f(x)=\\sin^{-1}x+\\cos^{-1}x$. The value of $16\\left((\\sec^{-1}x)^2+(\\csc^{-1}x)^2\\right)$ at its minimum is:',
         'A block of mass $m=2\\,\\text{kg}$ rests on a rough incline of angle $30^\\circ$ with $\\mu=0.2$. Its acceleration is: $$a=g(\\sin\\theta-\\mu\\cos\\theta)$$',
         'TEST <script>alert(1)</script> & "quotes" stay text: the pH of $10^{-8}\\,M$ HCl is closest to:',
         'If $\\displaystyle\\int_0^1 x^2\\,dx=\\frac{1}{k}$, then $k$ equals:',
         'The number of moles of $\\mathrm{O_2}$ needed to burn 1 mole of $\\mathrm{C_3H_8}$ completely is:',
         'Two charges $q$ and $-q$ are $d$ apart. The field at the midpoint has magnitude:']
OPTS = [['$29\\pi^2$', '$187\\pi^2$', '$31\\pi^2$', '$22\\pi^2$'], ['$3.2\\,\\text{m/s}^2$', '$4.9\\,\\text{m/s}^2$', '$1.6\\,\\text{m/s}^2$', '$0$'],
        ['6.98', '8', '7', '6'], ['1', '2', '3', '4'], ['3', '4', '5', '6'], ['$\\frac{2kq}{d^2}$', '$\\frac{8kq}{d^2}$', '$0$', '$\\frac{4kq}{d^2}$']]


def read(stem, options, n):
    return {'stem': stem, 'options': options, 'visual': {'type': 'None', 'description': ''}, 'key_agrees': True, 'problems': [],
            'solution': {'concept': f'TEST concept {n}: write the governing relation first.', 'steps': [
                {'title': 'Set up', 'work': 'Write $F=ma$ along the line of motion.'}, {'title': 'Solve', 'work': '$$a=\\frac{F}{m}$$ so the value follows.'}],
                'answer': '', 'insight': 'The decisive step is choosing the axis.', 'shortcut': None, 'seconds': 90},
            'paths': [{'family': 'TEST Chapter ' + str(n), 'topic': 'TEST Topic', 'subtopic_family': 'x', 'is_new': False}]}


async def main():
    try:
        src = AsyncIOMotorClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
        sets = [s async for s in src.tejas_sets.find({'title': {'$in': TITLES}}, {'_id': 0})]
        assert len(sets) == 2
        await H.TDB.tejas_sets.insert_many([dict(s) for s in sets])
        fids = sorted({f for s in sets for f in s.get('file_ids') or []})
        await H.TDB.tejas_files.insert_many([f async for f in src.tejas_files.find({'id': {'$in': fids}})])
        a = next(s for s in sets if '2025' in s['title'])
        mcq = [q for q in a['questions'] if q['type'] == 'mcq' and q.get('disposition') == 'standard'][:6]
        num = next(q for q in a['questions'] if q['type'] == 'integer')
        rows = [(q, read(STEMS[i], OPTS[i], q['number'])) for i, q in enumerate(mcq)]
        rows.append((num, read('Find the number of integers $n$, $1\\le n\\le 20$, for which $n^2+1$ is prime.', [], num['number'])))
        await H.TDB.tejas_matched_reals.insert_many([{'_id': f"{a['id']}:{q['id']}", 'paper': a['id'], 'set_id': a['id'], 'qid': q['id'], 'stage': 'read', 'read': r}
                                                      for q, r in rows])
        await H.TDB.tejas_site_flags.insert_one({'_id': 'seo', 'google_pages': True, 'pyq': True})
        import bcrypt, json, time, uuid
        email, pw = f'qa-seo-owner-{uuid.uuid4().hex[:6]}@example.com', 'QaSeo!' + uuid.uuid4().hex[:10]
        await H.TDB.tejas_users.insert_one({'id': str(uuid.uuid4()), 'name': 'TEST Owner', 'email': email, 'role': 'owner', 'credential_generation': 0,
                                           'password_hash': bcrypt.hashpw(pw.encode(), bcrypt.gensalt(4)).decode(), 'created_at': time.time()})
        with open('/tmp/seo_bridge.json', 'w') as fh:
            json.dump({'email': email, 'password': pw}, fh)
        os.chmod('/tmp/seo_bridge.json', 0o600)
        print('READY', H.TEST_DB, sorted(q['number'] for q, _ in rows), flush=True)
        server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
        try:
            await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
        except asyncio.TimeoutError:
            pass
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_'), H.TEST_DB  # only ever its own disposable test DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        Path('/tmp/seo_bridge.json').unlink(missing_ok=True)
        print('dropped', H.TEST_DB, flush=True)

asyncio.run(main())
