"""TEST-ONLY walk: Run Your Institute pocket 8a (papers and work) in real browsers against tests/institute_bridge.py.
Owner: a paper by hand and by paste, reorder, give it as a DPP, a timed test from Work, notes and a worksheet from the Drive.
Student: takes the DPP in JeeLive's player (no report button), full result with institute rank; the timed test seals answers;
worksheet done; notes open. Owner: results table, Excel, take back. Teacher: reads the owner's paper, cannot change it. Phones."""
import asyncio, re, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, shot  # noqa: E402
from ui_institute_p2 import toast  # noqa: E402
from ui_institute_p4 import pick, sign_in_as  # noqa: E402
from ui_institute_p7 import DIR, STATE, item_id, open_dev, owner_setup, student_joins, teacher_claims  # noqa: E402

IST = timezone(timedelta(hours=5, minutes=30))
PASTE = """1. Unit of force is
(A) joule (B) newton (C) watt (D) pascal
2. 2 + 3 = ?
3. Speed of light is about
(A) 3e8 m/s (B) 3e5 m/s (C) 30 m/s (D) 300 m/s
Answer Key
1. B 2. 5 3. A"""
ANSWERS = ['B', 'B', 'A', '5']  # after moving the speed-of-light question to number 3


def tid_of(el, prefix):
    return el[len(prefix):]


async def row_id(page, prefix, text):
    el = page.locator(f'[data-testid^="{prefix}"]', has_text=text).first
    await el.wait_for(timeout=20000)
    return tid_of(await el.get_attribute('data-testid'), prefix)


async def give(page, kind, title, paper=None, file_id=None, start=None):
    await page.get_by_test_id('wk-give').click(); await page.get_by_test_id('wk-give-dialog').wait_for(timeout=10000)
    await page.get_by_test_id('wk-kind-' + kind).click()
    await page.get_by_test_id('wk-title').fill(title)
    await page.get_by_test_id('wk-batch-' + STATE['bid']).click()
    if paper:
        await pick(page, 'wk-paper', paper)
    if file_id:
        await page.get_by_test_id('dv-browser-file-' + file_id).click(); await page.get_by_test_id('wk-file-chosen').wait_for(timeout=5000)
    if start:
        await page.get_by_test_id('wk-start').fill(start); await page.get_by_test_id('wk-minutes').fill('30')
    await page.get_by_test_id('wk-give-save').click()


