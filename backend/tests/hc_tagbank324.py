"""TEST-ONLY iteration 324 (new Phase 1, pocket 3): the High Chance Tag Bank on machine-cut questions (by printed label). Isolated test DB
(kept), storage in memory, no AI. With /root/hc/physics.pdf and /root/hc/tagbank.xlsx present it also puts the owner's real Tag Bank on the
owner's real Physics book. Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_tagbank324.py
"""
import asyncio
import io
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, RESULTS, check, client, drain, mkstaff, upload  # noqa: E402
import openpyxl  # noqa: E402
from hc_label_book324 import book_pdf  # noqa: E402
from tejas import hc_ai_read as R  # noqa: E402
from tejas import structure  # noqa: E402

DB = H.TDB
ADMIN = '/api/admin/high-chance/jee-main'
HEAD = ['AITS ID', 'Mock', 'Question', 'Subject', 'Primary chapter', 'Primary topic', 'Primary subtopic', 'Secondary chapter', 'Secondary topic',
        'Secondary subtopic', 'Third chapter', 'Third topic', 'Third subtopic', 'Difficulty /100', 'Difficulty band', 'Answer format']
REAL_PDF, REAL_BANK = Path('/root/hc/physics.pdf'), Path('/root/hc/tagbank.xlsx')


def J(r):
    try:
        return r.json() or {}
    except Exception:  # noqa: BLE001
        return {}


def row(label, subject, chapter, topic, score, kind='Single-correct MCQ', second=None):
    return [label, None, label[-3:], subject, chapter, topic, None, second, None, None, None, None, None, score, None, kind]


def xlsx(rows, sheet='Question Tags', head=HEAD):
    wb = openpyxl.Workbook()
    wb.active.title = 'Overview'
    ws = wb.create_sheet(sheet)
    ws.append(head)
    for r in rows:
        ws.append(r)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


BANK = [row('PHY-001', 'Physics', 'Kinematics', 'Projectile height', 24),
        row('PHY-002', 'Physics', 'Centre of Mass and Collisions', 'Speed from impulse', 55, 'Numerical answer'),
        row('PHY-003', 'Physics', 'Work, Energy and Power', 'Smooth plane force', 85),
        row('PHY-004', 'Physics', 'Laws of Motion', 'Tension', 40),
        row('CHE-001', 'Chemistry', 'Atomic Structure', 'Bohr model', 30)]


