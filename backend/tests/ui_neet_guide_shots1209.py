"""TEST-ONLY (9 Dec 2026): screenshots of the JeeLive machine for the NeetLive guide (/app/docs/neetlive). Preview frontend, /api routed to
tests/signin_bridge.py (disposable DB, TEST owner + TEST students, AI blocked). The preview's CONTENT collections are copied READ-ONLY into
that disposable DB first, so the screens are full; no user, profile, session, attempt, audit or other personal collection is copied, so
no real student appears in any picture. Nothing is ever written to the preview DB (only find() there).
Run: bash tests/runners/signin_ui.sh ui_neet_guide_shots1209   -> /root/p2/nl_shots/*.png"""
import asyncio
import os
import re
import time

from motor.motor_asyncio import AsyncIOMotorClient
from playwright.async_api import async_playwright
from pymongo.errors import BulkWriteError

from signin_walk_kit import B, BASE, open_dev, say, sign_in, total

DST = re.search(r'^READY (\S+)', open('/root/p2/bridge_ui_neet_guide_shots1209.log').read(), re.M).group(1)
assert DST.startswith('tejas_isolated_'), DST
SRC = [l.split('=', 1)[1].strip().strip('"') for l in open('/app/backend/.env') if l.startswith('DB_NAME=')][0]
assert SRC != DST and not SRC.startswith('tejas_isolated_')
OUT = '/root/p2/nl_shots'
PERSONAL = {'tejas_users', 'tejas_profiles', 'tejas_phone_profiles', 'tejas_sessions', 'tejas_attempts', 'tejas_attempt_timeline',
            'tejas_cohort_entries', 'tejas_class_entries', 'tejas_misfires', 'tejas_events', 'tejas_audits', 'tejas_student_resets',
            'tejas_login_limits', 'tejas_phone_limits', 'tejas_invite_contacts', 'tejas_mission_visits', 'tejas_mission_links', 'tejas_rf_links',
            'tejas_rf_codes', 'tejas_saved_tests', 'tejas_dreams', 'tejas_reviews', 'tejas_question_reports', 'tejas_analysis', 'tejas_series_board',
            'tejas_cron_receipts', 'tejas_ai_daily', 'tejas_class_stats', 'tejas_cohort_snapshots', 'tejas_cohorts', 'tejas_series_board_meta',
            'tejas_chapter_stats', 'tejas_solution_opens', 'tejas_solution_requests', 'tejas_operations', 'tejas_content_transfers'}


def client():
    return AsyncIOMotorClient(os.environ['MONGO_URL'])


async def copy_content():
    src, dst = client()[SRC], client()[DST]
    n = 0
    for name in await src.list_collection_names():
        if name in PERSONAL or not name.startswith('tejas_'):
            continue
        batch = []
        async for d in src[name].find({}):
            batch.append(d)
            if len(batch) == 500:
                n += await put(dst[name], batch); batch = []
        if batch:
            n += await put(dst[name], batch)
    print('copied', n, 'content documents', flush=True)


async def put(col, docs):
    try:
        await col.insert_many(docs, ordered=False)
    except BulkWriteError:
        pass   # the bridge's own seed rows (same _id) stay
    return len(docs)


async def ids():
    d = client()[DST]
    mocks = [m async for m in d.tejas_sets.find({'exam': 'JEE Main', 'status': 'published', 'test_kind': 'mock', 'archived': {'$ne': True},
                                                'series_id': {'$exists': False}, 'questions.0': {'$exists': True}}, {'id': 1, 'title': 1, 'display_title': 1})]
    mock = next((m for m in mocks if 'TEST' not in str(m.get('display_title') or m.get('title'))), mocks[0] if mocks else None)
    bm = await d.tejas_book_mocks.find_one({'book_id': {'$exists': True}}, {'book_id': 1})
    book = {'id': bm['book_id']} if bm else None
    chap = await d.tejas_chapter_books.find_one({}, {'id': 1, '_id': 1})
    pyq = await d.tejas_sets.find_one({'exam': 'JEE Main', 'status': 'published', 'test_kind': 'pyq', 'archived': {'$ne': True}}, {'id': 1, 'slug': 1, 'pyq_slug': 1})
    pick = lambda x: (x or {}).get('id') or str((x or {}).get('_id') or '')
    return {'mock': pick(mock), 'book': pick(book), 'chapter_book': pick(chap), 'pyq': pyq or {}}


