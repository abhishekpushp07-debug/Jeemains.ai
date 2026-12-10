"""TEST-ONLY T1 walk (online classes): link remove choices, one-off dialog, LectureDetail edit + inline remove, search, Player undo,
class "Add recording" -> recording chip opens the detail. Same bridge/seed as ui_institute_ph3_online (disposable DB, outside sites stubbed).
Run: cd /app/backend && BRIDGE_PHONES=3 BRIDGE_EXTRA=online_bridge_seed bash tests/runners/institute_ui.sh ui_institute_ph3_online_t1"""
import asyncio, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, say  # noqa: E402
from ui_institute_p1 import open_dev, shot  # noqa: E402
from ui_institute_ph3_online import HOME, LATER, MB, NOW, PHY, TOM, YT, card_id, stub_outside, words  # noqa: E402


async def links(page):
    await page.goto(HOME + '/online', wait_until='domcontentloaded'); await page.get_by_test_id('ol-class-' + NOW).wait_for(timeout=25000)
    T = page.get_by_test_id
    await T('ol-edit-' + NOW).click(); await T('ol-link-dialog').wait_for(timeout=8000)
    say('T1 a new link defaults to "Only this class"', await T('ol-scope-one').is_checked())
    await T('ol-url').fill('meet.google.com/abc-defg-hij'); await T('ol-scope-series').check(); await T('ol-link-save').click()
    await T('ol-link-' + TOM).wait_for(timeout=10000)
    await T('ol-edit-' + NOW).click(); await T('ol-link-dialog').wait_for(timeout=8000)
    say('T1 change dialog shows saved url and weekly scope', await T('ol-url').input_value() == 'https://meet.google.com/abc-defg-hij' and await T('ol-scope-series').is_checked())
    await T('ol-link-remove').click()
    say('T1 weekly remove offers both choices', await T('ol-link-remove-one').count() == 1 and await T('ol-link-remove-series').count() == 1)
    await T('ol-link-remove-back').click()
    say('T1 "Keep it" closes the choices only', await T('ol-link-removing').count() == 0 and await T('ol-link-dialog').count() == 1)
    await T('ol-link-remove').click(); await T('ol-link-remove-one').click()
    await T('ol-nolink-' + NOW).wait_for(timeout=10000)
    say('T1 "No link for this class": today none, tomorrow keeps weekly', await T('ol-link-' + TOM).count() == 1)
    await shot(page, 'ph3ol_t1_01_nolink_one')
    await T('ol-edit-' + TOM).click(); await T('ol-link-dialog').wait_for(timeout=8000)
    await T('ol-link-remove').click(); await T('ol-link-remove-series').click()
    await T('ol-nolink-' + TOM).wait_for(timeout=10000)
    say('T1 "Remove for every class" clears tomorrow too', await T('ol-nolink-' + NOW).count() == 1)
    await T('ol-edit-' + LATER).click(); await T('ol-link-dialog').wait_for(timeout=8000)
    say('T1 one-off class: no scope radios', await T('ol-scope-one').count() == 0)
    await T('ol-url').fill('zoom.us/j/1234567890'); await T('ol-link-save').click(); await T('ol-link-' + LATER).wait_for(timeout=10000)
    say('T1 one-off Zoom link saved', 'Zoom' in await words(page, 'ol-link-' + LATER) and 'weekly' not in await words(page, 'ol-link-' + LATER))
    await T('ol-edit-' + LATER).click(); await T('ol-link-dialog').wait_for(timeout=8000); await T('ol-link-remove').click()
    say('T1 one-off remove offers a single Remove link', await T('ol-link-remove-confirm').count() == 1 and await T('ol-link-remove-one').count() == 0)
    await T('ol-link-remove-confirm').click(); await T('ol-nolink-' + LATER).wait_for(timeout=10000)
    say('T1 one-off link removed', True)
    await T('ol-edit-' + NOW).click(); await T('ol-link-dialog').wait_for(timeout=8000)
    await T('ol-url').fill('https://meet.google.com/abc-defg-hij'); await T('ol-scope-series').check(); await T('ol-link-save').click()
    await T('ol-link-' + NOW).wait_for(timeout=10000)
    say('T1 weekly link set again brings today back', 'weekly' in await words(page, 'ol-link-' + NOW))
    # class recording chip -> detail
    await T('ol-addrec-' + NOW).click(); await T('ol-form').wait_for(timeout=8000)
    await T('ol-form-url').fill('https://vimeo.com/123456789'); await T('ol-form-save').click()
    chip = page.locator(f'[data-testid="ol-class-{NOW}"] .ol-rec').first
    await chip.wait_for(timeout=10000); await chip.click()
    await T('ol-detail').wait_for(timeout=10000)
    say('T1 recording chip opens the lecture detail on Recordings', 'lecture=' in page.url and 'view=recordings' in page.url)
    await T('ol-detail-close').click()
    K.no_errors(page, 'T1 links')


