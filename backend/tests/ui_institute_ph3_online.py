"""TEST-ONLY walk: Run Your Institute Phase 3, online classes + lecture courses, in real Chromium through the disposable-DB bridge.
Run: cd /app/backend && BRIDGE_PHONES=3 BRIDGE_EXTRA=online_bridge_seed bash tests/runners/institute_ui.sh ui_institute_ph3_online
Mehta: a weekly Meet link (a strange site refused first; "New Google Meet" offered first), a YouTube Live kept as a lecture, a class recording,
two lectures in one chapter (the title comes from the pasted link; a private video is warned about), and the chapter's order.
Riya: Join on Meet from Today, the YouTube Live inside JeeLive, Physics > chapter > Start, pause at 5:00, "Continue watching", resume,
the end counts it watched and "Up next" plays part 2. Mehta: 50% watched, who joined, attendance filled from Join and saved.
Meet, YouTube (its player script too), Vimeo and thumbnails are answered inside the test browser: no outside site is called. 340 px and Android fit."""
import asyncio, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, open_dev, shot  # noqa: E402

IID, NOW, TOM, LATER, YTC, MB, PHY, KID = B['iid'], B['c_now'], B['c_tom'], B['c_later'], B['c_yt'], B['batch'], B['phy'], B['kid']
HOME = f'{BASE}/institute/{IID}'
YT, YT2, YT3 = 'dQw4w9WgXcQ', 'aBcDeFgHiJk', 'kJQP7kiw5Fk'
STUB = '<!doctype html><title>stub</title><h1>outside site (test stub)</h1>'
# YouTube's player script, stood in for: it makes a plain iframe, and the walk moves its clock and fires pause / end itself.
FAKE_YT = """window.YT={PlayerState:{ENDED:0,PLAYING:1,PAUSED:2},Player:function(el,o){var f=document.createElement('iframe');
f.src='https://www.youtube-nocookie.com/embed/'+o.videoId+'?fake=1';f.setAttribute('data-testid','fake-yt');el.replaceWith(f);var me=this;me.t=0;me.len=600;
window.__yt=me;window.__ytOpts=o;me.getCurrentTime=function(){return me.t};me.getDuration=function(){return me.len};me.destroy=function(){};
me.fire=function(s){o.events.onStateChange({data:s})};}};setTimeout(function(){window.onYouTubeIframeAPIReady&&window.onYouTubeIframeAPIReady()},0);"""


async def words(page, tid):
    return ' '.join((await page.get_by_test_id(tid).first.inner_text()).split())


async def stub_outside(ctx):
    for pat in ('https://meet.google.com/**', 'https://www.youtube-nocookie.com/**', 'https://zoom.us/**', 'https://player.vimeo.com/**'):
        await ctx.route(pat, lambda r: r.fulfill(status=200, body=STUB, content_type='text/html'))
    await ctx.route('https://www.youtube.com/iframe_api', lambda r: r.fulfill(status=200, body=FAKE_YT, content_type='text/javascript'))
    await ctx.route('https://i.ytimg.com/**', lambda r: r.fulfill(status=204, body=''))


async def order(page):
    return [x.replace('oc-lecture-open-', '') for x in await page.locator('[data-testid^="oc-lecture-open-"]').evaluate_all('e=>e.map(x=>x.dataset.testid)')]


async def add_lecture(page, url, title=None, chapter='Rotational Motion'):
    await page.get_by_test_id('ol-add').click(); await page.get_by_test_id('ol-form').wait_for(timeout=8000)
    await page.get_by_test_id('ol-form-url').fill(url); await page.get_by_test_id('ol-form-info').wait_for(timeout=8000)
    await page.wait_for_timeout(300)
    if title:
        await page.get_by_test_id('ol-form-title').fill(title)
    await page.get_by_test_id('ol-form-batch-' + MB).click()
    await page.get_by_test_id('ol-form-subject').click(); await page.wait_for_timeout(300); await page.get_by_test_id('ol-form-subject-' + PHY).click()
    await page.get_by_test_id('ol-form-chapter').fill(chapter); await page.get_by_test_id('ol-form-save').click()
    await page.get_by_test_id('ol-form').wait_for(state='detached', timeout=10000)