async def owner_papers(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}/drive", wait_until='domcontentloaded')
        await page.get_by_test_id('drive-page').wait_for(timeout=20000)
        await page.get_by_test_id('dv-file-input').set_input_files([str(DIR / 'Kinematics Notes.pdf')])
        await page.get_by_test_id('dv-up-Kinematics Notes.pdf').get_by_text('In the Drive').wait_for(timeout=60000)
        STATE['kn'] = await item_id(page, 'Kinematics Notes.pdf')
        await page.get_by_test_id('institute-tab-papers').click(); await page.get_by_test_id('pp-empty').wait_for(timeout=20000)
        say('Papers tab for the owner, empty to start', True)
        await page.get_by_test_id('pp-new').click(); await page.get_by_test_id('pp-new-title').fill('Kinematics DPP 1')
        await page.get_by_test_id('pp-new-save').click(); await page.get_by_test_id('pp-editor').wait_for(timeout=15000)
        STATE['pid'] = re.search(r'paper=([0-9a-f-]{36})', page.url).group(1)
        say('new paper opens its editor (URL keeps it)', True)
        await page.get_by_test_id('question-text').fill('A ball is thrown up. Its speed at the top is')
        for k, v in zip('ABCD', ('maximum', 'zero', 'g', 'infinite')):
            await page.get_by_test_id('question-option-text-' + k).fill(v)
        await page.get_by_test_id('question-correct-B').click()
        say('subject is the institute\'s Physics already', 'Physics' in await page.get_by_test_id('question-subject').inner_text())
        await page.get_by_test_id('question-save').click(); await toast(page, 'Question 1 added.')
        await page.get_by_test_id('pp-question-1').wait_for(timeout=10000)
        await page.get_by_test_id('pp-paste-toggle').click(); await page.get_by_test_id('pp-paste-text').fill(PASTE)
        await page.get_by_test_id('pp-paste-send').click(); await toast(page, '3 questions added. All of them look complete.')
        await page.get_by_test_id('pp-question-4').wait_for(timeout=10000)
        say('pasted paper: 4 questions in the list', await page.locator('[data-testid^="pp-question-"][data-testid$="1"],[data-testid="pp-question-2"],[data-testid="pp-question-3"],[data-testid="pp-question-4"]').count() >= 4)
        await page.get_by_test_id('pp-question-4').click(); await page.get_by_test_id('pp-move-up').click(); await toast(page, 'Moved to number 3.')
        await page.get_by_test_id('pp-question-3').click(); await page.wait_for_timeout(500)
        say('moved: Q3 is now the speed of light', 'Speed of light' in await page.get_by_test_id('question-text').input_value())
        await shot(page, 'w01_editor')
        await page.get_by_test_id('pp-give').click(); await page.get_by_test_id('wk-give-dialog').wait_for(timeout=10000)
        say('give from the editor: DPP picked, title filled, only DPP / test offered', await page.get_by_test_id('wk-kind-dpp').get_attribute('aria-pressed') == 'true'
            and await page.get_by_test_id('wk-title').input_value() == 'Kinematics DPP 1' and await page.get_by_test_id('wk-kind-notes').count() == 0)
        await page.get_by_test_id('wk-batch-' + STATE['bid']).click()
        await shot(page, 'w02_give_dpp')
        await page.get_by_test_id('wk-give-save').click(); await toast(page, 'DPP given to Morning.')
        await page.get_by_test_id('institute-tab-work').click(); await page.get_by_test_id('wk-given-list').wait_for(timeout=20000)
        now = datetime.now(IST).strftime('%Y-%m-%dT%H:%M')
        await give(page, 'test', 'Unit Test 1', paper='Kinematics DPP 1', start=now); await toast(page, 'Timed test given to Morning.')
        await give(page, 'notes', 'Kinematics notes', file_id=STATE['kn']); await toast(page, 'Notes given to Morning.')
        await give(page, 'worksheet', 'Worksheet 1', file_id=STATE['kn']); await toast(page, 'Worksheet given to Morning.')
        await page.wait_for_timeout(600)
        say('Work given lists all four', await page.locator('[data-testid^="wk-given-"][data-testid]:not([data-testid*="count"]):not([data-testid$="list"])').count() == 4)
        await shot(page, 'w03_given')
        K.no_errors(page, 'owner papers')
    finally:
        await br.close()


async def play(page, answers):
    await page.get_by_test_id('get-ready-begin').wait_for(timeout=45000)
    await page.wait_for_function("() => { const b = document.querySelector('[data-testid=get-ready-begin]'); return b && !b.disabled; }", timeout=90000)
    await page.get_by_test_id('get-ready-begin').click()
    await page.get_by_test_id('player-submit-button').wait_for(timeout=30000)
    say('player: no report-wrong button on an institute paper', await page.locator('[data-testid^="attempt-report-"]').count() == 0)
    for i, v in enumerate(answers):
        if await page.get_by_test_id('player-numerical-input').count():
            await page.get_by_test_id('player-numerical-input').fill(v)
        else:
            await page.get_by_test_id('player-option-' + v).click()
        await page.wait_for_timeout(400)
        if i < len(answers) - 1:
            await page.get_by_test_id('player-next').click(); await page.wait_for_timeout(400)
    await page.wait_for_timeout(1500)
    await page.get_by_test_id('player-submit-button').click(); await page.wait_for_timeout(600)
    await page.get_by_role('button', name=re.compile('Submit & see results')).click()
    await page.wait_for_url(re.compile(r'/results/'), timeout=30000); await page.wait_for_timeout(2500)


async def card(page, title):
    return await row_id(page, 'wk-item-', title)


