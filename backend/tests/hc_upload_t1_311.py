"""TEST-ONLY T1 iteration 311 (Pocket 6, adversarial): High Chance's own PDF through the main machine.
Gaps not in hc_upload311: remaining validation fields (paper, competitive, closes_at, replace_ids, other exam), student/non-owner create,
Mathematics/Chemistry mock-wise destinations, a held mock in fix[] that publishes by itself after the fix (auto_publish), privacy of the
private test on other student routes, withdrawn HC test not offered. Isolated test DB (kept), storage in memory, no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_upload_t1_311.py
"""
import asyncio
import time
import uuid
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, RESULTS, build_pdf, check, client, complete, drain, mkstaff, q3, upload  # noqa: E402
from tejas import structure  # noqa: E402
from hc_upload311 import J, create, page, ADMIN  # noqa: E402

DB = H.TDB


async def settle(bid, want_all_set=True, rounds=20):
    ms = []
    for _ in range(rounds):
        await drain(100000)
        ms = await DB.tejas_book_mocks.find({'book_id': bid}).sort('order', 1).to_list(20)
        if ms and all(m['state'] in ('published', 'held', 'scheduled') for m in ms):
            break
        await asyncio.sleep(0.5)
    return ms


# Validation of the remaining refused fields
async def validation(own, stu):
    raw = build_pdf([{'n': 1, 'qs': q3('TV1'), 'keys': [(1, 'B'), (2, 'B'), (3, 'C')]}])
    before = await DB.tejas_books.count_documents({})
    cases = {'paper': dict(paper={'date': '2025-01-22', 'shift': 1}), 'competitive': dict(competitive=True),
             'closes_at': dict(closes_at=time.time() + 99999), 'replace_ids': dict(replace_ids=['x1']),
             'lowercase subject': dict(high_chance='physics'), 'other exam mocks': dict(section_id='jee-advanced:mocks')}
    codes = {}
    for k, extra in cases.items():
        body = {'section_id': 'jee-main:mocks', 'high_chance': 'Physics', **extra}
        codes[k] = (await create(own, raw, **body)).status_code
    check('validation: paper/competitive/closes_at/replace_ids/lowercase/other exam -> 422', all(v == 422 for v in codes.values()), codes)
    check('validation: no book row from refused uploads', await DB.tejas_books.count_documents({}) == before, await DB.tejas_books.count_documents({}))
    r = await create(stu, raw, section_id='jee-main:mocks', high_chance='Physics')
    check('student cannot create a High Chance upload (401/403)', r.status_code in (401, 403), r.status_code)


# Maths + Chemistry mock-wise destinations; chapter-wise forced subject
async def destinations(own):
    raw = build_pdf([{'n': 1, 'qs': q3('TD1'), 'keys': [(1, 'B'), (2, 'B'), (3, 'C')]}])
    m = J(await create(own, raw, section_id='jee-main:mocks', high_chance='Mathematics', subject='Physics'))
    row = await DB.tejas_books.find_one({'_id': m.get('id')}) or {}
    d = (row.get('payload') or {}).get('destination') or {}
    check('Maths mock-wise: section high-chance:mathematics:mocks, name High Chance · <short>', d.get('section_id') == 'high-chance:mathematics:mocks'
          and d.get('section_name', '').startswith('High Chance · ') and d.get('high_chance') == 'Mathematics' and row['payload'].get('auto_publish') is True, d)
    c = J(await create(own, raw, section_id='jee-main:chapters', high_chance='Chemistry', subject='Physics'))
    row = await DB.tejas_books.find_one({'_id': c.get('id')}) or {}
    p = row.get('payload') or {}
    check('Chemistry chapter-wise forces subject Chemistry (ignores asked Physics)', p.get('subject') == 'Chemistry' and p.get('chapters') is True
          and p['destination']['section_id'] == 'high-chance:chemistry:chapters', (p.get('subject'), p.get('destination', {}).get('section_id')))
    check('three uploads of one PDF (Maths mocks / Chem chapters) are separate rows', m.get('id') != c.get('id'), (m.get('id'), c.get('id')))


