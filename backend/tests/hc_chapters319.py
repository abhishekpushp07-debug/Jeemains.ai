"""TEST-ONLY iteration 319 (High Chance 900, Phase 2, pockets 1-11): chapters clean. The name rule and the near-name warning (pure), the
owner's chapters card (MCQ / numerical counts, "Chapter nahi diya", a chapter-wise PDF's own name, rebuilt only when the list changes),
the tags sheet download (id, number, chapter, tag, score; formula-safe), upload by id first, rows of questions since taken off and empty
rows left out, the number-only warning, the three-state chapter-wise switch, new joins keeping a chapter-wise PDF's name, and the
student door's old answer unchanged. Isolated test DB (kept), no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_chapters319.py
"""
import asyncio
import io
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hc_upload311 import ADMIN, DB, H, J, RESULTS, check, client, mkstaff  # noqa: E402
from openpyxl import Workbook, load_workbook  # noqa: E402
from tejas import hc_chapters as C  # noqa: E402
from tejas import hc_switch as SW  # noqa: E402
from tejas import structure  # noqa: E402

N = [0]


def q(subject, n, kind='mcq', text=True):
    base = {'id': f'TEST_q319_{subject[:3]}_{n}', 'number': n, 'subject': subject, 'section': subject, 'type': kind, 'render_mode': 'written',
            'text': f'TEST 319 {subject} question {n}: pick one.' if text else ''}
    return {**base, 'options': ['a', 'b', 'c', 'd'], 'answer': 'A'} if kind == 'mcq' else {**base, 'answer': '5'}


def item(subject, chapter, kind='mcq', src='TEST_imp319', text=True):
    N[0] += 1
    iid = f'hc-{"phy" if subject == "Physics" else "chem"}-{N[0]:012x}'
    return {'_id': iid, 'id': iid, 'subject': subject, 'import_id': src, 'import_title': 'TEST 319', 'source_number': N[0], 'position': N[0],
            'removed': False, 'chapter': chapter, 'tag': '', 'score': None, 'level': None, 'question': q(subject, N[0], kind, text),
            'added_at': time.time(), 'added_by': 'TEST'}


async def rev(own):
    return J(await own.get(ADMIN))['revision']


def sheet(head, rows):
    wb = Workbook()
    ws = wb.active
    ws.append(head)
    for r in rows:
        ws.append(r)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            if isinstance(c.value, str) and c.value.startswith('='):
                c.data_type = 's'   # as Excel keeps the downloaded words
    o = io.BytesIO()
    wb.save(o)
    return o.getvalue()