async def teacher_live(page):
    await page.goto(HOME + '/online', wait_until='domcontentloaded'); await page.get_by_test_id('ol-class-' + NOW).wait_for(timeout=25000)
    say('the Online classes tab is in the menu', await page.get_by_test_id('institute-tab-online').count() == 1)
    await page.get_by_test_id('ol-edit-' + NOW).click(); await page.get_by_test_id('ol-link-dialog').wait_for(timeout=8000)
    makes = await page.locator('[data-testid^="ol-make-"]').evaluate_all('e=>e.map(x=>x.dataset.testid)')
    say('"make the meeting first": Google Meet first, then YouTube Live, Teams, Zoom', makes == ['ol-make-meet', 'ol-make-ytlive', 'ol-make-teams', 'ol-make-zoom']
        and await page.get_by_test_id('ol-make-meet').get_attribute('href') == 'https://meet.google.com/new', makes)
    say('a weekly class starts on "every class of this weekly class"', await page.get_by_test_id('ol-scope-series').is_checked())
    await page.get_by_test_id('ol-url').fill('https://evil.example.com/meet'); await page.get_by_test_id('ol-link-save').click()
    await page.wait_for_timeout(1200)
    say('a strange site is refused and the dialog stays open', await page.get_by_test_id('ol-link-dialog').count() == 1 and await page.get_by_text('Use a Google Meet, YouTube Live').count() >= 1)
    await page.get_by_test_id('ol-url').fill('meet.google.com/abc-defg-hij')
    say('the pasted link is recognised as it is typed', 'Google Meet link' in await words(page, 'ol-url-kind'))
    await shot(page, 'ph3ol_01_link_dialog')
    await page.get_by_test_id('ol-link-save').click(); await page.get_by_test_id('ol-link-' + NOW).wait_for(timeout=10000)
    say('saved: Google Meet, weekly, on today and tomorrow', 'Google Meet · weekly' in await words(page, 'ol-link-' + NOW) and await page.get_by_test_id('ol-link-' + TOM).count() == 1)
    await page.get_by_test_id('ol-edit-' + YTC).click(); await page.get_by_test_id('ol-url').fill(f'https://www.youtube.com/live/{YT}')
    await page.get_by_test_id('ol-link-save').click(); await page.get_by_test_id('ol-link-' + YTC).wait_for(timeout=10000)
    say('the Chemistry class goes live on YouTube', 'YouTube Live' in await words(page, 'ol-link-' + YTC))
    await page.get_by_test_id('ol-keeplive-' + YTC).click(); await page.get_by_test_id('ol-form').wait_for(timeout=8000)
    say('"Keep the live as a lecture" brings the live video\'s link', await page.get_by_test_id('ol-form-url').input_value() == f'https://www.youtube.com/live/{YT}')
    await page.get_by_test_id('ol-form-save').click(); await page.locator(f'[data-testid="ol-class-{YTC}"] .ol-rec').first.wait_for(timeout=10000)
    say('the live is now a lecture of that class', await page.locator(f'[data-testid="ol-class-{YTC}"] .ol-rec').count() == 1)
    await page.get_by_test_id('ol-addrec-' + NOW).click(); await page.get_by_test_id('ol-form').wait_for(timeout=8000)
    await page.get_by_test_id('ol-form-url').fill('https://zoom.us/rec/share/abcDEF123'); await page.get_by_test_id('ol-form-save').click()
    await page.locator(f'[data-testid="ol-class-{NOW}"] .ol-rec').first.wait_for(timeout=10000)
    say('the Physics class shows its Zoom recording', await page.locator(f'[data-testid="ol-class-{NOW}"] .ol-rec').count() == 1)
    await shot(page, 'ph3ol_02_teacher_live')
    K.no_errors(page, 'teacher live')


