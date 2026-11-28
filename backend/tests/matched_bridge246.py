"""TEST-ONLY iteration 246 browser bridge: the real app on 127.0.0.1:8786 bound to a disposable isolated DB. Seeds the website's own
records of AITS Mock 01 (from the owner's Source B workbook) and one JEE Main PYQ paper; the AI is a script (no paid call). Writes
/tmp/uibridge246/bridge.json (owner cookie, 0600). Stop with SIGINT: its finally drops only its own tejas_isolated_* database.
Run: cd /app/backend && python tests/matched_bridge246.py 900 &
"""
import asyncio
import hashlib
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import uvicorn
from choice_iso229 import H, T, staff
from matched_iso246 import SAME, SCRIPT, fake_call

from tejas import matched_ai as A
from tejas import matched_grade as G
from tejas import matched_pack as P
from tejas import matched_rubric as R
from tejas import matched_sources as S

OUT, PORT = '/tmp/uibridge246', 8786


async def seed():
    rows = {(r['mock'], r['q']): r['values'] for r in S.read('B', Path('/root/matched/tag_cards.xlsx').read_bytes())['rows'] if r['mock'] == 1}
    pk = P.read(Path('/root/matched/pack.zip').read_bytes())
    sid, qs, recs = 'TEST_AITS_M01', [], []
    for q in range(1, 76):
        v = rows[(1, q)]
        kind, qid = 'mcq' if v['format'] == 'mcq' else 'integer', f'TEST_AITS_M01-q{q}'
        qs.append({'id': qid, 'number': q, 'type': kind, 'subject': v['subject'], 'text': f'TEST AITS M1 Q{q}', 'answer': v['printed_answer']})
        recs.append({'_id': f'TEST-rec-{q}', 'exam_slug': 'jee-main', 'series': 'AITS Mock', 'mock': 1, 'q': q, 'address': f'AITS Mock 01 / Q{q}', 'type': kind,
                     'answer': v['printed_answer'], 'subject': v['subject'], 'text': f'TEST AITS M1 Q{q} words', 'words_sha': hashlib.sha256(f'w1-{q}'.encode()).hexdigest(),
                     'has_paper': True, 'state': 'paper', 'places': [{'side': 'paper', 'set_id': sid, 'qid': qid}]})
    await T.tejas_sets.insert_one({'id': sid, 'title': sid, 'exam': 'JEE Main', 'test_kind': 'series', 'questions': qs})
    await T.tejas_question_records.insert_many(recs)
    real = [{'id': f'TEST_PYQ_UI-q{i}', 'number': i, 'type': 'mcq', 'subject': rows[(1, i)]['subject'], 'text': f'TEST REAL UI {i}', 'answer': 'B'} for i in range(1, 5)]
    await T.tejas_sets.insert_one({'id': 'TEST_PYQ_UI', 'title': 'JEE Main PYQ · 20 Jan 2027 · Shift 1 (TEST)', 'exam': 'JEE Main', 'test_kind': 'pyq',
                                   'pyq_date': '2027-01-20', 'pyq_shift': 1, 'pyq_year': 2027, 'questions': real})
    for i in range(1, 5):
        fam = pk['identity'][R.card_key(1, i)]
        SCRIPT['paths'][f'TEST REAL UI {i}'] = {'family': fam['family'], 'topic': fam['topic_a'], 'subtopic_family': fam['subtopic_a'], 'is_new': False}
    SCRIPT['pick'].update({'TEST REAL UI 1': 'AITS-M01-Q01', 'TEST REAL UI 2': 'AITS-M01-Q02'})
    SCRIPT['verdicts'].update({'AITS-M01-Q01': (SAME, True, 'DIRECT'), 'AITS-M01-Q02': ({**SAME, 'given': 'CLOSE', 'asked': 'CLOSE', 'method': 'CLOSE'}, False, 'ONE_STEP')})


async def main():
    assert not H.leftover_real_handles()
    A.call_model = fake_call   # no paid call, ever
    SCRIPT.update(paths={}, pick={}, verdicts={})
    await H.tdbmod.indexes()
    await seed()
    os.makedirs(OUT, exist_ok=True)
    owner = await staff('owner')
    path = OUT + '/bridge.json'
    with open(path, 'w') as f:
        json.dump({'owner': dict(owner.cookies)}, f)
    os.chmod(path, 0o600)
    print('READY', H.TEST_DB, G.RULE, flush=True)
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