async def lectures(page):
    T = page.get_by_test_id
    await page.goto(HOME + '/online?view=recordings', wait_until='domcontentloaded'); await T('ol-add').wait_for(timeout=25000)
    await T('ol-add').click(); await T('ol-form').wait_for(timeout=8000)
    say('T1 Add lecture is disabled until url, title and batch', await T('ol-form-save').is_disabled())
    await T('ol-form-url').fill(f'https://youtu.be/{YT}'); await T('ol-form-title').fill('TEST_T1 Kinematics')
    await T('ol-form-batch-' + MB).click()
    await T('ol-form-subject').click(); await page.wait_for_timeout(300); await T('ol-form-subject-' + PHY).click(force=True)
    await T('ol-form-save').click(); await page.locator('button.ol-card', has_text='TEST_T1 Kinematics').wait_for(timeout=10000)
    lid = await card_id(page, 'TEST_T1 Kinematics')
    await T('ol-lecture-' + lid).click(); await T('ol-detail').wait_for(timeout=10000)
    say('T1 detail stats 0 of 1 watched', '0 of 1 watched' in await words(page, 'ol-detail-stats'), await words(page, 'ol-detail-stats'))
    await T('ol-detail-edit').click(); await T('ol-form').wait_for(timeout=8000)
    say('T1 edit form is prefilled', await T('ol-form-title').input_value() == 'TEST_T1 Kinematics' and YT in await T('ol-form-url').input_value())
    await T('ol-form-title').fill('TEST_T1 Kinematics edited'); await T('ol-form-chapter').fill('Motion 1D'); await T('ol-form-save').click()
    await page.wait_for_timeout(1500)
    ok = await T('ol-detail-title').count() == 1 and 'edited' in await words(page, 'ol-detail-title')
    say('T1 after Save the detail shows the new title', ok, await T('ol-detail-title').count())
    if await T('ol-detail-close').count():
        await T('ol-detail-close').click()
    seen = []
    page.on('response', lambda r: seen.append((r.url.split('/online/')[-1], r.status)) if '/online/lectures?' in r.url else None)
    await T('ol-search').fill('motion 1d'); await page.wait_for_timeout(3500)
    print('DEBUG list calls', seen, 'value', await T('ol-search').input_value(), 'body-pe', await page.evaluate("getComputedStyle(document.body).pointerEvents"), 'dialogs', await page.locator('[role=dialog]').count())
    titles = await page.locator('.ol-card-title').all_inner_texts()
    say('T1 search by chapter finds it', titles == ['TEST_T1 Kinematics edited'], titles)
    await T('ol-search').fill('kinematics'); await page.wait_for_timeout(3500)
    titles = await page.locator('.ol-card-title').all_inner_texts()
    print('DEBUG calls after kinematics', seen)
    await page.locator('button.ol-card').first.click(); await T('ol-detail').wait_for(timeout=10000); await page.wait_for_timeout(800)
    await T('ol-detail-close').click(); await page.wait_for_timeout(1500)
    say('T1 search text kept after opening and closing a lecture', await T('ol-search').input_value() == 'kinematics', await T('ol-search').input_value())
    say('T1 search one word finds it', titles == ['TEST_T1 Kinematics edited'], titles)
    await T('ol-search').fill('zzzz'); await T('ol-lectures-empty').wait_for(timeout=8000)
    say('T1 no match says "No lectures match."', 'No lectures match' in await words(page, 'ol-lectures-empty'))
    await T('ol-search').fill('')
    await shot(page, 'ph3ol_t1_02_shelf')
    K.no_errors(page, 'T1 lectures')
    return lid


async def student(page, lid):
    T = page.get_by_test_id
    await page.goto(HOME + '/online?view=recordings&lecture=' + lid, wait_until='domcontentloaded'); await T('ol-player-watched').wait_for(timeout=25000)
    await T('ol-player-watched').click(); await page.wait_for_timeout(1200)
    await T('ol-player-watched').click(); await page.wait_for_timeout(1200)
    say('T1 undo turns it back to "Mark as watched"', 'Mark as watched' in await words(page, 'ol-player-watched'))
    sandbox = await T('ol-frame').get_attribute('sandbox')
    say('T1 player iframe is sandboxed', bool(sandbox) and 'allow-top-navigation' not in sandbox, sandbox)
    await T('ol-player-close').click(); await T('ol-opened-' + lid).wait_for(timeout=10000)
    say('T1 shelf shows Opened (not Watched) after undo', True)
    K.no_errors(page, 'T1 student')


async def teacher_removes(page, lid):
    T = page.get_by_test_id
    await page.goto(HOME + '/online?view=recordings&lecture=' + lid, wait_until='domcontentloaded')
    try:
        await T('ol-detail').wait_for(timeout=25000)
    except Exception:
        await shot(page, 'ph3ol_t1_detail_fail'); print('DEBUG url', page.url, 'body', (await page.locator('body').inner_text())[:600]); raise
    say('T1 roster shows Riya Opened', 'Opened' in await words(page, 'ol-detail-students'), await words(page, 'ol-detail-students'))
    await T('ol-detail-remove').click()
    say('T1 inline confirm shows', await T('ol-detail-removing').count() == 1)
    await T('ol-detail-remove-back').click()
    say('T1 Keep it hides the confirm', await T('ol-detail-removing').count() == 0)
    await T('ol-detail-remove').click(); await T('ol-detail-remove-confirm').click()
    await T('ol-detail').wait_for(state='detached', timeout=10000)
    await page.wait_for_timeout(800)
    say('T1 removed lecture is gone from the shelf', await T('ol-lecture-' + lid).count() == 0)
    K.no_errors(page, 'T1 teacher remove')


async def walk(pw, phone_no, fn, *args):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await stub_outside(ctx)
        await ctx.route('https://player.vimeo.com/**', lambda r: r.fulfill(status=200, body='<h1>stub</h1>', content_type='text/html'))
        await K.sign_in(page, phone_no)
        return await fn(page, *args)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        await walk(pw, B['phones'][1], links)
        lid = await walk(pw, B['phones'][1], lectures)
        await walk(pw, B['phones'][2], student, lid)
        await walk(pw, B['phones'][1], teacher_removes, lid)
    K.total()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