async def send(own, subject, raw, dry, revision=None):
    revision = await rev(own) if revision is None else revision
    return await own.post(f"{ADMIN}/{subject}/tags?revision={revision}{'&dry=true' if dry else ''}",
                          files={'file': ('TEST_319.xlsx', raw, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')})


def pure():
    check('rule: case and extra spaces are one chapter', C.key_of('  Ray   OPTICS ') == C.key_of('ray optics') == 'ray optics')
    check('rule: empty and made-up chapters are "Chapter nahi diya"', all(C.key_of(x) is None for x in ('', None, 'Physics', ' maths ', 'General', 'Chemistry')))
    check('near: "Rotational Motion" / "Rotation Motion"', C.near('rotational motion', 'rotation motion'))
    check('near: "Ray-Optics" / "Ray Optics" and "&" / "and"', C.near('ray-optics', 'ray optics') and C.near('sequence & series', 'sequences and series'))
    check('not near: "Alkanes" / "Alkenes", "Parabola" / "Hyperbola", "Electrostatics" / "Magnetostatics"',
          not C.near('alkanes', 'alkenes') and not C.near('parabola', 'hyperbola') and not C.near('electrostatics', 'magnetostatics'))
    check('near: a one-letter / digit word that is the meaning is never warned (p/s block, d and f / p block, 1D/2D, I/II)',
          not any(C.near(C.key_of(a), C.key_of(b)) for a, b in (('p-Block Elements', 's-Block Elements'), ('d and f Block Elements', 'p Block Elements'),
                                                               ('Kinematics 1D', 'Kinematics 2D'), ('Organic Chemistry I', 'Organic Chemistry II')))
          and C.near(C.key_of('p-Block Elements'), C.key_of('p Block Element')))
    check('near: same words in another order warned', C.near(C.key_of('Work Power Energy'), C.key_of('Work, Energy and Power')))
    check('similar(): pairs by shown names', C.similar({'rotational motion': 'Rotational Motion', 'rotation motion': 'Rotation Motion', 'optics': 'Optics'})
          == [['Rotation Motion', 'Rotational Motion']], C.similar({'rotational motion': 'Rotational Motion', 'rotation motion': 'Rotation Motion'}))


async def seed():
    await DB.tejas_sets.insert_one({'id': 'TEST_set319ch', 'title': 'TEST chapter test', 'exam': 'JEE Main', 'status': 'published', 'test_kind': 'chapter',
                                    'chapter_title': 'Current  Electricity', 'high_chance_upload': 'Physics', 'questions': []})
    rows = [item('Physics', 'Ray Optics'), item('Physics', 'Ray Optics', 'integer'), item('Physics', 'ray  optics '), item('Physics', 'RAY OPTICS'),
            item('Physics', 'Rotational Motion'), item('Physics', 'Rotational Motion', 'integer'), item('Physics', 'Rotation Motion'),
            item('Physics', ''), item('Physics', '', 'integer'), item('Physics', 'Physics'),
            item('Physics', '', src='TEST_set319ch'), item('Physics', '', 'integer', src='TEST_set319ch'),
            item('Physics', '=SUM(A1:A2)'), item('Physics', 'Hidden', text=False)]
    await DB.tejas_hc_items.insert_many(rows)
    return [r['id'] for r in rows]


async def card(own, ids):
    r = await own.get(f'{ADMIN}/chapters?subject=Physics')
    c = J(r)
    by = {x['name']: x for x in c.get('chapters', [])}
    check('card: 200 with the subject', r.status_code == 200 and c.get('subject') == 'Physics' and c.get('none_name') == 'Chapter nahi diya', r.text[:200])
    check('card: the unshown question is not counted (13 of 14)', c.get('total') == 13, c.get('total'))
    check('card: 4 spellings of Ray Optics are one chapter, MCQ 3 + Numerical 1, its most used spelling shown',
          by.get('Ray Optics', {}).get('total') == 4 and by['Ray Optics']['mcq'] == 3 and by['Ray Optics']['numerical'] == 1
          and len(by['Ray Optics']['spellings']) == 3, by.get('Ray Optics'))
    check('card: "Chapter nahi diya" = 2 empty + 1 "Physics" (MCQ 2, Numerical 1)', c.get('none') == {'mcq': 2, 'numerical': 1, 'total': 3}, c.get('none'))
    check("card: a chapter-wise PDF's own name counts for its 2 questions", by.get('Current Electricity', {}).get('total') == 2 and c.get('from_pdf') == 2, c.get('from_pdf'))
    check('card: "Rotational Motion" / "Rotation Motion" warned as near names, not merged', ['Rotation Motion', 'Rotational Motion'] in c.get('similar', [])
          and by.get('Rotational Motion', {}).get('total') == 2 and by.get('Rotation Motion', {}).get('total') == 1, c.get('similar'))
    await DB.tejas_hc_items.update_one({'_id': ids[6]}, {'$set': {'chapter': 'Rotational Motion'}})   # written without a list change
    c2 = J(await own.get(f'{ADMIN}/chapters?subject=Physics'))
    check('card: built once per list revision (a write outside a list change is not seen yet)', c2 == c)
    d = J(await own.get(ADMIN))
    r = await own.put(ADMIN + '/settings', json={'open': {'Physics': True, 'Chemistry': False, 'Mathematics': False}, 'expected_revision': d['revision']})
    c3 = J(await own.get(f'{ADMIN}/chapters?subject=Physics'))
    check('card: after a list change it is built again', r.status_code == 200 and {x['name']: x['total'] for x in c3['chapters']}.get('Rotational Motion') == 3
          and not c3['similar'], c3.get('similar'))
    empty = J(await own.get(f'{ADMIN}/chapters?subject=Chemistry'))
    check('card: an empty subject has no chapters', empty.get('chapters') == [] and empty.get('total') == 0)
    check('card: an unknown subject is 404', (await own.get(f'{ADMIN}/chapters?subject=Biology')).status_code == 404)


async def download(own, stu, ids):
    r = await own.get(f'{ADMIN}/Physics/tags-sheet')
    ok = r.status_code == 200 and r.content.startswith(b'PK') and 'High_chance_Physics_tags.xlsx' in r.headers.get('content-disposition', '')
    check('download: an .xlsx with its file name, nothing written', ok and r.headers.get('cache-control') == 'private, no-store', (r.status_code, r.headers.get('content-disposition')))
    ws = load_workbook(io.BytesIO(r.content)).worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    check('download: columns id, number, chapter, tag, score', list(rows[0]) == ['id', 'number', 'chapter', 'tag', 'score'], rows[0])
    check('download: every listed question in list order with its id and number', [x[0] for x in rows[1:]] == ids and [x[1] for x in rows[1:]] == list(range(1, 15)),
          [x[:2] for x in rows[1:4]])
    by = {x[0]: x for x in rows[1:]}
    check("download: chapter as stored, a chapter-wise PDF's name for its empty ones, the made-up one as it is",
          by[ids[0]][2] == 'Ray Optics' and by[ids[2]][2] == 'ray optics' and by[ids[10]][2] == 'Current Electricity' and by[ids[9]][2] == 'Physics' and by[ids[7]][2] in ('', None))
    cell = ws.cell(row=14, column=3)
    check('download: a chapter starting with "=" stays words, never a formula', cell.value == '=SUM(A1:A2)' and cell.data_type == 's', (cell.value, cell.data_type))
    check('download: owner only (student 401/403)', (await stu.get(f'{ADMIN}/Physics/tags-sheet')).status_code in (401, 403))
    return rows


async def roundtrip(own, ids):
    """Fix after T1 review: the downloaded sheet sent back unedited changes nothing; a PDF's own name is never written into old rows."""
    await DB.tejas_hc_items.update_one({'_id': ids[11]}, {'$set': {'chapter': 'Physics'}})   # made-up name on a chapter-wise PDF question
    r = await own.get(f'{ADMIN}/Physics/tags-sheet')
    rows = list(load_workbook(io.BytesIO(r.content)).worksheets[0].iter_rows(values_only=True))
    by = {x[0]: x for x in rows[1:]}
    check("download matches the card: a made-up name on a chapter-wise PDF question shows the PDF's name", by[ids[11]][2] == 'Current Electricity', by[ids[11]][2])
    before = {d['id']: (d.get('chapter'), d.get('score')) async for d in DB.tejas_hc_items.find({'subject': 'Physics'})}
    r = await send(own, 'Physics', sheet(list(rows[0]), [list(x) for x in rows[1:]]), True)
    check('round trip: the downloaded sheet sent back unedited -> 0 changes', r.status_code == 200 and J(r).get('changed') == 0, r.text[:250])
    r = await send(own, 'Physics', sheet(list(rows[0]), [list(x) for x in rows[1:]]), False)
    after = {d['id']: (d.get('chapter'), d.get('score')) async for d in DB.tejas_hc_items.find({'subject': 'Physics'})}
    check("round trip Lagao: no old row gets the PDF's name or a tidied spelling (stored chapters as they were)", r.status_code == 200 and before == after,
          [(k, before[k], after.get(k)) for k in before if before[k] != after.get(k)][:3])
    await DB.tejas_hc_items.update_one({'_id': ids[11]}, {'$set': {'chapter': ''}})


async def upload(own, rows, ids):
    head = list(rows[0])
    body = [list(x) for x in rows[1:]]
    body[0][1], body[0][2], body[0][3], body[0][4] = 99, 'TEST Ray Optics by id', 'TEST tag', 45   # wrong number, right id
    r = await send(own, 'Physics', sheet(head, body), True)
    d = J(r)
    check('upload: id goes first (wrong number ignored); the 2 empty-chapter rows of the download left out and counted', r.status_code == 200
          and d.get('changed', 0) >= 1 and d.get('left_out', {}).get('empty') == 2 and not d.get('warning'), r.text[:300])
    r = await own.post(f"{ADMIN}/items/{ids[4]}/remove", json={'removed': True, 'expected_revision': await rev(own)})
    r = await send(own, 'Physics', sheet(head, body), True)
    d = J(r)
    check('upload: a row of a question taken off since is left out (not an error), counted', r.status_code == 200 and d.get('left_out', {}).get('gone') == 1
          and 'ab list mein nahi' in d.get('message', ''), r.text[:300])
    r = await send(own, 'Physics', sheet(head, body), False)
    it = await DB.tejas_hc_items.find_one({'_id': ids[0]})
    check('upload Lagao: applied by id', r.status_code == 200 and it['chapter'] == 'TEST Ray Optics by id' and it['score'] == 45, (r.status_code, it.get('chapter')))
    mark = await DB.tejas_hc_sheet_marks.find_one({'_id': 'Physics'})
    check('upload Lagao: the list as applied is remembered', mark and ids[0] in mark['ids'] and ids[4] not in mark['ids'])
    nums = [['number', 'chapter', 'tag', 'score'], [1, 'TEST n1', '', 40], [3, 'TEST n3', '', 41]]
    r = await send(own, 'Physics', sheet(nums[0], nums[1:]), True)
    check('number-only sheet, list unchanged since the last sheet: no warning', r.status_code == 200 and not J(r).get('warning'), r.text[:200])
    r = await own.post(f"{ADMIN}/items/{ids[1]}/remove", json={'removed': True, 'expected_revision': await rev(own)})   # number 2 leaves: 3 moves
    r = await send(own, 'Physics', sheet(nums[0], nums[1:]), True)
    w = J(r).get('warning', '')
    check('number-only sheet after the list changed: warning with the moved count (1 of 2)', r.status_code == 200 and '1 number ab doosre sawaal par' in w, w)
    r = await send(own, 'Physics', sheet(nums[0], nums[1:]), False)
    check('the owner can still press Lagao after the warning (warning in the message)', r.status_code == 200 and 'Chetavni' in J(r).get('message', ''), r.text[:200])
    r = await send(own, 'Physics', sheet(head, [[ids[2], 1, '', '', ''], [ids[3], '', '', 'TEST', 30]]), True)
    check('a row with a tag but no chapter is still an error (422), the left-out count said too', r.status_code == 422 and 'chapter ka naam chahiye' in r.text
          and '1 khaali rows chhodi' in r.text, r.text[:250])
    r = await send(own, 'Physics', sheet(head, [[ids[3], 2, 'TEST stale', '', 30]]), False, revision=0)
    check('upload with an old page: 409, nothing written', r.status_code == 409 and (await DB.tejas_hc_items.find_one({'_id': ids[3]}))['chapter'] != 'TEST stale')
    await DB.tejas_hc_items.insert_many([item('Chemistry', 'TEST chem'), item('Chemistry', 'TEST chem 2')])
    cid = (await DB.tejas_hc_items.find_one({'subject': 'Chemistry', 'chapter': 'TEST chem'}))['id']
    await DB.tejas_hc_items.update_one({'_id': cid}, {'$set': {'removed': True}})
    r = await send(own, 'Chemistry', sheet(nums[0], [[1, 'TEST c1', '', 40]]), True)
    check('number-only sheet, no sheet applied yet but a question left: a careful warning', 'ho sakte hain' in J(r).get('warning', ''), r.text[:200])


async def switch(own, stu, stu_phone):
    d = J(await own.get(ADMIN))
    check('switch: never saved by the owner = "Sab students" (owner\'s decision, 4 Dec)', d.get('chapterwise') == 'all', d.get('chapterwise'))
    r = await own.put(f'{ADMIN}/chapterwise', json={'state': 'test', 'expected_revision': d['revision'] - 1})
    check('switch: old page 409', r.status_code == 409, r.status_code)
    r = await own.put(f'{ADMIN}/chapterwise', json={'state': 'maybe', 'expected_revision': d['revision']})
    check('switch: only off / test / all (422)', r.status_code == 422, r.status_code)
    check('switch: owner only (student 401/403)', (await stu.put(f'{ADMIN}/chapterwise', json={'state': 'all', 'expected_revision': d['revision']})).status_code in (401, 403))
    p = await DB.tejas_phone_profiles.find_one({'phone': {'$regex': stu_phone + '$'}})
    u = {'id': p['id'], 'phone': p['phone'], 'access_type': 'unverified_phone'}
    check('never saved: a plain student gets chapter-wise', await SW.allowed(u))
    r = await own.put(f'{ADMIN}/chapterwise', json={'state': 'off', 'expected_revision': await rev(own)})
    check('the owner saves Off: his choice wins', r.status_code == 200 and J(r).get('chapterwise') == 'off', r.text[:150])
    check('switch Off: nobody gets chapter-wise', not await SW.allowed(u))
    r = await own.put(f'{ADMIN}/chapterwise', json={'state': 'test', 'expected_revision': await rev(own)})
    check('switch: "Sirf test account" saved, page says so, audited', r.status_code == 200 and J(r).get('chapterwise') == 'test'
          and await DB.tejas_audits.count_documents({'action': 'High chance chapter-wise switch', 'detail': 'test'}) == 1, r.text[:200])
    check('switch test: a plain student does not get it', not await SW.allowed(u))
    await DB.tejas_phone_profiles.update_one({'id': p['id']}, {'$set': {'test_account': True}})
    check('switch test: "Test account" alone (no Aage ke AITS) does not get it', not await SW.allowed(u))
    await DB.tejas_phone_profiles.update_one({'id': p['id']}, {'$set': {'test_pass': True}})
    check('switch test: the owner\'s test account (both marks) gets it', await SW.allowed(u))
    r = await own.put(f'{ADMIN}/chapterwise', json={'state': 'all', 'expected_revision': await rev(own)})
    await DB.tejas_phone_profiles.update_one({'id': p['id']}, {'$unset': {'test_account': '', 'test_pass': ''}})
    check('switch all: every student gets it', r.status_code == 200 and await SW.allowed(u))
    r = await own.put(f'{ADMIN}/chapterwise', json={'state': 'off', 'expected_revision': await rev(own)})
    check('switch back Off: nobody, at once', r.status_code == 200 and J(r).get('chapterwise') == 'off' and not await SW.allowed(u))


async def joins(own, stu):
    qs = [q('Physics', 900 + n) for n in range(2)]
    await DB.tejas_sets.insert_one({'id': 'TEST_set319join', 'title': 'TEST 8 Optics', 'exam': 'JEE Main', 'status': 'published', 'test_kind': 'chapter',
                                    'chapter_title': 'Wave Optics', 'high_chance_upload': 'Physics', 'book_import_id': 'TEST_book319', 'questions': qs})
    r = await own.post(f'{ADMIN}/Physics/add-test', json={'set_id': 'TEST_set319join', 'expected_revision': await rev(own)})
    got = await DB.tejas_hc_items.find({'import_id': 'TEST_set319join'}).to_list(5)
    check("new join from a chapter-wise PDF's test: its questions keep the chapter's name", r.status_code == 200 and len(got) == 2
          and all(x['chapter'] == 'Wave Optics' for x in got), (r.status_code, r.text[:150], [x.get('chapter') for x in got]))
    await DB.tejas_books.insert_one({'_id': 'TEST_book319b', 'removed': False, 'state': 'published', 'payload': {'title': 'TEST 319 book', 'destination': {'high_chance': 'Physics'}}})
    await DB.tejas_sets.insert_one({'id': 'TEST_set319all', 'title': 'TEST 9 Heat', 'exam': 'JEE Main', 'status': 'published', 'test_kind': 'chapter',
                                    'chapter_title': 'Thermal Properties', 'high_chance_upload': 'Physics', 'book_import_id': 'TEST_book319b',
                                    'questions': [{**q('Physics', 950 + n), 'id': f'TEST_q319_all_{n}'} for n in range(2)]})
    r = await own.post(f'{ADMIN}/pdfs/book/TEST_book319b/add-all', json={'expected_revision': await rev(own)})
    got = await DB.tejas_hc_items.find({'import_id': 'TEST_set319all'}).to_list(5)
    check('"Saare tests list mein jodo" from a chapter-wise PDF: the chapter name too', r.status_code == 200 and len(got) == 2
          and all(x['chapter'] == 'Thermal Properties' for x in got), (r.status_code, r.text[:150]))
    sq = J(await stu.get('/api/high-chance/subjects/Physics/questions'))
    old = [i for i in sq.get('items', []) if i['id'] in {x['id'] for x in await DB.tejas_hc_items.find({'chapter': ''}).to_list(20)}]
    check("student door 2 unchanged: an empty chapter still reads as before ('Physics'), keys the same",
          old and all(i['chapter'] == 'Physics' for i in old) and set(sq['items'][0]) == {'id', 'number', 'type', 'chapter', 'text', 'stem'}, [i['chapter'] for i in old][:3])


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    pure()
    await structure.seed()
    own, _ = await mkstaff('owner', 'hc319')
    stu, phone = client(), '93' + str(uuid.uuid4().int)[:8]
    r = await stu.post('/api/auth/phone/signup', json={'phone': phone, 'pin': '4826', 'confirm_pin': '4826'})
    check('student signup (isolated)', r.status_code == 200, r.text[:150])
    ids = await seed()
    await card(own, ids)
    rows = await download(own, stu, ids)
    await roundtrip(own, ids)
    await upload(own, rows, ids)
    await switch(own, stu, phone)
    await joins(own, stu)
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
            kept.write(f'{H.TEST_DB} hc_chapters319 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
