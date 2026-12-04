"""TEST-ONLY iteration 324 (new Phase 1 acceptance): the owner's real High Chance Physics PDF (502 pages) through "Machine se kaato"
end to end. Isolated test DB (kept), storage in memory, no AI. Needs /root/hc/physics.pdf (the owner's upload, downloaded for this check).
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_label_real324.py
"""
import asyncio
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, RESULTS, check, client, drain, mkstaff, upload  # noqa: E402
from tejas import hc_ai_read as R  # noqa: E402
from tejas import structure  # noqa: E402

DB = H.TDB
ADMIN = '/api/admin/high-chance/jee-main'
PDF = Path('/root/hc/physics.pdf')


def J(r):
    try:
        return r.json() or {}
    except Exception:  # noqa: BLE001
        return {}


async def no_ai(*a, **k):
    raise AssertionError('AI must not be called for "Machine se kaato"')


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    R.ASK[0] = no_ai
    await structure.seed()
    own, _ = await mkstaff('owner', 'hc324r')
    t0 = time.time()
    b = await upload(own, PDF.read_bytes(), 'TEST_HC JEE_Main_2027_High_Chance_300_Physics', section_id='jee-main:mocks', high_chance='Physics',
                     hc_whole=True, hc_reader='machine')
    await own.post(f"/api/admin/books/{b['id']}/complete")
    print('uploaded', round(time.time() - t0, 1), 's', flush=True)
    bk = None
    for _ in range(900):
        await drain(100000)
        bk = await DB.tejas_books.find_one({'_id': b['id']})
        if bk['state'] in ('published', 'failed'):
            break
        await asyncio.sleep(.5)
    p = bk['payload']
    print('STATE', bk['state'], p.get('message'), round(time.time() - t0, 1), 's', flush=True)
    card = p.get('hc_card') or {}
    print('CARD', card, flush=True)
    check('real book: 300 sawaal (240 MCQ + 60 numerical), 300 key, 300 solution',
          (card.get('questions'), card.get('mcq'), card.get('integer'), card.get('keys'), card.get('solutions')) == (300, 240, 60, 300, 300), card)
    check('real book pages: questions 3-157, key 158-169, solutions 170-469, index 470-502',
          card.get('where') == {'question': [[3, 157]], 'key': [[158, 169]], 'solution': [[170, 469]], 'index': [[470, 502]]}, card.get('where'))
    check('the book is done, no AI page read', bk['state'] == 'published' and await DB.tejas_hc_pages.count_documents({'book_id': b['id']}) == 0, bk['state'])
    items = await DB.tejas_hc_items.find({'import_id': b['id']}).sort('position', 1).to_list(400)
    held = await DB.tejas_hc_held.find({'book_id': b['id']}).to_list(400)
    print('HELD', [(h.get('label'), h['why']) for h in held][:20], flush=True)
    labels = [i.get('source_label') for i in items]
    check('all 300 in the Physics list, PHY-001..PHY-300 in book order, none held', labels == [f'PHY-{n:03d}' for n in range(1, 301)] and not held,
          (len(items), len(held), labels[:3], labels[-3:]))
    qs = [i['question'] for i in items]
    check('every question has an answer of its own kind (240 A-D, 60 numbers)', sum(bool(x['type'] == 'mcq' and x['answer'] and x['answer'] in 'ABCD') for x in qs) == 240
          and sum(x['type'] == 'integer' and bool(x['answer']) for x in qs) == 60)
    check('every MCQ has its 4 options', all(len(x['options']) == 4 and all(v for v in (x['options'].values() if isinstance(x['options'], dict) else x['options']))
                                             for x in qs if x['type'] == 'mcq'))
    check('every question has its question picture and its solution picture', all(x['q_refs'] and x['s_refs'] for x in qs),
          sum(1 for x in qs if not (x['q_refs'] and x['s_refs'])))
    chapters = [i['chapter'] for i in items]
    print('CHAPTERS', sum(bool(c) for c in chapters), 'without', [i['source_label'] for i in items if not i['chapter']][:40], flush=True)
    official = {name for _, name, _ in __import__('tejas.hc_syllabus', fromlist=['UNITS']).UNITS['Physics']}
    check('chapters: 265 printed in the book, each an official NTA unit; the 35 others left empty, said in the message',
          sum(bool(c) for c in chapters) == 265 and all(c in official for c in chapters if c) and '35 ka chapter kitaab mein nahi chhapa' in p['message'],
          sorted({c for c in chapters if c and c not in official}))
    fids = {r['file_id'] for x in qs for r in x['q_refs'] + x['s_refs']}
    check('pictures are private crops of the original pages', await DB.tejas_files.count_documents({'id': {'$in': list(fids)}, 'kind': 'rendered_png',
                                                                                                     'book_import_id': b['id']}) == len(fids), len(fids))
    r = await own.put(ADMIN + '/settings', json={'open': {'Physics': True, 'Chemistry': False, 'Mathematics': False}, 'expected_revision': J(await own.get(ADMIN))['revision']})
    stu = client()
    await stu.post('/api/auth/phone/signup', json={'phone': '95' + str(uuid.uuid4().int)[:8], 'pin': '4826', 'confirm_pin': '4826'})
    r = await stu.post('/api/high-chance/papers', json={'exam': 'jee-main', 'request_key': 'TESTr324' + uuid.uuid4().hex[:6], 'mode': 'random',
                                                       'counts': {'Physics': 25, 'Chemistry': 0, 'Mathematics': 0}})
    pid = J(r).get('set_id')
    st = await stu.post(f'/api/sets/{pid}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    check('a student makes a 25-question Physics mock from this book and starts it', r.status_code == 200 and st.status_code == 200
          and len(J(st).get('questions', [])) == 25, (r.text[:150], st.text[:150]))
    print('SAMPLE', [(x['source_label'], x['type'], x['answer'], x['options'] if x['type'] == 'mcq' else '', x.get('text', '')[:90]) for x in qs[:2] + qs[80:81]], flush=True)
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
            kept.write(f'{H.TEST_DB} hc_label_real324 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
