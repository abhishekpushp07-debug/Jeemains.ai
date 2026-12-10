"""TEST-ONLY NEET bridge (Phase 22): the real app on 127.0.0.1:$BRIDGE_PORT bound to a disposable test DB with this site's own catalogue
(NEET UG only), TEST Live mocks in some sections only (Mock Tests, Chapter-wise Botany + Zoology, PYQ 2025; a Draft PYQ 2024), one TEST student
and one TEST owner. Writes $BRIDGE_OUT/bridge.json (0600). Stopping it (SIGINT or its lifetime) drops only its own DB.
Run: cd /app/backend && BRIDGE_OUT=/tmp/neetbridge22 BRIDGE_PORT=8792 python tests/neet_bridge22.py 900 &
"""
import asyncio, json, os, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'   # Phase 23: this site's catalogue + profile before the app is built
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, client  # noqa: E402
from structure_iso173 import mkset  # noqa: E402
from tejas import structure  # noqa: E402
import bcrypt, uvicorn  # noqa: E402

OUT, PORT, PIN = os.environ['BRIDGE_OUT'], int(os.environ['BRIDGE_PORT']), '8262'


async def main():
    path = OUT + '/bridge.json'
    try:
        assert not H.leftover_real_handles()
        os.makedirs(OUT, exist_ok=True)
        H.use_neet()
        await H.tdbmod.indexes(); await structure.seed()
        t = time.time()
        live = {'live_enabled': True, 'start_at': t - 3600, 'end_at': t + 86400 * 30, 'exam': 'NEET UG'}
        for n in (1, 2):
            await mkset(f'NM{n}', test_kind='mock', full_length=True, mock_number=n, catalog_section_id='neet-ug:mocks', **live)
        for n, subj in enumerate(('Botany', 'Zoology', 'Botany'), 1):
            await mkset(f'NC{n}', test_kind='chapter', chapter_book_id='TEST_CB22', chapter_subject=subj, chapter_number=n, catalog_section_id='neet-ug:chapters', **live)
        await mkset('NP25', test_kind='pyq', master_pyq=True, pyq_year=2025, display_title='NEET UG PYQ · 2025', catalog_section_id='neet-ug:pyq', **live)
        await mkset('NP24', test_kind='pyq', master_pyq=True, pyq_year=2024, status='draft', catalog_section_id='neet-ug:pyq', **live)
        await mkset('NA1', test_kind='mock', full_length=True, catalog_section_id='neet-ug:mocks', archived=True, archived_at=t, archived_reason='TEST archived', **live)
        from neet180_iso23 import paper as neet180, RULES as R180
        n180 = await mkset('N180', questions=neet180(), title='TEST NEET 180 speed', test_kind='mock', full_length=True, catalog_section_id='neet-ug:mocks', rules=dict(R180), **live)
        phones = []
        for _ in range(7):
            phone = '95' + str(uuid.uuid4().int)[:8]
            r = await client().post('/api/auth/phone/signup', json={'phone': phone, 'pin': PIN, 'confirm_pin': PIN})
            assert r.status_code == 200, r.text
            phones.append(phone)
        email, pw = f'qa-n22-owner-{uuid.uuid4().hex[:6]}@example.com', 'QaN22!' + uuid.uuid4().hex[:10]
        await H.TDB.tejas_users.insert_one({'id': str(uuid.uuid4()), 'name': 'TEST Owner', 'email': email, 'role': 'owner', 'credential_generation': 0,
                                           'password_hash': bcrypt.hashpw(pw.encode(), bcrypt.gensalt(4)).decode(), 'created_at': time.time()})
        s650 = None
        if os.environ.get('BRIDGE_S650') == '1':   # Phase 26: one TEST Score 650 Bloodline mock (180 MCQ) made Live by the owner
            from mcq_iso26 import items_for
            from tejas.t200_store import col
            from tejas.t200_check import recipe_from
            rows = items_for('bloodline', 1, ['Physics', 'Chemistry', 'Botany', 'Zoology'], 45)
            await col('banks').replace_one({'_id': 'bloodline'}, {'_id': 'bloodline', 'pdf_sha': 'sha-test', 'live': True, 'weightage_on': False}, upsert=True)
            await col('items').insert_many(rows)
            await col('mocks').insert_one({'_id': 'bloodline:1', 'series': 'bloodline', 'mock': 1, 'ids': [x['qid'] for x in rows], 'recipe': recipe_from(rows), 'status': 'draft', 'issues': []})
            oc = client(); await oc.post('/api/auth/login', json={'email': email, 'password': pw})
            await oc.post('/api/admin/score200/bloodline/mocks/1/crop-check', json={'ok': True, 'note': 'TEST crop pass'})
            s650 = (await oc.post('/api/admin/score200/bloodline/mocks/1/live', json={'on': True})).status_code
        with open(path, 'w') as fh:
            json.dump({'s650': s650, 'phones': phones, 'n180': n180, 'pin': PIN, 'owner': {'email': email, 'password': pw}}, fh)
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
