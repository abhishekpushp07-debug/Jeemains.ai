"""TEST-ONLY walk: Run Your Institute pocket 7 (the Drive) in real browsers against tests/institute_bridge.py.
Owner: folder, uploads (small, 9 MB in parts, a video refused), a network drop mid-file then "Try again" carries on, share with a batch,
view only, rename, bin and bring back, attach a file to a class. Teacher: sees the Drive, cannot change the owner's files.
Student: "Shared with you", opens a file, no download on a view-only file, the class file on Today. Phones: no sideways scroll."""
import asyncio, hashlib, os, re, sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, shot, start  # noqa: E402
from ui_institute_p1 import open_dev as open_dev1  # noqa: E402
from ui_institute_p2 import add, toast  # noqa: E402
from ui_institute_p4 import pick, sign_in_as  # noqa: E402
from ui_institute_p6 import soon  # noqa: E402

STATE = {'drop': 0, 'dropped': 0}
DIR = Path('/tmp/inst_drive_walk'); DIR.mkdir(exist_ok=True)
CHUNK = 4 * 2 ** 20
FILES = {'Kinematics Notes.pdf': b'%PDF-1.4\n' + os.urandom(20_000), 'Full Book.pdf': b'%PDF-1.4\n' + os.urandom(2 * CHUNK + 9000),
         'Lecture.mp4': os.urandom(3000)}
