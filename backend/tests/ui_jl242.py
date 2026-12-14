"""TEST-ONLY iteration 242 UI walk (JLive Command tracking) via local Playwright against the preview frontend, /api routed to
tests/jl_bridge242.py (127.0.0.1:8785). Requests to the collector (tribeapp.pro) and wa.me are BLOCKED, so jl stays its own
queue (window.jl.q) and the walk reads what the site asked jl.js to do. Run: python tests/ui_jl242.py desk mob
"""
import asyncio, json, os, re, sys
os.environ['BRIDGE_PORT'] = '8785'
os.environ['BRIDGE_OUT'] = '/tmp/uibridge242'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ui_cut210 as U  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

U.B = json.load(open('/tmp/uibridge242/bridge.json'))
SS = '/app/.screenshots/ui242'; os.makedirs(SS, exist_ok=True)
say, BASE = U.say, U.BASE
Q = "(m) => (window.jl && window.jl.q || []).filter(x => x[0] === m).map(x => Array.from(x[1]))"


async def opened(pw, role, size):
    br, page, bad, logs = await U.open_as(pw, role, size)
    seen = []
    async def block(route):
        seen.append(route.request.url[:80]); await route.abort()
    await page.route('https://tribeapp.pro/**', block)
    await page.route('https://wa.me/**', block)
    return br, page, bad, logs, seen


async def shot(page, name):
    await page.screenshot(path=f'{SS}/{name}.jpeg', quality=30, full_page=False)


async def api(page, path, method='GET', body=None):
    return await page.evaluate("""async ([p, m, b]) => { const r = await fetch(p, {method: m, credentials: 'include', headers: {'Content-Type': 'application/json'},
        body: b ? JSON.stringify(b) : undefined}); const j = await r.json(); return j && j.data !== undefined && j.meta ? j.data : j; }""", [BASE + '/api' + path, method, body])


async def desk(pw):
    br, page, bad, logs, seen = await opened(pw, 'anon', 'desk')
    try:
        await page.goto(BASE + '/signup'); await page.get_by_test_id('signup-marketing-consent').wait_for(timeout=30000)
        say('jl.js: the snippet loads it from the collector (request seen, blocked here)', any('tribeapp.pro/api/sdk/v1/jl.js' in s for s in seen), seen[:3])
        init = await page.evaluate(Q, 'init')
        say('jl.init with the public key and endpoint', init and init[0][0] == 'pk_fNOwNKmRJib_T0Ve5tit8frx' and init[0][1] == {'endpoint': 'https://tribeapp.pro'}, init)
        boxes = [await page.get_by_test_id('signup-consent-' + k).get_attribute('data-state') for k in ('whatsapp', 'sms', 'call', 'email')]
        say('sign-up: four update boxes, none ticked', boxes == ['unchecked'] * 4, boxes)
        say('sign-up: analytics notice under the form', 'first-party analytics' in await page.get_by_test_id('signup-analytics-notice').inner_text())
        await page.get_by_test_id('signup-consent-whatsapp').click()
        await page.get_by_test_id('student-login-phone-input').fill('9811124298')
        await page.locator('#student-pin-input').fill('8261'); await page.locator('#student-confirm-pin-input').fill('8261')
        await shot(page, 'desk_signup')
        await page.get_by_test_id('student-login-continue-button').click(); await page.wait_for_url(re.compile(r'/home'), timeout=30000)
        me = (await api(page, '/auth/session'))['user']
        ids = await page.evaluate(Q, 'identify')
        say('after sign-up: jl.identify(user id), never the phone', ids and ids[-1] == [me['id']] and '9811124298' not in json.dumps(ids), ids)
        pref = await api(page, '/me/preferences')
        say('sign-up saved WhatsApp granted, others unknown', pref['consent']['whatsapp']['status'] == 'granted' and pref['consent']['sms']['status'] == 'unknown' and
            pref['analytics'] is True, pref)
        await page.goto(BASE + '/rank'); await asyncio.sleep(3)
        tr = await page.evaluate(Q, 'track')
        say('rank tool open is forwarded as rank_tool_opened {tool}', any(t[0] == 'rank_tool_opened' and 'tool' in t[1] for t in tr), tr)
        say('page_open is not forwarded (jl.js counts pages itself)', not any(t[0] in ('page_open', 'page_view') for t in tr) and not await page.evaluate(Q, 'page'))
        await page.goto(BASE + '/privacy'); await page.get_by_test_id('privacy-analytics-notice').wait_for(timeout=20000)
        say('privacy page: analytics notice', 'Share usage analytics' in await page.get_by_test_id('privacy-analytics-notice').inner_text())
        await page.goto(BASE + '/profile'); await page.get_by_test_id('invite-link').wait_for(timeout=30000)
        say('profile: invite link from JLive Command', (await page.get_by_test_id('invite-link').inner_text()) == 'https://jeelive.ai/?ref=AB12CD34')
        href = await page.get_by_test_id('invite-whatsapp').get_attribute('href')
        say('profile: WhatsApp share carries the message and link', href.startswith('https://wa.me/?text=') and 'jeelive.ai%2F%3Fref%3DAB12CD34' in href, href)
        await page.get_by_test_id('profile-share-analytics').wait_for(timeout=20000)
        say('profile: Share usage analytics on by default', (await page.get_by_test_id('profile-share-analytics').get_attribute('aria-checked')) == 'true')
        say('profile: WhatsApp updates shows On (from sign-up)', (await page.get_by_test_id('profile-consent-whatsapp').get_attribute('aria-checked')) == 'true')
        await shot(page, 'desk_profile')
        async with page.context.expect_page() as pop:
            await page.get_by_test_id('invite-whatsapp').click()
        await (await pop.value).close()
        tr = await page.evaluate(Q, 'track')
        say('WhatsApp share -> share_sheet_opened {target whatsapp, from profile}', ['share_sheet_opened', {'target': 'whatsapp', 'from': 'profile'}] in tr, tr[-3:])
        await page.get_by_test_id('profile-share-analytics').click(); await asyncio.sleep(1.2)
        pref = await api(page, '/me/preferences')
        say('analytics Off: saved, jl.optOut, jl_optout=1', pref['analytics'] is False and await page.evaluate(Q, 'optOut') and
            await page.evaluate("localStorage.getItem('jl_optout')") == '1', pref)
        await page.get_by_test_id('profile-share-analytics').click(); await asyncio.sleep(1.2)
        say('analytics On again: jl.optIn, jl_optout=0', (await api(page, '/me/preferences'))['analytics'] is True and await page.evaluate(Q, 'optIn') and
            await page.evaluate("localStorage.getItem('jl_optout')") == '0')
        await page.get_by_test_id('profile-consent-sms').click(); await asyncio.sleep(1.2)
        await page.get_by_test_id('profile-consent-whatsapp').click(); await asyncio.sleep(1.2)
        c = (await api(page, '/me/preferences'))['consent']
        say('consent toggles: SMS granted, WhatsApp denied', c['sms']['status'] == 'granted' and c['whatsapp']['status'] == 'denied', c)
        await page.get_by_test_id('app-header-profile-menu').click(); await page.get_by_test_id('logout').click()
        await page.wait_for_url(re.compile(r'/$'), timeout=20000)
        say('sign out: jl.reset', await page.evaluate(Q, 'reset'))
        bad, logs = U.quiet(bad, logs)
        say('desk: no 5xx and no page errors', not [b for b in bad if b[0] >= 500] and not [l for l in logs if 'PAGEERROR' in l], (bad[:5], logs[:3]))
    finally:
        await br.close()


