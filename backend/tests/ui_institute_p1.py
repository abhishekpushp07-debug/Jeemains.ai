"""TEST-ONLY walk: Run Your Institute pocket 1 in real browsers against tests/institute_bridge.py (disposable DB).
Laptop: Home entry + top bar, start an institute with a logo, settings, a second one + switcher, delete + restore, another account shut out,
Super Admin tab (pause / open again / switch Off). Phones 340 and 390: no sideways scroll on Home, landing, start, space, settings."""
import asyncio, io, os, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from PIL import Image  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402

SHOTS = Path('/tmp/inst_p1_shots'); SHOTS.mkdir(exist_ok=True)
LOGO = '/tmp/inst_p1_logo.png'
out = io.BytesIO(); Image.new('RGB', (420, 300), (14, 70, 160)).save(out, 'PNG'); open(LOGO, 'wb').write(out.getvalue())
NAME1, NAME2 = 'TEST_Sharma Classes', 'TEST_Verma Academy'
K.DEVICES['chromium_340'] = ('chromium', 340, 740, K.PHONE, True)  # WebKit is not installed in this pod


async def shot(page, name):
    await page.wait_for_timeout(400); await page.screenshot(path=str(SHOTS / f'{name}.jpg'), quality=35, type='jpeg')


async def no_sideways(page, tag):
    w = await page.evaluate('[document.documentElement.scrollWidth, window.innerWidth]')
    say(f'{tag}: no sideways scroll {w}', w[0] <= w[1] + 1, w)


async def start(page, name, city, exams, logo=False):
    await page.goto(BASE + '/institute/start', wait_until='domcontentloaded')
    await page.get_by_test_id('institute-start-form').wait_for(timeout=30000)
    await page.get_by_test_id('institute-start-name').fill(name)
    await page.get_by_test_id('institute-start-city').fill(city)
    for e in exams:
        await page.get_by_test_id('institute-exam-' + e).click()
    if logo:
        await page.get_by_test_id('institute-start-logo').set_input_files(LOGO)
    await page.get_by_test_id('institute-start-submit').click()
    await page.get_by_test_id('institute-space-name').wait_for(timeout=30000)
    return page.url.rstrip('/').split('/')[-1]


async def open_dev(pw, name):
    """The kit's browser, plus file uploads forwarded byte-for-byte (the kit's generic forward re-sends the body as text)."""
    br, ctx, page = await K.open_dev(pw, name)

    async def upload(route):
        req = route.request
        if req.method != 'POST':
            return await route.fallback()
        hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer', 'content-type', 'content-length')}
        hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
        body = req.post_data_buffer or b''
        print('UPLOAD seen by the browser route:', len(body), 'bytes', flush=True)
        # Chromium does not hand a file part's bytes to a route; the walk re-sends the same picture the page picked
        resp = await ctx.request.post(req.url.replace(BASE, K.API), headers=hd, multipart={
            'file': {'name': 'logo.png', 'mimeType': 'image/png', 'buffer': open(LOGO, 'rb').read()}})
        await route.fulfill(response=resp)
    await page.route(re.compile(r'.*/api/institutes/[0-9a-f-]{36}/logo$'), upload)
    return br, ctx, page


