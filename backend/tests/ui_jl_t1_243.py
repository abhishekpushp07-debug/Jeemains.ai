"""TEST-ONLY T1 extra UI walk (iteration 243, JLive Command tracking) against the preview frontend with /api routed to the
tests/jl_bridge242.py bridge (127.0.0.1:8785, disposable DB, collector mocked). tribeapp.pro and wa.me are BLOCKED.
Run via: bash /root/p2/solo.sh bash /root/p2/jl_ui_t1.sh  -> /root/p2/ui243_t1.log
"""
import asyncio, json, os, re, sys
os.environ['BRIDGE_PORT'] = '8785'
os.environ['BRIDGE_OUT'] = '/tmp/uibridge242'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ui_cut210 as U  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

U.B = json.load(open('/tmp/uibridge242/bridge.json'))
U.SIZES['tab'] = (768, 1024)
SS = '/app/.screenshots/ui243_t1'; os.makedirs(SS, exist_ok=True)
say, BASE = U.say, U.BASE
Q = "(m) => (window.jl && window.jl.q || []).filter(x => x[0] === m).map(x => Array.from(x[1]))"


async def opened(pw, role, size, init=None):
    br, page, bad, logs = await U.open_as(pw, role, size)
    seen = []
    async def block(route):
        seen.append(route.request.url[:80]); await route.abort()
    await page.route('https://tribeapp.pro/**', block)
    await page.route('https://wa.me/**', block)
    if init:
        await page.context.add_init_script(init)
    return br, page, bad, logs, seen


async def shot(page, name):
    await page.screenshot(path=f'{SS}/{name}.jpeg', quality=40, full_page=False)


async def riya_profile(pw, size):
    br, page, bad, logs, seen = await opened(pw, 'riya', size)
    ev = []
    page.on('response', lambda r: ev.append(r.status) if r.url.endswith('/api/events') and r.request.method == 'POST' else None)
    try:
        await page.goto(BASE + '/home'); await asyncio.sleep(3)
        await page.goto(BASE + '/profile'); await page.get_by_test_id('invite-link').wait_for(timeout=30000)
        await page.get_by_test_id('profile-share-analytics').wait_for(timeout=20000)
        say(f'{size}: invite + privacy cards visible', await page.get_by_test_id('invite-friends').is_visible() and await page.get_by_test_id('profile-privacy').is_visible())
        await U.overflow(page, f'{size} profile')
        await page.get_by_test_id('profile-settings').scroll_into_view_if_needed(); await shot(page, f'{size}_profile_settings')
        # the My Tests library below still works
        await page.get_by_test_id('my-tests-total').wait_for(timeout=20000)
        b1 = await page.get_by_test_id('profile-settings').bounding_box(); b2 = await page.get_by_test_id('my-tests-tab-completed').bounding_box()
        say(f'{size}: My Tests tabs sit below the new cards', b1 and b2 and b2['y'] > b1['y'] + b1['height'] - 2, (b1, b2))
        await page.get_by_test_id('my-tests-tab-completed').click(); await asyncio.sleep(1.5)
        say(f'{size}: My Tests Completed tab opens (URL + total line)', 'tab=completed' in page.url and await page.get_by_test_id('my-tests-total').is_visible(), page.url)
        await page.get_by_test_id('my-tests-search').fill('zzz'); await asyncio.sleep(1.5)
        say(f'{size}: My Tests search still filters', 'q=zzz' in page.url and '0 ' in await page.get_by_test_id('my-tests-total').inner_text(),
            await page.get_by_test_id('my-tests-total').inner_text())
        say(f'{size}: site events POST /api/events returned 204 (unchanged contract)', ev and all(s == 204 for s in ev), ev)
        r = await page.evaluate("async (u) => (await fetch(u, {method:'POST', credentials:'include', headers:{'Content-Type':'application/json'}, body: JSON.stringify({name:'rank_tool_open', vid:'TEST-vid-1', props:{tool:'rank'}})})).status", BASE + '/api/events')
        say(f'{size}: direct POST /api/events (rank_tool_open) 204', r == 204, r)
        bad, logs = U.quiet(bad, logs)
        say(f'{size}: no 5xx / page errors', not [b for b in bad if b[0] >= 500] and not [l for l in logs if 'PAGEERROR' in l], (bad[:5], logs[:3]))
    finally:
        await br.close()


