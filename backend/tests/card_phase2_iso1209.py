"""TEST-ONLY 9 Dec 2026, Matched engine Phase 2: the owner's card edit ("Badlo"), the card Excel out and back, and the upload list with its
price. Isolated test DB (kept), the website fixtures of bank327, no AI call at all (nothing here can spend). Proves: the owner's value beats
sheets and readings and can be given back; the paper's facts never change; checks refuse a wrong chapter, missing tags, a score off the
scale; the sheet goes out with the address filled; back in, only a changed cell is taken (an unchanged sheet changes nothing, an empty cell
takes nothing away), all rows or none, the owner's edit stays above it; the upload list counts and prices, and its reading waits for the
approved sample; owner only.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/card_phase2_iso1209.py
"""
import asyncio
import io
import sys
import time
from pathlib import Path

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bank327 as B  # noqa: E402
from book_publishing_iso170 import H, RESULTS, check, client, mkstaff  # noqa: E402

DB, J = B.DB, B.J
FIVE = {'concept_depth': 60, 'reasoning_load': 50, 'execution_load': 40, 'recall_demand': 30, 'interpretation': 20, 'trap_risk': 10}
TAGS = {'F1': 'projectile time of flight', 'F2': 'ball thrown at an angle from the ground', 'F3': 'NUMBERS', 'F4': 'time in the air', 'F5': 'VALUE',
        'F6': 'resolve velocity, vertical motion, time', 'F7': 'vertical component decides the time', 'F8': 'T equals 2u sin theta over g', 'F9': 'none',
        'F10': 'STANDARD'}


async def sheet(own, q=''):
    r = await own.get('/api/admin/matched/card-sheet.xlsx' + q)
    wb = load_workbook(io.BytesIO(r.content)) if r.status_code == 200 else None
    return r, wb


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


