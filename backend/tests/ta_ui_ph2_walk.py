"""TEST-ONLY walk (testing agent, iteration 348): Phase 2 offline sheet preview statuses, student/parent views at 340 px, tabs follow
switches. Run: cd /app/backend && BRIDGE_PHONES=5 BRIDGE_EXTRA=offline_bridge_seed bash tests/runners/institute_ui.sh ta_ui_ph2_walk"""
import asyncio, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import httpx  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, open_dev as open_base, shot  # noqa: E402
from ta_ph2_bridge_api import C, D, phone, me, csv_bytes, day  # noqa: E402

IID, SID, MB = B['iid'], B['sid'], B['batch']
I = f'/api/institutes/{IID}'
OF = f'{BASE}/institute/{IID}/offline'
SHEET = {}


async def open_dev(pw, name):
    br, ctx, page = await open_base(pw, name)

    async def upload(route):
        req = route.request
        hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer', 'content-type', 'content-length')}
        hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
        resp = await ctx.request.post(req.url.replace(BASE, K.API), headers=hd, multipart={'file': {'name': 'filled.csv', 'mimeType': 'text/csv', 'buffer': SHEET['raw']}})
        await route.fulfill(response=resp)
    await page.route(re.compile(r'.*/api/institutes/[0-9a-f-]{36}/offline/[0-9a-f-]{36}/sheet$'), upload)
    return br, ctx, page


async def txt(page, tid):
    return ' '.join((await page.get_by_test_id(tid).inner_text()).split())