PARTS = {}
for name, raw in FILES.items():
    (DIR / name).write_bytes(raw)
    for i in range(0, len(raw), CHUNK):
        PARTS[hashlib.sha256(raw[i:i + CHUNK]).hexdigest()] = (name, i // CHUNK, raw[i:i + CHUNK])


async def open_dev(pw, name):
    """p1's browser, plus Drive parts re-sent byte-for-byte (Chromium keeps a file slice's bytes from the route), and a network drop on demand."""
    br, ctx, page = await open_dev1(pw, name)

    async def part(route):
        req = route.request
        sha = parse_qs(urlparse(req.url).query)['sha256'][0]
        fname, n, data = PARTS[sha]
        if STATE['drop'] and fname == 'Full Book.pdf' and n == 1:
            STATE['drop'] -= 1; STATE['dropped'] += 1
            return await route.abort('internetdisconnected')
        hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer', 'content-length')}
        hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
        resp = await ctx.request.put(req.url.replace(BASE, K.API), headers=hd, data=data)
        await route.fulfill(response=resp)
    await page.route(re.compile(r'.*/api/institutes/[0-9a-f-]{36}/drive/files/[0-9a-f-]{36}/parts/\d+\?sha256=[0-9a-f]{64}$'), part)
    return br, ctx, page


async def item_id(page, name):
    row = page.locator('[data-testid^="dv-item-"]', has_text=name).first
    await row.wait_for(timeout=20000)
    return (await row.get_attribute('data-testid'))[len('dv-item-'):]


async def menu(page, rid, what):
    await page.get_by_test_id('dv-more-' + rid).click(); await page.get_by_test_id(f'dv-{what}-{rid}').click()


async def owner_setup(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        iid = await start(page, 'TEST_Drive Classes', 'Kota', ['jee-main'])
        await page.goto(f'{BASE}/institute/{iid}/setup', wait_until='domcontentloaded')
        await add(page, 'course-add', 'JEE 2027'); await toast(page, 'JEE 2027 added.')
        await add(page, 'batch-add-jee-2027', 'Morning'); await toast(page, 'Morning added.')
        row = page.locator('[data-testid^="batch-row-"][data-testid$="-name"]').first
        bid = (await row.get_attribute('data-testid'))[len('batch-row-'):-len('-name')]
        STATE.update(iid=iid, bid=bid, code=await page.get_by_test_id('batch-code-value-' + bid).inner_text())
        await page.get_by_test_id('setup-pane-subjects').click(); await add(page, 'subject-add', 'Physics'); await toast(page, 'Physics added.')
        await page.get_by_test_id('institute-tab-people').click()
        await page.get_by_test_id('people-add-staff').click()
        await page.get_by_test_id('add-staff-phone').fill(B['phones'][1]); await page.get_by_test_id('add-staff-name').fill('Sharma Sir')
        await page.get_by_test_id('add-staff-save').click(); await toast(page, 'Added. Sharma Sir will see')
        K.no_errors(page, 'owner setup')
    finally:
        await br.close()


async def teacher_claims(page):
    await page.get_by_test_id('home-institute-open-' + STATE['iid']).wait_for(timeout=20000)


async def student_joins(page):
    await page.goto(BASE + '/institute', wait_until='domcontentloaded')
    await page.get_by_test_id('institute-join').wait_for(timeout=20000)
    await page.get_by_test_id('institute-join-code').fill(STATE['code']); await page.get_by_test_id('institute-join-submit').click()
    await page.get_by_test_id('td-student').wait_for(timeout=20000)


async def owner_drive(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}", wait_until='domcontentloaded')
        await page.get_by_test_id('institute-tab-drive').click(); await page.get_by_test_id('drive-page').wait_for(timeout=20000)
        await page.get_by_test_id('dv-empty').wait_for(timeout=15000)
        say('empty Drive says what to do, meter at 0 of 2 GB', 'of 2.0 GB used' in await page.get_by_test_id('dv-meter').inner_text())
        await page.get_by_test_id('dv-new-folder').click(); await page.get_by_test_id('dv-name-input').fill('Physics Notes')
        await page.get_by_test_id('dv-name-save').click(); await toast(page, 'Folder "Physics Notes" made.')
        fo = await item_id(page, 'Physics Notes'); STATE['fo'] = fo
        await page.get_by_test_id('dv-open-folder-' + fo).click()
        await page.get_by_test_id('dv-trail-' + fo).wait_for(timeout=10000)
        say('inside the folder: path shows it, URL keeps it', f'folder={fo}' in page.url)
        STATE['drop'] = 5  # the network drops on part 2 of the big file, all five tries
        await page.get_by_test_id('dv-file-input').set_input_files([str(DIR / n) for n in FILES])
        await page.get_by_test_id('dv-up-state-Lecture.mp4').wait_for(timeout=10000)
        say('a video is refused before sending', 'Videos are not allowed' in await page.get_by_test_id('dv-up-state-Lecture.mp4').inner_text())
        await page.get_by_test_id('dv-up-retry-Full Book.pdf').wait_for(timeout=60000)
        say('network drop: the file stops with "Try again"', STATE['dropped'] == 5 and 'Try again' in await page.get_by_test_id('dv-up-Full Book.pdf').inner_text(),
            await page.get_by_test_id('dv-up-state-Full Book.pdf').inner_text())
        await shot(page, 'v01_dropped')
        await page.get_by_test_id('dv-up-retry-Full Book.pdf').click()
        await page.get_by_test_id('dv-up-Full Book.pdf').get_by_text('In the Drive').wait_for(timeout=60000)
        say('"Try again" carries on and finishes', True)
        say('small file in the Drive too', 'In the Drive' in await page.get_by_test_id('dv-up-state-Kinematics Notes.pdf').inner_text())
        kn, fb = await item_id(page, 'Kinematics Notes.pdf'), await item_id(page, 'Full Book.pdf')
        STATE.update(kn=kn, fb=fb)
        say('meter counts both files (8.0 MB+)', re.search(r'^8\.\d MB of 2\.0 GB used', await page.get_by_test_id('dv-meter').inner_text()) is not None,
            await page.get_by_test_id('dv-meter').inner_text())
        await shot(page, 'v02_folder')
        async with page.expect_download() as d:
            await page.get_by_test_id('dv-download-' + kn).click()
        say('download gives the file with its name', (await d.value).suggested_filename == 'Kinematics Notes.pdf')
        await menu(page, fb, 'rename'); await page.get_by_test_id('dv-name-input').fill('Full Book Part 1')
        await page.get_by_test_id('dv-name-save').click(); await toast(page, 'Saved.')
        say('rename keeps .pdf', await page.get_by_test_id('dv-item-' + fb).get_by_text('Full Book Part 1.pdf').count() == 1)
        await menu(page, fb, 'share')
        await page.get_by_test_id('dv-share-dialog').wait_for(timeout=10000)
        await page.get_by_test_id('dv-share-view-only').locator('button[role="switch"]').click()
        await page.get_by_test_id('dv-share-save').click(); await toast(page, 'Saved.')
        await page.get_by_test_id('dv-view-only-' + fb).wait_for(timeout=10000)
        say('view only shows on the file', True)
        await page.get_by_test_id('dv-trail-top').click(); await item_id(page, 'Physics Notes')
        await menu(page, fo, 'share'); await page.get_by_test_id('dv-share-batch-' + STATE['bid']).click()
        await page.get_by_test_id('dv-share-save').click(); await toast(page, 'Saved.')
        await page.get_by_test_id('dv-shared-' + fo).wait_for(timeout=10000)
        say('folder shows shared with Morning', 'Morning' in await page.get_by_test_id('dv-shared-' + fo).inner_text())
        await shot(page, 'v03_shared')
        # bin and bring back
        await page.get_by_test_id('dv-new-folder').click(); await page.get_by_test_id('dv-name-input').fill('Old Papers')
        await page.get_by_test_id('dv-name-save').click(); await toast(page, 'Folder "Old Papers" made.')
        op = await item_id(page, 'Old Papers')
        await menu(page, op, 'bin'); await toast(page, 'moved to the bin')
        await page.get_by_test_id('dv-item-' + op).wait_for(state='detached', timeout=10000)
        await page.get_by_test_id('dv-open-bin').click(); await page.get_by_test_id('dv-bin-item-' + op).wait_for(timeout=10000)
        say('bin: 30 days left', '30 days left' in await page.get_by_test_id('dv-bin-item-' + op).inner_text())
        await shot(page, 'v04_bin')
        await page.get_by_test_id('dv-restore-' + op).click(); await toast(page, 'is back.')
        await page.get_by_test_id('dv-bin-empty').wait_for(timeout=10000)
        await page.get_by_test_id('dv-bin-close').click()
        await page.get_by_test_id('dv-item-' + op).wait_for(timeout=10000)
        say('brought back into the Drive', True)
        # a class today, its files from the attendance sheet
        day, s, e = soon()
        await page.get_by_test_id('institute-tab-timetable').click()
        await page.get_by_test_id('tt-add-open').click(); await page.get_by_test_id('tt-add-dialog').wait_for(timeout=15000)
        await page.get_by_test_id('tt-add-repeat-once').click()
        await pick(page, 'tt-add-batch', 'Morning'); await pick(page, 'tt-add-subject', 'Physics'); await pick(page, 'tt-add-teacher', 'Sharma Sir')
        await page.get_by_test_id('tt-add-date').fill(day)
        await page.get_by_test_id('tt-add-start').fill(s); await page.get_by_test_id('tt-add-end').fill(e)
        await page.get_by_test_id('tt-add-save').click(); await toast(page, 'Class added.')
        await page.get_by_test_id('institute-tab-overview').click(); await page.get_by_test_id('td-staff').wait_for(timeout=20000)
        await page.locator('[data-testid^="td-mark-"]').first.click(); await page.get_by_test_id('att-files').wait_for(timeout=15000)
        await page.get_by_test_id('att-files-attach').click(); await page.get_by_test_id('dv-pick-dialog').wait_for(timeout=10000)
        await page.get_by_test_id('dv-browser-folder-' + fo).click()
        await page.get_by_test_id('dv-browser-file-' + kn).click()
        say('picker counts 1 picked', '1 picked' in await page.get_by_test_id('dv-pick-count').inner_text())
        await shot(page, 'v05_pick')
        await page.get_by_test_id('dv-pick-save').click(); await toast(page, '1 file attached and shared with the batch.')
        say('sheet lists the class file', await page.get_by_test_id('att-file-' + kn).count() == 1)
        await page.keyboard.press('Escape')
        K.no_errors(page, 'owner drive')
    finally:
        await br.close()


async def teacher_drive(page):
    await page.goto(f"{BASE}/institute/{STATE['iid']}/drive?folder={STATE['fo']}", wait_until='domcontentloaded')
    await page.get_by_test_id('dv-item-' + STATE['kn']).wait_for(timeout=20000)
    say('teacher sees the files, can download', await page.get_by_test_id('dv-download-' + STATE['kn']).count() == 1)
    say('teacher cannot change the owner\'s files (no menu)', await page.get_by_test_id('dv-more-' + STATE['kn']).count() == 0)
    say('teacher can upload', await page.get_by_test_id('dv-upload').is_visible())
    K.no_errors(page, 'teacher drive')


async def student_drive(page):
    await page.goto(f"{BASE}/institute/{STATE['iid']}", wait_until='domcontentloaded')
    await page.get_by_test_id('td-student').wait_for(timeout=20000)
    say('student Today: the class file is there', await page.get_by_test_id(f"td-files-{await class_id(page)}-{STATE['kn']}").count() == 1)
    await shot(page, 'v06_student_today')
    await page.get_by_test_id('institute-tab-drive').click(); await page.get_by_test_id('drive-page').wait_for(timeout=20000)
    await page.get_by_test_id('dv-item-' + STATE['fo']).wait_for(timeout=15000)
    say('student: "Shared with you", the folder, no upload, no meter', 'Shared with you' in await page.get_by_test_id('dv-trail').inner_text()
        and await page.get_by_test_id('dv-upload').count() == 0 and await page.get_by_test_id('dv-meter').count() == 0)
    await page.get_by_test_id('dv-open-folder-' + STATE['fo']).click()
    await page.get_by_test_id('dv-item-' + STATE['fb']).wait_for(timeout=15000)
    say('view-only file: no download button', await page.get_by_test_id('dv-download-' + STATE['fb']).count() == 0)
    say('normal file: download button', await page.get_by_test_id('dv-download-' + STATE['kn']).count() == 1)
    say('student never gets a change menu', await page.locator('[data-testid^="dv-more-"]').count() == 0)
    async with page.expect_popup() as p, page.expect_response(lambda r: f"{STATE['fb']}/download?view=true" in r.url) as rs:
        await page.get_by_test_id('dv-open-' + STATE['fb']).click()
    pop, r = await p.value, await rs.value
    # headless Chromium has no PDF viewer (a PDF tab turns into a download there), so the walk checks what the tab is given
    say('opening a view-only PDF: a new tab, the file sent to show (inline), not to save', r.status == 200
        and (await r.header_value('content-disposition') or '').startswith('inline') and (await r.header_value('content-type')) == 'application/pdf')
    await pop.close()
    await shot(page, 'v07_student_drive')
    K.no_errors(page, 'student drive')


async def class_id(page):
    el = page.locator('[data-testid^="td-files-"]').first
    await el.wait_for(timeout=15000)
    return (await el.get_attribute('data-testid'))[len('td-files-'):]


async def phone(pw, dev):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}/drive?folder={STATE['fo']}", wait_until='domcontentloaded')
        await page.get_by_test_id('dv-item-' + STATE['kn']).wait_for(timeout=20000); await page.wait_for_timeout(600)
        await no_sideways(page, f'{dev} drive'); await shot(page, f'{dev}_drive')
        await menu(page, STATE['kn'], 'share'); await page.get_by_test_id('dv-share-dialog').wait_for(timeout=10000)
        await no_sideways(page, f'{dev} share dialog'); await shot(page, f'{dev}_share')
        await page.get_by_test_id('dv-share-cancel').click()
        K.no_errors(page, dev)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        await owner_setup(pw)
        await sign_in_as(pw, B['phones'][1], teacher_claims)
        await sign_in_as(pw, B['phones'][2], student_joins)
        await owner_drive(pw)
        await sign_in_as(pw, B['phones'][1], teacher_drive)
        await sign_in_as(pw, B['phones'][2], student_drive)
        for dev in ('chromium_340', 'android_phone'):
            await phone(pw, dev)
    K.total()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
