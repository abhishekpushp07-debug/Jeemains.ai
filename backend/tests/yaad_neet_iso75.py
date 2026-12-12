"""TEST-ONLY NeetLive Phase 75b: Yaad cards on the NEET pack — the card list with filters and search, the owner's edit and its undo, the
card Excel out and back with Hindi (Unicode) text, a bad Excel refused with plain reasons, "Ek sawaal, do bhasha" join and its undo,
"Taaza karo", and the Exams tab's "Single paper". Throw-away isolated DB; any model call fails the run (no AI, no money).
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/yaad_neet_iso75.py
"""
import asyncio
import io
import os
import sys
import time
from pathlib import Path

os.environ['TEJAS_SUITE_SITE'] = 'neet'
sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import RESULTS, H, T, check, client, staff, student  # noqa: E402
from exam_neet_iso75 import CALLS, q, seed, tset  # noqa: E402  (also: any model call fails)
from openpyxl import load_workbook  # noqa: E402

FIVE = {'concept_depth': 60, 'reasoning_load': 50, 'execution_load': 40, 'recall_demand': 30, 'interpretation': 20, 'trap_risk': 10}   # Difficulty 41
HINDI = 'माइटोकॉन्ड्रिया कोशिका का ऊर्जा घर है'
HI_Q = 'QA NEET पौधे की कोशिका भित्ति मुख्यतः किस पदार्थ की बनी होती है?'


def rows_of(wb):
    ws = wb['Cards']
    head = [c.value for c in ws[1]]
    return head, {r[0]: dict(zip(head, r)) for r in ws.iter_rows(min_row=2, values_only=True)}


def put_cell(wb, yid, col, value):
    ws = wb['Cards']
    head = [c.value for c in ws[1]]
    for row in ws.iter_rows(min_row=2):
        if row[0].value == yid:
            row[head.index(col)].value = value
            return True
    return False


def blob(wb):
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


