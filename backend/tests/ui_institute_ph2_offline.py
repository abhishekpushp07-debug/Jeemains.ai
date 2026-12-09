"""TEST-ONLY walk: Run Your Institute Phase 2 pocket 2 (offline/OMR results, makeup tests) in real Chromium through the disposable-DB bridge.
Run: cd /app/backend && BRIDGE_EXTRA=offline_bridge_seed bash tests/runners/institute_ui.sh ui_institute_ph2_offline
Teacher adds an offline test, types marks, downloads the marks sheet, fills it and reads it back, publishes; gives the student who missed
an online test a makeup; the student sees his offline result and the makeup on Work. 340 px and Android: lists, table and dialogs fit."""
import asyncio, io, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from openpyxl import load_workbook  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, open_dev as open_base, shot  # noqa: E402
from ui_institute_p2 import toast  # noqa: E402

IID, SID, RID = B['iid'], B['sid'], B['rid']
OF, WORK = f'{BASE}/institute/{IID}/offline', f'{BASE}/institute/{IID}/work'
TMP = Path('/tmp/of_walk'); TMP.mkdir(exist_ok=True)


async def open_dev(pw, name):
    """The kit's browser, plus the marks-sheet upload forwarded byte-for-byte (Chromium does not hand a file part's bytes to a route)."""
    br, ctx, page = await open_base(pw, name)

    async def upload(route):
        req = route.request
        hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer', 'content-type', 'content-length')}
        hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
        resp = await ctx.request.post(req.url.replace(BASE, K.API), headers=hd, multipart={
            'file': {'name': 'filled.xlsx', 'mimeType': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'buffer': (TMP / 'filled.xlsx').read_bytes()}})
        await route.fulfill(response=resp)
    await page.route(re.compile(r'.*/api/institutes/[0-9a-f-]{36}/offline/[0-9a-f-]{36}/sheet$'), upload)
    return br, ctx, page


async def words(page, tid):
    return ' '.join((await page.get_by_test_id(tid).inner_text()).split())


async def teacher_adds(page):
    await page.goto(OF, wait_until='domcontentloaded'); await page.get_by_test_id('of-page').wait_for(timeout=20000)
    say('teacher: Offline tests tab, nothing yet', await page.get_by_test_id('institute-tab-offline').count() == 1 and await page.get_by_test_id('of-empty').count() == 1)
    await page.get_by_test_id('of-add').click(); await page.get_by_test_id('of-add-dialog').wait_for(timeout=10000)
    say('Add stays off until a title and a batch are given', await page.get_by_test_id('of-add-save').is_disabled())
    await page.get_by_test_id('of-title').fill('Unit test 3 (OMR)'); await page.get_by_test_id('of-batch-' + B['batch']).click()
    await page.get_by_test_id('of-sub-remove-2').click()
    say('Maths removed: two subjects left', await page.locator('[data-testid^="of-sub-name-"]').count() == 2)
    await page.get_by_test_id('of-add-save').click(); await toast(page, 'Unit test 3 (OMR) added. Now fill its marks.')
    await page.get_by_test_id('of-students').wait_for(timeout=15000)
    say('the test opens: Not published, the student listed', await words(page, 'of-detail-state') == 'Not published' and await page.get_by_test_id('of-student-' + SID).count() == 1)
    await page.get_by_test_id(f'of-mark-{SID}-0').fill('72'); await page.get_by_test_id(f'of-mark-{SID}-1').fill('65')
    say('the save bar shows 1 changed', '1 changed' in await words(page, 'of-savebar'))
    await page.get_by_test_id('of-save').click(); await toast(page, 'Marks saved for 1 student.')
    await page.wait_for_timeout(600)
    say('typed marks saved: total 137, rank 1', await words(page, 'of-total-' + SID) == '137' and await words(page, 'of-rank-' + SID) == '1')
    async with page.expect_download() as dl:
        await page.get_by_test_id('of-template').click()
    path = TMP / 'marks.xlsx'; await (await dl.value).save_as(path)
    wb = load_workbook(path); ws = wb.active; head = [c.value for c in ws[1]]
    say("the marks sheet: Student ID, the student's 72 and 65, no phone column for a teacher",
        head[0] == 'Student ID' and 'Phone' not in head and [c.value for c in ws[2]][3:5] == [72, 65], (head, [c.value for c in ws[2]]))
    ws.cell(row=2, column=4, value=80); ws.cell(row=2, column=5, value=70)
    buf = io.BytesIO(); wb.save(buf); (TMP / 'filled.xlsx').write_bytes(buf.getvalue())
    await page.get_by_test_id('of-sheet-input').set_input_files(str(TMP / 'filled.xlsx'))
    await page.get_by_test_id('of-sheet-dialog').wait_for(timeout=15000)
    say('the filled sheet is checked: row 2 Ready, 80 + 70, nothing saved yet', await words(page, 'of-sheet-status-2') == 'Ready' and '80 + 70' in await words(page, 'of-sheet-row-2'))
    await shot(page, 'ph2of_01_sheet')
    await page.get_by_test_id('of-sheet-save').click(); await toast(page, 'Marks saved for 1 student.')
    await page.get_by_test_id('of-sheet-dialog').wait_for(state='hidden', timeout=10000); await page.wait_for_timeout(600)
    say('the sheet replaced the marks: total 150', await words(page, 'of-total-' + SID) == '150')
    await page.get_by_test_id('of-publish').click(); await toast(page, 'Published.')
    await page.wait_for_timeout(500)
    say('published: state and button change', await words(page, 'of-detail-state') == 'Published' and 'Hide from students' in await words(page, 'of-publish'))
    await shot(page, 'ph2of_02_detail')
    K.no_errors(page, 'teacher offline')
    return page.url.split('item=')[1]