async def student_work(page):
    await page.goto(f"{BASE}/institute/{STATE['iid']}/work", wait_until='domcontentloaded')
    await page.get_by_test_id('wk-list').wait_for(timeout=20000)
    say('student Work: four items', await page.locator('[data-testid^="wk-item-"]').count() == 4)
    await shot(page, 'w04_student_work')
    dpp = await card(page, 'Kinematics DPP 1')
    await page.get_by_test_id('wk-start-' + dpp).click()
    say('start asks first, with the rules', 'You can take it once' in await page.get_by_role('dialog').inner_text())
    await page.get_by_test_id('confirm-accept').click()
    await page.wait_for_url(re.compile(r'/attempts/'), timeout=30000)
    await play(page, ANSWERS)
    body = ' '.join((await page.locator('body').inner_text()).split())
    say('DPP: full result at once, 16 / 16', 'Your score 16 / 16' in body, body[:300])
    say('result links back to the institute', 'Back to your institute work' in await page.get_by_test_id('results-home').inner_text())
    say('institute result: no Rapid Fire link, no official-keys note, says SUBMITTED', await page.get_by_test_id('results-rapid-fire').count() == 0
        and await page.get_by_test_id('results-answer-keys-only-disclosure').count() == 0 and 'SUBMITTED' in body)
    await page.get_by_test_id('result-view-rank').click(); await page.get_by_test_id('result-institute-rank').wait_for(timeout=15000)
    await page.wait_for_function("() => !/Loading/.test(document.querySelector('[data-testid=result-institute-rank-text]').innerText)", timeout=15000)
    say('Rank view: inside the institute, 1 of 1', '1 of 1 in the institute' in await page.get_by_test_id('result-institute-rank-text').inner_text(),
        await page.get_by_test_id('result-institute-rank-text').inner_text())
    await shot(page, 'w05_result_rank')
    await page.get_by_test_id('results-home').click(); await page.get_by_test_id('wk-list').wait_for(timeout=20000)
    await page.get_by_test_id('wk-ranks-' + dpp).wait_for(timeout=15000)
    say('Work card: score and institute rank', '16' in await page.get_by_test_id('wk-score-' + dpp).inner_text() and 'Rank 1 of 1' in await page.get_by_test_id('wk-ranks-' + dpp).inner_text())
    test = await card(page, 'Unit Test 1')
    await page.get_by_test_id('wk-start-' + test).click(); await page.get_by_test_id('confirm-accept').click()
    await page.wait_for_url(re.compile(r'/attempts/'), timeout=30000)
    await play(page, ['B'])
    await page.get_by_test_id('results-embargoed').wait_for(timeout=20000)
    say('timed test: score now, answers sealed until it closes', 'open at' in await page.get_by_test_id('results-release-time').inner_text(),
        await page.get_by_test_id('results-release-time').inner_text())
    await shot(page, 'w06_sealed')
    await page.get_by_test_id('results-institute-work').click(); await page.get_by_test_id('wk-list').wait_for(timeout=20000)
    say('Work card: test done, answers open later', 'open' in await page.get_by_test_id('wk-opens-' + test).inner_text())
    ws = await card(page, 'Worksheet 1')
    await page.get_by_test_id('wk-done-' + ws).locator('button[role="checkbox"]').click(); await toast(page, 'Marked done.')
    await page.get_by_test_id('wk-state-' + ws).wait_for(timeout=10000)
    say('worksheet marked done', 'Done' in await page.get_by_test_id('wk-state-' + ws).inner_text())
    notes = await card(page, 'Kinematics notes')
    async with page.expect_popup() as p, page.expect_response(lambda r: f"{STATE['kn']}/download?view=true" in r.url) as rs:
        await page.get_by_test_id('wk-open-' + notes).click()
    pop, r = await p.value, await rs.value
    say('notes open in a new tab', r.status == 200)
    await pop.close()
    STATE.update(dpp=dpp, test=test, notes=notes)
    K.no_errors(page, 'student work')


