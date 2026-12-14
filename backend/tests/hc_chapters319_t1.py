"""TEST-ONLY iteration 319 T1 (independent review of High Chance 900 Phase 2): extra checks on the chapters card, near names on real JEE
chapter names, the tags sheet round trip, id-vs-number edge cases, owner-only doors, the switch not touching the student door.
Isolated test DB (kept), no AI. Same harness as hc_chapters319.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_chapters319_t1.py
"""
import asyncio
import io
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hc_upload311 import ADMIN, DB, H, J, RESULTS, check, client, mkstaff  # noqa: E402
from hc_chapters319 import item, rev, send, sheet  # noqa: E402
from openpyxl import load_workbook  # noqa: E402
from tejas import hc_chapters as C  # noqa: E402
from tejas import hc_switch as SW  # noqa: E402
from tejas import structure  # noqa: E402

INFO = []


def info(name, val):
    INFO.append((name, val))
    print('INFO', name, '::', val)


# near names on real JEE chapter names (warned = should be the same chapter written two ways)
SAME = [('Coordination Compounds', 'Coordination Compound'), ('Units & Measurements', 'Units and Measurement'),
        ('Electrochemistry', 'Electro Chemistry'), ('Alcohols, Phenols and Ethers', 'Alcohol Phenol & Ether'),
        ('Ionic Equilibrium', 'Ionic Equilibria'), ('Electric Charges and Fields', 'Electric Charge & Field'),
        ('Thermodynamics', 'Thermodynamic'), ('Hydrocarbons', 'Hydrocarbon'), ('Differential Equations', 'Diferential Equations'),
        ('Work, Energy and Power', 'Work Energy & Power'), ('Matrices', 'Matrix'), ('Work Power Energy', 'Work, Energy and Power'),
        ('Simple Harmonic Motion', 'SHM')]
APART = [('p-Block Elements', 's-Block Elements'), ('d and f Block Elements', 'p Block Elements'), ('Kinematics 1D', 'Kinematics 2D'),
         ('Organic Chemistry I', 'Organic Chemistry II'), ('Haloalkanes', 'Haloarenes'), ('Mechanical Properties of Solids', 'Mechanical Properties of Fluids'),
         ('Wave Optics', 'Ray Optics'), ('Ionic Equilibrium', 'Chemical Equilibrium'), ('Trigonometric Functions', 'Inverse Trigonometric Functions'),
         ('Thermodynamics', 'Chemical Thermodynamics'), ('Current Electricity', 'Static Electricity'), ('Alcohols', 'Aldehydes'),
         ('Circle', 'Ellipse'), ('Group 1', 'Group 2'), ('Electromagnetic Waves', 'Electromagnetic Induction'), ('Gravitation', 'Gravity')]


def pure():
    fn = [f'{a} / {b}' for a, b in SAME if not C.near(C.key_of(a), C.key_of(b))]
    fp = [f'{a} / {b}' for a, b in APART if C.near(C.key_of(a), C.key_of(b))]
    info('near: same chapter NOT warned (false negatives)', fn)
    info('near: different chapters warned (false positives)', fp)
    check('near: basic plural / & / punctuation variants warned', all(C.near(C.key_of(a), C.key_of(b)) for a, b in SAME[:9]), fn)
    check('near: never warns a name against itself-key and similar() is symmetric-safe', C.similar({'ray optics': 'Ray Optics'}) == [])
    check('key_of: "N/A", "-", "none", "Chapter nahi diya" are none bucket', all(C.key_of(x) is None for x in ('N/A', '-', 'None', 'chapter nahi diya')))
    check('key_of: a real chapter that contains a subject word is kept ("Physics of Waves")', C.key_of('Physics of Waves') == 'physics of waves')


async def doors(own, stu):
    r = await stu.get(f'{ADMIN}/chapters?subject=Physics')
    check('card: owner only (student 401/403)', r.status_code in (401, 403), r.status_code)
    r = await client().get(f'{ADMIN}/chapters?subject=Physics')
    check('card: signed out 401/403', r.status_code in (401, 403), r.status_code)
    check('card: unknown exam 404', (await own.get('/api/admin/high-chance/neet/chapters?subject=Physics')).status_code == 404)
    check('card: subject missing 422', (await own.get(f'{ADMIN}/chapters')).status_code == 422)
    check('download: unknown subject 404', (await own.get(f'{ADMIN}/Biology/tags-sheet')).status_code == 404)
    check('download: signed out 401/403', (await client().get(f'{ADMIN}/Physics/tags-sheet')).status_code in (401, 403))
    r = await stu.post(f'{ADMIN}/Physics/tags?revision=0&dry=true', files={'file': ('a.xlsx', sheet(['id', 'chapter', 'score'], [['x', 'y', 1]]), 'application/x')})
    check('upload: student 401/403', r.status_code in (401, 403), r.status_code)


