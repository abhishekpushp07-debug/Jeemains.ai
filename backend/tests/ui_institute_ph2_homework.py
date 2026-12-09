"""TEST-ONLY walk: Run Your Institute Phase 2 pocket 1 (homework uploads) in real Chromium through the disposable-DB bridge.
Run: cd /app/backend && BRIDGE_EXTRA=homework_bridge_seed bash tests/runners/institute_ui.sh ui_institute_ph2_homework
Teacher gives homework; the student sees it on Today, sends a big phone photo (made lighter before it goes) and a PDF, removes one,
hands in; the teacher checks it (8 / 10 with a comment); the student sees the marks. 340 px and Android: lists and dialogs fit."""
import asyncio, io, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, open_dev, shot  # noqa: E402
from ui_institute_p2 import toast  # noqa: E402

IID, SID = B['iid'], B['sid']
HW = f'{BASE}/institute/{IID}/homework'
TMP = Path('/tmp/hw_walk'); TMP.mkdir(exist_ok=True)
PHOTO, PDF, SPARE = TMP / 'page1.jpg', TMP / 'answers.pdf', TMP / 'spare.png'


def files():
    img = Image.effect_noise((3200, 2400), 60).convert('RGB')
    img.save(PHOTO, 'JPEG', quality=97)
    Image.new('RGB', (400, 300), (30, 90, 200)).save(SPARE, 'PNG')
    buf = io.BytesIO(); Image.new('RGB', (600, 800), (255, 255, 255)).save(buf, 'PDF'); PDF.write_bytes(buf.getvalue())


async def words(page, tid):
    return ' '.join((await page.get_by_test_id(tid).inner_text()).split())


async def teacher_gives(page):
    await page.goto(HW, wait_until='domcontentloaded'); await page.get_by_test_id('hw-page').wait_for(timeout=20000)
    say('teacher: Homework tab, nothing given yet', await page.get_by_test_id('institute-tab-homework').count() == 1 and await page.get_by_test_id('hw-empty').count() == 1)
    await page.get_by_test_id('hw-give').click(); await page.get_by_test_id('hw-give-dialog').wait_for(timeout=10000)
    say('Give stays off until a title and a batch are chosen', await page.get_by_test_id('hw-give-save').is_disabled())
    await page.get_by_test_id('hw-title').fill('NLM exercise 4.2'); await page.get_by_test_id('hw-batch-' + B['batch']).click()
    await page.get_by_test_id('hw-note').fill('Q 1 to 15, show working')
    await page.get_by_test_id('hw-give-save').click(); await toast(page, 'Homework given to Morning')
    await page.get_by_test_id('hw-given-list').wait_for(timeout=10000)
    row = page.locator('[data-testid^="hw-given-count-"]').first
    say('the homework is listed: 0 of 1 handed in', ' '.join((await row.inner_text()).split()) == '0/1 handed in')
    K.no_errors(page, 'teacher gives')


async def student_hands_in(page):
    await page.goto(f'{BASE}/institute/{IID}', wait_until='domcontentloaded'); await page.get_by_test_id('td-homework').wait_for(timeout=20000)
    say("student Today: '1 homework to hand in', next NLM exercise 4.2", '1 homework to hand in' in await words(page, 'td-homework') and 'NLM exercise 4.2' in await words(page, 'td-homework'))
    await page.get_by_test_id('td-homework').click(); await page.get_by_test_id('hw-mine-list').wait_for(timeout=15000)
    card = page.locator('[data-testid^="hw-item-"]').first
    hid = (await card.get_attribute('data-testid'))[len('hw-item-'):]
    say('My homework: To do, due date, out of 10', 'To do' in await words(page, 'hw-state-' + hid) and 'out of 10' in await words(page, 'hw-item-' + hid))
    await page.get_by_test_id('hw-act-' + hid).click(); await page.get_by_test_id('hw-hand-dialog').wait_for(timeout=10000)
    say("the teacher's note shows; Hand in waits for a file", 'show working' in await words(page, 'hw-hand-note') and await page.get_by_test_id('hw-hand-save').is_disabled())
    await page.get_by_test_id('hw-pick-input').set_input_files([str(PHOTO), str(PDF), str(SPARE)])
    await page.locator('[data-testid^="hw-hand-files-open-"]').nth(2).wait_for(timeout=60000)
    sizes = await page.locator('.hw-file-name small').all_inner_texts()
    say('three files arrive; the 3200 px phone photo went lighter (under 2 MB)', len(sizes) == 3 and ('MB' not in sizes[0] or float(sizes[0].split()[0]) < 2), sizes)
    await page.locator('[data-testid^="hw-hand-files-remove-"]').nth(2).click(); await toast(page, 'File removed')
    await page.wait_for_timeout(500)
    say('the spare picture is removed: 2 files left', await page.locator('[data-testid^="hw-hand-files-open-"]').count() == 2)
    await page.get_by_test_id('hw-hand-text').fill('Q 7 is hard')
    await shot(page, 'ph2hw_01_handin')
    await page.get_by_test_id('hw-hand-save').click(); await toast(page, 'Handed in. Your teacher will check it.')
    await page.get_by_test_id('hw-state-' + hid).wait_for(timeout=10000)
    say('the card now says Handed in', 'Handed in' in await words(page, 'hw-state-' + hid))
    K.no_errors(page, 'student hands in')
    return hid


