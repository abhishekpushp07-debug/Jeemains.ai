"""TEST-ONLY iteration 308: High chance takes its questions from tests the main upload machine (Library) built.
SUPERSEDED (1 Dec, Pocket 6, owner's choice): High Chance now lists and joins only tests made from its own PDFs (tests/hc_upload311.py);
the "any machine-built JEE Main test" checks below describe the old behaviour on purpose and are expected to fail now.
A machine-built JEE Main test (book_import_id) lists per subject, "List mein jodo" adds its questions once each, stale revision,
other exams and hand-made tests refused; the old upload door still adds (shared code path). Isolated test DB, storage in memory.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_machine308.py
"""
import asyncio
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import RESULTS, H, T, check, staff, student
from high_chance_iso277 import (
    ADMIN,
    listing,
    opened,
    page,
    paper,
    pdfs,
    ready,
    rnd,
    subj,
    upload,
)
from levels_iso271 import no_ai

from tejas import choice, structure
from tejas import high_chance as HC
from tejas import matched_ai as A


async def made_upload(own):
    q, s = pdfs('Physics', 'TEST_M308', 4)
    r = await upload(own, 'Physics', {'questions': ('TEST_q.pdf', q, 'application/pdf'), 'solutions': ('TEST_s.pdf', s, 'application/pdf')}, 'pdf')
    v = await ready(own, r.json()['id'])
    check('setup: a 4-question Physics upload is ready', v.get('status') == 'ready', v.get('status'))
    return await T.tejas_imports.find_one({'id': v['id']}, {'_id': 0})


async def machine_sets(imp):
    qs = imp['questions']
    base = {'status': 'draft', 'created_at': time.time(), 'rules': {}, 'test_kind': 'mock'}
    mine = [{**q, 'subject': 'Physics'} for q in qs] + [{**q, 'id': q['id'] + 'c', 'subject': 'Chemistry'} for q in qs[:2]]
    await T.tejas_sets.insert_many([
        {**base, 'id': 'TEST_set308', 'title': 'TEST Machine Mock 01', 'book_import_id': 'TEST_book308', 'exam': 'JEE Main', 'questions': mine},
        {**base, 'id': 'TEST_set308x', 'title': 'TEST hand-made', 'exam': 'JEE Main', 'questions': mine},
        {**base, 'id': 'TEST_set308b', 'title': 'TEST BITSAT machine', 'book_import_id': 'TEST_book308b', 'exam': 'BITSAT', 'questions': mine}])


def add(own, subject, sid, rev):
    return own.post(f'{ADMIN}/{subject}/add-test', json={'set_id': sid, 'expected_revision': rev})


async def lists(own):
    p, c, m = await subj(own, 'Physics'), await subj(own, 'Chemistry'), await subj(own, 'Mathematics')
    ids = [t['id'] for t in p['tests']]
    check('machine tests: Physics lists the machine JEE Main test (4 sawaal, 0 added), not the hand-made or BITSAT one',
          ids == ['TEST_set308'] and p['tests'][0]['count'] == 4 and p['tests'][0]['added'] == 0 and p['tests'][0]['status'] == 'draft', p['tests'])
    check('machine tests: Chemistry sees 2 of its own; Mathematics none', [(t['id'], t['count']) for t in c['tests']] == [('TEST_set308', 2)] and m['tests'] == [],
          (c['tests'], m['tests']))


async def adding(own):
    rev = (await page(own))['revision']
    r = await add(own, 'Physics', 'TEST_set308', rev)
    rows = await T.tejas_hc_items.find({'subject': 'Physics', 'import_id': 'TEST_set308'}).to_list(None)
    check('List mein jodo: 4 Physics questions join, from the machine test, in its order', r.status_code == 200 and len(rows) == 4
          and all(x['import_title'] == 'TEST Machine Mock 01' and x['question']['subject'] == 'Physics' for x in rows)
          and [x['position'] for x in sorted(rows, key=lambda x: x['source_number'])] == [1, 2, 3, 4], (r.status_code, r.text[:200]))
    p = next(s for s in r.json()['subjects'] if s['name'] == 'Physics')
    check('page after: the test shows 4 added and the list holds 4', p['tests'][0]['added'] == 4 and len(p['items']) == 4, p['tests'])
    again = await add(own, 'Physics', 'TEST_set308', r.json()['revision'])
    check('pressing again adds nothing twice', again.status_code == 200 and again.json()['message'].startswith('0 sawaal')
          and await T.tejas_hc_items.count_documents({'subject': 'Physics'}) == 4, again.text[:200])
    stale = await add(own, 'Chemistry', 'TEST_set308', rev)
    check('stale revision refused (409), nothing added', stale.status_code == 409 and await T.tejas_hc_items.count_documents({'subject': 'Chemistry'}) == 0, stale.status_code)
    rev = (await page(own))['revision']
    codes = [(await add(own, 'Physics', s, rev)).status_code for s in ('TEST_set308x', 'TEST_set308b', 'TEST_nope')]
    none = await add(own, 'Mathematics', 'TEST_set308', rev)
    check('hand-made, BITSAT and unknown tests 404; a test without that subject 409', codes == [404, 404, 404] and none.status_code == 409, (codes, none.status_code))
    ch = await add(own, 'Chemistry', 'TEST_set308', rev)
    check('Chemistry: only its 2 questions join', ch.status_code == 200 and await T.tejas_hc_items.count_documents({'subject': 'Chemistry'}) == 2, ch.text[:200])
    acts = await T.tejas_audits.distinct('action')
    check('audit written for the machine test', await T.tejas_audits.count_documents({'action': 'High chance list: machine test added'}) == 3, acts)


async def old_door(own, imp):
    rev = (await page(own))['revision']
    r = await own.post(f'{ADMIN}/Physics/add', json={'import_id': imp['id'], 'expected_revision': rev})
    n = await T.tejas_hc_items.count_documents({'subject': 'Physics', 'import_id': imp['id']})
    pos = sorted([x['position'] async for x in T.tejas_hc_items.find({'import_id': imp['id']})])
    check('old upload door unchanged: its 4 join after the machine ones (positions 5..8)', r.status_code == 200 and n == 4
          and await T.tejas_audits.count_documents({'action': 'High chance list: upload added'}) == 1 and pos == [5, 6, 7, 8], (r.text[:200], pos))


async def student_side(own, riya):
    await opened(own, P=True)
    lst = (await listing(riya, 'Physics')).json()['items']
    p = await paper(await rnd(riya, 3, 0, 0))
    srcs = {x['import_id'] async for x in T.tejas_hc_items.find({'id': {'$in': [i['hc_id'] for i in p['items']]}})}
    check('student: Physics list shows 8; a 3-question mock is made from the list', len(lst) == 8 and len(p['items']) == 3 and srcs, (len(lst), srcs))


async def main():
    assert not H.leftover_real_handles()
    A.call_model = no_ai
    choice.reset()
    HC.forget()
    await structure.seed()
    own, riya = await staff('owner'), await student('9811130801')
    imp = await made_upload(own)
    await machine_sets(imp)
    await lists(own)
    await adding(own)
    await old_door(own, imp)
    await student_side(own, riya)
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
            kept.write(f'{H.TEST_DB} hc_machine308 {int(time.time())}\n')
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
