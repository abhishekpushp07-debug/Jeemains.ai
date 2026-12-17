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
        n180 = None
        if os.environ.get('BRIDGE_EMPTY') != '1':   # Phase 102: BRIDGE_EMPTY=1 = production-like, no content at all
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
        books = {}
        if os.environ.get('BRIDGE_BOOKS') == '1':   # Phase 34: two read TEST NEET books — one clean (ready), one with a held cut (Fix list)
            from reader_neet_iso33 import read
            oc = client(); await oc.post('/api/auth/login', json={'email': email, 'password': pw})
            for v in ('base', 'crossing'):
                r = await read(oc, v, f'TEST NEET book {v}')
                q50 = next((q for q in r['qs'] if q['original_number'] == 50), {})
                boxes = None
                if v == 'crossing':   # the hissa the owner draws in Fix (question, A–D; C takes the figure)
                    from tejas import book_pdf
                    from tejas.book_store import load_book, original
                    ls = book_pdf.inspect(await original(await load_book(r['b']['id'])), 'text', r['truth']['crossing']['page'])['lines']
                    at = lambda pre: next(x['rect'] for x in ls if x['text'].startswith(pre))
                    pad = lambda b: [max(0, b[0] - .004), max(0, b[1] - .003), min(1, b[2] + .004), min(1, b[3] + .003)]
                    f = r['truth']['crossing']['rect']; c = at('(C) option C for 50')
                    boxes = {'q': pad(at('50. ')), 'A': pad(at('(A) option A for 50')), 'B': pad(at('(B) option B for 50')), 'D': pad(at('(D) option D for 50')),
                             'C': pad([c[0], min(c[1], f[1]), max(c[2], f[2]), max(c[3], f[3])])}
                books[v] = {'boxes': boxes, 'book': r['b']['id'], 'mock': r['mocks'][0]['_id'], 'state': r['mocks'][0]['state'], 'q50': q50.get('id'),
                            'page': r['truth'].get('crossing', {}).get('page'), 'figure': r['truth'].get('crossing', {}).get('rect')}
        if os.environ.get('BRIDGE_LIVE') == '1' and books.get('base'):   # Phase 35: the clean book Live; the first bridge student sits it
            from book_publishing_iso170 import drain
            from publish_neet_iso35 import sit
            await oc.post('/api/admin/master/status', json={'items': [{'kind': 'book_mock', 'id': books['base']['mock']}], 'to': 'live'}); await drain(400)
            m = await H.TDB.tejas_book_mocks.find_one({'_id': books['base']['mock']}); sid = m.get('set_id')
            s = await H.TDB.tejas_sets.find_one({'id': sid})
            sc = client(); await sc.post('/api/auth/phone', json={'phone': phones[0], 'pin': PIN})
            _, aid, _ = await sit(sc, sid, s['questions'], lambda q: q['answer'] if q['number'] % 2 else None)
            books['live'] = {'set': sid, 'attempt': aid, 'q2': s['questions'][1]['id'], 'q3': s['questions'][2]['id'], 'q3_answer': s['questions'][2]['answer']}
        chapters = {}
        if os.environ.get('BRIDGE_CHAPTERS') == '1':   # Phase 36: the four chapter-wise TEST books split; Botany + Chemistry chapter 1 Live
            from book_publishing_iso170 import drain
            from chapter_neet_iso36 import send
            from chapter_pdf_maker36 import make, BOOKS
            oc = client(); await oc.post('/api/auth/login', json={'email': email, 'password': pw})
            for subj in BOOKS:
                bid, _ = await send(oc, make(subj)[0], f'TEST NEET {subj} chapter-wise')
                chapters[subj] = {'book': bid, 'mocks': [m['_id'] async for m in H.TDB.tejas_book_mocks.find({'book_id': bid}).sort('order', 1)]}
            for subj in ('Botany', 'Chemistry'):
                if chapters[subj]['mocks']:
                    await oc.post('/api/admin/master/status', json={'items': [{'kind': 'book_mock', 'id': chapters[subj]['mocks'][0]}], 'to': 'live'}); await drain(400)
                    chapters[subj]['live_set'] = (await H.TDB.tejas_book_mocks.find_one({'_id': chapters[subj]['mocks'][0]})).get('set_id')
                    qs = (await H.TDB.tejas_sets.find_one({'id': chapters[subj]['live_set']}) or {}).get('questions', [])
                    chapters[subj]['keys'] = {q['id']: q['answer'] if q['number'] != 1 else 'ABCD'[('ABCD'.index(q['answer']) + 1) % 4] for q in qs}
        pyq = {}
        if os.environ.get('BRIDGE_PYQ') == '1':   # Phase 37: two Live TEST PYQs (2025, 2024), a Draft PYQ for the key tab, a Draft written mock
            from book_publishing_iso170 import drain
            from pyq_live_iso37 import paper
            from pyq_write_iso37 import pyq_text
            oc = client(); await oc.post('/api/auth/login', json={'email': email, 'password': pw})
            async def made(sid, text=None, **body):
                i = (await oc.post(f'/api/admin/master/types/{sid}/written', json=body)).json()['id']
                if text:
                    await oc.post(f'/api/admin/master/written/{i}/paste', json={'text': text})
                return i
            for y in (2025, 2024):
                pyq[str(y)] = await made('neet-ug:pyq', paper(y), title=f'TEST NEET UG PYQ {y}', year=y)
                await oc.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': pyq[str(y)]}], 'to': 'live'}); await drain(200)
            pyq['key_draft'] = await made('neet-ug:pyq', pyq_text(), title='TEST NEET UG PYQ 2023 key', year=2023)
            pyq['mock'] = await made('neet-ug:mocks', title='TEST NEET written mock (walk)')
        # Phase 36: this TEST world has Live chapter tests, so its Chapter-wise switch is On (TEST only) unless a walk asks for it Off
        await H.TDB.tejas_catalog_sections.update_one({'_id': 'neet-ug:chapters'}, {'$set': {'hidden': os.environ.get('BRIDGE_CHAPTERS_OFF') == '1'}})
        with open(path, 'w') as fh:
            json.dump({'books': books, 'chapters': chapters, 'pyq': pyq, 's650': s650, 'phones': phones, 'n180': n180, 'pin': PIN, 'owner': {'email': email, 'password': pw}}, fh)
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