async def owner_profile(pw):
    br, page, bad, logs, seen = await opened(pw, 'owner', 'desk')
    try:
        await page.goto(BASE + '/profile'); await page.get_by_test_id('profile-page').wait_for(timeout=30000); await asyncio.sleep(2)
        say('staff profile: no Invite/Privacy cards (no 403 noise)', await page.get_by_test_id('profile-settings').count() == 0)
    finally:
        await br.close()


async def signup_ref(pw):
    # A fake jl with ref() (jl.js itself is blocked): the snippet keeps an existing window.jl, so refCode() reads it.
    init = "window.jl = {q: [], ref: () => 'REFT1234'};"
    br, page, bad, logs, seen = await opened(pw, 'anon', 'desk', init)
    bodies = []
    page.on('request', lambda r: bodies.append(r.post_data) if r.url.endswith('/api/auth/phone/signup') else None)
    try:
        await page.goto(BASE + '/signup'); await page.get_by_test_id('signup-marketing-consent').wait_for(timeout=30000)
        await page.get_by_test_id('signup-consent-sms').click()
        st = await page.get_by_test_id('signup-consent-sms').get_attribute('data-state')
        await page.get_by_test_id('signup-consent-email').click(); await page.get_by_test_id('signup-consent-email').click()
        st2 = await page.get_by_test_id('signup-consent-email').get_attribute('data-state')
        say('signup: a box ticks, and unticks again', st == 'checked' and st2 == 'unchecked', (st, st2))
        txt = await page.get_by_test_id('signup-marketing-consent').inner_text()
        say('signup: the four channels are labelled', all(w in txt for w in ('WhatsApp', 'SMS', 'calls', 'email')), txt[:200])
        await page.get_by_test_id('student-login-phone-input').fill('9811124297')
        await page.locator('#student-pin-input').fill('8261'); await page.locator('#student-confirm-pin-input').fill('8261')
        await page.get_by_test_id('student-login-continue-button').click(); await page.wait_for_url(re.compile(r'/home'), timeout=30000)
        b = json.loads(bodies[0]) if bodies else {}
        say('signup body: ref from jl.ref() and consent picks sent', b.get('ref') == 'REFT1234' and b.get('marketing_consent') ==
            {'whatsapp': False, 'sms': True, 'call': False, 'email': False}, b)
        say('signup body: no name or extra PII added', set(b) <= {'phone', 'pin', 'confirm_pin', 'source', 'ref', 'marketing_consent'}, sorted(b))
    finally:
        await br.close()
    br, page, bad, logs, seen = await opened(pw, 'anon', 'desk')
    bodies = []
    page.on('request', lambda r: bodies.append(r.post_data) if r.url.endswith('/api/auth/phone/signup') else None)
    try:
        await page.goto(BASE + '/signup'); await page.get_by_test_id('signup-marketing-consent').wait_for(timeout=30000)
        await page.get_by_test_id('student-login-phone-input').fill('9811124296')
        await page.locator('#student-pin-input').fill('8261'); await page.locator('#student-confirm-pin-input').fill('8261')
        await page.get_by_test_id('student-login-continue-button').click(); await page.wait_for_url(re.compile(r'/home'), timeout=30000)
        b = json.loads(bodies[0]) if bodies else {}
        say('signup without jl.ref (jl.js blocked): sign-up still works, no ref, nothing ticked', 'ref' not in b and
            b.get('marketing_consent') == {'whatsapp': False, 'sms': False, 'call': False, 'email': False}, b)
    finally:
        await br.close()


async def privacy_mob(pw):
    br, page, bad, logs, seen = await opened(pw, 'anon', 'mob')
    try:
        await page.goto(BASE + '/privacy'); await page.get_by_test_id('privacy-analytics-notice').wait_for(timeout=20000)
        await U.overflow(page, 'mob privacy')
        await page.get_by_test_id('privacy-analytics-notice').scroll_into_view_if_needed(); await shot(page, 'mob_privacy')
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for name, fn in (('desk', lambda: riya_profile(pw, 'desk')), ('tab', lambda: riya_profile(pw, 'tab')), ('mob', lambda: riya_profile(pw, 'mob')),
                         ('owner', lambda: owner_profile(pw)), ('signup', lambda: signup_ref(pw)), ('privacy', lambda: privacy_mob(pw))):
            try:
                await fn()
            except Exception as e:  # noqa: BLE001
                say(f'{name} walk finished', False, repr(e)[:300])
    f = [r for r in U.RESULT if not r[1]]
    print(f'TOTAL {len(U.RESULT)} PASS {len(U.RESULT) - len(f)} FAIL {len(f)}')

asyncio.run(main())
