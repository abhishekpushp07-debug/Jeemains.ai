"""TEST-ONLY iteration 269 UI walk for Student Choice "Random sawaal" and Chapter Weightage via local Playwright against the
preview frontend, /api routed to tests/choice_shuffle_bridge269.py (127.0.0.1:8789).
Run: python tests/ui_choice_shuffle269.py desk mob     (through tests/runners/shuffle_ui.sh)
"""
import asyncio, json, os, re, sys
os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge269'); os.environ.setdefault('BRIDGE_PORT', '8789')
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, quiet, BASE, say, RESULT, API, OVERFLOW  # noqa: E402
import httpx  # noqa: E402

SS = '/app/.screenshots/ui269'; os.makedirs(SS, exist_ok=True)
B = json.load(open('/tmp/uibridge269/bridge.json'))
SENTENCE = 'Chune hue chapters mein Physics ke sirf 16 sawaal hain. Ginti kam karo.'
MINUTES = {'Physics': 2.4, 'Chemistry': 1.6, 'Mathematics': 3.2}
SIDE = "() => [...document.querySelectorAll('body *')].filter(e => e.getBoundingClientRect().right > innerWidth + 1 && !e.closest('.ch-pills')).slice(0,5).map(e => (e.className && e.className.toString()) || e.tagName)"


async def shot(page, name):
    await page.screenshot(path=f'{SS}/{name}.jpeg', quality=30, full_page=False)


async def text(page, tid):
    return (await page.get_by_test_id(tid).inner_text()).strip()


async def student_page(pw, size):
    br, page, bad, logs = await open_as(pw, 'riya', size)
    await page.route('https://tribeapp.pro/**', lambda route: route.fulfill(status=204, body=''))  # never send test events to the real collector
    posts = []
    page.on('request', lambda r: posts.append(r.post_data_json) if r.method == 'POST' and r.url.endswith('/api/choice/papers') else None)
    return br, page, logs, posts


async def owner_switches(**change):
    async with httpx.AsyncClient(base_url=API, cookies=B['owner'], headers={'origin': BASE}) as c:
        cur = (await c.get('/api/admin/choice/jee-main')).json()['data']['settings']
        r = await c.put('/api/admin/choice/jee-main', json={'expected_revision': cur['revision'], 'pick': True, 'random': True, 'max_questions': 75,
                                                            'max_per_subject': None, 'minutes_per_question': MINUTES, 'daily_limit': 5, **change})
        assert r.status_code == 200, r.text


