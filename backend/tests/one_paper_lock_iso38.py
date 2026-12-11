"""TEST-ONLY Phase 38 S2 (JRN-305 follow-up): the NEET 2027 one-paper rule is a database lock. Papers sent at the same moment (Write and PDF
upload together) → exactly one gets in; the lock alone holds when the first check is skipped; an archived paper frees the section for one
new paper. Disposable DB; storage mocked; no AI.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/one_paper_lock_iso38.py   (drops only its own disposable database)
"""
import asyncio, os, sys
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS, drain  # noqa: E402
from tejas import structure, attempt_papers  # noqa: E402

DB, SEC = H.TDB, 'neet-ug:neet-2027'


def write(own, n):
    return own.post(f'/api/admin/master/types/{SEC}/written', json={'title': f'TEST 2027 paper {n}', 'exam_date': f'2027-05-{n + 1:02d}', 'shift': 1, 'origin': 'memory'})


def upload(own, n):
    return own.post('/api/admin/books', json={'filename': f'p{n}.pdf', 'title': f'TEST 2027 upload {n}', 'sha256': f'{n:x}' * 64 if n < 16 else 'a' * 64, 'size': 1000,
                                              'rights_confirmed': True, 'section_id': SEC, 'paper': {'date': f'2027-06-{n + 1:02d}', 'shift': 1, 'origin': 'memory'}})


async def papers():
    return (await DB.tejas_sets.count_documents({'catalog_section_id': SEC, 'archived': {'$ne': True}})
            + await DB.tejas_books.count_documents({'payload.destination.section_id': SEC, 'removed': False, 'archived': {'$ne': True}}))


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own38l')
    rs = await asyncio.gather(*[write(own, n) for n in range(1, 7)])
    codes = sorted(r.status_code for r in rs)
    check('S2 six papers written at the same moment: exactly one gets in, five are refused (409)', codes == [200] + [409] * 5 and await papers() == 1, (codes, await papers()))
    win = next(r.json()['id'] for r in rs if r.status_code == 200)
    row = await DB.tejas_one_paper.find_one({'_id': SEC})
    check('S2 the lock row names the paper that got in', row and row['holder'] == win, row)
    # the lock alone: skip the first check (the race window) — the database still refuses
    real = attempt_papers.taken_by_paper

    async def skip(_sid):
        return None
    attempt_papers.taken_by_paper = skip
    try:
        r = await write(own, 8)
        b = await upload(own, 9)
    finally:
        attempt_papers.taken_by_paper = real
    check('S2 with the first check skipped, the database lock alone refuses a second paper (Write and PDF upload, 409)', r.status_code == b.status_code == 409 and await papers() == 1,
          (r.status_code, b.status_code, r.text[:120]))
    # free the section: the paper goes to the Library (archived) → one new paper may take it, the rest are refused
    sr = await own.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': win}], 'to': 'library'}); await drain(100)
    check('the paper goes to the Library (archived)', sr.status_code == 200 and (await DB.tejas_sets.find_one({'id': win}) or {}).get('archived') is True, (sr.status_code, sr.text[:160]))
    r = await write(own, 9)
    check('S2 a fresh holder (still being saved, under 2 minutes) is never taken over: refused (409)', r.status_code == 409, r.status_code)
    await DB.tejas_one_paper.update_many({}, {'$inc': {'at': -300}})   # 5 minutes later
    rs = await asyncio.gather(*[write(own, n) for n in range(10, 13)], *[upload(own, n) for n in range(13, 16)])
    codes = sorted(r.status_code for r in rs)
    check('S2 after it is archived: of 3 written + 3 uploads sent together, exactly one takes the section', codes.count(200) == 1 and codes.count(409) == 5 and await papers() == 1, (codes, await papers()))
    row2 = await DB.tejas_one_paper.find_one({'_id': SEC})
    check('S2 the lock moved to the new paper (compare-and-set)', row2['holder'] != win and await attempt_papers.holder_alive(row2['holder']), row2)
    # Library restore of a book upload goes through the same lock (iteration 398): a PDF upload holds it, goes to the Library, a written paper
    # takes the section, then restoring the upload is refused and the section still has one paper
    h = row2['holder']
    if await DB.tejas_sets.find_one({'id': h}):
        await own.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': h}], 'to': 'library'}); await drain(100)
    else:
        await own.post(f"/api/admin/master/uploads/book/{(await DB.tejas_books.find_one({'payload.destination.one_paper_lock': h}))['_id']}/dismiss")
    await DB.tejas_one_paper.update_many({}, {'$inc': {'at': -300}})
    u = await upload(own, 20); bid = (u.json().get('data') or u.json()).get('id') if u.status_code == 200 else None
    check('a PDF upload takes the freed section', u.status_code == 200 and bid, (u.status_code, u.text[:160]))
    d = await own.post(f'/api/admin/master/uploads/book/{bid}/dismiss'); await DB.tejas_one_paper.update_many({}, {'$inc': {'at': -300}})
    w = await write(own, 21)
    check('the upload goes to the Library and a written paper takes the section', d.status_code == 200 and w.status_code == 200, (d.status_code, w.status_code, w.text[:160]))
    r = await own.post('/api/admin/library/restore', json={'uploads': [{'kind': 'book', 'id': bid}]})
    check('restoring the upload while the written paper holds the section is refused (409); still one paper', r.status_code == 409 and await papers() == 1
          and (await DB.tejas_books.find_one({'_id': bid}) or {}).get('archived') is True, (r.status_code, r.text[:160], await papers()))


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
