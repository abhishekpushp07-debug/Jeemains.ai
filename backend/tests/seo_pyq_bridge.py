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


def read(stem, options, n, chapter=None, agrees=True):
    return {'stem': stem, 'options': options, 'visual': {'type': 'None', 'description': ''}, 'key_agrees': agrees, 'problems': [],
            'solution': {'concept': f'TEST concept {n}: write the governing relation first.', 'steps': [
                {'title': 'Set up', 'work': 'Write $F=ma$ along the line of motion.'}, {'title': 'Solve', 'work': '$$a=\\frac{F}{m}$$ so the value follows.'}],
                'answer': '', 'insight': 'The decisive step is choosing the axis.', 'shortcut': None, 'seconds': 90},
            'paths': [{'family': chapter or 'TEST Chapter ' + str(n), 'topic': 'TEST Topic', 'subtopic_family': 'x', 'is_new': False}]}


# pocket 7: q1-q3 + q21 share 'TEST Chapter A' (4 public: its page), q4-q5 'TEST Chapter B' (2: no page), q6 its own. The 2026 paper is
# read and tagged in full but held (key) so it only counts for "how often": Maths q1-q5 'TEST Chapter A', the rest one chapter per subject.
CHAPTER_OF = {1: 'TEST Chapter A', 2: 'TEST Chapter A', 3: 'TEST Chapter A', 21: 'TEST Chapter A', 4: 'TEST Chapter B', 5: 'TEST Chapter B'}


def held_2026(paper):
    out = []
    for q in paper['questions']:
        n, sub = q['number'], q.get('subject') or ''
        fam = 'TEST Chapter A' if sub == 'Mathematics' and n <= 5 else f'TEST {sub} Other'
        out.append({'_id': f"{paper['id']}:{q['id']}", 'paper': paper['id'], 'set_id': paper['id'], 'qid': q['id'], 'stage': 'read',
                    'read': read('TEST held 2026 question text long enough to pass the length rule.', ['1', '2', '3', '4'] if q['type'] == 'mcq' else [], n, fam, agrees=False)})
    return out


def attempts_for(paper, q1, q2, qn):
    """Pocket 6b: TEST attempts. First completed attempts of 31 students: q1 right 10/31 (32%), q2 answered by 29 (below 30: no line),
    numerical right 15/30 (50%). Ignored: their later all-right attempts, an unfinished one, 3 TEST_ students and a staff account."""
    import uuid
    wrong = next(k for k in 'ABCD' if k != q1['answer'])
    rows = []

    def one(user, at, answers, status='completed'):
        rows.append({'id': str(uuid.uuid4()), 'user_id': user, 'set_id': paper['id'], 'exam': 'JEE Main', 'test_kind': 'pyq', 'mode': 'exam',
                     'title': paper['title'], 'status': status, 'started_at': at - 600, 'submitted_at': at,
                     'answers': {qid: {'value': v, 'normalized_value': v} for qid, v in answers.items()}})
    right = {q1['id']: q1['answer'], q2['id']: q2['answer'], qn['id']: str(qn['answer'])}
    for i in range(31):
        u = f'qa-seo-student-{i}'
        first = {q1['id']: q1['answer'] if i < 10 else wrong}
        if i < 29:
            first[q2['id']] = q2['answer']
        if i < 30:
            first[qn['id']] = str(qn['answer']) if i % 2 == 0 else '999'
        one(u, 1000 + i, first)
        one(u, 9000 + i, right)
    one('qa-seo-student-0', 500, right, status='active')
    for u in ['qa-seo-test-1', 'qa-seo-test-2', 'qa-seo-test-3', 'qa-seo-staff']:
        one(u, 2000, right)
    return rows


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
        rows = [(q, read(STEMS[i], OPTS[i], q['number'], CHAPTER_OF.get(q['number']))) for i, q in enumerate(mcq)]
        rows.append((num, read('Find the number of integers $n$, $1\\le n\\le 20$, for which $n^2+1$ is prime.', [], num['number'], CHAPTER_OF.get(num['number']))))
        await H.TDB.tejas_matched_reals.insert_many([{'_id': f"{a['id']}:{q['id']}", 'paper': a['id'], 'set_id': a['id'], 'qid': q['id'], 'stage': 'read', 'read': r}
                                                      for q, r in rows])
        await H.TDB.tejas_matched_reals.insert_many(held_2026(next(s for s in sets if '2026' in s['title'])))
        await H.TDB.tejas_site_flags.insert_one({'_id': 'seo', 'google_pages': True, 'pyq': True})
        import bcrypt, json, time, uuid
        await H.TDB.tejas_attempts.insert_many(attempts_for(a, mcq[0], mcq[1], num))
        await H.TDB.tejas_phone_profiles.insert_many([{'id': f'qa-seo-test-{i}', 'phone': f'+9190000000{i:02d}', 'name': f'TEST_seo_{i}', 'role': 'student',
                                                       'access_type': 'unverified_phone', 'created_at': time.time()} for i in (1, 2, 3)])
        await H.TDB.tejas_users.insert_one({'id': 'qa-seo-staff', 'name': 'QA Staff', 'email': 'qa-seo-staff@example.com', 'role': 'teacher', 'created_at': time.time()})
        email, pw = f'qa-seo-owner-{uuid.uuid4().hex[:6]}@example.com', 'QaSeo!' + uuid.uuid4().hex[:10]
        await H.TDB.tejas_users.insert_one({'id': str(uuid.uuid4()), 'name': 'TEST Owner', 'email': email, 'role': 'owner', 'credential_generation': 0,
                                           'password_hash': bcrypt.hashpw(pw.encode(), bcrypt.gensalt(4)).decode(), 'created_at': time.time()})
        with open('/tmp/seo_bridge.json', 'w') as fh:
            json.dump({'email': email, 'password': pw}, fh)
        os.chmod('/tmp/seo_bridge.json', 0o600)
        print('READY', H.TEST_DB, sorted(q['number'] for q, _ in rows), 'stats: q%d 32%% of 31, q%d none (29), q%d 50%% of 30' % (mcq[0]['number'], mcq[1]['number'], num['number']), flush=True)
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
