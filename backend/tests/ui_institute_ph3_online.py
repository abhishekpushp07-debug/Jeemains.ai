"""TEST-ONLY walk: Run Your Institute Phase 3 pocket 1 (online classes) in real Chromium through the disposable-DB bridge.
Run: cd /app/backend && BRIDGE_PHONES=3 BRIDGE_EXTRA=online_bridge_seed bash tests/runners/institute_ui.sh ui_institute_ph3_online
Mehta adds a weekly Meet link (a strange site is refused first), the recording of today's class and a YouTube lecture; Riya joins from
Today (a new tab opens on Meet), watches the lecture in the player and marks it watched; Mehta then sees 1 joined and 1 of 1 watched.
Meet, YouTube and thumbnails are answered inside the test browser (no outside site is called). 340 px and Android fit."""
import asyncio, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, open_dev, shot  # noqa: E402

IID, NOW, TOM, LATER, MB, PHY = B['iid'], B['c_now'], B['c_tom'], B['c_later'], B['batch'], B['phy']
HOME = f'{BASE}/institute/{IID}'
YT = 'dQw4w9WgXcQ'
STUB = '<!doctype html><title>stub</title><h1>outside site (test stub)</h1>'


async def words(page, tid):
    return ' '.join((await page.get_by_test_id(tid).inner_text()).split())


async def stub_outside(ctx):
    for pat in ('https://meet.google.com/**', 'https://www.youtube-nocookie.com/**', 'https://zoom.us/**'):
        await ctx.route(pat, lambda r: r.fulfill(status=200, body=STUB, content_type='text/html'))
    await ctx.route('https://i.ytimg.com/**', lambda r: r.fulfill(status=204, body=''))


async def card_id(page, title):
    tid = await page.locator('button.ol-card', has_text=title).first.get_attribute('data-testid')
    return tid.replace('ol-lecture-', '')


async def teacher_adds(page):
    await page.goto(HOME + '/online', wait_until='domcontentloaded'); await page.get_by_test_id('ol-class-' + NOW).wait_for(timeout=25000)
    say('the Online classes tab is in the menu', await page.get_by_test_id('institute-tab-online').count() == 1)
    say("today's Physics class has no link yet", await page.get_by_test_id('ol-nolink-' + NOW).count() == 1)
    await page.get_by_test_id('ol-edit-' + NOW).click(); await page.get_by_test_id('ol-link-dialog').wait_for(timeout=8000)
    await page.get_by_test_id('ol-url').fill('https://evil.example.com/meet'); await page.get_by_test_id('ol-link-save').click()
    await page.wait_for_timeout(1200)
    say('a strange site is refused and the dialog stays open', await page.get_by_test_id('ol-link-dialog').count() == 1
        and await page.get_by_text('Use a Google Meet, Zoom').count() >= 1)
    await page.get_by_test_id('ol-url').fill('meet.google.com/abc-defg-hij'); await page.get_by_test_id('ol-scope-series').check()
    await shot(page, 'ph3ol_01_link_dialog')
    await page.get_by_test_id('ol-link-save').click(); await page.get_by_test_id('ol-link-' + NOW).wait_for(timeout=10000)
    say('saved: Google Meet, weekly, on today and tomorrow', 'Google Meet · weekly' in await words(page, 'ol-link-' + NOW)
        and await page.get_by_test_id('ol-link-' + TOM).count() == 1, await words(page, 'ol-link-' + NOW))
    say('the one-off Chemistry class keeps no link', await page.get_by_test_id('ol-nolink-' + LATER).count() == 1)
    await page.get_by_test_id('ol-addrec-' + NOW).click(); await page.get_by_test_id('ol-form').wait_for(timeout=8000)
    say("Add recording starts with the class's name", 'Physics class' in await page.get_by_test_id('ol-form-title').input_value())
    await page.get_by_test_id('ol-form-url').fill('https://zoom.us/rec/share/abcDEF123'); await page.get_by_test_id('ol-form-save').click()
    await page.locator(f'[data-testid="ol-class-{NOW}"] .ol-rec').first.wait_for(timeout=10000)
    say("the class now shows its recording", await page.locator(f'[data-testid="ol-class-{NOW}"] .ol-rec').count() == 1)
    await shot(page, 'ph3ol_02_teacher_live')
    await page.get_by_test_id('online-view-recordings').click(); await page.get_by_test_id('ol-add').wait_for(timeout=15000)
    await page.get_by_test_id('ol-add').click(); await page.get_by_test_id('ol-form').wait_for(timeout=8000)
    await page.get_by_test_id('ol-form-url').fill(f'https://youtu.be/{YT}'); await page.get_by_test_id('ol-form-title').fill('Rotational motion, part 1')
    await page.get_by_test_id('ol-form-batch-' + MB).click()
    await page.get_by_test_id('ol-form-subject').click(); await page.wait_for_timeout(300); await page.get_by_test_id('ol-form-subject-' + PHY).click()
    await page.get_by_test_id('ol-form-chapter').fill('Rotation'); await page.get_by_test_id('ol-form-save').click()
    await page.locator('button.ol-card', has_text='Rotational motion').wait_for(timeout=10000)
    lid = await card_id(page, 'Rotational motion')
    say('the YouTube lecture is on the shelf: 0 of 1 watched', '0/1 watched' in await words(page, 'ol-stats-' + lid), await words(page, 'ol-stats-' + lid))
    await shot(page, 'ph3ol_03_teacher_shelf')
    K.no_errors(page, 'teacher adds')
    return lid


