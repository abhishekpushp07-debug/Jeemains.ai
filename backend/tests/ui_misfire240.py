"""TEST-ONLY iteration 240 UI walk for Misfire Mock via local Playwright against the preview frontend, /api routed to
tests/misfire_bridge240.py (127.0.0.1:8784). Run: BRIDGE_PORT=8784 python tests/ui_misfire240.py desk mob
"""
import asyncio, json, os, re, sys, uuid
os.environ['BRIDGE_PORT'] = '8784'
os.environ['BRIDGE_OUT'] = '/tmp/uibridge240'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ui_cut210 as U  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import httpx  # noqa: E402

U.B = B = json.load(open('/tmp/uibridge240/bridge.json'))
SS = '/app/.screenshots/ui240'; os.makedirs(SS, exist_ok=True)
say, BASE, API = U.say, U.BASE, U.API


async def shot(page, name):
    await page.screenshot(path=f'{SS}/{name}.jpeg', quality=30, full_page=False)


async def text(page, tid):
    return (await page.get_by_test_id(tid).inner_text()).strip()


def bridge(role='riya'):
    return httpx.AsyncClient(base_url=API, cookies=B[role], headers={'Origin': BASE}, timeout=60)


def unwrap(r):
    d = r.json()
    return d['data'] if isinstance(d, dict) and 'data' in d and 'meta' in d else d


async def answer_and_submit(attempt_id, set_id):
    """Answers the first 3 right through the API (the player itself is the normal paper player), then submits."""
    async with bridge() as c:
        a = unwrap(await c.post(f'/api/sets/{set_id}/start', json={'start_key': 'TEST' + uuid.uuid4().hex}))
        assert a['id'] == attempt_id, (a['id'], attempt_id)
        r = await c.post(f'/api/attempts/{attempt_id}/begin', json={})
        assert r.status_code == 200, r.text[:200]
        for q in a['questions'][:3]:
            v = 'B' if q['type'] == 'mcq' else '5'
            r = await c.put(f"/api/attempts/{attempt_id}/answers/{q['id']}", json={'value': v, 'revision': 1, 'request_id': 'TEST' + uuid.uuid4().hex})
            assert r.status_code == 200, r.text[:200]
        r = await c.post(f'/api/attempts/{attempt_id}/submit')
        assert r.status_code in (200, 202), r.text[:200]


