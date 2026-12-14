"""TEST-ONLY T1 iteration 381 (Phase 26 adversarial): Excel import key rule (A, D, E, 5, empty, numerical row), paste edge keys (lowercase b, 1),
PUT MCQ with key E / five options, High chance fix lowercase key, written mock with no type field. Disposable DB only.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/t1_mcq_iso26.py
"""
import asyncio, io, json, os, sys
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS  # noqa: E402
from neet180_iso23 import J  # noqa: E402
from tejas import structure  # noqa: E402

OUT = {}
M = '/api/admin/master'


async def main():
    H.use_neet()
    await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'ownt126')
    # Excel import: same rule as paste
    import openpyxl
    r = await own.get('/api/studio/imports/template', params={'variant': 'combined'})
    wb = openpyxl.load_workbook(io.BytesIO(r.content)); ws = wb.worksheets[0]
    heads = [str(c.value or '').strip().lower() for c in ws[1]]
    OUT['heads'] = heads
    keys = ['A', 'D', 'E', '5', '', 'b']
    for i, k in enumerate(keys):
        vals = {'question_no': str(i + 1), 'question_text': f'TEST excel q{i + 1}', 'option_a': 'a', 'option_b': 'b', 'option_c': 'c', 'option_d': 'd',
                'correct_option': k, 'solution_text': 'TEST.', 'subject': 'Physics', 'exam': 'NEET UG', 'duration_minutes': '180'}
        ws.append([vals.get(h, 'mcq' if 'type' in h else '') for h in heads])
    # a numerical row (no options, numeric answer)
    vals = {'question_no': '7', 'question_text': 'TEST excel numerical 3 + 9', 'correct_option': '12', 'solution_text': 'TEST.', 'subject': 'Physics', 'exam': 'NEET UG', 'duration_minutes': '180'}
    ws.append([vals.get(h, ('integer' if 'type' in h else '')) for h in heads])
    xb = io.BytesIO(); wb.save(xb)
    wid = J(await own.post(f'{M}/types/neet-ug:mocks/written', json={'title': 'TEST T1 Excel 26'})).get('id')
    r = await own.post(f'{M}/written/{wid}/excel', files={'file': ('q.xlsx', xb.getvalue(), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')})
    d = J(await own.get(f'{M}/written/{wid}')) or {}
    rows = [(int(q['text'].split('q')[-1]) if q.get('text','').startswith('TEST excel q') else (7 if 'numerical' in q.get('text','') else -1), q.get('answer'), q.get('type'), q.get('flag')) for q in d.get('questions') or []]
    OUT['excel'] = (r.status_code, r.text[:200], rows)
    byn = {x[0]: x for x in rows}
    check('Excel: A and D accepted (no flag)', r.status_code == 200 and byn.get(1, (0, 0, 0, 'x'))[3] == '' and byn.get(2, (0, 0, 0, 'x'))[3] == '', rows[:2])
    check("Excel: E flagged \"Key 'E' is not A–D\"", "'E' is not A–D" in (byn.get(3, (0, 0, 0, ''))[3] or ''), byn.get(3))
    check("Excel: 5 flagged \"Key '5' is not A–D\"", "'5' is not A–D" in (byn.get(4, (0, 0, 0, ''))[3] or ''), byn.get(4))
    check('Excel: an empty key is flagged with a readable reason (not "Key \'\'")', bool(byn.get(5, (0, 0, 0, ''))[3]) and "Key ''" not in (byn.get(5)[3] or ''), byn.get(5))
    check('Excel: lowercase b accepted', byn.get(6, (0, 0, 0, 'x'))[3] == '', byn.get(6))
    check('Excel: numerical row held with MCQ only reason', any('MCQ only' in (x[3] or '') for x in rows if x[0] == 7) or any('MCQ only' in (x[3] or '') and x[2] == 'integer' for x in rows), rows[-1:])
    # PUT an MCQ with key E, and five options
    base = {'id': '', 'subject': 'Physics', 'chapter': '', 'text': 'TEST put', 'image': '', 'solution': 'TEST', 'solution_image': ''}
    r = await own.put(f'{M}/written/{wid}/questions', json={**base, 'type': 'mcq', 'options': [{'text': x, 'image': ''} for x in 'abcde'], 'answer': 'E'})
    OUT['put_e'] = (r.status_code, r.text[:200])
    check('PUT MCQ with 5 options and key E refused for NEET (422)', r.status_code == 422, OUT['put_e'])
    r = await own.put(f'{M}/written/{wid}/questions', json={**base, 'type': 'numerical', 'options': [], 'answer': '12'})
    OUT['put_numerical_word'] = (r.status_code, r.text[:200])
    check('PUT type "numerical" refused (422)', r.status_code == 422, OUT['put_numerical_word'])
    # paste: lowercase and digit keys
    pid = J(await own.post(f'{M}/types/neet-ug:mocks/written', json={'title': 'TEST T1 Paste 26'})).get('id')
    paste = ('Physics\n1. TEST one\n(A) a (B) b (C) c (D) d\n2. TEST two\n(A) a (B) b (C) c (D) d\n\nAnswer Key\n1. b\n2. 1\n')
    r = await own.post(f'{M}/written/{pid}/paste', json={'text': paste})
    d = J(await own.get(f'{M}/written/{pid}')) or {}
    rows = [(q.get('number'), q.get('answer'), q.get('type'), q.get('flag')) for q in d.get('questions') or []]
    OUT['paste'] = (r.status_code, rows)
    check('Paste: lowercase key b accepted as B', len(rows) == 2 and rows[0][1] == 'B' and not rows[0][3], rows)
    check("Paste: key '1' held with a reason", len(rows) == 2 and bool(rows[1][3]), rows)
    from tejas import hc_fix
    try:
        OUT['hc_b'] = hc_fix.answer_of('mcq', 'b')
        ok = True
    except Exception as e:   # noqa: BLE001
        OUT['hc_b'] = repr(e); ok = False
    check('High chance fix: lowercase b accepted', ok, OUT['hc_b'])
    # student cannot use owner endpoints
    from analysis_fixture195 import student
    c = await student()
    r = await c.put(f'{M}/written/{wid}/questions', json={**base, 'type': 'mcq', 'options': [{'text': x, 'image': ''} for x in 'abcd'], 'answer': 'A'})
    check('student PUT written 401/403', r.status_code in (401, 403), r.status_code)
    r = await c.post('/api/admin/score200/bloodline/mocks/1/live', json={'on': True})
    check('student Score 650 live 401/403', r.status_code in (401, 403), r.status_code)


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('MEASURED', json.dumps(OUT, default=str, ensure_ascii=False)[:5000], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