# Held mock waits in fix[] and publishes by itself after the fix
async def held_then_fix(own, stu, owner_email):
    mocks = [{'n': 1, 'qs': q3('TH1'), 'keys': [(1, 'B'), (2, 'B'), (3, 'C')]},
             {'n': 2, 'qs': q3('TH2'), 'keys': [(1, 'B'), (2, 'B'), (2, 'A'), (3, 'C')]}]
    b = await upload(own, build_pdf(mocks), 'TEST_T1 HC held', section_id='jee-main:mocks', high_chance='Physics')
    await complete(own, b['id'])
    ms = await settle(b['id'])
    st = {m['label']: m['state'] for m in ms}
    check('held: clean mock published, conflicting mock held', sorted(st.values()) == ['held', 'published'], st)
    s, d = await page(own, 'Physics')
    bk = next((x for x in s['books'] if x['id'] == b['id']), {})
    held = next((m for m in ms if m['state'] == 'held'), None)
    check('owner page: book shows held 1 with fix[] naming the held mock id', bk.get('held') == 1 and held and [f['id'] for f in bk.get('fix', [])] == [held['_id']], bk)
    if not held:
        return
    q2 = next((q for q in held['questions'] if q.get('original_number') == 2), None)
    r = await own.post(f"/api/admin/books/{b['id']}/mocks/{held['_id']}/fix", json={'revision': held['revision'], 'question_id': q2['id'], 'response_type': 'mcq',
                                                                                  'option_labels': ['A', 'B', 'C', 'D'], 'answer': 'B', 'complete': True})
    check('fix the held question (200)', r.status_code == 200, (r.status_code, r.text[:200]))
    ms = await settle(b['id'])
    h2 = next(m for m in ms if m['_id'] == held['_id'])
    check('after fix the held mock publishes by itself (auto_publish)', h2['state'] == 'published' and h2.get('set_id'), (h2['state'], h2.get('issues', [])[:2]))
    sets = await DB.tejas_sets.find({'book_import_id': b['id'], 'status': 'published'}).to_list(10)
    check('after fix both tests private HC (qa_only, restricted, owner only, no section)', len(sets) == 2 and all(
        x.get('high_chance_upload') == 'Physics' and x.get('qa_only') and x.get('audience') == 'restricted' and x.get('allowed_emails') == [owner_email]
        and not x.get('catalog_section_id') and not x.get('competition') for x in sets), [(x.get('high_chance_upload'), x.get('audience')) for x in sets])
    s, d = await page(own, 'Physics')
    bk = next((x for x in s['books'] if x['id'] == b['id']), {})
    check('owner page after fix: made 2, held 0, fix []', bk.get('made') == 2 and bk.get('held') == 0 and bk.get('fix') == [], bk)
    return sets, d['revision']


# Privacy on other student routes
async def privacy(own, stu, sets):
    sid = sets[0]['id']
    paths = [f'/api/my/sets/{sid}', f'/api/sets/{sid}', f'/api/sets/{sid}/leaderboard', f'/api/papers/{sid}']
    out = {}
    for p in paths:
        r = await stu.get(p)
        out[p] = r.status_code
        if r.status_code == 200:
            check(f'student route {p} leaks no questions', 'TH1' not in r.text and 'TH2' not in r.text, r.text[:200])
    check('student: HC test routes give no 200 with paper', all(v != 200 for k, v in out.items() if '/my/sets/' in k or k.endswith(sid)), out)
    print('PRIVACY CODES', out, flush=True)
    for path in ('/api/my/tests', '/api/attempts', '/api/exam-navigation/jee-main/history'):
        r = await stu.get(path)
        check(f'student {path} does not mention HC test', sid not in r.text, (r.status_code, r.text[:150]))
    nav = await stu.get('/api/exam-navigation/jee-main')
    check('student exam navigation does not list HC test', sid not in nav.text, (nav.status_code, nav.text[:120]))
    lib = await own.get('/api/admin/library')
    check('Library call unaffected (not 500)', lib.status_code < 500, lib.status_code)


# Withdrawn HC test not offered / not joinable; owner can still preview-start
async def withdrawn(own, sets, rev):
    sid = sets[1]['id']
    r = await own.post(f'/api/sets/{sid}/start', json={'preview': False, 'start_key': 'k311t1-' + uuid.uuid4().hex[:10]})
    check('owner can open/start his own private HC test', r.status_code == 200, (r.status_code, r.text[:200]))
    await DB.tejas_sets.update_one({'id': sid}, {'$set': {'status': 'withdrawn'}})
    s, d = await page(own, 'Physics')
    check('withdrawn HC test is not offered', sid not in [x['id'] for x in s['tests']], [x['id'] for x in s['tests']])
    r = await own.post(f'{ADMIN}/Physics/add-test', json={'set_id': sid, 'expected_revision': d['revision']})
    check('withdrawn HC test cannot join (404)', r.status_code == 404, r.status_code)
    r = await own.post(f'{ADMIN}/Physics/add-test', json={'set_id': sets[0]['id'], 'expected_revision': d['revision'] + 5})
    check('stale revision on add-test -> 409', r.status_code == 409, r.status_code)
    if r.status_code == 200:
        return
    st = await own.get('/api/attempts')
    check('owner attempts list still 200', st.status_code == 200, st.status_code)


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    await structure.seed()
    own, own_id = await mkstaff('owner', 't1hc311')
    owner_email = (await DB.tejas_users.find_one({'id': own_id}))['email']
    stu = client(); r = await stu.post('/api/auth/phone/signup', json={'phone': '96' + str(uuid.uuid4().int)[:8], 'pin': '4826', 'confirm_pin': '4826'})
    check('student signup (isolated)', r.status_code == 200, r.text[:150])
    await validation(own, stu)
    await destinations(own)
    got = await held_then_fix(own, stu, owner_email)
    if got:
        sets, rev = got
        await privacy(own, stu, sets)
        await withdrawn(own, sets, rev)
    fx = await own.get('/api/admin/master/fix')
    check('GET /api/admin/master/fix 200 with HC books present', fx.status_code == 200, fx.status_code)
    mt = await own.get('/api/admin/master/types/jee-main:mocks/mocks')
    check('JEE Main mocks type does not show HC tests', mt.status_code == 200 and 'TEST_T1 HC held' not in mt.text, (mt.status_code, mt.text[:150]))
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
            kept.write(f'{H.TEST_DB} hc_upload_t1_311 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