async def teacher_makeup(page):
    await page.goto(f'{WORK}?item={RID}', wait_until='domcontentloaded'); await page.get_by_test_id('wk-makeup').wait_for(timeout=20000)
    await page.get_by_test_id('wk-makeup').click(); await page.get_by_test_id('mk-dialog').wait_for(timeout=10000)
    say('the makeup dialog lists the student who missed it, already ticked', await page.get_by_test_id('mk-pick-' + SID).count() == 1 and '1' in await words(page, 'mk-save'))
    await shot(page, 'ph2mk_01_dialog')
    await page.get_by_test_id('mk-save').click(); await toast(page, 'Makeup given to 1 student')
    await page.get_by_test_id('mk-dialog').wait_for(state='hidden', timeout=10000); await page.wait_for_timeout(600)
    say("the student's row says makeup with its time", 'makeup' in await words(page, 'wk-student-makeup-' + SID))
    K.no_errors(page, 'teacher makeup')


async def teacher_removes(page):
    await page.goto(f'{WORK}?item={RID}', wait_until='domcontentloaded'); await page.get_by_test_id('wk-makeup').wait_for(timeout=20000)
    await page.get_by_test_id('wk-makeup').click(); await page.get_by_test_id('mk-dialog').wait_for(timeout=10000)
    say('a student with a makeup is not ticked again; Remove shows once she is ticked', await page.get_by_test_id('mk-undo').count() == 0)
    await page.get_by_test_id('mk-pick-' + SID).click()
    say('...Remove makeup for 1', await words(page, 'mk-undo') == 'Remove makeup for 1')
    await page.get_by_test_id('mk-undo').click(); await toast(page, 'Makeup cancelled for 1 student.')
    await page.get_by_test_id('mk-dialog').wait_for(state='hidden', timeout=10000); await page.wait_for_timeout(600)
    say('the makeup tag is gone from her row', await page.get_by_test_id('wk-student-makeup-' + SID).count() == 0)
    K.no_errors(page, 'teacher removes makeup')


async def student_sees(page, oid):
    await page.goto(OF, wait_until='domcontentloaded'); await page.get_by_test_id('of-mine-list').wait_for(timeout=20000)
    say('student: Unit test 3 (OMR) 150 / 200, Rank 1 of 1', await words(page, 'of-mine-list-total-' + oid) == '150 / 200' and await words(page, 'of-mine-list-rank-' + oid) == 'Rank 1 of 1')
    say('no Add or marks table for a student', await page.get_by_test_id('of-add').count() == 0 and await page.get_by_test_id('of-students').count() == 0)
    await shot(page, 'ph2of_03_mine')
    await page.goto(WORK, wait_until='domcontentloaded'); await page.get_by_test_id('wk-state-' + RID).wait_for(timeout=20000)
    say('Work: the missed test now opens at the makeup time', (await words(page, 'wk-state-' + RID)).startswith('Opens'), await words(page, 'wk-state-' + RID))
    K.no_errors(page, 'student sees')


async def phone(pw, dev, oid):
    for who, url, ready, name in ((2, OF, 'of-mine-list', 'mine'), (1, f'{OF}?item={oid}', 'of-students', 'detail'), (1, f'{WORK}?item={RID}', 'wk-makeup', 'work')):
        br, ctx, page = await open_dev(pw, dev)
        try:
            await K.sign_in(page, B['phones'][who])
            await page.goto(url, wait_until='domcontentloaded'); await page.get_by_test_id(ready).wait_for(timeout=20000)
            await no_sideways(page, f'{dev} offline {name}'); await shot(page, f'ph2of_{dev}_{name}')
            if name == 'detail':
                await page.get_by_test_id('of-back').click(); await page.get_by_test_id('of-list').wait_for(timeout=10000)
                await page.get_by_test_id('of-add').click(); await page.get_by_test_id('of-add-dialog').wait_for(timeout=10000); await page.wait_for_timeout(600)
                await no_sideways(page, f'{dev} offline add dialog'); await shot(page, f'ph2of_{dev}_add_dialog')
            if name == 'work':
                await page.get_by_test_id('wk-makeup').click(); await page.get_by_test_id('mk-dialog').wait_for(timeout=10000); await page.wait_for_timeout(600)
                await no_sideways(page, f'{dev} makeup dialog'); await shot(page, f'ph2of_{dev}_makeup_dialog')
            K.no_errors(page, f'{dev} {name}')
        finally:
            await br.close()


async def walk(pw, phone_no, fn, *args):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page, phone_no)
        return await fn(page, *args)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        oid = await walk(pw, B['phones'][1], teacher_adds)
        await walk(pw, B['phones'][1], teacher_makeup)
        await walk(pw, B['phones'][2], student_sees, oid)
        await walk(pw, B['phones'][1], teacher_removes)
        for dev in ('chromium_340', 'android_phone'):
            await phone(pw, dev, oid)
    K.total()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