async def teacher_course(page):
    await page.goto(HOME + '/online?view=recordings', wait_until='domcontentloaded'); await page.get_by_test_id('ol-add').wait_for(timeout=25000)
    await add_lecture(page, f'https://youtu.be/{YT3}')
    await page.get_by_test_id('ol-add').click(); await page.get_by_test_id('ol-form').wait_for(timeout=8000)
    await page.get_by_test_id('ol-form-url').fill(f'https://youtu.be/{YT2}'); await page.get_by_test_id('ol-form-info').wait_for(timeout=8000)
    say('a private YouTube video is warned about before saving', 'Students cannot play this video' in await words(page, 'ol-form-info'))
    await page.get_by_test_id('ol-form-cancel').click()
    await add_lecture(page, 'https://vimeo.com/123456789', title='Rotation, part 2', chapter='rotational motion')
    await page.get_by_test_id('oc-subject-' + PHY).click(); await page.get_by_test_id('oc-chapter-rotational-motion').wait_for(timeout=10000)
    names = await page.locator('[data-testid^="oc-chapter-name-"]').all_inner_texts()
    say('Physics: "Rotational Motion" (both spellings, one chapter), then Other lectures', names == ['Rotational Motion', 'Other lectures'], names)
    say('...2 lectures, 0% watched', '2' in await words(page, 'oc-chapter-rotational-motion') and '0% watched' in await words(page, 'oc-chapter-stat-rotational-motion'))
    await shot(page, 'ph3ol_03_teacher_course')
    await page.get_by_test_id('oc-chapter-open-rotational-motion').click(); await page.get_by_test_id('oc-lectures').wait_for(timeout=10000)
    l1, l2 = await order(page)
    say('the title came from the pasted link', await words(page, 'oc-lecture-title-' + l1) == 'Rotation explained (TEST stub)')
    await page.get_by_test_id('oc-move-up-' + l2).click(); await page.wait_for_timeout(1500)
    say('part 2 moved up', await order(page) == [l2, l1])
    await page.get_by_test_id('oc-move-down-' + l2).click(); await page.wait_for_timeout(1500)
    say('...and back down', await order(page) == [l1, l2])
    await shot(page, 'ph3ol_04_teacher_chapter')
    K.no_errors(page, 'teacher course')
    return l1, l2


async def student(page, ctx, l1, l2):
    await page.goto(HOME, wait_until='domcontentloaded'); await page.get_by_test_id('td-student').wait_for(timeout=25000)
    say("Riya's Today: Join on Google Meet, Watch live here, 4 new lectures", 'Join on Google Meet' in await words(page, 'td-join-' + NOW)
        and 'Watch live here' in await words(page, 'td-join-' + YTC) and '4 lectures not opened this week' in await words(page, 'td-lectures'), await words(page, 'td-lectures'))
    async with ctx.expect_page(timeout=15000) as info:
        await page.get_by_test_id('td-join-' + NOW).click()
    tab = await info.value
    await tab.wait_for_url('**meet.google.com/**', timeout=15000)
    say('Join opens Meet in a new tab', tab.url == 'https://meet.google.com/abc-defg-hij', tab.url)
    await tab.close()
    await page.get_by_test_id('td-join-' + YTC).click(); await page.get_by_test_id('ol-live-watch').wait_for(timeout=10000)
    src = await page.get_by_test_id('ol-live-frame').get_attribute('src')
    say('the YouTube Live plays here, from the no-cookie player', src == f'https://www.youtube-nocookie.com/embed/{YT}?rel=0&autoplay=1', src)
    await page.get_by_test_id('ol-live-close').click()
    await page.goto(HOME + '/online', wait_until='domcontentloaded'); await page.get_by_test_id('ol-class-' + NOW).wait_for(timeout=25000)
    say('Online classes: Join now, tomorrow "Join opens", Chemistry later in the classroom', await page.get_by_test_id('ol-join-' + NOW).count() == 1
        and 'Join opens' in await words(page, f'ol-join-{TOM}-later') and await page.get_by_test_id('ol-inclass-' + LATER).count() == 1)
    say('no Meet address is anywhere on her page', 'abc-defg-hij' not in await page.content())
    await page.get_by_test_id('online-view-recordings').click(); await page.get_by_test_id('oc-subject-' + PHY).wait_for(timeout=15000)
    await page.get_by_test_id('oc-subject-' + PHY).click(); await page.get_by_test_id('oc-chapter-rotational-motion').wait_for(timeout=10000)
    say('Physics: 0/3 watched; the chapter says Start', '0/3 watched' in await words(page, 'oc-subject-' + PHY) and 'Start' in await words(page, 'oc-chapter-play-rotational-motion'))
    await shot(page, 'ph3ol_05_student_course')
    await page.get_by_test_id('oc-chapter-play-rotational-motion').click(); await page.get_by_test_id('fake-yt').wait_for(timeout=15000)
    say('Start plays lecture 1 of 2 with the playlist beside it', 'Lecture 1 of 2' in await words(page, 'ol-player-where')
        and await page.locator('[data-testid^="ol-pl-"]').count() == 2 and await page.evaluate('window.__ytOpts.playerVars.start') == 0)
    await shot(page, 'ph3ol_06_player')
    await page.evaluate('window.__yt.t=300;window.__yt.fire(2)'); await page.wait_for_timeout(1500)
    await page.get_by_test_id('ol-player-close').click(); await page.get_by_test_id('oc-chapter-view').wait_for(timeout=10000)
    say('back in the chapter: part 1 says "Resume at 5:00"', 'Resume at 5:00' in await words(page, 'oc-lecture-' + l1), await words(page, 'oc-lecture-' + l1))
    await page.get_by_test_id('oc-back').click(); await page.get_by_test_id('oc-continue-' + l1).wait_for(timeout=10000)
    say('"Continue watching" offers part 1 at 5:00', 'resume at 5:00' in await words(page, 'oc-continue-' + l1))
    await page.get_by_test_id('oc-continue-' + l1).click(); await page.get_by_test_id('fake-yt').wait_for(timeout=15000)
    say('...and it starts again at 5:00', await page.evaluate('window.__ytOpts.playerVars.start') == 300)
    await page.evaluate('window.__yt.t=600;window.__yt.fire(0)'); await page.get_by_test_id('ol-upnext').wait_for(timeout=10000)
    await page.wait_for_function("() => (document.querySelector('[data-testid=ol-player-watched]')?.textContent || '').includes('Watched (undo)')", timeout=10000)
    say('the end counts it watched by itself and offers part 2', 'Watched (undo)' in await words(page, 'ol-player-watched') and 'Rotation, part 2' in await words(page, 'ol-upnext'))
    await page.get_by_test_id('ol-upnext-now').click(); await page.get_by_test_id('ol-frame').wait_for(timeout=10000)
    src = await page.get_by_test_id('ol-frame').get_attribute('src')
    say('"Play now" opens part 2 on Vimeo, lecture 2 of 2, part 1 ticked in the playlist', src == 'https://player.vimeo.com/video/123456789'
        and 'Lecture 2 of 2' in await words(page, 'ol-player-where') and await page.locator(f'[data-testid="ol-pl-{l1}"] .op-n.is-done').count() == 1, src)
    await page.get_by_test_id('ol-player-close').click(); await page.get_by_test_id('oc-chapter-stat-rotational-motion').wait_for(timeout=10000)
    say('the chapter: 1 of 2 watched, Continue', '1 of 2 watched' in await words(page, 'oc-chapter-stat-rotational-motion') and 'Continue' in await words(page, 'oc-chapter-play-rotational-motion'))
    K.no_errors(page, 'student')