async def send(own, data, dry, name='cards.xlsx'):
    return await own.post('/api/admin/matched/card-sheet' + ('?dry=true' if dry else ''),
                          files={'file': (name, data if isinstance(data, bytes) else blob(data), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')})


async def card(qid):
    return await T.tejas_yaad_cards.find_one({'locations.question_id': qid}) or {}


async def main():
    await seed()
    await T.tejas_sets.insert_one(tset('TEST_HI', 'QA NEET Hindi paper', 'pyq', [q('TEST_HI-q1', 1, 'Botany', HI_Q)]))
    own, riya, anon = await staff('owner'), await student('9' + str(int(time.time() * 1000))[-9:]), client()
    e = (await own.get('/api/admin/matched/exams')).json()['exams'][0]
    check('Exams tab: NEET UG reads "Single paper" (no shifts; the field is still "shifts")', e['shifts'] == ['Single paper'], e['shifts'])
    r = await own.post('/api/admin/matched/yaad/cards/build', json={})
    check('cards built, no AI', r.status_code == 200 and r.json()['total']['cards'] == 9 and not CALLS, r.text[:200])
    # --- list, filters, search ---
    L = lambda **p: own.get('/api/admin/matched/yaad/cards/list', params=p)  # noqa: E731
    r = await L(section='Series')
    check('filter: the Series section lists its 2 cards', r.status_code == 200 and r.json()['total'] == 2, r.text[:200])
    r = await L(q='frog')
    check('search: a word finds its card', r.status_code == 200 and r.json()['total'] == 1, r.text[:200])
    r = await L(q='पदार्थ')
    check('search: a Hindi word finds the Hindi card', r.status_code == 200 and r.json()['total'] == 1, r.text[:200])
    check('filter: a wrong state is refused', (await L(state='x')).status_code == 422)
    every = (await L()).json()['items']
    r = await L(subject='Botany')
    check('Poora database: filter by subject gives exactly the Botany cards', r.status_code == 200 and r.json()['total'] == sum(x['subject'] == 'Botany' for x in every) > 0 and {x['subject'] for x in r.json()['items']} == {'Botany'}, (r.json().get('total'), list(r.json())))
    check('filter: a wrong level is refused; no card has a level yet', (await L(level='legendary')).status_code == 422 and (await L(level='medium')).json()['total'] == 0)
    sm = (await own.get('/api/admin/matched/yaad/cards')).json()
    check('Poora database counts: per section and in all, on the NEET pack', sm['pack']['id'] == 'neet-ug' and sm['total']['cards'] == 9 and {x['section']: x['cards'] for x in sm['sections']}.get('PYQ') == 3, [(x['section'], x['cards']) for x in sm['sections']])
    # --- edit and undo ---
    a, b = await card('TEST_CH1-q3'), await card('TEST_SER1-q2')
    before_a = a.get('card')
    o = (await own.get(f"/api/admin/matched/card/{a['_id']}/edit")).json()
    check("edit options: Botany's own chapters from the pack (17), the tag choices, the 0-100 scale", len(o.get('chapters') or {}) == 17 and 'Cell: The Unit of Life' in o['chapters']
          and o.get('scale') == [0, 100] and o.get('choices'), (len(o.get('chapters') or {}), list(o.get('choices') or {})))
    tags = {f: (o['choices'][f][0] if f in o['choices'] else f'{HINDI} {f}') for f in [f'F{i}' for i in range(1, 11)]}
    bad = [await own.put(f"/api/admin/matched/card/{a['_id']}/edit", json=x) for x in ({'path': {'chapter': 'Organic Chemistry'}}, {'scores': {'concept_depth': 120}}, {'level': 'legendary'})]
    check('checks refuse: a chapter of another subject, a score off the scale, an unknown level (422)', [x.status_code for x in bad] == [422] * 3, [x.text[:80] for x in bad])
    r = await own.put(f"/api/admin/matched/card/{a['_id']}/edit", json={'path': {'chapter': 'Cell: The Unit of Life', 'topic': o['chapters']['Cell: The Unit of Life'][0]},
                                                                        'tags': tags, 'scores': FIVE})
    k = (r.json().get('card') or {}).get('card') or {}
    check('"Badlo": path, Hindi tags and scores are the owner\'s; Difficulty 41 by the pack formula = Medium', r.status_code == 200 and k.get('path', {}).get('value', {}).get('chapter') == 'Cell: The Unit of Life'
          and k.get('tags', {}).get('value', {}).get('F1') == f'{HINDI} F1' and k.get('difficulty', {}).get('value') == 41 and k.get('level', {}).get('value') == 'medium', (r.status_code, k.get('difficulty'), r.text[:200]))
    r = await own.put(f"/api/admin/matched/card/{a['_id']}/edit", json={'clear': ['path', 'tags', 'scores']})
    after = (await card('TEST_CH1-q3')).get('card')
    check('undo ("Mera hatao"): the card goes back exactly to what it was', r.status_code == 200 and after == before_a, (after or {}).get('path'))
    a = await card('TEST_CH1-q3')
    check('each save kept on the card (owner history) and the paper facts unchanged', len(a.get('owner_history') or []) == 2 and a['answer'] == ['B'] and a['type'] == 'mcq')
    # --- Excel out and in (Unicode) ---
    r = await own.get('/api/admin/matched/card-sheet.xlsx')
    wb = load_workbook(io.BytesIO(r.content)) if r.status_code == 200 else None
    head, rows = rows_of(wb) if wb else ([], {})
    check('Card Excel out: every card, the address, MCQ, the Hindi question as it is', r.status_code == 200 and len(rows) == 9 and head[:7] == ['Card ID', 'Kahan', 'Subject', 'Format', 'Answer', 'Sawaal', 'Haalat']
          and {x['Format'] for x in rows.values()} == {'MCQ'} and any(HI_Q[:20] in str(x['Sawaal']) for x in rows.values()), (r.status_code, len(rows), head[:7]))
    r = await send(own, wb, True)
    check('the same sheet back unchanged: nothing would change', r.status_code == 200 and r.json().get('changed') == 0, r.text[:300])
    f1 = next(h for h in head if str(h).startswith('F1 '))
    put_cell(wb, b['_id'], f1, HINDI)
    put_cell(wb, b['_id'], next(h for h in head if str(h).startswith('F7 ')), HINDI + ' F7')   # F1 and F7 are required tags
    put_cell(wb, b['_id'], 'Chapter', 'Animal Kingdom')
    r = await send(own, wb, True)
    check('dry run: one card would change, nothing written', r.status_code == 200 and r.json().get('changed') == 1 and r.json().get('dry_run') is True, r.text[:300])
    r = await send(own, wb, False)
    kb = (await card('TEST_SER1-q2')).get('card') or {}
    check('Excel in: the Hindi text comes back byte for byte, the chapter from the sheet', r.status_code == 200 and kb.get('tags', {}).get('value', {}).get('F1') == HINDI
          and kb.get('path', {}).get('value', {}).get('chapter') == 'Animal Kingdom', (r.status_code, kb.get('tags'), r.text[:200]))
    put_cell(wb, b['_id'], 'Level', 'Legendary')
    put_cell(wb, a['_id'], 'concept_depth', 120)
    wb['Cards'].append(['Y00000000000000000000'] + [None] * (len(head) - 1))
    snap = [x async for x in T.tejas_yaad_cards.find({}, {'card': 1}).sort('_id', 1)]
    r = await send(own, wb, False)
    check('a bad Excel: wrong level, score off the scale, unknown card — refused with plain reasons, nothing changed', r.status_code == 422 and 'Level' in r.text
          and 'concept_depth' in r.text and 'nahi mila' in r.text and snap == [x async for x in T.tejas_yaad_cards.find({}, {'card': 1}).sort('_id', 1)], r.text[:300])
    r = await send(own, b'not a workbook', True, 'cards.csv')
    check('not an .xlsx: refused (422)', r.status_code == 422)
    # --- join (Ek sawaal, do bhasha), Taaza karo, undo ---
    en, hi = await card('TEST_PYQ1-q1'), await card('TEST_HI-q1')
    r = await own.post(f"/api/admin/matched/yaad/cards/{hi['_id']}/join", json={'other': en['_id'], 'kind': 'language'})
    check('"Ek sawaal, do bhasha": the Hindi card joins the English one', r.status_code == 200, r.text[:200])
    r = await own.post('/api/admin/matched/yaad/sync')
    both = [{x['question_id'] for x in (await T.tejas_yaad_cards.find_one({'_id': c['_id']})).get('locations') or []} for c in (en, hi)]
    check('"Taaza karo": the join holds — one card carries both papers\' places, the other none', r.status_code == 200 and 'taaza' in r.json().get('message', '')
          and sorted(map(len, both)) == [0, 3] and set().union(*both) >= {'TEST_PYQ1-q1', 'TEST_CH1-q1', 'TEST_HI-q1'}, both)
    r = await own.post(f"/api/admin/matched/yaad/cards/{hi['_id']}/unjoin", json={'other': en['_id']})
    await own.post('/api/admin/matched/yaad/sync')
    en3, hi3 = await T.tejas_yaad_cards.find_one({'_id': en['_id']}), await T.tejas_yaad_cards.find_one({'_id': hi['_id']})
    check('undo the join: each card has its own places again', r.status_code == 200 and {x['question_id'] for x in en3.get('locations') or []} == {'TEST_PYQ1-q1', 'TEST_CH1-q1'}
          and [x['question_id'] for x in hi3.get('locations') or []] == ['TEST_HI-q1'], (r.status_code, r.text[:200]))
    sr = [await riya.get(f"/api/admin/matched/card/{a['_id']}/edit"), await riya.get('/api/admin/matched/card-sheet.xlsx'),
          await riya.post(f"/api/admin/matched/yaad/cards/{hi['_id']}/join", json={'other': en['_id'], 'kind': 'language'}), await anon.get('/api/admin/matched/yaad/cards/list')]
    check('students and visitors cannot use any of it', [x.status_code for x in sr] == [403, 403, 403, 401], [x.status_code for x in sr])
    check('no model call in the whole run', not CALLS, len(CALLS))


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