async def shot(page, path, name, wait=None, full=False, clip_from=None):
    try:
        await page.goto(BASE + path, wait_until='domcontentloaded', timeout=60000)
        try:
            await page.wait_for_load_state('networkidle', timeout=15000)
        except Exception:  # noqa: BLE001
            pass
        if wait:
            await page.get_by_test_id(wait).first.wait_for(timeout=30000)
        await page.wait_for_timeout(1500)
        if clip_from:
            box = await page.get_by_test_id(clip_from).first.bounding_box()
            y = max(0, (box or {}).get('y', 0) - 24) + await page.evaluate('window.scrollY')
            await page.screenshot(path=f'{OUT}/{name}.png', full_page=True, clip={'x': 0, 'y': y, 'width': 1440, 'height': 1500})
        else:
            await page.screenshot(path=f'{OUT}/{name}.png', full_page=full)
        say(f'shot {name} {path}', True)
    except Exception as e:  # noqa: BLE001
        await page.screenshot(path=f'{OUT}/{name}.png')
        say(f'shot {name} {path}', False, str(e)[:200])


OWNER = [('/super-admin', 'sa01_home'), ('/super-admin/exam/jee-main', 'sa02_exam'), ('/super-admin/library', 'sa04_library'),
         ('/super-admin/students', 'sa05_students'), ('/super-admin/team', 'sa06_team'), ('/super-admin/choice', 'sa07_choice'),
         ('/super-admin/high-chance', 'sa08_high_chance'), ('/super-admin/solution', 'sa09_solution'), ('/super-admin/score-200', 'sa10_score200'),
         ('/super-admin/levels', 'sa11_levels'), ('/super-admin/final-check', 'sa12_final_check'), ('/super-admin/guides', 'sa13_guides'),
         ('/super-admin/reports', 'sa14_reports'), ('/super-admin/fix', 'sa15_fix'), ('/studio', 'sa16_studio'), ('/super-admin/uploads', 'sa17_uploads')]
MATCHED = ['upload', 'mocks', 'review', 'cards', 'papers', 'students', 'yaad', 'bank', 'january', 'exams', 'issues', 'settings']
PUBLIC = [('/', 'st01_landing'), ('/guides', 'st08_guides')]
STUDENT = [('/exams', 'st02_exams'), ('/exams/jee-main', 'st03_exam_hub'), ('/exams/jee-main/mocks', 'st04_mocks'),
           ('/exams/jee-main/chapters', 'st05_chapters'), ('/exams/jee-main/pyq', 'st06_pyq'),
           ('/home', 'st10_home'), ('/series/all-india-jee', 'st11_aits_hub'), ('/series/all-india-jee/analysis', 'st12_aits_analysis'),
           ('/rank', 'st13_rank'), ('/high-chance', 'st14_high_chance'), ('/score-200', 'st15_score200'), ('/matched', 'st16_matched'),
           ('/mission', 'st17_mission'), ('/my-tests', 'st18_my_tests'), ('/profile', 'st19_profile'), ('/choice', 'st20_choice'),
           ('/book-series', 'st21_book_series'), ('/competitions', 'st22_competitions'), ('/exams/jee-main/jan-2027', 'st23_jan_2027')]


async def owner_walk(pw, x):
    br, ctx, page = await open_dev(pw, 'laptop')
    await page.set_viewport_size({'width': 1440, 'height': 900})
    await page.goto(BASE + '/owner-login', wait_until='domcontentloaded')
    await page.get_by_test_id('login-email-input').fill(B['owner']['email'])
    await page.get_by_test_id('login-password-input').fill(B['owner']['password'])
    await page.get_by_test_id('login-submit-button').click()
    await page.wait_for_url('**/super-admin**', timeout=45000)
    for path, name in OWNER:
        await shot(page, path, name, full=True)
    await page.goto(BASE + '/super-admin/exam/jee-main', wait_until='domcontentloaded')
    try:
        link = page.locator('a.master-type-open').first
        await link.wait_for(timeout=30000)
        await shot(page, await link.get_attribute('href'), 'sa03_exam_type', full=True)
    except Exception as e:  # noqa: BLE001
        say('shot sa03_exam_type', False, e)
    if x['book']:
        await shot(page, f"/super-admin/upload?book={x['book']}", 'sa18_book_pages', full=True)
    for i, tab in enumerate(MATCHED):
        await shot(page, f'/super-admin/matched?tab={tab}', f'sm{i + 1:02d}_matched_{tab}', clip_from='matched-tab-' + tab)
    await br.close()