async def teacher_sees(page, l1):
    await page.goto(f'{HOME}/online?view=recordings&subject={PHY}', wait_until='domcontentloaded'); await page.get_by_test_id('oc-chapter-stat-rotational-motion').wait_for(timeout=25000)
    say('Mehta sees the chapter 50% watched', '50% watched' in await words(page, 'oc-chapter-stat-rotational-motion'), await words(page, 'oc-chapter-stat-rotational-motion'))
    await page.get_by_test_id('oc-chapter-open-rotational-motion').click(); await page.get_by_test_id('oc-lecture-stat-' + l1).wait_for(timeout=10000)
    say('...part 1: 1/1 watched', '1/1 watched' in await words(page, 'oc-lecture-stat-' + l1))
    await page.get_by_test_id('oc-watch-list').wait_for(timeout=10000)
    say('the chapter\'s Students: Riya 1/2, part way; "Remind 1"', '1/2' in await words(page, 'oc-watch-count-' + KID) and 'Part way' in await words(page, 'oc-watch-state-' + KID)
        and 'Remind 1' in await words(page, 'oc-watch-remind'), await words(page, 'oc-watch'))
    await page.get_by_test_id('oc-watch-only-incomplete').click(); await page.wait_for_timeout(600)
    say('"Not finished" keeps Riya', await page.get_by_test_id('oc-watch-row-' + KID).count() == 1)
    await page.get_by_test_id('oc-watch-remind').click(); await page.get_by_text('Reminder sent to 1 student').first.wait_for(timeout=10000); await page.wait_for_timeout(600)
    say('"Remind": sent to Riya once, then "Reminded today" (off)', 'Reminded today' in await words(page, 'oc-watch-remind') and await page.get_by_test_id('oc-watch-remind').is_disabled())
    await shot(page, 'ph3ol_06b_watch')
    await page.get_by_test_id('oc-lecture-open-' + l1).click(); await page.get_by_test_id('ol-detail-students').wait_for(timeout=10000)
    say('...the list says Riya watched it', 'TEST Riya Sharma Watched' in await words(page, 'ol-detail-students'), await words(page, 'ol-detail-students'))
    await page.get_by_test_id('ol-detail-close').click()
    await page.goto(HOME + '/online', wait_until='domcontentloaded'); await page.get_by_test_id('ol-joined-open-' + NOW).wait_for(timeout=25000)
    say('the class says 1 joined', '1 joined' in await words(page, 'ol-joined-open-' + NOW))
    await page.get_by_test_id('ol-joined-open-' + NOW).click(); await page.get_by_test_id('ol-joined-list').wait_for(timeout=8000)
    say('...Riya joined', 'TEST Riya Sharma Joined' in await words(page, 'ol-joined-list'))
    await page.get_by_test_id('ol-joined-attendance').click(); await page.get_by_test_id('att-sheet').wait_for(timeout=10000)
    await page.get_by_test_id('att-present-' + KID).wait_for(timeout=10000)
    say('"Mark attendance from Join" opens the sheet with Riya present and says how it was filled',
        await page.get_by_test_id('att-present-' + KID).get_attribute('aria-checked') == 'true' and await page.get_by_test_id('att-prefill-note').count() == 1)
    await shot(page, 'ph3ol_07_attendance')
    await page.get_by_test_id('att-save').click(); await page.get_by_test_id('att-sheet').wait_for(state='detached', timeout=10000)
    say('one tap saves the attendance', await page.get_by_text('Saved: 1 present').count() >= 1)
    K.no_errors(page, 'teacher sees')