async def send(own, rows_or_raw, dry, rev=None, name='TEST_tagbank.xlsx', book=''):
    raw = rows_or_raw if isinstance(rows_or_raw, bytes) else xlsx(rows_or_raw)
    rev = J(await own.get(ADMIN))['revision'] if rev is None else rev
    return await own.post(f'{ADMIN}/Physics/tag-bank?revision={rev}' + ('&dry=true' if dry else '') + (f'&book={book}' if book else ''),
                          files={'file': (name, raw, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')})


async def cut(own, raw, title):
    b = await upload(own, raw, title, section_id='jee-main:mocks', high_chance='Physics', hc_whole=True, hc_reader='machine')
    await own.post(f"/api/admin/books/{b['id']}/complete")
    for _ in range(900):
        await drain(100000)
        bk = await DB.tejas_books.find_one({'_id': b['id']})
        if bk['state'] in ('published', 'failed'):
            return bk
        await asyncio.sleep(.3)
    return bk


async def small(own, stu):
    bk = await cut(own, book_pdf(), 'TEST_HC tagbank book')
    check('the label book is cut by the machine (3 in the list)', bk['state'] == 'published'
          and await DB.tejas_hc_items.count_documents({'import_id': bk['_id'], 'removed': False}) == 3, bk['payload'].get('message'))
    await DB.tejas_hc_items.update_one({'import_id': bk['_id'], 'source_label': 'PHY-002'}, {'$set': {'chapter': None}})   # a question the book left without a chapter
    before = await DB.tejas_hc_items.find({'import_id': bk['_id']}, {'_id': 0, 'chapter': 1, 'tag': 1, 'score': 1}).sort('position', 1).to_list(5)
    r = await send(own, BANK, dry=True)
    d = J(r)
    print('DRY', d.get('message'), flush=True)
    check('dry run: 3 of the list matched by label, all 3 change, 1 gets a chapter, 1 differs from the book, 1 bank row not in the list',
          r.status_code == 200 and (d.get('matched'), d.get('changed'), d.get('filled'), d.get('conflict_count'), d.get('not_in_list')) == (3, 3, 1, 1, 1), d)
    check('dry run names the conflict (PHY-003: book Laws of Motion, bank Work, Energy and Power) and the levels it would give',
          d.get('conflicts') == [{'label': 'PHY-003', 'book': 'Laws of Motion', 'bank': 'Work, Energy and Power'}] and sum(d.get('levels', {}).values()) == 3, d)
    check('dry run wrote nothing', await DB.tejas_hc_items.find({'import_id': bk['_id']}, {'_id': 0, 'chapter': 1, 'tag': 1, 'score': 1}).sort('position', 1).to_list(5)
          == before)
    x = await send(own, BANK, dry=False, rev=J(await own.get(ADMIN))['revision'] + 5)
    y = await stu.post(f'{ADMIN}/Physics/tag-bank?revision=0', files={'file': ('TEST.xlsx', xlsx(BANK), 'application/octet-stream')})
    z1 = await send(own, b'not a workbook', dry=True, name='TEST.xlsx')
    z2 = await send(own, xlsx(BANK, sheet='Other'), dry=True)
    z3 = await send(own, xlsx([r[:4] for r in BANK], head=HEAD[:4]), dry=True)
    z4 = await send(own, [row('CHE-001', 'Chemistry', 'Atomic Structure', 'Bohr', 30)], dry=True)
    check('refused: stale page 409, student 401/403, not an .xlsx 422, no "Question Tags" 422, missing columns 422, no Physics rows 422',
          (x.status_code, y.status_code in (401, 403), z1.status_code, z2.status_code, z3.status_code, z4.status_code) == (409, True, 422, 422, 422, 422),
          (x.status_code, y.status_code, z1.text[:90], z2.text[:90], z3.text[:120], z4.text[:90]))
    r = await send(own, BANK, dry=False)
    print('APPLY', J(r).get('message'), flush=True)
    items = await DB.tejas_hc_items.find({'import_id': bk['_id']}).sort('position', 1).to_list(5)
    got = [(i['source_label'], i['chapter'], i['tag'], i['score'], i['level']) for i in items]
    print('GOT', got, flush=True)
    check('Lagao: tag = Primary topic, score = Difficulty, level from the score',
          r.status_code == 200 and [g[2] for g in got] == ['Projectile height', 'Speed from impulse', 'Smooth plane force'] and [g[3] for g in got] == [24, 55, 85]
          and all(g[4] for g in got), got)
    check('Lagao: the empty chapter took the bank one as the official unit (Centre of Mass -> Rotational Motion); the printed ones stayed',
          [g[1] for g in got] == ['Kinematics', 'Rotational Motion', 'Laws of Motion'], [g[1] for g in got])
    check('written in the audit trail', bool(await DB.tejas_audits.find_one({'action': 'High chance tag bank'})))
    r = await send(own, BANK, dry=True)
    check('a second dry run: nothing left to change', J(r).get('changed') == 0, J(r).get('message'))


async def real(own):
    if not (REAL_PDF.exists() and REAL_BANK.exists()):
        print('SKIP real book: files not here', flush=True)
        return
    t0 = time.time()
    bk = await cut(own, REAL_PDF.read_bytes(), 'TEST_HC real Physics for tag bank')
    print('REAL CUT', bk['state'], bk['payload'].get('message'), round(time.time() - t0), 's', flush=True)
    r = await send(own, REAL_BANK.read_bytes(), dry=True, name='JEE_Main_2027_High_Chance_900_Tag_Bank.xlsx')
    d = J(r)
    w = await send(own, REAL_BANK.read_bytes(), dry=False, name='JEE_Main_2027_High_Chance_900_Tag_Bank.xlsx')
    check('the same labels in two books (the small test book too): dry run lists both, most matches first, changes nothing; Lagao without a book refused (422)',
          [b['id'] for b in d.get('books', [])] == [bk['_id'], d['books'][-1]['id']] and [b['matched'] for b in d['books']] == [300, 3]
          and d['books'][0]['title'] == 'TEST_HC real Physics for tag bank' and d.get('matched') == 0 and w.status_code == 422, (d.get('books'), d.get('message'), w.status_code))
    r = await send(own, REAL_BANK.read_bytes(), dry=True, name='JEE_Main_2027_High_Chance_900_Tag_Bank.xlsx', book=bk['_id'])
    d = J(r)
    print('REAL DRY', d.get('message'), d.get('levels'), d.get('conflicts'), d.get('no_chapter'), d.get('format_mismatch'), flush=True)
    check('real Tag Bank on the real book: 300 rows, all 300 list questions matched, 35 get a chapter, 0 conflicts, 0 format mismatches',
          (d.get('bank'), d.get('matched'), d.get('filled'), d.get('conflict_count'), len(d.get('format_mismatch', [])), d.get('not_in_list')) == (300, 300, 35, 0, 0, 0), d)
    small_before = await DB.tejas_hc_items.find({'import_id': {'$ne': bk['_id']}, 'subject': 'Physics'},
                                                {'_id': 0, 'chapter': 1, 'tag': 1, 'score': 1}).to_list(10)
    r = await send(own, REAL_BANK.read_bytes(), dry=False, name='JEE_Main_2027_High_Chance_900_Tag_Bank.xlsx', book=bk['_id'])
    check('the other book was not touched', await DB.tejas_hc_items.find({'import_id': {'$ne': bk['_id']}, 'subject': 'Physics'},
                                                                        {'_id': 0, 'chapter': 1, 'tag': 1, 'score': 1}).to_list(10) == small_before)
    items = await DB.tejas_hc_items.find({'import_id': bk['_id']}).to_list(400)
    check('after Lagao: all 300 have an official chapter, a topic, a 0-100 score and a level', r.status_code == 200 and len(items) == 300
          and all(i['chapter'] and i['tag'] and i['score'] is not None and i['level'] for i in items), sum(1 for i in items if not i['chapter']))
    print('REAL LEVELS', {k: sum(i['level'] == k for i in items) for k in ('easy', 'medium', 'hard', 'extremely_hard')}, flush=True)


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())

    async def no_ai(*a, **k):
        raise AssertionError('no AI here')
    R.ASK[0] = no_ai
    await structure.seed()
    own, _ = await mkstaff('owner', 'hc324t')
    stu = client()
    await stu.post('/api/auth/phone/signup', json={'phone': '95' + str(uuid.uuid4().int)[:8], 'pin': '4826', 'confirm_pin': '4826'})
    await small(own, stu)
    await real(own)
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
            kept.write(f'{H.TEST_DB} hc_tagbank324 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