async def student(page, ctx, lid):
    await page.goto(HOME, wait_until='domcontentloaded'); await page.get_by_test_id('td-student').wait_for(timeout=25000)
    say("Riya's Today: Join on Google Meet next to the class", 'Join on Google Meet' in await words(page, 'td-join-' + NOW))
    say('...and 2 new recorded lectures', '2 new recorded lectures' in await words(page, 'td-lectures'), await words(page, 'td-lectures'))
    async with ctx.expect_page(timeout=15000) as info:
        await page.get_by_test_id('td-join-' + NOW).click()
    tab = await info.value
    await tab.wait_for_url('**meet.google.com/**', timeout=15000)
    say('Join opens Meet in a new tab', tab.url == 'https://meet.google.com/abc-defg-hij', tab.url)
    await tab.close()
    await page.goto(HOME + '/online', wait_until='domcontentloaded'); await page.get_by_test_id('ol-class-' + NOW).wait_for(timeout=25000)
    say('Online classes: Join now, tomorrow "Join opens", Chemistry in the classroom', await page.get_by_test_id('ol-join-' + NOW).count() == 1
        and 'Join opens' in await words(page, f'ol-join-{TOM}-later') and await page.get_by_test_id('ol-inclass-' + LATER).count() == 1)
    say('no link address is anywhere on her page', 'abc-defg-hij' not in await page.content())
    await page.get_by_test_id('online-view-recordings').click(); await page.get_by_test_id('ol-lectures').wait_for(timeout=15000)
    say('the lecture is marked New', await page.get_by_test_id('ol-new-' + lid).count() == 1)
    await page.get_by_test_id('ol-lecture-' + lid).click(); await page.get_by_test_id('ol-player').wait_for(timeout=10000)
    src = await page.get_by_test_id('ol-frame').get_attribute('src')
    say('the player plays the no-cookie YouTube address built by the server', src == f'https://www.youtube-nocookie.com/embed/{YT}?rel=0', src)
    await shot(page, 'ph3ol_04_player')
    await page.get_by_test_id('ol-player-watched').click(); await page.wait_for_timeout(1200)
    say('Mark as watched turns into "Watched (undo)"', 'Watched (undo)' in await words(page, 'ol-player-watched'))
    await page.get_by_test_id('ol-player-close').click(); await page.get_by_test_id('ol-watched-' + lid).wait_for(timeout=10000)
    say('the shelf shows Watched', await page.get_by_test_id('ol-watched-' + lid).count() == 1)
    await page.locator('button.ol-card', has_text='Physics class').first.click(); await page.get_by_test_id('ol-player').wait_for(timeout=10000)
    href = await page.get_by_test_id('ol-open-video').get_attribute('href')
    say('a Zoom recording opens on Zoom (no player)', href == 'https://zoom.us/rec/share/abcDEF123' and await page.get_by_test_id('ol-frame').count() == 0, href)
    await page.get_by_test_id('ol-player-close').click()
    K.no_errors(page, 'student')