async def phone(pw, dev, l1):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await stub_outside(ctx)
        await K.sign_in(page, B['phones'][2])
        await page.goto(HOME + '/online', wait_until='domcontentloaded'); await page.get_by_test_id('ol-class-' + NOW).wait_for(timeout=25000); await page.wait_for_timeout(500)
        await no_sideways(page, f'{dev} live classes'); await shot(page, f'ph3ol_{dev}_live')
        await page.goto(f'{HOME}/online?view=recordings&subject={PHY}', wait_until='domcontentloaded'); await page.get_by_test_id('oc-chapters').wait_for(timeout=25000)
        await page.wait_for_timeout(500); await no_sideways(page, f'{dev} course'); await shot(page, f'ph3ol_{dev}_course')
        await page.goto(f'{HOME}/online?view=recordings&subject={PHY}&chapter=rotational%20motion', wait_until='domcontentloaded')
        await page.get_by_test_id('oc-lectures').wait_for(timeout=25000); await page.wait_for_timeout(500); await no_sideways(page, f'{dev} chapter'); await shot(page, f'ph3ol_{dev}_chapter')
        await page.get_by_test_id('oc-lecture-open-' + l1).click(); await page.get_by_test_id('ol-player-list').wait_for(timeout=15000)
        await page.wait_for_timeout(600); await no_sideways(page, f'{dev} player'); await shot(page, f'ph3ol_{dev}_player')
        await page.goto(HOME + '/notices', wait_until='domcontentloaded'); await page.locator('[data-testid^="notice-reminder-"]').first.wait_for(timeout=25000)
        say(f'{dev}: Riya\'s Notices has the teacher\'s lecture reminder', 'Rotational Motion' in await page.locator('.nt-item').first.inner_text())
        await no_sideways(page, f'{dev} notices'); await shot(page, f'ph3ol_{dev}_notice')
        K.no_errors(page, dev)
    finally:
        await br.close()
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page, B['phones'][1])
        await page.goto(HOME + '/online', wait_until='domcontentloaded'); await page.get_by_test_id('ol-edit-' + LATER).wait_for(timeout=25000)
        await page.get_by_test_id('ol-edit-' + LATER).click(); await page.get_by_test_id('ol-link-dialog').wait_for(timeout=8000); await page.wait_for_timeout(400)
        await no_sideways(page, f'{dev} link dialog'); await shot(page, f'ph3ol_{dev}_link')
        await page.keyboard.press('Escape')
        await page.goto(f'{HOME}/online?view=recordings&subject={PHY}&chapter=rotational%20motion', wait_until='domcontentloaded')
        await page.get_by_test_id('oc-watch-list').wait_for(timeout=25000); await page.wait_for_timeout(500)
        await page.get_by_test_id('oc-watch').scroll_into_view_if_needed(); await no_sideways(page, f'{dev} watch list'); await shot(page, f'ph3ol_{dev}_watch')
        K.no_errors(page, dev + ' teacher')
    finally:
        await br.close()


async def walk(pw, phone_no, fn, *args):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await stub_outside(ctx)
        await K.sign_in(page, phone_no)
        return await fn(page, ctx, *args) if fn is student else await fn(page, *args)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        await walk(pw, B['phones'][1], teacher_live)
        l1, l2 = await walk(pw, B['phones'][1], teacher_course)
        await walk(pw, B['phones'][2], student, l1, l2)
        await walk(pw, B['phones'][1], teacher_sees, l1)
        for dev in ('chromium_340', 'android_phone'):
            await phone(pw, dev, l1)
    K.total()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