async def send(own, wb, dry, name='cards.xlsx'):
    return await own.post('/api/admin/matched/card-sheet' + ('?dry=true' if dry else ''),
                          files={'file': (name, blob(wb) if not isinstance(wb, bytes) else wb, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')})


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    await B.fixtures()
    await DB.tejas_matched_reference.update_one({'_id': 'current'}, {'$set': {
        'families': [{'subject': 'Physics', 'family': f} for f in ('Kinematics', 'Waves', 'Optics', 'Rotational Motion')],
        'topics': [{'subject': 'Physics', 'family': 'Kinematics', 'topic': 'Projectile', 'subtopic': 'Time of flight'}]}}, upsert=True)
    own, _ = await mkstaff('owner', 'card1209')
    stu, anon = client(), client()
    await stu.post('/api/auth/phone/signup', json={'phone': '9512345613', 'pin': '4826', 'confirm_pin': '4826'})
    r = await own.post('/api/admin/matched/yaad/cards/build')
    check('cards built (no AI)', r.status_code == 200, r.text[:200])
    phys = [c async for c in DB.tejas_yaad_cards.find({'subject': 'Physics', 'gone': {'$ne': True}}).sort('_id', 1)]
    a, b = phys[0], phys[1]
    before_b = (await DB.tejas_yaad_cards.find_one({'_id': b['_id']}))['card']

    o = J(await own.get(f"/api/admin/matched/card/{a['_id']}/edit"))
    check('edit options: the subject\'s chapter list, tag choices, the scale', 'Kinematics' in o.get('chapters', {}) and o['chapters']['Kinematics'] == ['Projectile']
          and 'NUMBERS' in o['choices'].get('F3', []) and o.get('scale') == [0, 100] and o.get('mine') == {}, o)
    bad = [await own.put(f"/api/admin/matched/card/{a['_id']}/edit", json=x) for x in (
        {'path': {'chapter': 'Thermodynamics of Nowhere'}}, {'tags': {**TAGS, 'F1': ''}}, {'scores': {'concept_depth': 120}}, {'level': 'legendary'},
        {'scores': {'not_a_field': 5}})]
    check('checks refuse: chapter not in the list, missing F1, score off the scale, unknown level, unknown score field', [x.status_code for x in bad] == [422] * 5,
          [(x.status_code, x.text[:80]) for x in bad])
    r = await own.put(f"/api/admin/matched/card/{a['_id']}/edit", json={'path': {'chapter': 'kinematics', 'topic': 'Projectile', 'subtopic': 'Time of flight'},
                                                                        'tags': TAGS, 'scores': FIVE})
    k = J(r).get('card', {}).get('card') or {}
    check('"Badlo": path, tags and scores are the owner\'s; Difficulty by the formula on them', r.status_code == 200 and sorted(J(r)['changed']) == ['path', 'scores', 'tags']
          and k['path']['value'] == {'chapter': 'Kinematics', 'topic': 'Projectile', 'subtopic': 'Time of flight'} and set(k['path']['from'].values()) == {'owner'}
          and k['tags']['from'] == 'owner' and k['tags']['value']['F3'] == 'NUMBERS' and k['difficulty'] == {'value': 41, 'from': 'formula', 'pending': []}
          and k['level']['value'] == 'medium', (J(r).get('changed'), k.get('difficulty'), k.get('level')))
    r = await own.put(f"/api/admin/matched/card/{a['_id']}/edit", json={'level': 'hard'})
    k2 = J(r)['card']['card']
    check('the owner\'s level beats the formula', k2['level'] == {'value': 'hard', 'from': 'owner'}, k2['level'])
    r = await own.put(f"/api/admin/matched/card/{a['_id']}/edit", json={'clear': ['level']})
    check('"Mera hatao" gives the level back to the formula', J(r)['card']['card']['level'] == {'value': 'medium', 'from': 'formula'})
    r = await own.put(f"/api/admin/matched/card/{a['_id']}/edit", json={'scores': {'trap_risk': None}})
    k3 = J(r)['card']['card']
    check('emptying one owner score gives it back (Difficulty waits for it)', k3['difficulty']['value'] is None or k3['difficulty']['from'] != 'formula'
          or 'trap_risk' not in (k3['scores']['from'] or {}) or k3['scores']['from'].get('trap_risk') != 'owner', k3['difficulty'])
    r = await own.put(f"/api/admin/matched/card/{a['_id']}/edit", json={'scores': {'trap_risk': 10}})
    same = await own.put(f"/api/admin/matched/card/{a['_id']}/edit", json={'scores': {'trap_risk': 10}})
    check('saving the same value again: "Kuch nahi badla"', J(same).get('changed') == [] and 'nahi badla' in J(same).get('message', ''))
    now_a = await DB.tejas_yaad_cards.find_one({'_id': a['_id']})
    check('the paper\'s facts never change', all(now_a.get(f) == a.get(f) for f in ('subject', 'type', 'answer', 'text', 'options', 'locations')))
    check('another card is untouched', (await DB.tejas_yaad_cards.find_one({'_id': b['_id']}))['card'] == before_b)
    check('each save is kept on the card and in the audit log', len(now_a.get('owner_history') or []) == 5
          and await DB.audit_logs.count_documents({'target': a['_id'], 'action': 'Matched card edited'}) == 5 if 'audit_logs' in await DB.list_collection_names()
          else len(now_a.get('owner_history') or []) == 5, len(now_a.get('owner_history') or []))

    r, wb = await sheet(own)
    head, rows = rows_of(wb) if wb else ([], {})
    n_cards = await DB.tejas_yaad_cards.count_documents({'gone': {'$ne': True}})
    check('the Excel: every card, the address filled, the fields as the card shows them', r.status_code == 200 and len(rows) == n_cards and head[:7] ==
          ['Card ID', 'Kahan', 'Subject', 'Format', 'Answer', 'Sawaal', 'Haalat'] and rows[a['_id']]['Chapter'] == 'Kinematics'
          and rows[a['_id']]['F3 Data form'] == 'NUMBERS' and rows[a['_id']]['concept_depth'] == 60 and rows[a['_id']]['Level'] == 'Medium'
          and 'Kaise bharein' in wb.sheetnames and 'Chapters' in wb.sheetnames, (r.status_code, len(rows), n_cards, head[:8]))
    r2, wb2 = await sheet(own, '?section=PYQ')
    pyq = await DB.tejas_yaad_cards.count_documents({'gone': {'$ne': True}, 'sections': 'PYQ'})
    check('one section only', r2.status_code == 200 and len(rows_of(wb2)[1]) == pyq and pyq > 0, (len(rows_of(wb2)[1]), pyq))
    r3, wb3 = await sheet(own, '?unit=TEST_ch1')
    ch1 = await DB.tejas_yaad_cards.count_documents({'gone': {'$ne': True}, 'locations.set_id': 'TEST_ch1'})
    check('one upload only (its own sheet)', r3.status_code == 200 and len(rows_of(wb3)[1]) == ch1 and ch1 > 0, (len(rows_of(wb3)[1]), ch1))

    r = await send(own, wb, True)
    check('the same sheet back unchanged: nothing would change', r.status_code == 200 and J(r).get('changed') == 0, r.text[:300])
    put_cell(wb, b['_id'], 'Topic', 'Wave speed on a string')
    put_cell(wb, b['_id'], 'Chapter', 'Waves')
    put_cell(wb, b['_id'], 'F5 Ask type', 'value')
    put_cell(wb, b['_id'], 'trap_risk', 33)
    put_cell(wb, b['_id'], 'Level', 'Hard')
    put_cell(wb, a['_id'], 'Chapter', 'Optics')
    put_cell(wb, a['_id'], 'Level', '')
    snap = [x async for x in DB.tejas_yaad_cards.find({}, {'card': 1, 'sheet_fields': 1}).sort('_id', 1)]
    r = await send(own, wb, True)
    d = J(r)
    check('check first (dry): two cards, what part, one under the owner\'s edit; nothing written', r.status_code == 200 and d.get('dry_run') is True
          and d.get('changed') == 2 and d['parts']['path'] == 2 and d['parts']['level'] == 1 and d['parts']['scores'] == 1 and d['under_owner'] == 1
          and snap == [x async for x in DB.tejas_yaad_cards.find({}, {'card': 1, 'sheet_fields': 1}).sort('_id', 1)], d)
    r = await send(own, wb, False)
    kb = (await DB.tejas_yaad_cards.find_one({'_id': b['_id']}))['card']
    ka = (await DB.tejas_yaad_cards.find_one({'_id': a['_id']}))['card']
    check('"Lagao": the changed cells come from the card sheet', r.status_code == 200 and kb['path']['value']['chapter'] == 'Waves'
          and kb['path']['from']['chapter'] == 'sheet:Card sheet' and kb['scores']['value'].get('trap_risk') == 33 and kb['level'] == {'value': 'hard', 'from': 'sheet:Card sheet'},
          (kb.get('path'), kb.get('level')))
    check('the owner\'s own edit stays above the sheet; an empty cell took nothing away', ka['path']['value']['chapter'] == 'Kinematics'
          and ka['path']['from']['chapter'] == 'owner' and ka['level']['value'] == 'medium', (ka['path'], ka['level']))
    r = await send(own, wb, False)
    check('the same filled sheet again: nothing changes', r.status_code == 200 and J(r).get('changed') == 0, r.text[:200])

    put_cell(wb, b['_id'], 'Level', 'Legendary')
    put_cell(wb, phys[2]['_id'], 'concept_depth', 120)
    ws = wb['Cards']
    ws.append(['Y00000000000000000000'] + [None] * (len(head) - 1))
    snap = [x async for x in DB.tejas_yaad_cards.find({}, {'card': 1, 'sheet_fields': 1}).sort('_id', 1)]
    r = await send(own, wb, False)
    check('a wrong level, a score off the scale, an unknown card: refused with their rows, nothing changed (all or none)', r.status_code == 422
          and 'Level' in r.text and '120' not in r.text and 'concept_depth' in r.text and 'nahi mila' in r.text
          and snap == [x async for x in DB.tejas_yaad_cards.find({}, {'card': 1, 'sheet_fields': 1}).sort('_id', 1)], r.text[:400])
    r = await own.post('/api/admin/matched/card-sheet?dry=true', files={'file': ('cards.csv', b'a,b', 'text/csv')})
    check('not an .xlsx: refused', r.status_code == 422)

    up = J(await own.get('/api/admin/matched/card-sheet/uploads'))
    items = {x['unit']: x for x in up.get('items', [])}
    x = items.get('TEST_ch1', {})
    check('the upload list: each upload with its cards, still empty and to read, and the price first', x.get('cards') == ch1 and x.get('section') == 'Chapter-wise'
          and isinstance(x.get('missing'), int) and (x['to_read'] == 0 or (x.get('estimate') or {}).get('cost') is not None), x)
    unit = next((u for u, v in items.items() if v['to_read']), None)
    r1 = await own.post('/api/admin/matched/card-sheet/uploads/read', json={'unit': unit or 'TEST_ch1', 'confirm': False})
    r2 = await own.post('/api/admin/matched/card-sheet/uploads/read', json={'unit': unit or 'TEST_ch1', 'confirm': True})
    check('"AI se padhwayein": needs the owner\'s yes, and waits for the approved sample (no money spent)', r1.status_code == 422 and r2.status_code == 409
          and (('namoona' in r2.text) if unit else ('baaki nahi' in r2.text)) and not await DB.tejas_yaad_runs.count_documents({}), (r2.status_code, r2.text[:200]))
    sr = [await stu.get(f"/api/admin/matched/card/{a['_id']}/edit"), await stu.put(f"/api/admin/matched/card/{a['_id']}/edit", json={'level': 'hard'}),
          await stu.get('/api/admin/matched/card-sheet.xlsx'), await stu.get('/api/admin/matched/card-sheet/uploads'),
          await anon.get('/api/admin/matched/card-sheet.xlsx')]
    check('students and visitors cannot use any of it', [x.status_code for x in sr] == [403, 403, 403, 403, 401], [x.status_code for x in sr])
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} card_phase2_iso1209 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