async def desk(pw):
    br, page, bad, logs = await U.open_as(pw, 'riya', 'desk')
    try:
        await page.goto(BASE + '/misfire'); await page.get_by_test_id('misfire-tab-mock').wait_for(timeout=30000)
        say('misfire: Mock tab shows while the switch is On', True)
        await page.get_by_test_id('misfire-tab-mock').click(); await page.get_by_test_id('mock-setup').wait_for(timeout=20000)
        say('mock tab: URL keeps ?tab=mock', 'tab=mock' in page.url, page.url)
        say('mock tab: Physics open count', re.search(r'\d+ khule', await text(page, 'mock-open-physics')), await text(page, 'mock-open-physics'))
        say('mock tab: Make disabled at 0', await page.get_by_test_id('mock-make').is_disabled())
        for _ in range(5):
            await page.get_by_test_id('mock-plus-physics').click()
        await page.get_by_test_id('mock-count-chemistry').fill('10')
        say('mock tab: 15 questions, 28 min live', (await text(page, 'mock-total-questions')) == '15 sawaal' and (await text(page, 'mock-total-minutes')) == '28 min',
            (await text(page, 'mock-total-questions'), await text(page, 'mock-total-minutes')))
        await page.get_by_test_id('mock-count-physics').fill('40')
        say('mock tab: count caps at 25', await page.get_by_test_id('mock-count-physics').input_value() == '25')
        await page.get_by_test_id('mock-count-physics').fill('5')
        await page.get_by_test_id('mock-chapter-physics-0').click(); await asyncio.sleep(0.6)
        say('mock tab: a chapter chip ticks', (await page.get_by_test_id('mock-chapter-physics-0').get_attribute('aria-pressed')) == 'true' and
            '1 chapter' in await text(page, 'mock-chapter-hint-physics'))
        await shot(page, 'desk_setup')
        await page.get_by_test_id('mock-make').click(); await page.wait_for_url(re.compile(r'/sets/'), timeout=30000)
        await page.get_by_test_id('set-misfire-asked').wait_for(timeout=20000)
        say('made: paper page "Maange 15, mile 15"', (await text(page, 'set-misfire-asked')) == 'Maange 15, mile 15', await text(page, 'set-misfire-asked'))
        say('made: 15 questions, 28 minutes, 60 marks', (await text(page, 'set-question-count')) == '15' and (await text(page, 'set-duration')) == '28' and
            (await text(page, 'set-maximum-marks')) == '60')
        say('made: MISFIRE MOCK eyebrow, no Save button', 'MISFIRE MOCK' in (await page.content()) and await page.locator('.save-paper-button').count() == 0)
        set_id = page.url.split('/sets/')[1].split('?')[0]
        await shot(page, 'desk_set')
        await page.get_by_test_id('set-back').click(); await page.get_by_test_id('mock-card-1').wait_for(timeout=20000)
        say('back: Mock tab with card #1, not started', 'tab=mock' in page.url and (await text(page, 'mock-card-state-1')) == 'Shuru nahi hua' and
            (await text(page, 'mock-card-action-1')).startswith('Start'), await text(page, 'mock-card-state-1'))
        say('back: card facts maange/mile', 'maange 15, mile 15' in await text(page, 'mock-card-facts-1'), await text(page, 'mock-card-facts-1'))
        say('back: today count 1', '1 /' in await text(page, 'mock-today'), await text(page, 'mock-today'))
        await page.get_by_test_id('mock-card-action-1').click(); await page.wait_for_url(re.compile(r'/sets/'), timeout=20000)
        await page.get_by_test_id('set-preflight-start-button').click(); await page.wait_for_url(re.compile(r'/attempts/'), timeout=30000)
        say('start: the normal player opens', '/attempts/' in page.url, page.url)
        attempt_id = page.url.split('/attempts/')[1].split('?')[0]
        await answer_and_submit(attempt_id, set_id)
        await page.goto(BASE + '/results/' + attempt_id); await page.get_by_test_id('result-misfire-card').wait_for(timeout=60000)
        say('result: "Samajh gaya 3 / 15" card', (await text(page, 'result-misfire-understood')) == '3' and (await text(page, 'result-misfire-total')) == '15',
            await text(page, 'result-misfire-card'))
        await shot(page, 'desk_result')
        await page.goto(BASE + '/misfire?tab=mock'); await page.get_by_test_id('mock-card-1').wait_for(timeout=20000)
        say('list: #1 shows its score and Result', 'Score' in await text(page, 'mock-card-state-1') and (await text(page, 'mock-card-action-1')).startswith('Result'),
            await text(page, 'mock-card-state-1'))
        await page.get_by_test_id('misfire-tab-fixed').click(); await page.get_by_test_id('misfire-list').wait_for(timeout=20000)
        await asyncio.sleep(1)
        say('Samajh gaya tab: 3 questions moved', (await text(page, 'misfire-count-fixed')) == '3', await text(page, 'misfire-count-fixed'))
        async with bridge('owner') as o:
            rev = unwrap(await o.get('/api/admin/choice/jee-main'))['settings']['revision']
            r = await o.put('/api/admin/choice/jee-main', json={'expected_revision': rev, 'pick': False, 'random': False, 'max_questions': 75, 'max_per_subject': None,
                                                                'minutes_per_question': {'Physics': 2.4, 'Chemistry': 1.6, 'Mathematics': 3.2}, 'daily_limit': 5, 'misfire': False})
            assert r.status_code == 200, r.text[:200]
        await page.goto(BASE + '/misfire?tab=mock'); await page.get_by_test_id('misfire-tab-open').wait_for(timeout=20000); await asyncio.sleep(2)
        say('switch Off: no Mock tab, page falls back to Galtiyan', await page.get_by_test_id('misfire-tab-mock').count() == 0 and
            (await page.get_by_test_id('misfire-tab-open').get_attribute('aria-selected')) == 'true')
        bad, logs = U.quiet(bad, logs)
        say('desk: no API errors or page errors', not [b for b in bad if b[0] >= 500] and not [l for l in logs if 'PAGEERROR' in l], (bad[:5], logs[:3]))
    finally:
        await br.close()


async def admin(pw):
    br, page, bad, logs = await U.open_as(pw, 'owner', 'desk')
    try:
        await page.goto(BASE + '/super-admin/choice'); await page.get_by_test_id('admin-misfire-mock').wait_for(timeout=30000)
        say('admin: Misfire Mock section shows', True)
        say('admin: switch reads Off (turned Off in the walk)', (await page.get_by_test_id('admin-misfire-switch').get_attribute('aria-checked')) == 'false')
        say('admin: stats 1 mock, 1 result', (await text(page, 'admin-misfire-stat-total')) == '1' and (await text(page, 'admin-misfire-stat-finished')) == '1')
        await page.get_by_test_id('admin-misfire-switch').click(); await page.get_by_test_id('admin-misfire-daily').fill('6')
        await page.get_by_test_id('admin-misfire-save').click(); await asyncio.sleep(2.5)
        async with bridge('owner') as o:
            s = unwrap(await o.get('/api/admin/choice/jee-main'))['settings']
        say('admin: saved On with limit 6, Student Choice untouched', s['misfire'] is True and s['misfire_daily_limit'] == 6 and s['pick'] is False and s['random'] is False, s)
        await page.get_by_test_id('admin-misfire-mock').scroll_into_view_if_needed(); await shot(page, 'desk_admin')
    finally:
        await br.close()