async def teacher_sees(page, lid):
    await page.goto(HOME + '/online?view=recordings', wait_until='domcontentloaded'); await page.get_by_test_id('ol-stats-' + lid).wait_for(timeout=25000)
    say('Mehta sees 1/1 watched', '1/1 watched' in await words(page, 'ol-stats-' + lid), await words(page, 'ol-stats-' + lid))
    await page.get_by_test_id('ol-lecture-' + lid).click(); await page.get_by_test_id('ol-detail-students').wait_for(timeout=10000)
    say('...the list says Riya watched it', 'TEST Riya Sharma Watched' in await words(page, 'ol-detail-students'), await words(page, 'ol-detail-students'))
    await page.get_by_test_id('ol-detail-close').click()
    await page.get_by_test_id('online-view-live').click(); await page.get_by_test_id('ol-joined-open-' + NOW).wait_for(timeout=15000)
    say('the class says 1 joined', '1 joined' in await words(page, 'ol-joined-open-' + NOW))
    await page.get_by_test_id('ol-joined-open-' + NOW).click(); await page.get_by_test_id('ol-joined-list').wait_for(timeout=8000)
    say('...Riya joined', 'TEST Riya Sharma Joined' in await words(page, 'ol-joined-list'), await words(page, 'ol-joined-list'))
    K.no_errors(page, 'teacher sees')


async def phone(pw, dev, lid):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await stub_outside(ctx)
        await K.sign_in(page, B['phones'][2])
        await page.goto(HOME + '/online', wait_until='domcontentloaded'); await page.get_by_test_id('ol-class-' + NOW).wait_for(timeout=25000); await page.wait_for_timeout(500)
        await no_sideways(page, f'{dev} live classes'); await shot(page, f'ph3ol_{dev}_live')
        await page.goto(HOME + '/online?view=recordings&lecture=' + lid, wait_until='domcontentloaded'); await page.get_by_test_id('ol-player').wait_for(timeout=25000)
        await page.wait_for_timeout(600); await no_sideways(page, f'{dev} player'); await shot(page, f'ph3ol_{dev}_player')
        K.no_errors(page, dev)
    finally:
        await br.close()
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page, B['phones'][1])
        await page.goto(HOME + '/online', wait_until='domcontentloaded'); await page.get_by_test_id('ol-edit-' + LATER).wait_for(timeout=25000)
        await page.get_by_test_id('ol-edit-' + LATER).click(); await page.get_by_test_id('ol-link-dialog').wait_for(timeout=8000); await page.wait_for_timeout(400)
        await no_sideways(page, f'{dev} link dialog'); await shot(page, f'ph3ol_{dev}_link')
        K.no_errors(page, dev + ' teacher')
    finally:
        await br.close()


async def walk(pw, phone_no, fn, *args):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await stub_outside(ctx)
        await K.sign_in(page, phone_no)
        return await fn(page, *args) if fn is not student else await fn(page, ctx, *args)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        lid = await walk(pw, B['phones'][1], teacher_adds)
        await walk(pw, B['phones'][2], student, lid)
        await walk(pw, B['phones'][1], teacher_sees, lid)
        for dev in ('chromium_340', 'android_phone'):
            await phone(pw, dev, lid)
    K.total()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
