"""TEST-ONLY iteration 264 UI walk: 2027 JEE Main Jan Attempt (pockets 1-3) on the preview frontend with /api routed to
tests/attempt_bridge264.py. Signed out: the first page's cards. Student: Home's card, the empty page, the paper list, a start.
Owner: Master › JEE Main › 2027 Jan Attempt (Write, Upload PDF, Pehchaan, Live, NTA). Mob: the same pages fit a phone.
Run via tests/runners/attempt_ui.sh
"""
import asyncio
import os
import re
import sys

os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge264'); os.environ.setdefault('BRIDGE_PORT', '8787')
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright
from ui_cut210 import BASE, OVERFLOW, RESULT, open_as, say

SS = '/app/.screenshots/ui264'; os.makedirs(SS, exist_ok=True)
CARD, RIBBON, CHOICE = 'exam-home-exam-card-jee-main-jan-2027', 'exam-home-ribbon-jee-main-jan-2027', 'exam-home-exam-card-student-choice'
PAGE, TYPE = BASE + '/exams/jee-main/jan-2027', BASE + '/super-admin/exam/jee-main/jee-main:jan-2027'
NAMES = {'TEST_M1': '22 Jan 2027 · Shift 1 · Memory-based', 'TEST_N1': '22 Jan 2027 · Shift 1 · NTA', 'TEST_M2': '24 Jan 2027 · Shift 2 · Memory-based'}
ARTICLES = 'article[data-testid^="attempt-paper-"]'


async def text(page, tid):
    return ' '.join((await page.get_by_test_id(tid).first.inner_text()).split())


async def becomes(page, tid, want, secs=25):
    for _ in range(secs * 2):
        loc = page.get_by_test_id(tid)
        if await loc.count() and want in ' '.join((await loc.first.inner_text()).split()):
            return True
        await asyncio.sleep(.5)
    return False


async def gone(page, tid, secs=15):
    for _ in range(secs * 2):
        if not await page.get_by_test_id(tid).count():
            return True
        await asyncio.sleep(.5)
    return False


async def start(pw, role, size):
    br, page, bad, logs = await open_as(pw, role, size)
    await page.route('https://tribeapp.pro/**', lambda route: route.fulfill(status=204, body=''))
    return br, page, bad, logs


async def cards(page):
    return [await a.get_attribute('data-testid') for a in await page.locator(ARTICLES).all()]