async def teacher_checks(page, hid):
    await page.goto(f'{BASE}/institute/{IID}', wait_until='domcontentloaded'); await page.get_by_test_id('td-homework').wait_for(timeout=20000)
    say("teacher Today: '1 homework to check'", '1 homework to check' in await words(page, 'td-homework'))
    await page.goto(f'{HW}?item={hid}', wait_until='domcontentloaded'); await page.get_by_test_id('hw-students').wait_for(timeout=20000)
    say('the student is listed as Handed in', 'Handed in' in await words(page, 'hw-student-status-' + SID))
    await page.get_by_test_id('hw-open-' + SID).click(); await page.get_by_test_id('hw-check-dialog').wait_for(timeout=10000)
    await page.locator('[data-testid="hw-check-files"] img').first.wait_for(timeout=20000)
    say("her photo shows as a picture, her note shows", await page.locator('[data-testid="hw-check-files"] img').count() == 1 and 'Q 7 is hard' in await words(page, 'hw-check-note'))
    await shot(page, 'ph2hw_02_check')
    await page.get_by_test_id('hw-marks').fill('8'); await page.get_by_test_id('hw-comment').fill('Good work. Check Q 4 again.')
    await page.get_by_test_id('hw-check-save').click(); await toast(page, 'Checked: 8 / 10.')
    await page.get_by_test_id('hw-check-dialog').wait_for(state='hidden', timeout=10000)
    await page.wait_for_timeout(800)
    say('the list shows 8 / 10 and Checked', await words(page, 'hw-student-marks-' + SID) == '8 / 10' and 'Checked' in await words(page, 'hw-student-status-' + SID))
    K.no_errors(page, 'teacher checks')


async def student_sees(page, hid):
    await page.goto(HW, wait_until='domcontentloaded'); await page.get_by_test_id('hw-mine-list').wait_for(timeout=20000)
    say('the student sees Checked, 8 / 10 and the comment', 'Checked' in await words(page, 'hw-state-' + hid) and await words(page, 'hw-marks-' + hid) == '8 / 10'
        and 'Check Q 4 again' in await words(page, 'hw-comment-' + hid))
    await shot(page, 'ph2hw_03_marks')
    K.no_errors(page, 'student sees marks')


async def phone(pw, dev, hid):
    for who, url, ready, name in ((2, HW, 'hw-mine-list', 'mine'), (1, f'{HW}?item={hid}', 'hw-students', 'detail')):
        br, ctx, page = await open_dev(pw, dev)
        try:
            await K.sign_in(page, B['phones'][who])
            await page.goto(url, wait_until='domcontentloaded'); await page.get_by_test_id(ready).wait_for(timeout=20000)
            await no_sideways(page, f'{dev} homework {name}'); await shot(page, f'ph2hw_{dev}_{name}')
            if who == 2:
                await page.get_by_test_id('hw-act-' + hid).click(); await page.get_by_test_id('hw-hand-dialog').wait_for(timeout=10000); await page.wait_for_timeout(600)
            else:
                await page.get_by_test_id('hw-open-' + SID).click(); await page.get_by_test_id('hw-check-dialog').wait_for(timeout=10000); await page.wait_for_timeout(900)
            await no_sideways(page, f'{dev} homework {name} dialog'); await shot(page, f'ph2hw_{dev}_{name}_dialog')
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
    files()
    async with async_playwright() as pw:
        await walk(pw, B['phones'][1], teacher_gives)
        hid = await walk(pw, B['phones'][2], student_hands_in)
        await walk(pw, B['phones'][1], teacher_checks, hid)
        await walk(pw, B['phones'][2], student_sees, hid)
        for dev in ('chromium_340', 'android_phone'):
            await phone(pw, dev, hid)
    K.total()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