async def owner_results(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}/work", wait_until='domcontentloaded')
        await page.get_by_test_id('wk-given-list').wait_for(timeout=20000)
        say('DPP row: 1/1 submitted', '1/1' in await page.get_by_test_id('wk-given-count-' + STATE['dpp']).inner_text())
        await page.get_by_test_id('wk-given-' + STATE['dpp']).click(); await page.get_by_test_id('wk-detail').wait_for(timeout=20000)
        st = await page.get_by_test_id('wk-students').inner_text()
        say('results table: the student, rank 1, 16 / 16, submitted', '16 / 16' in st and 'Submitted' in st, st)
        say('question by question table with 4 rows', await page.locator('[data-testid^="wk-q-"]').count() == 4)
        say('stats: 1 submitted, top 16', '16' in await page.get_by_test_id('wk-stats').inner_text())
        await shot(page, 'w07_results')
        async with page.expect_download() as d:
            await page.get_by_test_id('wk-export').click()
        say('Excel export downloads', (await d.value).suggested_filename == 'Kinematics DPP 1 results.xlsx', (await d.value).suggested_filename)
        say('a DPP with results cannot be taken back from here without asking', await page.get_by_test_id('wk-take-back').count() == 1)
        await page.get_by_test_id('wk-back').click(); await page.get_by_test_id('wk-given-list').wait_for(timeout=20000)
        await page.get_by_test_id('wk-given-' + STATE['test']).click(); await page.get_by_test_id('wk-detail').wait_for(timeout=20000)
        say('test still running: no "Show solutions now" yet', await page.get_by_test_id('wk-solutions-now').count() == 0
            and 'open' in await page.get_by_test_id('wk-detail-opens').inner_text())
        await page.get_by_test_id('wk-back').click(); await page.get_by_test_id('wk-given-list').wait_for(timeout=20000)
        await page.get_by_test_id('wk-given-' + STATE['notes']).click(); await page.get_by_test_id('wk-detail').wait_for(timeout=20000)
        await page.get_by_test_id('wk-take-back').click(); await page.get_by_test_id('confirm-accept').click(); await toast(page, 'taken back')
        await page.get_by_test_id('wk-given-list').wait_for(timeout=20000)
        say('notes taken back: three left', await page.locator(f"[data-testid='wk-given-{STATE['notes']}']").count() == 0)
        K.no_errors(page, 'owner results')
    finally:
        await br.close()


async def teacher_papers(page):
    await page.goto(f"{BASE}/institute/{STATE['iid']}/papers", wait_until='domcontentloaded')
    await page.get_by_test_id('pp-paper-' + STATE['pid']).wait_for(timeout=20000)
    await page.get_by_test_id('pp-paper-' + STATE['pid']).click(); await page.get_by_test_id('pp-editor').wait_for(timeout=15000)
    say('teacher reads the owner\'s paper but cannot change it', await page.get_by_test_id('pp-readonly').count() == 1
        and await page.get_by_test_id('pp-paste-toggle').count() == 0 and await page.get_by_test_id('pp-question-new').count() == 0)
    await page.get_by_test_id('institute-tab-work').click(); await page.get_by_test_id('wk-empty').wait_for(timeout=20000)
    say('teacher who teaches no batch sees no given work', True)
    K.no_errors(page, 'teacher papers')


async def phone(pw, dev, phone_no, path, ready, tag):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page, phone_no)
        await page.goto(f"{BASE}/institute/{STATE['iid']}/{path}", wait_until='domcontentloaded')
        await page.get_by_test_id(ready).wait_for(timeout=20000); await page.wait_for_timeout(800)
        await no_sideways(page, f'{dev} {tag}'); await shot(page, f'{dev}_{tag}')
        if tag == 'editor':
            await page.get_by_test_id('pp-give').click(); await page.get_by_test_id('wk-give-dialog').wait_for(timeout=10000)
            await no_sideways(page, f'{dev} give dialog'); await shot(page, f'{dev}_give')
        K.no_errors(page, f'{dev} {tag}')
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        await owner_setup(pw)
        await sign_in_as(pw, B['phones'][1], teacher_claims)
        await sign_in_as(pw, B['phones'][2], student_joins)
        await owner_papers(pw)
        await sign_in_as(pw, B['phones'][2], student_work)
        await owner_results(pw)
        await sign_in_as(pw, B['phones'][1], teacher_papers)
        for dev in ('chromium_340', 'android_phone'):
            await phone(pw, dev, B['phones'][2], 'work', 'wk-list', 'work')
            await phone(pw, dev, B['phones'][0], f"papers?paper={STATE['pid']}", 'pp-editor', 'editor')
    K.total()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