async def desk(pw):
    br, page, logs, posts = await student_page(pw, 'desk')
    try:
        await page.goto(BASE + '/choice'); await page.get_by_test_id('choice-way-shuffle').wait_for(timeout=30000)
        say('start: the new way sits beside the two old ways', await page.get_by_test_id('choice-way-pick').is_visible() and await page.get_by_test_id('choice-way-random').is_visible())
        await shot(page, 'desk_start')
        await page.get_by_test_id('choice-way-shuffle').click(); await page.get_by_test_id('choice-pick-screen').wait_for()
        say('no chapter ticked: the way opens the chapters, no Random sawaal button yet', await page.get_by_test_id('choice-shuffle-open').count() == 0)
        await page.get_by_test_id('choice-chapter-TEST_P1').click(); await page.get_by_test_id('choice-chapter-TEST_P2').click()
        await page.get_by_test_id('choice-subject-chemistry').click(); await page.get_by_test_id('choice-chapter-TEST_C1').click()
        say('chapters: the Random sawaal button appears once a chapter is ticked', await page.get_by_test_id('choice-shuffle-open').is_visible())
        say('chapters: the old bar is as before (3 chapters, Sawaal chuno)', '3 chapters chune' in await text(page, 'choice-pick-bar-count') and
            await text(page, 'choice-pick-bar-go') == 'Sawaal chuno', await text(page, 'choice-pick-bar-go'))
        await shot(page, 'desk_chapters')
        await page.get_by_test_id('choice-shuffle-open').click(); await page.get_by_test_id('choice-shuffle-screen').wait_for()
        say('counts: 30 to start = Physics 15 + Chemistry 15', await text(page, 'choice-shuffle-all-value') == '30' and await text(page, 'choice-shuffle-physics-value') == '15' and
            await text(page, 'choice-shuffle-chemistry-value') == '15', await text(page, 'choice-shuffle-all-value'))
        say('counts: what each subject holds', '2 chapters · 64 sawaal' in await text(page, 'choice-shuffle-physics-has') and '1 chapter · 25 sawaal' in await text(page, 'choice-shuffle-chemistry-has'),
            await text(page, 'choice-shuffle-physics-has'))
        say('counts: no row for Maths, and it is said', await page.get_by_test_id('choice-shuffle-mathematics').count() == 0 and 'Maths ka koi chapter nahi chuna hai' in await text(page, 'choice-shuffle-none'))
        say('bar: 30 sawaal · 1 ghanta, Phy 15 · Chem 15', '30 sawaal · 1 ghanta' in await text(page, 'choice-shuffle-bar-count') and await text(page, 'choice-shuffle-bar-note') == 'Phy 15 · Chem 15',
            (await text(page, 'choice-shuffle-bar-count'), await text(page, 'choice-shuffle-bar-note')))
        await page.get_by_test_id('choice-shuffle-quick-15').click()
        say('total 15 = 8 + 7, 31 min', await text(page, 'choice-shuffle-physics-value') == '8' and await text(page, 'choice-shuffle-chemistry-value') == '7' and
            '15 sawaal · 31 min' in await text(page, 'choice-shuffle-bar-count'), await text(page, 'choice-shuffle-bar-count'))
        await page.get_by_test_id('choice-shuffle-physics-plus-5').click(); await page.get_by_test_id('choice-shuffle-chemistry-minus-1').click()
        say('a subject changed by hand: 13 + 6 = 19', await text(page, 'choice-shuffle-physics-value') == '13' and await text(page, 'choice-shuffle-chemistry-value') == '6' and
            await text(page, 'choice-shuffle-all-value') == '19', await text(page, 'choice-shuffle-all-value'))
        await page.get_by_test_id('choice-shuffle-all-plus-1').click()
        say('the total changed: shared equally again (10 + 10)', await text(page, 'choice-shuffle-physics-value') == '10' and await text(page, 'choice-shuffle-chemistry-value') == '10')
        await page.get_by_test_id('choice-shuffle-quick-75').click()
        say('75: Chemistry gives its 25, Physics the rest (50)', await text(page, 'choice-shuffle-physics-value') == '50' and await text(page, 'choice-shuffle-chemistry-value') == '25',
            (await text(page, 'choice-shuffle-physics-value'), await text(page, 'choice-shuffle-chemistry-value')))
        say('75: nothing can go over the paper\'s top', await page.get_by_test_id('choice-shuffle-all-plus-1').is_disabled() and await page.get_by_test_id('choice-shuffle-physics-plus-1').is_disabled() and
            await page.get_by_test_id('choice-shuffle-chemistry-plus-1').is_disabled())
        await page.get_by_test_id('choice-shuffle-chemistry-minus-5').click(); await page.get_by_test_id('choice-shuffle-chemistry-minus-5').click()
        await page.get_by_test_id('choice-shuffle-chemistry-minus-5').click(); await page.get_by_test_id('choice-shuffle-chemistry-minus-5').click()
        await page.get_by_test_id('choice-shuffle-chemistry-minus-5').click()
        say('one subject can take the whole paper: Chemistry 0, its minus stops', await text(page, 'choice-shuffle-chemistry-value') == '0' and
            await page.get_by_test_id('choice-shuffle-chemistry-minus-1').is_disabled() and await text(page, 'choice-shuffle-bar-note') == 'Phy 50')
        say('"zyada": offered where a subject has two or more ticked chapters only', await page.get_by_test_id('choice-shuffle-physics-more').is_visible() and
            await page.get_by_test_id('choice-shuffle-chemistry-more').count() == 0 and await page.get_by_test_id('choice-shuffle-more-hint').is_visible())
        chip = page.get_by_test_id('choice-more-TEST_P2')
        await chip.click()
        say('"zyada": a tap marks the chapter', await chip.get_attribute('aria-checked') == 'true' and 'zyada' in await chip.inner_text(), await chip.inner_text())
        await page.get_by_test_id('choice-shuffle-quick-15').click()
        await shot(page, 'desk_counts')
        await page.get_by_test_id('choice-shuffle-bar-go').click(); await page.get_by_test_id('choice-shuffle-sheet').wait_for()
        say('sheet: 15 sawaal, 31 min, 60 marks, 1 chapter "zyada"', (await text(page, 'choice-shuffle-makeup-total')).startswith('15') and '31 min' in await text(page, 'choice-shuffle-makeup-time') and
            'Poore 60 marks' in await text(page, 'choice-shuffle-rule') and '1 chapter "zyada"' in await text(page, 'choice-shuffle-rule'), await text(page, 'choice-shuffle-rule'))
        await shot(page, 'desk_sheet')

        async def refuse(route):
            await route.fulfill(status=422, content_type='application/json', body=json.dumps({'error': {'message': SENTENCE, 'code': 'validation_error'}}))
        await page.route('**/api/choice/papers', refuse)
        await page.get_by_test_id('choice-shuffle-make').click(); await page.get_by_test_id('choice-shuffle-error').wait_for(timeout=15000)
        say('a 422 sentence is shown as the website wrote it, the sheet stays', await text(page, 'choice-shuffle-error') == SENTENCE and await page.get_by_test_id('choice-shuffle-sheet').is_visible())
        await page.unroute('**/api/choice/papers', refuse)
        await page.get_by_test_id('choice-shuffle-make').click(); await page.wait_for_url(re.compile(r'/sets/'), timeout=20000)
        say('door C was asked with mode shuffle, the counts, the ticked chapters and the "zyada" chapter', len(posts) == 2 and posts[1]['mode'] == 'shuffle' and
            posts[1]['counts'] == {'Physics': 8, 'Chemistry': 7, 'Mathematics': 0} and posts[1]['chapters'] == {'Physics': ['TEST_P1', 'TEST_P2'], 'Chemistry': ['TEST_C1']} and
            posts[1]['more'] == {'Physics': ['TEST_P2']} and set(posts[1]) == {'exam', 'request_key', 'mode', 'counts', 'chapters', 'more'}, posts[-1:])
        say('the retry carried the same request_key', len(posts) == 2 and posts[0]['request_key'] == posts[1]['request_key'], [p['request_key'] for p in posts])
        await page.get_by_test_id('set-detail-page').wait_for(); await page.get_by_test_id('set-duration').wait_for()
        say('paper page: STUDENT CHOICE, 15 Q, 31 min, 60 marks', 'STUDENT CHOICE' in (await page.locator('.eyebrow').first.inner_text()).upper() and await text(page, 'set-question-count') == '15'
            and await text(page, 'set-duration') == '31' and await text(page, 'set-maximum-marks') == '60', await page.locator('.eyebrow').first.inner_text())
        say('paper page: back to Student Choice', 'Student Choice' in await text(page, 'set-back'))
        await shot(page, 'desk_paper')
        await page.get_by_test_id('set-preflight-start-button').click(); await page.wait_for_url(re.compile(r'/attempts/'), timeout=30000)
        say('start: the player opens', '/attempts/' in page.url, page.url)
        await page.goto(BASE + '/choice'); await page.get_by_test_id('choice-today').wait_for()
        say('after the paper: today 1 / 5, the chapters stay ticked', '1 / 5' in await text(page, 'choice-today') and '3 chapters chune hue hain' in await text(page, 'choice-way-shuffle-note'),
            await text(page, 'choice-today'))
        await page.get_by_test_id('choice-way-shuffle').click(); await page.get_by_test_id('choice-shuffle-screen').wait_for()
        say('ticked chapters: the way opens the counts at once, "zyada" is remembered', await page.get_by_test_id('choice-more-TEST_P2').get_attribute('aria-checked') == 'true')
        await page.get_by_test_id('choice-more-TEST_P2').click(); await page.get_by_test_id('choice-more-TEST_P1').click(); await page.get_by_test_id('choice-more-TEST_P1').click()
        await page.get_by_test_id('choice-shuffle-bar-go').click(); await page.get_by_test_id('choice-shuffle-make').click(); await page.wait_for_url(re.compile(r'/sets/'), timeout=20000)
        say('no chapter "zyada": no "more" is sent', len(posts) == 3 and 'more' not in posts[2] and posts[2]['request_key'] != posts[1]['request_key'], posts[-1:])
        say('desk: no page overflow', not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
        logs = [x for x in logs if '422' not in x]
        say('desk: no console errors', not quiet([], logs)[1], quiet([], logs)[1][:3])
    finally:
        await br.close()
    br, page, bad, logs = await open_as(pw, 'owner', 'desk')
    try:
        await page.route('https://tribeapp.pro/**', lambda route: route.fulfill(status=204, body=''))
        await page.goto(BASE + '/super-admin/choice'); await page.get_by_test_id('admin-choice-page').wait_for(timeout=30000)
        await page.get_by_test_id('admin-choice-stat-shuffle').wait_for()
        say('owner: 2 Random sawaal papers counted', await text(page, 'admin-choice-stat-shuffle') == '2' and await text(page, 'admin-choice-stat-today') == '2', await text(page, 'admin-choice-stat-shuffle'))
        sw, more = page.get_by_test_id('admin-choice-shuffle-switch'), page.get_by_test_id('admin-choice-shuffle-more-switch')
        say('owner: both new switches show On', await sw.get_attribute('aria-checked') == 'true' and await more.get_attribute('aria-checked') == 'true')
        await shot(page, 'desk_admin')
        await sw.click()
        say('owner: Random sawaal Off takes "zyada" with it', await more.get_attribute('aria-checked') == 'false' and await more.is_disabled())
        await page.get_by_test_id('admin-choice-save').click(); await page.wait_for_timeout(1500)
        say('owner: saved (revision 2)', 'Revision 2' in await text(page, 'admin-choice-revision'), await text(page, 'admin-choice-revision'))
        say('owner: no console errors', not quiet([], logs)[1], quiet([], logs)[1][:3])
    finally:
        await br.close()
    br, page, logs, posts = await student_page(pw, 'desk')
    try:
        await page.goto(BASE + '/choice'); await page.get_by_test_id('choice-way-pick').wait_for(timeout=30000)
        say('switch Off: the new way is gone, the old ways stay', await page.get_by_test_id('choice-way-shuffle').count() == 0 and await page.get_by_test_id('choice-way-random').is_visible())
        await page.goto(BASE + '/choice?step=shuffle'); await page.get_by_test_id('choice-pick-screen').wait_for(timeout=20000)
        await page.get_by_test_id('choice-chapter-TEST_P1').click()
        say('switch Off: its address opens the chapters, no Random sawaal button', await page.get_by_test_id('choice-shuffle-screen').count() == 0 and
            await page.get_by_test_id('choice-shuffle-open').count() == 0 and await page.get_by_test_id('choice-pick-bar-go').is_visible())
    finally:
        await br.close()


async def mob(pw):
    await owner_switches(shuffle=True, shuffle_more=True)
    br, page, logs, posts = await student_page(pw, 'mob')
    try:
        await page.goto(BASE + '/choice?step=chapters'); await page.get_by_test_id('choice-pick-screen').wait_for(timeout=30000)
        await page.get_by_test_id('choice-chapter-TEST_P1').click(); await page.get_by_test_id('choice-chapter-TEST_P2').click(); await page.get_by_test_id('choice-chapter-TEST_PO').click()
        await page.get_by_test_id('choice-subject-mathematics').click(); await page.get_by_test_id('choice-chapter-TEST_M1').click()
        await page.wait_for_timeout(500)
        btn, bar = await page.get_by_test_id('choice-shuffle-open').bounding_box(), await page.get_by_test_id('choice-pick-bar').bounding_box()
        say('mob: the Random sawaal button sits above the bottom bar, on screen', btn and bar and btn['y'] > 0 and btn['y'] + btn['height'] <= bar['y'] + 1, (btn, bar))
        say('mob: chapters no sideways overflow', not await page.evaluate(SIDE), await page.evaluate(SIDE))
        await shot(page, 'mob_chapters')
        await page.get_by_test_id('choice-shuffle-open').click(); await page.get_by_test_id('choice-shuffle-screen').wait_for()
        say('mob: 30 to start = Physics 15 + Maths 15, 1 ghanta 24 min', await text(page, 'choice-shuffle-physics-value') == '15' and await text(page, 'choice-shuffle-mathematics-value') == '15' and
            '1 ghanta 24 min' in await text(page, 'choice-shuffle-bar-count'), await text(page, 'choice-shuffle-bar-count'))
        say('mob: counts no sideways overflow', not await page.evaluate(SIDE), await page.evaluate(SIDE))
        tap = await page.get_by_test_id('choice-shuffle-physics-plus-1').bounding_box()
        say('mob: a count button is big enough for a thumb (40 px)', tap and tap['width'] >= 40 and tap['height'] >= 40, tap)
        await page.get_by_test_id('choice-more-TEST_PO').click()
        bar = await page.get_by_test_id('choice-shuffle-bar').bounding_box()
        say('mob: bottom bar on screen above the tabs', bar and bar['y'] + bar['height'] <= 844 and bar['y'] > 500, bar)
        await shot(page, 'mob_counts')
        await page.evaluate('window.scrollTo(0, document.body.scrollHeight)'); await page.wait_for_timeout(400)
        last, bar = await page.get_by_test_id('choice-shuffle-new').bounding_box(), await page.get_by_test_id('choice-shuffle-bar').bounding_box()
        say('mob: the last line is not hidden behind the bar', last and last['y'] + last['height'] <= bar['y'] + 1, (last, bar))
        await page.get_by_test_id('choice-shuffle-bar-go').click(); await page.get_by_test_id('choice-shuffle-sheet').wait_for()
        box = await page.get_by_test_id('choice-shuffle-make').bounding_box()
        say('mob: the sheet\'s button is reachable', box and box['y'] + box['height'] <= 844, box)
        await shot(page, 'mob_sheet')
        await page.get_by_test_id('choice-shuffle-make').click(); await page.wait_for_url(re.compile(r'/sets/'), timeout=20000)
        await page.get_by_test_id('set-duration').wait_for()
        say('mob: paper made: 30 Q, 84 min; "zyada" chapter sent', await text(page, 'set-question-count') == '30' and await text(page, 'set-duration') == '84' and
            len(posts) == 1 and posts[0]['more'] == {'Physics': ['TEST_PO']} and posts[0]['counts'] == {'Physics': 15, 'Chemistry': 0, 'Mathematics': 15}, posts)
        say('mob: no console errors', not quiet([], logs)[1], quiet([], logs)[1][:3])
    finally:
        await br.close()


async def only(pw):
    """Random sawaal On alone (picking and the random mock Off, "zyada" Off)."""
    await owner_switches(pick=False, random=False, shuffle=True, shuffle_more=False)
    br, page, logs, posts = await student_page(pw, 'desk')
    try:
        await page.goto(BASE + '/home'); await page.get_by_test_id('home-choice-card').wait_for(timeout=30000)
        say('only: Home shows the Student Choice card with its own line', 'bas ginti batao' in await text(page, 'home-choice-sub'), await text(page, 'home-choice-sub'))
        await page.goto(BASE + '/choice'); await page.get_by_test_id('choice-way-shuffle').wait_for(timeout=30000)
        say('only: the new way and the chapters way; no picking, no random mock', await page.get_by_test_id('choice-way-chapters').is_visible() and
            await page.get_by_test_id('choice-way-pick').count() == 0 and await page.get_by_test_id('choice-way-random').count() == 0)
        await page.get_by_test_id('choice-way-shuffle').click(); await page.get_by_test_id('choice-pick-screen').wait_for()
        await page.get_by_test_id('choice-subject-chemistry').click(); await page.get_by_test_id('choice-chapter-TEST_C2').click()
        say('only: the old bar still leads to the chapter tests', await text(page, 'choice-pick-bar-go') == 'Tests dekho', await text(page, 'choice-pick-bar-go'))
        await page.get_by_test_id('choice-shuffle-open').click(); await page.get_by_test_id('choice-shuffle-screen').wait_for()
        say('only: one small chapter: the paper starts at all its 13 questions, 21 min', await text(page, 'choice-shuffle-all-value') == '13' and
            '13 sawaal · 21 min' in await text(page, 'choice-shuffle-bar-count') and await page.get_by_test_id('choice-shuffle-all-plus-1').is_disabled(), await text(page, 'choice-shuffle-bar-count'))
        say('only: "zyada" Off: no mark, no hint', await page.get_by_test_id('choice-shuffle-more-hint').count() == 0 and await page.locator('[data-testid^=choice-more-]').count() == 0)
        say('only: Physics and Maths are said to give nothing', 'Physics aur Maths ka koi chapter nahi chuna hai' in await text(page, 'choice-shuffle-none'), await text(page, 'choice-shuffle-none'))
        await page.get_by_test_id('choice-shuffle-bar-go').click(); await page.get_by_test_id('choice-shuffle-make').click(); await page.wait_for_url(re.compile(r'/sets/'), timeout=20000)
        await page.get_by_test_id('set-duration').wait_for()
        say('only: paper made: 13 Q, 21 min, no "more" sent', await text(page, 'set-question-count') == '13' and await text(page, 'set-duration') == '21' and len(posts) == 1 and
            'more' not in posts[0] and posts[0]['chapters'] == {'Chemistry': ['TEST_C2']} and posts[0]['counts'] == {'Physics': 0, 'Chemistry': 13, 'Mathematics': 0}, posts)
        say('only: no console errors', not quiet([], logs)[1], quiet([], logs)[1][:3])
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for part in sys.argv[1:] or ['desk', 'mob', 'only']:
            try:
                await {'desk': desk, 'mob': mob, 'only': only}[part](pw)
            except Exception as e:  # noqa: BLE001
                say(f'{part}: walk finished without exception', False, repr(e)[:400])
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')

asyncio.run(main())