async def returning(pw):
    br, page, bad, logs, seen = await opened(pw, 'riya', 'desk')
    try:
        await page.goto(BASE + '/home'); await asyncio.sleep(4)
        ids = await page.evaluate(Q, 'identify')
        me = (await api(page, '/auth/session'))['user']
        say('returning student: session restore calls jl.identify(id)', ids and ids[-1] == [me['id']], ids)
        say('session user carries his analytics choice', me.get('analytics') is True, me)
        await api(page, '/me/analytics', 'PUT', {'share': False})
        await page.reload(); await asyncio.sleep(4)
        say('turned Off on another device: jl.optOut at restore, no identify', await page.evaluate(Q, 'optOut') and not await page.evaluate(Q, 'identify') and
            await page.evaluate("localStorage.getItem('jl_optout')") == '1')
        await api(page, '/me/analytics', 'PUT', {'share': True})
    finally:
        await br.close()


async def mob(pw):
    br, page, bad, logs, seen = await opened(pw, 'riya', 'mob')
    try:
        await page.goto(BASE + '/profile'); await page.get_by_test_id('profile-share-analytics').wait_for(timeout=30000)
        await U.overflow(page, 'mob profile')
        await page.get_by_test_id('profile-settings').scroll_into_view_if_needed(); await shot(page, 'mob_profile')
    finally:
        await br.close()
    br, page, bad, logs, seen = await opened(pw, 'anon', 'mob')
    try:
        await page.goto(BASE + '/signup'); await page.get_by_test_id('signup-marketing-consent').wait_for(timeout=30000)
        await U.overflow(page, 'mob signup')
        await page.get_by_test_id('signup-marketing-consent').scroll_into_view_if_needed(); await shot(page, 'mob_signup')
    finally:
        await br.close()


async def staff_walk(pw):
    br, page, bad, logs, seen = await opened(pw, 'owner', 'desk')
    try:
        await page.goto(BASE + '/super-admin'); await asyncio.sleep(5)
        say('staff session: never identified to JLive Command', not await page.evaluate(Q, 'identify'))
    finally:
        await br.close()


async def main():
    want = sys.argv[1:] or ['desk', 'returning', 'staff', 'mob']
    async with async_playwright() as pw:
        for name in want:
            try:
                await {'desk': desk, 'returning': returning, 'staff': staff_walk, 'mob': mob}[name](pw)
            except Exception as e:  # noqa: BLE001
                say(f'{name} walk finished', False, repr(e)[:300])
    f = [r for r in U.RESULT if not r[1]]
    print(f'TOTAL {len(U.RESULT)} PASS {len(U.RESULT) - len(f)} FAIL {len(f)}')

asyncio.run(main())