async def mob(pw):
    br, page, bad, logs = await U.open_as(pw, 'riya', 'mob')
    try:
        await page.goto(BASE + '/misfire?tab=mock'); await page.get_by_test_id('mock-setup').wait_for(timeout=30000)
        await page.get_by_test_id('mock-plus-mathematics').click()
        say('mob: all four tabs visible, Mock on', await page.get_by_test_id('misfire-tab-mock').is_visible() and
            (await page.get_by_test_id('misfire-tab-mock').get_attribute('aria-selected')) == 'true')
        await U.overflow(page, 'mob mock tab')
        await shot(page, 'mob_setup')
        await page.get_by_test_id('mock-list').scroll_into_view_if_needed(); await shot(page, 'mob_list')
        say('mob: list card fits', await page.get_by_test_id('mock-card-1').is_visible())
    finally:
        await br.close()


async def extra(pw):
    br, page, bad, logs = await U.open_as(pw, 'riya', 'desk')
    try:
        await page.goto(BASE + '/misfire?tab=mock'); await page.get_by_test_id('mock-card-1').wait_for(timeout=30000)
        await page.get_by_test_id('mock-card-action-1').click(); await page.get_by_test_id('result-misfire-card').wait_for(timeout=30000)
        await page.get_by_test_id('result-view-rank').click(); await page.get_by_test_id('result-misfire-no-rank').wait_for(timeout=15000)   # the tab is called "Rank" (the app's name, 5 Dec)
        say('result: Rank tab says no rank for a Misfire Mock', 'Rank nahi banta' in await text(page, 'result-misfire-no-rank'))
        await page.goto(BASE + '/misfire?tab=mock'); await page.get_by_test_id('mock-setup').wait_for(timeout=30000)
        await page.get_by_test_id('mock-plus-chemistry').click(); await page.get_by_test_id('mock-make').click()
        await page.wait_for_url(re.compile(r'/sets/'), timeout=30000); await page.get_by_test_id('set-preflight-start-button').click()
        await page.wait_for_url(re.compile(r'/attempts/'), timeout=30000)
        await page.goto(BASE + '/misfire?tab=mock'); await page.get_by_test_id('mock-card-2').wait_for(timeout=30000)
        say('list: a running mock shows "Chal raha hai" and Resume', (await text(page, 'mock-card-state-2')) == 'Chal raha hai' and
            (await text(page, 'mock-card-action-2')).startswith('Resume'), await text(page, 'mock-card-state-2'))
        await page.get_by_test_id('mock-card-action-2').click(); await page.wait_for_url(re.compile(r'/attempts/'), timeout=20000)
        say('list: Resume opens the same running paper', '/attempts/' in page.url)
        await page.goto(BASE + '/misfire?tab=mock'); await page.get_by_test_id('mock-setup').wait_for(timeout=30000)
        await page.get_by_test_id('mock-plus-physics').click()
        async with bridge('owner') as o:
            rev = unwrap(await o.get('/api/admin/choice/jee-main'))['settings']['revision']
            r = await o.put('/api/admin/choice/jee-main', json={'expected_revision': rev, 'pick': False, 'random': False, 'max_questions': 75, 'max_per_subject': None,
                                                                'minutes_per_question': {'Physics': 2.4, 'Chemistry': 1.6, 'Mathematics': 3.2}, 'daily_limit': 5, 'misfire': False})
            assert r.status_code == 200, r.text[:200]
        await asyncio.sleep(16)  # the website follows the owner's save within 15 seconds
        await page.get_by_test_id('mock-make').click(); await page.get_by_test_id('mock-error').wait_for(timeout=20000)
        say('make: the server sentence is shown word for word', (await text(page, 'mock-error')) == 'Misfire Mock abhi band hai.', await text(page, 'mock-error'))
        await shot(page, 'desk_error')
    finally:
        await br.close()


async def main():
    want = sys.argv[1:] or ['desk', 'mob']
    async with async_playwright() as pw:
        for name in want:
            try:
                await {'desk': desk, 'admin': admin, 'mob': mob, 'extra': extra}[name](pw)
            except Exception as e:  # noqa: BLE001
                say(f'{name} walk finished', False, repr(e)[:300])
    f = [r for r in U.RESULT if not r[1]]
    print(f'TOTAL {len(U.RESULT)} PASS {len(U.RESULT) - len(f)} FAIL {len(f)}')

asyncio.run(main())