async def main():
    ph = B['phones']
    own, teach, kid, kid3, mum = [await phone(p) for p in ph[:5]]
    sa = C(); await sa.post('/api/auth/login', json={'email': B['owner']['email'], 'password': B['owner']['password']})
    await sa.put('/api/admin/institutes/parts', json={'part': 'parents', 'on': True})
    setup = D(await own.get(I + '/setup'))
    mcode = next(b['code'] for b in setup['batches'] if b['id'] == MB)
    await kid3.post('/api/institutes/join', json={'code': mcode}); await kid3.put('/api/profile/display-name', json={'name': 'TEST Neha Gupta'})
    sid3 = await me(kid3)
    code = D(await own.post(f'{I}/parents/students/{SID}/code')).get('code')
    r = await mum.post('/api/institutes/parents/claim', json={'code': code}); say('API: parent linked', r.status_code == 200, r.text[:200])
    r = await teach.post(I + '/offline', json={'title': 'TEST_Weekly OMR', 'held_on': day(-1), 'batch_ids': [MB],
                                               'subjects': [{'name': 'Physics', 'max': 50}, {'name': 'Chemistry', 'max': 50}]})
    tid = D(r)['item']['id']; say('API: offline test added', r.status_code == 200, r.text[:200])
    SHEET['raw'] = csv_bytes([['Student ID', 'Name', 'Physics', 'Chemistry', 'Absent'], [SID[:8], '', 40, 35, ''], [SID[:8], '', 1, 1, ''],
                              ['zzzz9999', 'Ghost', 5, 5, ''], ['', 'TEST Neha Gupta', 'AB', 'AB', '']])
    async with async_playwright() as pw:
        # teacher at 340 px: read the filled sheet, preview statuses, save, publish
        br, ctx, page = await open_dev(pw, 'chromium_340')
        try:
            await K.sign_in(page, ph[1])
            await page.goto(f'{OF}?item={tid}', wait_until='domcontentloaded'); await page.get_by_test_id('of-students').wait_for(timeout=20000)
            say('340: homework tab hidden while its switch is Off', await page.get_by_test_id('institute-tab-homework').count() == 0)
            await page.get_by_test_id('of-sheet-input').set_input_files(files=[{'name': 'filled.csv', 'mimeType': 'text/csv', 'buffer': SHEET['raw']}])
            await page.get_by_test_id('of-sheet-dialog').wait_for(timeout=15000); await page.wait_for_timeout(500)
            st = {n: await txt(page, f'of-sheet-status-{n}') for n in (2, 3, 4, 5) if await page.get_by_test_id(f'of-sheet-status-{n}').count()}
            print('statuses', st)
            say('preview row 2 Ready, 3 repeat, 4 not found, 5 absent', st.get(2) == 'Ready' and 'same student twice' in st.get(3, '').lower()
                and 'no such student' in st.get(4, '').lower() and ('absent' in st.get(5, '').lower() or 'absent' in (await txt(page, 'of-sheet-row-5')).lower()), st)
            await no_sideways(page, '340 sheet dialog'); await shot(page, 'ta348_sheet_340')
            bx = await page.get_by_test_id('of-sheet-dialog').bounding_box()
            say('340: sheet dialog fits the screen width', bx and bx['x'] >= 0 and bx['x'] + bx['width'] <= 341, bx)
            say('save button says 2 rows', 'Save 2 rows' in await txt(page, 'of-sheet-save'), await txt(page, 'of-sheet-save'))
            await page.get_by_test_id('of-sheet-save').click(); await page.get_by_test_id('of-sheet-dialog').wait_for(state='hidden', timeout=10000)
            await page.wait_for_timeout(800)
            say('saved: Riya total 75 rank 1; Neha absent ticked', await txt(page, 'of-total-' + SID) == '75' and await txt(page, 'of-rank-' + SID) == '1'
                and await page.get_by_test_id('of-absent-' + sid3).get_attribute('data-state') == 'checked')
            await page.get_by_test_id(f'of-mark-{SID}-0').fill('51'); await page.wait_for_timeout(300)
            dis = await page.get_by_test_id('of-save').is_disabled()
            if not dis:
                await page.get_by_test_id('of-save').click(); await page.wait_for_timeout(1200)
            d = D(await teach.get(f'{I}/offline/{tid}')); tot = {x['id']: x['total'] for x in d['students']}
            say('typed 51/50 is not saved', tot.get(SID) == 75, (dis, tot))
            await page.goto(f'{OF}?item={tid}', wait_until='domcontentloaded'); await page.get_by_test_id('of-publish').wait_for(timeout=20000)
            await page.get_by_test_id('of-publish').click(); await page.wait_for_timeout(1200)
            say('published', await txt(page, 'of-detail-state') == 'Published', await txt(page, 'of-detail-state'))
            K.no_errors(page, 'teacher 340')
        finally:
            await br.close()
        # student at 340: own result; staff view by URL shows no marks table
        br, ctx, page = await open_dev(pw, 'chromium_340')
        try:
            await K.sign_in(page, ph[2])
            await page.goto(OF, wait_until='domcontentloaded'); await page.get_by_test_id('of-mine-list').wait_for(timeout=20000)
            say('student: 75 / 100 and Rank 1 of 1', await txt(page, f'of-mine-list-total-{tid}') == '75 / 100' and await txt(page, f'of-mine-list-rank-{tid}') == 'Rank 1 of 1',
                (await txt(page, f'of-mine-list-total-{tid}'), await txt(page, f'of-mine-list-rank-{tid}')))
            await no_sideways(page, '340 student offline'); await shot(page, 'ta348_student_340')
            await page.goto(f'{OF}?item={tid}', wait_until='domcontentloaded'); await page.wait_for_timeout(3000)
            say('student opening staff URL sees no marks table', await page.get_by_test_id('of-students').count() == 0 and await page.get_by_test_id('of-mark-' + SID + '-0').count() == 0)
            await shot(page, 'ta348_student_staffurl')
        finally:
            await br.close()
        # parent at 340: child page shows offline result
        br, ctx, page = await open_dev(pw, 'chromium_340')
        try:
            await K.sign_in(page, ph[4])
            await page.goto(f'{BASE}/institute/parents/{IID}/{SID}', wait_until='domcontentloaded')
            await page.get_by_test_id('pc-offline').wait_for(timeout=20000)
            say('parent sees Offline tests card with 75 / 100', '75 / 100' in await txt(page, 'pc-offline'), await txt(page, 'pc-offline'))
            await no_sideways(page, '340 parent child'); await page.get_by_test_id('pc-offline').scroll_into_view_if_needed(); await shot(page, 'ta348_parent_340')
            K.no_errors(page, 'parent 340')
        finally:
            await br.close()
        # switch omr Off: Offline tab hidden
        await sa.put('/api/admin/institutes/parts', json={'part': 'omr', 'on': False}); await asyncio.sleep(16)
        br, ctx, page = await open_dev(pw, 'laptop')
        try:
            await K.sign_in(page, ph[1])
            await page.goto(f'{BASE}/institute/{IID}/work', wait_until='domcontentloaded'); await page.get_by_test_id('institute-tab-work').wait_for(timeout=20000)
            await page.wait_for_timeout(1500)
            say('omr Off: Offline tests tab hidden', await page.get_by_test_id('institute-tab-offline').count() == 0)
            say('omr Off: Work still opens, no Makeup button on the test', await page.get_by_test_id('institute-tab-work').count() == 1)
            await page.goto(f'{BASE}/institute/{IID}/work?item={B["rid"]}', wait_until='domcontentloaded'); await page.wait_for_timeout(4000)
            say('omr Off: Makeup button hidden', await page.get_by_test_id('wk-makeup').count() == 0)
        finally:
            await br.close()
    K.total()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