async def attempt(page, x):
    if not x['mock']:
        return say('attempt: a mock to start', False, 'no mock')
    await shot(page, f"/sets/{x['mock']}", 'st30_test_instructions', wait='set-preflight-start-button')
    try:
        await page.get_by_test_id('set-preflight-start-button').click()
        try:
            await page.get_by_test_id('get-ready-begin').wait_for(timeout=20000)
            await page.screenshot(path=f'{OUT}/st31_get_ready.png')
            await page.wait_for_function("() => !document.querySelector('[data-testid=get-ready-begin]')?.disabled", timeout=60000)
            await page.get_by_test_id('get-ready-begin').click()
        except Exception:  # noqa: BLE001
            pass
        await page.get_by_test_id('player-submit-button').wait_for(timeout=60000)
        for _ in range(3):
            opt = page.locator('[data-testid^="player-option-"]:not([data-testid*="label"]):not([data-testid*="math"])').first
            if await opt.count():
                await opt.click()
            await page.wait_for_timeout(500)
            if await page.get_by_test_id('player-next').count():
                await page.get_by_test_id('player-next').click()
            await page.wait_for_timeout(500)
        await page.screenshot(path=f'{OUT}/st32_player.png')
        await page.get_by_test_id('player-submit-button').click()
        await page.get_by_role('button', name='Submit & see results').click()
        await page.wait_for_url('**/results/**', timeout=60000)
        t = time.time()
        while time.time() - t < 120 and await page.get_by_test_id('results-review-shortcuts').count() == 0:
            await page.wait_for_timeout(5000)
            await page.reload(wait_until='domcontentloaded')
        await page.wait_for_timeout(2000)
        await page.screenshot(path=f'{OUT}/st33_results.png')
        await page.screenshot(path=f'{OUT}/st34_results_full.png', full_page=True)
        say('attempt: start, answer, submit, results', True)
    except Exception as e:  # noqa: BLE001
        await page.screenshot(path=f'{OUT}/st3x_attempt_stop.png')
        say('attempt: start, answer, submit, results', False, str(e)[:200])


async def student_walk(pw, x):
    br, ctx, page = await open_dev(pw, 'laptop')
    await page.set_viewport_size({'width': 1440, 'height': 900})
    for path, name in PUBLIC:
        await shot(page, path, name)
    pyq = x['pyq'].get('pyq_slug') or x['pyq'].get('slug')
    if pyq:
        await shot(page, f'/jee-main/pyq/{pyq}', 'st07_pyq_paper')
    await sign_in(page)
    for path, name in STUDENT:
        await shot(page, path, name)
    await attempt(page, x)
    await br.close()
    br, ctx, page = await open_dev(pw, 'android_phone')
    await shot(page, '/', 'ph01_landing')
    await sign_in(page, B['phones'][1] if len(B['phones']) > 1 else None)
    for path, name in (('/home', 'ph02_home'), ('/series/all-india-jee', 'ph03_aits_hub'), ('/exams/jee-main', 'ph04_exam_hub'), ('/rank', 'ph05_rank')):
        await shot(page, path, name)
    await br.close()


async def main():
    os.makedirs(OUT, exist_ok=True)
    await copy_content()
    x = await ids()
    print('ids', {k: (v if k != 'pyq' else bool(v)) for k, v in x.items()}, flush=True)
    async with async_playwright() as pw:
        if os.environ.get('ONLY') == 'attempt':
            br, ctx, page = await open_dev(pw, 'laptop')
            await page.set_viewport_size({'width': 1440, 'height': 900})
            await sign_in(page)
            await attempt(page, x)
            await br.close()
            return total()
        await owner_walk(pw, x)
        await student_walk(pw, x)
    total()


if __name__ == '__main__':
    asyncio.run(main())
