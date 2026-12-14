"""TEST-ONLY (T1, 8 Dec 2026): no-"AI"-word check of the Results solutions. Like tests/signin_bridge.py (disposable tejas_isolated_* DB,
TEST students PIN 8261) plus one answer-key-only TEST paper whose questions carry saved stub solution tags (no paid AI):
Q1-Q10 agree with the key (ready), Q11-Q12 disagree (under review), Q14 disagrees + owner 'key_wrong' (ready + flag), the rest none.
Student 1 sits it. Writes $BRIDGE_OUT/bridge.json (+ attempt id) and $BRIDGE_OUT/report.txt (text of the report PDF rendered in-process,
no file storage). Stopping it drops only its own DB.
Run: cd /app/backend && BRIDGE_OUT=/tmp/t1noai BRIDGE_PORT=8790 python tests/t1_noai_results_bridge.py 1500 &
"""
import asyncio, json, os, sys, time, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_fixture195 as F  # noqa: E402
from book_publishing_iso170 import H, client  # noqa: E402
from structure_iso173 import mkset, RULES  # noqa: E402
import bcrypt  # noqa: E402
import uvicorn  # noqa: E402

OUT = os.environ['BRIDGE_OUT']
PORT = int(os.environ['BRIDGE_PORT'])
PIN = '8261'


def tag(q, agrees, review=None):
    key = q['answer']
    sol = {'concept': 'TEST concept: conservation of momentum applied along the line of motion for question %d.' % q['number'],
           'given': ['TEST mass m = 2 kg', 'TEST speed v = 3 m/s'],
           'steps': [{'title': '1. Write the law', 'explanation': 'TEST step one explains $p = mv$ before and after.'},
                     {'title': '2. Solve', 'explanation': 'TEST step two substitutes the numbers and simplifies carefully.'}],
           'final_answer': key if agrees else ('B' if key != 'B' else 'C'), 'insight': 'TEST insight line.',
           'shortcut': 'TEST shortcut line.', 'common_mistakes': ['TEST mistake one', 'TEST mistake two'],
           'time_tip': 'TEST time tip.', 'difficulty': 'Moderate', 'key_agrees': agrees}
    return {'solution_id': 'TEST_t1_' + uuid.uuid4().hex[:8], 'key': key, 'agrees': agrees, 'label': 'AI generated',
            'generated_at': time.time(), 'solution': sol, 'review': review}


async def main():
    path = OUT + '/bridge.json'
    try:
        assert not H.leftover_real_handles()
        os.makedirs(OUT, exist_ok=True)
        await F.build(others=1)
        phones, clients = [], []
        for n in range(2):
            phone = '95' + str(uuid.uuid4().int)[:8]
            c = client()
            r = await c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': PIN, 'confirm_pin': PIN})
            assert r.status_code == 200, r.text
            await c.put('/api/profile/display-name', json={'name': 'TEST Walk ' + str(n + 1)})
            phones.append(phone); clients.append(c)
        qs = F.paper()
        for q in qs:
            q['solution'] = ''
            q['solution_kind'] = 'answer_key_only'
            n = q['number']
            if n <= 10:
                q['ai_solution'] = tag(q, True)
            elif n in (11, 12):
                q['ai_solution'] = tag(q, False)
            elif n == 14:
                q['ai_solution'] = tag(q, False, {'status': 'key_wrong', 'note': 'TEST', 'by': 'TEST', 'at': time.time()})
        sid = await mkset('T1NOAI', exam='JEE Main', catalog_section_id='jee-main:mocks', test_kind='mock', title='TEST_T1 Key Only Mock',
                          questions=qs, rules={**RULES, 'minutes': 60, 'numeric_rule': 'Exact integer value'}, solution_kind='answer_key_only')
        await asyncio.sleep(1)
        from tejas import structure
        await structure.visibility(force=True)
        aid, _ = await F.sit(clients[0], sid, qs, F.HERO)
        r = await clients[0].get(f'/api/attempts/{aid}/ai-solutions')
        with open(OUT + '/ai_solutions.json', 'w') as fh:
            fh.write(json.dumps({'status': r.status_code, 'body': r.json()}))
        r2 = await clients[0].get(f'/api/attempts/{aid}/results')
        with open(OUT + '/results.json', 'w') as fh:
            fh.write(json.dumps({'status': r2.status_code, 'body': r2.json()}))
        # Report PDF, rendered in-process exactly as jobs.py 'report' does (no file storage write)
        try:
            from tejas.corrections import with_grade
            from tejas.mock_solutions import for_attempt
            from tejas_core import generate_report
            import fitz
            from tejas import jobs as J
            a = await with_grade(await J.get(J.attempts, aid), 'original')
            assert a.get('ledger'), 'no ledger'
            a['ai_solutions'] = {k: v[1] for k, v in (await for_attempt(a)).items() if v[0] == 'ready'}
            pdf = generate_report(a, lambda fid: b'')
            doc = fitz.open(stream=pdf, filetype='pdf')
            open(OUT + '/report.txt', 'w').write('\n'.join(p.get_text() for p in doc))
        except Exception as e:  # noqa: BLE001
            open(OUT + '/report.txt', 'w').write('PDF_ERROR ' + repr(e))
        email = f'qa-t1-owner-{uuid.uuid4().hex[:6]}@example.com'
        pw = 'QaT1!' + uuid.uuid4().hex[:10]
        await H.TDB.tejas_users.insert_one({'id': str(uuid.uuid4()), 'name': 'TEST Owner', 'email': email, 'role': 'owner', 'credential_generation': 0,
                                           'password_hash': bcrypt.hashpw(pw.encode(), bcrypt.gensalt(4)).decode(), 'created_at': time.time()})
        with open(path, 'w') as fh:
            json.dump({'phones': phones, 'pin': PIN, 'owner': {'email': email, 'password': pw}, 'attempt': aid, 'set': sid}, fh)
        os.chmod(path, 0o600)
        print('READY', H.TEST_DB, flush=True)
        server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
        try:
            await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
        except asyncio.TimeoutError:
            pass
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_'), H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        Path(path).unlink(missing_ok=True)
        print('dropped', H.TEST_DB, flush=True)

asyncio.run(main())