async def anon_before(pw):
    br, page, bad, logs = await start(pw, 'anon', 'desk')
    try:
        await page.goto(BASE + '/')
        await page.get_by_test_id('exam-home-exam-card-grid').wait_for(timeout=40000)
        await page.wait_for_timeout(1500)
        grid = (await page.get_by_test_id('exam-home-exam-card-grid').inner_text()).upper()
        say('first page: COMEDK card gone, "2027 JEE MAIN · jan attempt" in the grid', not await page.get_by_test_id('exam-home-exam-card-comedk').count()
            and 'COMEDK' not in grid and '2027 JEE MAIN' in grid and 'JAN ATTEMPT' in grid, grid)
        say('first page: COMING SOON ribbon on the card (no paper Live)', await page.get_by_test_id(RIBBON).count() == 1 and await text(page, RIBBON) == 'COMING SOON')
        say('first page: the card beside it is STUDENT CHOICE and leads to /choice', await page.get_by_test_id(CHOICE).get_attribute('href') == '/choice'
            and 'STUDENT CHOICE' in grid and 'ALL INDIA' not in grid, grid)
        say('first page: the 2027 card leads to its own page', await page.get_by_test_id(CARD).get_attribute('href') == '/exams/jee-main/jan-2027')
        say('first page: the big All India series card is still there', await page.get_by_test_id('series-feature-card').count() == 1)
        whole = (await page.get_by_test_id('free-landing-page').inner_text()).upper()
        say('first page: no COMEDK left in its words', 'COMEDK' not in whole, [whole[max(0, i - 60):i + 40] for i in [whole.find('COMEDK')] if i >= 0])
        say('first page: no sideways overflow', not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
    finally:
        await br.close()


async def student_before(pw):
    br, page, bad, logs = await start(pw, 'riya', 'desk')
    try:
        await page.goto(BASE + '/home')
        await page.get_by_test_id('exam-home-page').wait_for(timeout=40000)
        await page.get_by_test_id(CARD).wait_for(timeout=20000)
        say('home: the 2027 card with COMING SOON, no COMEDK card', await page.get_by_test_id(RIBBON).count() == 1 and not await page.get_by_test_id('exam-home-exam-card-comedk').count())
        await page.screenshot(path=f'{SS}/desk_home_soon.jpeg', quality=30)
        await page.get_by_test_id(CARD).click()
        await page.get_by_test_id('attempt-page').wait_for(timeout=30000)
        await page.get_by_test_id('attempt-empty').wait_for(timeout=20000)
        say('empty page: opens while COMING SOON and says papers come after the exam', 'Paper exam ke baad yahan aayenge.' in await text(page, 'attempt-empty')
            and '2027 JEE Main · Jan Attempt' in await text(page, 'attempt-title'), await text(page, 'attempt-empty'))
        await page.screenshot(path=f'{SS}/desk_empty.jpeg', quality=30)
        await page.goto(BASE + '/home')
        await page.get_by_test_id(CHOICE).wait_for(timeout=30000)
        await page.get_by_test_id(CHOICE).click()
        await page.get_by_test_id('choice-page').wait_for(timeout=30000)
        say('home: the STUDENT CHOICE card opens Student Choice', page.url.rstrip('/').endswith('/choice'), page.url)
    finally:
        await br.close()


async def owner_setup(pw):
    br, page, bad, logs = await start(pw, 'owner', 'desk')
    try:
        await page.goto(BASE + '/super-admin/exam/jee-main')
        await page.get_by_test_id('master-type-open-jan-2027').wait_for(timeout=40000)
        say('master: JEE Main has the type "2027 Jan Attempt"', '2027 Jan Attempt' in await text(page, 'master-type-open-jan-2027'))
        await page.get_by_test_id('master-type-open-jan-2027').click()
        await page.get_by_test_id('master-type-page-jan-2027').wait_for(timeout=30000)
        await page.get_by_test_id('mock-list').wait_for(timeout=30000)
        say('type page: three papers, each named by date, shift and kind, all Off', all([await text(page, 'mock-title-' + k) == v for k, v in NAMES.items()])
            and all([await text(page, 'mock-live-word-' + k) == 'Off' for k in NAMES]), [await text(page, 'mock-title-' + k) for k in NAMES])
        await page.screenshot(path=f'{SS}/desk_master.jpeg', quality=30)

        await page.get_by_test_id('type-write').click()
        await page.get_by_test_id('write-dialog').wait_for(timeout=20000)
        say('write: asks date, shift and kind instead of a name', await page.get_by_test_id('write-paper-fields').count() == 1 and not await page.get_by_test_id('write-title').count()
            and await page.get_by_test_id('write-create').is_disabled())
        await page.get_by_test_id('write-paper-date').fill('2026-01-25')
        await page.get_by_test_id('write-paper-shift-2').click()
        await page.get_by_test_id('write-paper-origin-nta').click()
        say('write: a 2026 date keeps the button off', await page.get_by_test_id('write-create').is_disabled() and '2027' in await text(page, 'write-paper-name'), await text(page, 'write-paper-name'))
        await page.get_by_test_id('write-paper-date').fill('2027-01-25')
        say('write: the name is made by itself', '25 Jan 2027 · Shift 2 · NTA' in await text(page, 'write-paper-name') and await page.get_by_test_id('write-create').is_enabled(), await text(page, 'write-paper-name'))
        await page.screenshot(path=f'{SS}/desk_write.jpeg', quality=30)
        await page.get_by_test_id('write-create').click()
        await page.wait_for_url(re.compile(r'/super-admin/write/'), timeout=30000)
        await page.goto(TYPE)
        await page.get_by_test_id('mock-list').wait_for(timeout=30000)
        say('write: the new Draft is in the list under its name', await page.locator('[data-testid^="mock-row-"]').count() == 4
            and '25 Jan 2027 · Shift 2 · NTA' in ' '.join((await page.get_by_test_id('mock-list').inner_text()).split()))

        await page.get_by_test_id('type-upload-pdf').click()
        await page.get_by_test_id('upload-dialog').wait_for(timeout=20000)
        say('upload: asks the identity, no year box, one PDF = one shift', await page.get_by_test_id('upload-paper-fields').count() == 1 and not await page.get_by_test_id('upload-year').count()
            and await page.get_by_test_id('upload-send').is_disabled() and 'Ek PDF = ek shift ka paper' in await text(page, 'upload-dialog'))
        await page.screenshot(path=f'{SS}/desk_upload.jpeg', quality=30)
        await page.get_by_test_id('upload-cancel').click()

        await page.get_by_test_id('mock-paper-edit-TEST_M2').click()
        await page.get_by_test_id('paper-edit-dialog').wait_for(timeout=20000)
        say('pehchaan: opens with the paper as it is, Save off until something changes', await page.get_by_test_id('paper-edit-save').is_disabled()
            and '24 Jan 2027 · Shift 2 · Memory-based' in await text(page, 'paper-edit-name'), await text(page, 'paper-edit-name'))
        await page.get_by_test_id('paper-edit-shift-1').click()
        await page.get_by_test_id('paper-edit-save').click()
        say('pehchaan: shift changed, the row is renamed', await becomes(page, 'mock-title-TEST_M2', '24 Jan 2027 · Shift 1 · Memory-based'), await text(page, 'mock-title-TEST_M2'))

        for k in ('TEST_M1', 'TEST_M2'):
            await page.get_by_test_id('mock-live-switch-' + k).click()
            say(f'live: {k} switched Live from its row', await becomes(page, 'mock-live-word-' + k, 'Live'), await text(page, 'mock-live-word-' + k))
        say('owner desk: no page errors', not [x for x in logs if 'PAGEERROR' in x], logs[:4])
        print('owner bad', bad[:8], 'logs', logs[:4], flush=True)
    finally:
        await br.close()


async def student_live(pw):
    br, page, bad, logs = await start(pw, 'riya', 'desk')
    try:
        await page.goto(BASE + '/home')
        await page.get_by_test_id(CARD).wait_for(timeout=40000)
        say('home: COMING SOON goes once a paper is Live', await gone(page, RIBBON))
        await page.screenshot(path=f'{SS}/desk_home_live.jpeg', quality=30)
        await page.get_by_test_id(CARD).click()
        await page.get_by_test_id('attempt-paper-list').wait_for(timeout=30000)
        say('list: one card a shift, newest date first', await cards(page) == ['attempt-paper-TEST_M2', 'attempt-paper-TEST_M1'] and (await text(page, 'attempt-total')).lower() == '2 papers', (await cards(page), await text(page, 'attempt-total')))  # the site's badges capitalise their words
        say('list: date, shift, kind, questions, time and marks on the card', '22 January 2027' in await text(page, 'attempt-paper-date-TEST_M1') and await text(page, 'attempt-shift-TEST_M1') == 'Shift 1'
            and await text(page, 'attempt-origin-TEST_M1') == 'Memory-based' and all([x in await text(page, 'attempt-paper-meta-TEST_M1') for x in ('3 questions', '180 min', '+4 / −1')]),
            await text(page, 'attempt-paper-TEST_M1'))
        say('list: the memory-based line', await text(page, 'attempt-memory-note-TEST_M1') == 'Students ki yaad se bana paper. NTA ka paper aate hi badal jayega.')
        say('list: the renamed paper shows its new shift', await text(page, 'attempt-shift-TEST_M2') == 'Shift 1' and '24 January 2027' in await text(page, 'attempt-paper-date-TEST_M2'))
        say('list desk: no sideways overflow', not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
        await page.screenshot(path=f'{SS}/desk_list.jpeg', quality=30)
        await page.get_by_test_id('attempt-start-TEST_M1').click()
        await page.get_by_test_id('set-detail-page').wait_for(timeout=30000)
        await page.get_by_test_id('set-duration').wait_for(timeout=20000)
        say('paper page: 3 questions, 180 minutes, back to the 2027 list', await text(page, 'set-question-count') == '3' and await text(page, 'set-duration') == '180'
            and await page.get_by_test_id('set-back').get_attribute('href') == '/exams/jee-main/jan-2027', (await text(page, 'set-question-count'), await page.get_by_test_id('set-back').get_attribute('href')))
        await page.screenshot(path=f'{SS}/desk_paper.jpeg', quality=30)
        await page.get_by_test_id('set-preflight-start-button').click()
        await page.wait_for_url(re.compile(r'/attempts/'), timeout=40000)
        say('start: the player opens', '/attempts/' in page.url, page.url)
        await page.goto(PAGE)
        await page.get_by_test_id('attempt-paper-list').wait_for(timeout=30000)
        say('list: the running paper says In progress and Resume', (await text(page, 'attempt-status-TEST_M1')).lower() == 'in progress' and 'Resume Test' in await text(page, 'attempt-start-TEST_M1'),
            await text(page, 'attempt-status-TEST_M1'))
        say('student desk: no page errors', not [x for x in logs if 'PAGEERROR' in x], logs[:4])
        print('student bad', bad[:8], 'logs', logs[:4], flush=True)
    finally:
        await br.close()


async def nta(pw):
    br, page, bad, logs = await start(pw, 'owner', 'desk')
    try:
        await page.goto(TYPE)
        await page.get_by_test_id('mock-list').wait_for(timeout=40000)
        await page.get_by_test_id('mock-live-switch-TEST_N1').click()
        say('NTA: switched Live from its row', await becomes(page, 'mock-live-word-TEST_N1', 'Live'))
        say('NTA: the memory-based row says "NTA aa gaya · students se chhupa"', await becomes(page, 'mock-paper-note-TEST_M1', 'NTA aa gaya · students se chhupa'))
        await page.screenshot(path=f'{SS}/desk_master_nta.jpeg', quality=30)
    finally:
        await br.close()
    br, page, bad, logs = await start(pw, 'riya', 'desk')
    try:
        await page.goto(PAGE)
        await page.get_by_test_id('attempt-paper-list').wait_for(timeout=40000)
        say('NTA: its shift now shows the NTA paper, the memory-based one is gone', await cards(page) == ['attempt-paper-TEST_M2', 'attempt-paper-TEST_N1']
            and await text(page, 'attempt-origin-TEST_N1') == 'NTA' and not await page.get_by_test_id('attempt-memory-note-TEST_N1').count(), await cards(page))
        await page.screenshot(path=f'{SS}/desk_list_nta.jpeg', quality=30)
    finally:
        await br.close()


READ = """() => { const lum = c => { const m = c.match(/[\\d.]+/g).map(Number); return +((0.2126 * m[0] + 0.7152 * m[1] + 0.0722 * m[2]) / 255).toFixed(2); };
  const card = document.querySelector('article[data-testid^="attempt-paper-"]');
  return Object.fromEntries(['h2', '.pyq-paper-meta span', '.attempt-memory-line', '.pyq-shift-badge', '.attempt-origin', '.pyq-status-badge'].map(s => [s, card.querySelector(s) ? lum(getComputedStyle(card.querySelector(s)).color) : null])); }"""


async def themes(pw):
    """The card's words must be readable on the white page (the site's default) and on the dark one."""
    br, page, bad, logs = await start(pw, 'riya', 'desk')
    try:
        await page.goto(PAGE)
        await page.get_by_test_id('attempt-paper-list').wait_for(timeout=40000)
        light = await page.evaluate(READ)
        say('light page: every word on the card is dark enough to read', await page.evaluate("document.documentElement.classList.contains('light')")
            and all(v is not None and v <= .5 for v in light.values()), light)
        await page.screenshot(path=f'{SS}/desk_list_light.jpeg', quality=30)
        try:  # PYQ Papers uses the same card: only looked at here, never changed by this pocket
            await page.goto(BASE + '/exams/jee-main/pyq')
            await page.get_by_test_id('pyq-paper-list').wait_for(timeout=20000)
            print('NOTE PYQ Papers card on the light page:', await page.evaluate("() => { const c = document.querySelector('article[data-testid^=\"pyq-paper-\"]'); if (!c) return null; const f = s => c.querySelector(s) ? getComputedStyle(c.querySelector(s)).color : null; return {title: f('h2'), facts: f('.pyq-paper-meta span'), lines: f('p'), card: getComputedStyle(c).backgroundImage.slice(0, 70)}; }"), flush=True)
            await page.screenshot(path=f'{SS}/desk_pyq_light.jpeg', quality=30)
        except Exception as e:  # noqa: BLE001
            print('NOTE PYQ Papers page not read:', repr(e)[:200], flush=True)
        await page.evaluate("localStorage.setItem('jeelive-theme', 'dark')")
        await page.goto(PAGE)
        await page.get_by_test_id('attempt-paper-list').wait_for(timeout=40000)
        dark = await page.evaluate(READ)
        say('dark page: every word on the card is light enough to read', await page.evaluate("document.documentElement.classList.contains('dark')")
            and all(v is not None and v >= .6 for v in dark.values()), dark)
        await page.screenshot(path=f'{SS}/desk_list_dark.jpeg', quality=30)
    finally:
        await br.close()


async def mob(pw):
    br, page, bad, logs = await start(pw, 'riya', 'mob')
    try:
        await page.goto(BASE + '/home')
        await page.get_by_test_id(CARD).wait_for(timeout=40000)
        await page.get_by_test_id(CARD).scroll_into_view_if_needed()
        say('mob home: four practice cards, no sideways overflow', await page.locator('[data-testid^="exam-home-exam-card-"]:not([data-testid$="grid"])').count() == 4
            and not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
        await page.screenshot(path=f'{SS}/mob_home.jpeg', quality=30)
        await page.goto(PAGE)
        await page.get_by_test_id('attempt-paper-list').wait_for(timeout=30000)
        say('mob list: cards fit, no sideways overflow', len(await cards(page)) == 2 and not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
        box = await page.get_by_test_id('attempt-start-TEST_N1').bounding_box()
        say('mob list: the Start button is inside the screen', bool(box) and box['x'] >= 0 and box['x'] + box['width'] <= 391, box)
        await page.screenshot(path=f'{SS}/mob_list.jpeg', quality=30)
    finally:
        await br.close()
    br, page, bad, logs = await start(pw, 'owner', 'mob')
    try:
        await page.goto(TYPE)
        await page.get_by_test_id('mock-list').wait_for(timeout=40000)
        say('mob master: the type page fits a phone', not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
        await page.get_by_test_id('mock-paper-edit-TEST_N1').click()
        await page.get_by_test_id('paper-edit-dialog').wait_for(timeout=20000)
        box = await page.get_by_test_id('paper-edit-save').bounding_box()
        say('mob master: the Pehchaan dialog fits, Save reachable', bool(box) and box['x'] + box['width'] <= 391 and box['y'] + box['height'] <= 845, box)
        await page.screenshot(path=f'{SS}/mob_pehchaan.jpeg', quality=30)
    finally:
        await br.close()


STEPS = (('anon', anon_before), ('student', student_before), ('owner', owner_setup), ('live', student_live), ('nta', nta), ('themes', themes), ('mob', mob))


async def main():
    async with async_playwright() as pw:
        for name, fn in STEPS:
            try:
                await fn(pw)
            except Exception as e:  # noqa: BLE001
                say(f'{name}: walk finished without exception', False, repr(e)[:500])
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')

asyncio.run(main())