async def laptop(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        await page.get_by_test_id('home-institute-section').wait_for(timeout=20000)
        say('home: institute section with the free offer', await page.get_by_test_id('home-institute-offer').is_visible())
        say('top bar: Run Your Institute shows', await page.get_by_test_id('header-nav-institute').is_visible())
        await shot(page, 'l01_home')
        await page.get_by_test_id('header-nav-institute').click()
        await page.get_by_test_id('institute-landing-title').wait_for(timeout=20000)
        say('landing: offer list', await page.get_by_test_id('institute-offer-list').is_visible())
        say('top bar link marked active on /institute', await page.get_by_test_id('header-nav-institute').get_attribute('aria-current') == 'page')
        await shot(page, 'l02_landing')
        await page.get_by_test_id('institute-start-button').click()
        await page.get_by_test_id('institute-start-form').wait_for(timeout=20000)
        say('start button opens the form', path_is(page, '/institute/start'))
        say('submit disabled until name, city and an exam', await page.get_by_test_id('institute-start-submit').is_disabled())
        await shot(page, 'l03_start')
        iid1 = await start(page, NAME1, 'Kota', ['jee-main', 'neet-ug'], logo=True)
        say('started: name shown', (await page.get_by_test_id('institute-space-name').inner_text()) == NAME1)
        say('started: role Owner', (await page.get_by_test_id('institute-space-role').inner_text()) == 'Owner')
        say('started: overview + settings tabs', await page.get_by_test_id('institute-tab-overview').is_visible() and await page.get_by_test_id('institute-tab-settings').is_visible())
        say('started: usage shows 2 GB drive', '2.0 GB' in (await page.get_by_test_id('institute-usage-drive').inner_text()))
        await shot(page, 'l04_space_pre')
        print('DEBUG logo', await page.evaluate("() => { const i = document.querySelector('.inst-space-logo'); return i ? [i.src, i.complete, i.naturalWidth] : 'no img'; }"),
              await page.evaluate("() => [...document.querySelectorAll('[data-sonner-toast]')].map(t => t.textContent)"), flush=True)
        await page.wait_for_function("() => { const i = document.querySelector('.inst-space-logo'); return i && i.complete && i.naturalWidth > 0; }", timeout=20000)
        say('started: logo picture loads', True)
        await shot(page, 'l04_space')
        await page.get_by_test_id('institute-tab-settings').click()
        await page.get_by_test_id('institute-settings-city').fill('Jaipur')
        await page.get_by_test_id('institute-settings-save').click()
        await page.get_by_text('Saved.').first.wait_for(timeout=15000)
        await page.wait_for_function("() => document.querySelector('[data-testid=institute-space-city]')?.textContent === 'Jaipur'", timeout=15000)
        say('settings: city saved and shown', True)
        await shot(page, 'l05_settings')
        iid2 = await start(page, NAME2, 'Delhi', ['jee-advanced'])
        await page.get_by_test_id('institute-switcher').wait_for(timeout=20000)
        say('second institute: switcher shows', True)
        await page.get_by_test_id('institute-switcher').click(); await page.wait_for_timeout(300)
        await page.get_by_test_id('institute-switch-' + iid1).click()
        await page.wait_for_function(f"() => document.querySelector('[data-testid=institute-space-name]')?.textContent === {NAME1!r}", timeout=20000)
        say('switcher opens the other institute', iid1 in page.url)
        await page.goto(BASE + '/home', wait_until='domcontentloaded')
        await page.get_by_test_id('home-institute-open-' + iid1).wait_for(timeout=20000)
        say('home: both institutes as cards', await page.get_by_test_id('home-institute-open-' + iid2).is_visible())
        await shot(page, 'l06_home_two')
        await page.goto(BASE + f'/institute/{iid2}/settings', wait_until='domcontentloaded')
        await page.get_by_test_id('institute-delete-open').click()
        await page.get_by_test_id('institute-delete-dialog').wait_for(timeout=10000)
        say('delete: confirm disabled until the name is typed', await page.get_by_test_id('institute-delete-confirm').is_disabled())
        await page.get_by_test_id('institute-delete-confirm-input').fill(NAME2.lower())
        await page.get_by_test_id('institute-delete-confirm').click()
        await page.get_by_test_id('institute-deleted-' + iid2).wait_for(timeout=20000)
        say('delete: back on landing with a restore card', path_is(page, '/institute'))
        await shot(page, 'l07_deleted')
        await page.get_by_test_id('institute-restore-' + iid2).click()
        await page.get_by_test_id('institute-open-' + iid2).wait_for(timeout=20000)
        say('restore: the institute is back', True)
        await K.sign_out(page)
        await page.wait_for_timeout(1500)
        await K.sign_in(page, B['phones'][1])
        await page.goto(BASE + '/institute/' + iid1, wait_until='domcontentloaded')
        await page.get_by_test_id('institute-closed').wait_for(timeout=20000)
        say('another account: shut out of the institute', NAME1 not in await page.content())
        await shot(page, 'l08_closed')
        K.no_errors(page, 'laptop')
        return iid1
    finally:
        await br.close()


def path_is(page, p):
    return K.path_of(page).split('?')[0].rstrip('/') == p


async def owner_login(page):
    await page.goto(BASE + '/owner-login', wait_until='domcontentloaded')
    await page.get_by_test_id('login-email-input').fill(B['owner']['email'])
    await page.get_by_test_id('login-password-input').fill(B['owner']['password'])
    await page.get_by_test_id('login-submit-button').click()
    await page.wait_for_url(re.compile(r'.*/super-admin.*'), timeout=45000)


async def super_admin(pw, iid):
    br, ctx, page = await K.open_dev(pw, 'laptop')
    try:
        await owner_login(page)
        await page.goto(BASE + '/super-admin/institutes', wait_until='domcontentloaded')
        await page.get_by_test_id('admin-institutes-page').wait_for(timeout=30000)
        await page.get_by_test_id('institute-row-' + iid).wait_for(timeout=20000)
        say('admin: switch shows Everyone chosen', await page.get_by_test_id('institutes-mode-all').get_attribute('aria-checked') == 'true')
        say('admin: total 2 institutes', '2 institutes' in (await page.get_by_test_id('institutes-total').inner_text()).lower())
        say('admin: row stats show students/staff/drive', 'staff' in await page.get_by_test_id('institute-row-stats-' + iid).inner_text())
        await shot(page, 'a01_admin')
        await page.get_by_test_id('institute-limits-' + iid).click()
        await page.get_by_test_id('institute-limits-dialog').wait_for(timeout=10000)
        await page.get_by_test_id('institute-limit-drive').fill('5')
        await page.get_by_test_id('institute-limits-save').click()
        await page.wait_for_function(f"() => document.querySelector('[data-testid=institute-row-stats-{iid}]')?.textContent.includes('5.0 GB')", timeout=15000)
        say('admin: per-institute drive limit 5 GB shown', True)
        await page.get_by_test_id('institute-pause-' + iid).click()
        await page.get_by_test_id('institute-pause-reason').fill('TEST checking a complaint')
        await page.get_by_test_id('institute-pause-confirm').click()
        await page.wait_for_function(f"() => document.querySelector('[data-testid=institute-row-status-{iid}]')?.textContent.includes('Paused')", timeout=15000)
        say('admin: pause shows Paused', True)
        await shot(page, 'a02_paused')
        return br, page
    except Exception:
        await br.close(); raise


async def paused_view(pw, iid):
    br, ctx, page = await K.open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        await page.goto(BASE + '/institute/' + iid, wait_until='domcontentloaded')
        await page.get_by_test_id('institute-paused').wait_for(timeout=20000)
        say('owner of a paused institute sees the pause note', True)
        await shot(page, 'l09_paused')
    finally:
        await br.close()


async def phone(pw, dev, iid):
    br, ctx, page = await K.open_dev(pw, dev)
    try:
        await K.sign_in(page)
        await page.get_by_test_id('home-institute-section').wait_for(timeout=20000)
        await page.get_by_test_id('home-institute-section').scroll_into_view_if_needed()
        await no_sideways(page, dev + ' home'); await shot(page, dev + '_home')
        for p, tid in (('/institute', 'institute-landing'), ('/institute/start', 'institute-start-form'), ('/institute/' + iid, 'institute-overview'),
                       (f'/institute/{iid}/settings', 'institute-settings')):
            await page.goto(BASE + p, wait_until='domcontentloaded')
            await page.get_by_test_id(tid).wait_for(timeout=20000)
            await no_sideways(page, f'{dev} {p}'); await shot(page, dev + '_' + tid)
        K.no_errors(page, dev)
    finally:
        await br.close()


async def switch_off(page):
    await page.get_by_test_id('institutes-mode-off').click()
    await page.get_by_test_id('institutes-settings-save').click()
    await page.get_by_text('Run Your Institute is Off').first.wait_for(timeout=15000)


async def off_view(pw):
    br, ctx, page = await K.open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        await page.wait_for_timeout(2500)
        say('off: no Home section', await page.get_by_test_id('home-institute-section').count() == 0)
        say('off: no top bar item', await page.get_by_test_id('header-nav-institute').count() == 0)
        await page.goto(BASE + '/institute', wait_until='domcontentloaded')
        await page.wait_for_url(re.compile(r'.*/home$'), timeout=20000)
        say('off: /institute goes back to Home', True)
        await shot(page, 'l10_off_home')
        K.no_errors(page, 'off')
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        iid = await laptop(pw)
        for dev in ('chromium_340', 'android_phone'):
            await phone(pw, dev, iid)
        br, page = await super_admin(pw, iid)
        try:
            await paused_view(pw, iid)
            await page.get_by_test_id('institute-unpause-' + iid).click()
            await page.wait_for_function(f"() => document.querySelector('[data-testid=institute-row-status-{iid}]')?.textContent.includes('Active')", timeout=15000)
            say('admin: open again shows Active', True)
            await switch_off(page)
            say('admin: switch now Off', await page.get_by_test_id('institutes-mode-off').get_attribute('aria-checked') == 'true')
            K.no_errors(page, 'super admin')
        finally:
            await br.close()
        await off_view(pw)
    K.total()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