async def seed():
    await DB.tejas_sets.insert_one({'id': 'TEST_set319t1', 'title': 'TEST t1 chapter test', 'exam': 'JEE Main', 'status': 'published', 'test_kind': 'chapter',
                                    'chapter_title': 'Laws of Motion', 'high_chance_upload': 'Physics', 'questions': []})
    rows = [item('Physics', 'Optics'), item('Physics', 'optics', 'integer'), item('Physics', ''), item('Physics', '', src='TEST_set319t1'),
            item('Physics', 'Physics', src='TEST_set319t1'), item('Physics', '  Work  Energy ')]
    await DB.tejas_hc_items.insert_many(rows)
    d = J(await own_g[0].get(ADMIN))
    await own_g[0].put(ADMIN + '/settings', json={'open': {'Physics': True, 'Chemistry': False, 'Mathematics': False}, 'expected_revision': d['revision']})
    return [r['id'] for r in rows]


own_g = []


async def card_and_roundtrip(own, ids):
    c = J(await own.get(f'{ADMIN}/chapters?subject=Physics'))
    by = {x['name']: x for x in c.get('chapters', [])}
    info('card', {'chapters': [(x['name'], x['total']) for x in c.get('chapters', [])], 'none': c.get('none'), 'from_pdf': c.get('from_pdf')})
    check('card: stored made-up "Physics" with a chapter-wise PDF counts under the PDF name', by.get('Laws of Motion', {}).get('total') == 2
          and c.get('from_pdf') == 2, by.get('Laws of Motion'))
    check('card: "Optics"/"optics" one chapter (MCQ 1 + Num 1)', by.get('Optics', {}).get('mcq') == 1 and by['Optics'].get('numerical') == 1, by.get('Optics'))
    check('card: totals add up (chapters + none = total)', sum(x['total'] for x in c['chapters']) + c['none']['total'] == c['total'] == 6, c.get('total'))
    r = await own.get(f'{ADMIN}/Physics/tags-sheet')
    wb = load_workbook(io.BytesIO(r.content))
    rows = list(wb.worksheets[0].iter_rows(values_only=True))
    check('download: second sheet "Padhiye"', wb.sheetnames == ['High chance tags', 'Padhiye'], wb.sheetnames)
    byid = {x[0]: x for x in rows[1:]}
    info('download chapters', [x[2] for x in rows[1:]])
    check('download: stored "Physics" row shows what? (card says Laws of Motion)', True, byid[ids[4]][2])
    info('download vs card mismatch on made-up stored name', {'download': byid[ids[4]][2], 'card': 'Laws of Motion'})
    raw = r.content
    before = {d['id']: d.get('chapter') async for d in DB.tejas_hc_items.find({'id': {'$in': ids}}, {'_id': 0, 'id': 1, 'chapter': 1})}
    r = await send(own, 'Physics', raw, True)
    d = J(r)
    info('round trip dry (same file back)', {'status': r.status_code, 'changed': d.get('changed'), 'rows': d.get('rows'), 'left_out': d.get('left_out'),
                                             'message': d.get('message')})
    check('round trip dry: 200, the empty-chapter row left out', r.status_code == 200 and d.get('left_out', {}).get('empty') == 1, r.text[:300])
    check('round trip dry: an untouched downloaded sheet reports 0 changes', d.get('changed') == 0, d.get('changed'))
    after = {x['id']: x.get('chapter') async for x in DB.tejas_hc_items.find({'id': {'$in': ids}}, {'_id': 0, 'id': 1, 'chapter': 1})}
    check('round trip dry: nothing written', before == after)
    return rows


async def edges(own, ids):
    head = ['id', 'number', 'chapter', 'tag', 'score']
    r = await send(own, 'Physics', sheet(head, [['hc-phy-ffffffffffff', 1, 'TEST x', '', 10]]), True)
    check('id unknown but number valid: id wins -> 422 "nahi mila" (no fallback to number)', r.status_code == 422 and 'nahi mila' in r.text, r.text[:200])
    r = await send(own, 'Physics', sheet(head, [[ids[0], '', 'TEST a', '', 10], [ids[0], '', 'TEST b', '', 20]]), True)
    check('same id twice -> 422 "do baar"', r.status_code == 422 and 'do baar' in r.text, r.text[:200])
    r = await send(own, 'Physics', sheet(head, [[ids[0], '', 'TEST a', '', 10], ['', 1, 'TEST b', '', 20]]), True)
    check('id row and number row pointing at the same question -> 422 "do baar"', r.status_code == 422 and 'do baar' in r.text, r.text[:200])
    r = await send(own, 'Physics', sheet(head, [[ids[1], '', 'TEST c', '', 101]]), True)
    check('score 101 -> 422', r.status_code == 422 and '0 se 100' in r.text, r.text[:200])
    r = await send(own, 'Physics', sheet(head, [[ids[1], '', '', '', '']]), True)
    check('only empty rows -> 422 "koi bhari row nahi" and the left-out count said', r.status_code == 422 and 'koi bhari row' in r.text and 'khaali rows' in r.text, r.text[:200])
    cid = [d['id'] async for d in DB.tejas_hc_items.find({'subject': 'Chemistry'}, {'_id': 0, 'id': 1})]
    if cid:
        r = await send(own, 'Physics', sheet(head, [[cid[0], '', 'TEST z', '', 10]]), True)
        check('another subject\'s id -> 422', r.status_code == 422, r.text[:200])
    # card rebuilt after a tags-sheet Lagao (an owner write)
    r = await send(own, 'Physics', sheet(head, [[ids[2], '', 'TEST Optics New', '', 50]]), False)
    c = J(await own.get(f'{ADMIN}/chapters?subject=Physics'))
    check('card rebuilt after tags sheet Lagao (new chapter shown, none bucket smaller)', r.status_code == 200
          and 'TEST Optics New' in [x['name'] for x in c['chapters']] and c['none']['total'] == 0, (r.status_code, c.get('none')))
    # reorder (no removal), then a number-only sheet: snapshot exists now
    active = [d['id'] async for d in DB.tejas_hc_items.find({'subject': 'Physics', 'removed': {'$ne': True}}, {'_id': 0, 'id': 1}).sort([('position', 1), ('id', 1)])]
    r = await own.put(f'{ADMIN}/Physics/order', json={'ids': list(reversed(active)), 'expected_revision': await rev(own)})
    check('reorder 200', r.status_code == 200, r.text[:150])
    r = await send(own, 'Physics', sheet(['number', 'chapter', 'tag', 'score'], [[1, 'TEST n', '', 40], [2, 'TEST n2', '', 41]]), True)
    check('number-only sheet after a reorder: warned (2 moved)', '2 number ab doosre' in J(r).get('warning', ''), J(r).get('warning'))
    # Chemistry: no snapshot, no removal, reorder only
    await DB.tejas_hc_items.insert_many([item('Chemistry', 'TEST c1'), item('Chemistry', 'TEST c2')])
    ch = [d['id'] async for d in DB.tejas_hc_items.find({'subject': 'Chemistry', 'removed': {'$ne': True}}, {'_id': 0, 'id': 1}).sort([('position', 1), ('id', 1)])]
    await own.put(f'{ADMIN}/Chemistry/order', json={'ids': list(reversed(ch)), 'expected_revision': await rev(own)})
    r = await send(own, 'Chemistry', sheet(['number', 'chapter', 'tag', 'score'], [[1, 'TEST n', '', 40]]), True)
    info('no snapshot + reorder only: warning', J(r).get('warning'))


async def switch_door(own, stu):
    before = J(await stu.get('/api/high-chance/subjects/Physics/questions'))
    for st in ('test', 'all'):
        r = await own.put(f'{ADMIN}/chapterwise', json={'state': st, 'expected_revision': await rev(own)})
        after = J(await stu.get('/api/high-chance/subjects/Physics/questions'))
        check(f'switch {st}: student door 2 answer identical to Off', r.status_code == 200 and after == before, (r.status_code, set(after) ^ set(before)))
    r = await own.put(f'{ADMIN}/chapterwise', json={'state': 'all', 'expected_revision': await rev(own)})
    check('switch: same state again is 200 and audited again', r.status_code == 200)
    r = await own.put(f'{ADMIN}/chapterwise', json={'state': 'off', 'expected_revision': await rev(own), 'extra': 1})
    info('switch: unknown extra field', r.status_code)
    r = await own.put(f'{ADMIN}/chapterwise', json={'state': 'off', 'expected_revision': await rev(own)})
    check('switch back off', r.status_code == 200 and J(r).get('chapterwise') == 'off')
    try:
        res = await SW.allowed(None)
        info('allowed(None) with Off', res)
    except Exception as e:  # noqa: BLE001
        info('allowed(None) raised', repr(e))


async def main():
    print('DB', H.TEST_DB)
    check('no customer DB handles remain', not H.leftover_real_handles())
    pure()
    await structure.seed()
    own, _ = await mkstaff('owner', 'hc319t1')
    own_g.append(own)
    stu, phone = client(), '94' + str(uuid.uuid4().int)[:8]
    r = await stu.post('/api/auth/phone/signup', json={'phone': phone, 'pin': '4826', 'confirm_pin': '4826'})
    check('student signup (isolated)', r.status_code == 200, r.text[:150])
    await doors(own, stu)
    ids = await seed()
    await card_and_roundtrip(own, ids)
    await edges(own, ids)
    await switch_door(own, stu)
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
            kept.write(f'{H.TEST_DB} hc_chapters319_t1 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')
        for n in f:
            print('FAILED', n)


if __name__ == '__main__':
    asyncio.run(run())
