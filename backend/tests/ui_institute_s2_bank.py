"""TEST-ONLY walk: Run Your Institute stage 2 pocket 2 (JeeLive's questions for coaching) in real browsers against tests/institute_bridge.py
with BRIDGE_EXTRA=bank_bridge_seed (yesterday's All India paper shown, today's hidden, the switch On).
Owner: browses and filters, adds 2 questions to a paper, reads one, gives it to Morning, sees "Given to Morning" and the not-yet-given
filter; draws at random, arranges, sees the suggested time in Give, downloads the answer key. Student: plays it, 8 / 8. Phones 340 px and Android: the panel and a JeeLive question fit. Super Admin: switches and the limit.
Run: cd /app/backend && BRIDGE_EXTRA=bank_bridge_seed bash tests/runners/institute_ui.sh ui_institute_s2_bank"""
import asyncio, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, owner_login, shot  # noqa: E402
from ui_institute_p2 import toast  # noqa: E402
from ui_institute_p4 import sign_in_as  # noqa: E402
from ui_institute_p7 import STATE, open_dev, owner_setup, student_joins, teacher_claims  # noqa: E402
from ui_institute_p8b import new_paper  # noqa: E402


async def words(page, tid):
    return ' '.join((await page.get_by_test_id(tid).inner_text()).split())


async def open_bank(page):
    await page.get_by_test_id('pp-bank-toggle').click()
    await page.get_by_test_id('bk-list').wait_for(timeout=20000)


async def owner_bank(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        STATE['pid'] = await new_paper(page, 'Bank DPP')
        await open_bank(page)
        say('bank opens on All India (the source with questions), 0 of 50 papers today',
            await page.get_by_test_id('bk-source-aits').get_attribute('aria-pressed') == 'true' and '0 of 50' in await words(page, 'bk-today'))
        say("only yesterday's paper: 5 questions", await words(page, 'bk-total') == '5 questions')
        await page.get_by_test_id('bk-unit').click(); await page.wait_for_timeout(300)
        say("paper picker lists Mock 1 only (today's Mock 2 is hidden)", await page.locator('[data-testid^="bk-unit-ai:"]').count() == 1
            and 'TEST AITS Mock 2' not in await page.locator('body').inner_text())
        await page.keyboard.press('Escape'); await page.wait_for_timeout(300)
        await page.get_by_test_id('bk-subject-Chemistry').click(); await page.wait_for_timeout(1200)
        say('Chemistry filter: 2 questions', await words(page, 'bk-total') == '2 questions')
        await page.get_by_test_id('bk-subject-all').click(); await page.get_by_test_id('bk-type-integer').click(); await page.wait_for_timeout(1200)
        say('Numerical filter: 1 question', await words(page, 'bk-total') == '1 question')
        await page.get_by_test_id('bk-type-all').click(); await page.wait_for_timeout(1200)
        cards = page.locator('[data-testid^="bk-pick-"]')
        await cards.nth(0).click(); await cards.nth(1).click()
        say('2 chosen, the add bar shows', await words(page, 'bk-chosen') == '2 chosen')
        say('cards show the typed question words', 'TEST Physics question 1' in await words(page, 'bk-list'))
        await shot(page, 's2b_01_bank')
        await page.get_by_test_id('bk-add').click()
        await toast(page, '2 questions added from JeeLive.')
        await page.get_by_test_id('pp-question-2').wait_for(timeout=15000)
        say('added: panel closed, 2 questions in the paper', await page.get_by_test_id('bk-panel').count() == 0 and await page.get_by_test_id('pp-question-3').count() == 0)
        await page.get_by_test_id('pp-question-1').click(); await page.get_by_test_id('pp-jeelive-question').wait_for(timeout=10000)
        origin = await words(page, 'pp-jeelive-origin')
        say('Q1 shows where it came from and cannot be edited', 'All India (AITS)' in origin and 'TEST AITS Mock 1' in origin
            and await page.get_by_test_id('pp-pdf-save').count() == 0 and 'cannot be changed' in await words(page, 'pp-jeelive-question'), origin)
        say('Q1 words and key show', 'TEST Physics question 1' in await words(page, 'pp-jeelive-words') and 'Key: B' in await words(page, 'pp-jeelive-answer'))
        await shot(page, 's2b_02_question')
        await page.get_by_test_id('pp-give').click(); await page.get_by_test_id('wk-give-dialog').wait_for(timeout=10000)
        await page.get_by_test_id('wk-batch-' + STATE['bid']).click()
        await page.get_by_test_id('wk-give-save').click(); await toast(page, 'DPP given to Morning.')
        await page.wait_for_timeout(800)
        await open_bank(page)
        say('the 2 given questions are marked "Given to Morning"', await page.locator('[data-testid^="bk-given-"]').count() == 2
            and 'Given to Morning' in await page.locator('[data-testid^="bk-given-"]').first.inner_text())
        await page.get_by_test_id('bk-batch').click(); await page.wait_for_timeout(300)
        await page.get_by_test_id('bk-batch-' + STATE['bid']).click(); await page.wait_for_timeout(1500)
        say('"Not yet given to Morning": 3 left, none marked', await words(page, 'bk-total') == '3 questions' and await page.locator('[data-testid^="bk-given-"]').count() == 0)
        await shot(page, 's2b_03_fresh')
        K.no_errors(page, 'owner bank')
    finally:
        await br.close()


async def owner_build(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        STATE['built'] = await new_paper(page, 'Built Test')
        await open_bank(page)
        await page.get_by_test_id('bk-mode-draw').click(); await page.get_by_test_id('bd-draw').wait_for(timeout=10000)
        say('random mode: by subject, with what is available', '3 available' in await words(page, 'bd-subject-row-Physics') and '0 available' in await words(page, 'bd-subject-row-Mathematics'))
        await page.get_by_test_id('bd-subject-Physics').fill('2'); await page.get_by_test_id('bd-subject-Chemistry').fill('2')
        say('the button counts the draw', await words(page, 'bd-go') == 'Draw 4 at random')
        await shot(page, 's2b_05_draw')
        await page.get_by_test_id('bd-go').click(); await toast(page, '4 questions drawn from JeeLive.')
        await page.get_by_test_id('pp-question-4').wait_for(timeout=15000)
        say('summary: 2 Physics, 2 Chemistry, suggested 8 min', '2 Physics' in await words(page, 'bd-plan-Physics') and '2 Chemistry' in await words(page, 'bd-plan-Chemistry')
            and 'Suggested time 8 min' in await words(page, 'bd-plan-minutes'))
        await page.get_by_test_id('bd-arrange-open').click(); await page.get_by_test_id('bd-arrange').wait_for(timeout=5000)
        say('arrange opens Physics, then Chemistry', 'Physics' in await words(page, 'bd-order-0') and 'Chemistry' in await words(page, 'bd-order-1'))
        await page.get_by_test_id('bd-order-up-1').click(); await page.get_by_test_id('bd-arrange-go').click(); await toast(page, 'Arranged by subject.')
        await page.wait_for_timeout(1000)
        say('arranged: Chemistry questions first', 'Chemistry' in await words(page, 'pp-question-1') and 'Physics' in await words(page, 'pp-question-4'))
        await shot(page, 's2b_06_plan')
        await page.get_by_test_id('pp-give').click(); await page.get_by_test_id('wk-give-dialog').wait_for(timeout=10000)
        await page.get_by_test_id('wk-kind-test').click(); await page.wait_for_timeout(300)
        say('test duration starts at the suggested 8 minutes', await page.get_by_test_id('wk-minutes').input_value() == '8' and '8 minutes' in await words(page, 'wk-suggested'))
        times = chr(215)
        say('full marks shown: 4 x 4 = 16', await words(page, 'wk-full-marks') == f'Full marks: 4 {times} 4 = 16')
        await page.get_by_test_id('wk-correct').fill('3'); await page.get_by_test_id('wk-minutes').fill('20')
        say('marks and time can be changed: 12, and "Use 8" offered', await words(page, 'wk-full-marks') == f'Full marks: 4 {times} 3 = 12'
            and await page.get_by_test_id('wk-use-suggested').count() == 1)
        await shot(page, 's2b_07_give')
        await page.get_by_test_id('wk-give-cancel').click()
        await page.get_by_test_id('pp-print').click(); await page.get_by_test_id('pp-print-menu').wait_for(timeout=5000)
        say('print menu: question paper, answer key, solutions', all([await page.get_by_test_id('pp-print-' + k).count() == 1 for k in ('questions', 'key', 'solutions')]))
        await shot(page, 's2b_08_print')
        async with page.expect_download(timeout=30000) as dl:
            await page.get_by_test_id('pp-print-key').click()
        d = await dl.value
        raw = Path(await d.path()).read_bytes()
        say('answer key downloads as a PDF named after the paper', raw[:4] == b'%PDF' and d.suggested_filename == 'Built Test - Answer key.pdf', d.suggested_filename)
        K.no_errors(page, 'owner build')
    finally:
        await br.close()


async def student_plays(page):
    await page.goto(f"{BASE}/institute/{STATE['iid']}/work", wait_until='domcontentloaded')
    await page.get_by_test_id('wk-list').wait_for(timeout=20000)
    el = page.locator('[data-testid^="wk-item-"]', has_text='Bank DPP').first
    await el.wait_for(timeout=20000)
    rid = (await el.get_attribute('data-testid'))[len('wk-item-'):]
    await page.get_by_test_id('wk-start-' + rid).click(); await page.get_by_test_id('confirm-accept').click()
    await page.wait_for_url(re.compile(r'/attempts/'), timeout=30000)
    await page.get_by_test_id('get-ready-begin').wait_for(timeout=45000)
    await page.wait_for_function("() => { const b = document.querySelector('[data-testid=get-ready-begin]'); return b && !b.disabled; }", timeout=90000)
    await page.get_by_test_id('get-ready-begin').click()
    await page.get_by_test_id('player-option-B').wait_for(timeout=30000)
    say('player shows the JeeLive question', 'TEST Physics question 1' in await page.locator('body').inner_text())
    await page.get_by_test_id('player-option-B').click(); await page.wait_for_timeout(400)
    await page.get_by_test_id('player-next').click(); await page.wait_for_timeout(400)
    await page.get_by_test_id('player-option-C').click(); await page.wait_for_timeout(1500)
    await page.get_by_test_id('player-submit-button').click(); await page.wait_for_timeout(600)
    await page.get_by_role('button', name=re.compile('Submit & see results')).click()
    await page.wait_for_url(re.compile(r'/results/'), timeout=30000); await page.wait_for_timeout(2500)
    text = ' '.join((await page.locator('body').inner_text()).split())
    say('JeeLive DPP: full result, 8 / 8', 'Your score 8 / 8' in text, text[:300])
    say('the student sees no JeeLive source names', 'TEST AITS Mock 1' not in text)
    K.no_errors(page, 'student bank play')


async def phone(pw, dev):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}/papers?paper={STATE['pid']}", wait_until='domcontentloaded')
        await page.get_by_test_id('pp-editor').wait_for(timeout=20000)
        await page.get_by_test_id('pp-question-1').click(); await page.get_by_test_id('pp-jeelive-question').wait_for(timeout=10000)
        await no_sideways(page, f'{dev} jeelive question'); await shot(page, f's2b_{dev}_question')
        await open_bank(page)
        await page.locator('[data-testid^="bk-pick-"]').nth(2).click(); await page.get_by_test_id('bk-bar').wait_for(timeout=5000)
        box, vh = await page.get_by_test_id('bk-add').bounding_box(), page.viewport_size['height']
        say(f'{dev}: the add button is on screen while choosing', box and box['y'] + box['height'] <= vh, (box, vh))
        await no_sideways(page, f'{dev} bank'); await shot(page, f's2b_{dev}_bank')
        await page.get_by_test_id('bk-mode-draw').click(); await page.get_by_test_id('bd-draw').wait_for(timeout=10000)
        await no_sideways(page, f'{dev} draw'); await shot(page, f's2b_{dev}_draw')
        K.no_errors(page, f'{dev} bank')
    finally:
        await br.close()


async def super_admin(pw):
    br, ctx, page = await K.open_dev(pw, 'laptop')
    try:
        await owner_login(page)
        await page.goto(BASE + '/super-admin/institutes', wait_until='domcontentloaded')
        await page.get_by_test_id('institutes-parts').wait_for(timeout=20000)
        states = [await words(page, 'institutes-part-state-' + k) for k in ('bank', 'print', 'parents', 'followup', 'fees')]
        say("Super Admin: JeeLive's questions and printing On, the other three parts Off", states == ['On', 'On', 'Off', 'Off', 'Off'], states)
        await page.get_by_test_id('institute-limits-' + STATE['iid']).click()
        await page.get_by_test_id('institute-limits-dialog').wait_for(timeout=10000)
        say('limits dialog: papers a day, default 50', await page.get_by_test_id('institute-limit-bank').get_attribute('placeholder') == 'Default 50')
        await shot(page, 's2b_04_super')
        await page.get_by_test_id('institute-limits-cancel').click()
        K.no_errors(page, 'super admin parts')
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        await owner_setup(pw)
        await sign_in_as(pw, B['phones'][1], teacher_claims)
        await sign_in_as(pw, B['phones'][2], student_joins)
        await owner_bank(pw)
        await owner_build(pw)
        await sign_in_as(pw, B['phones'][2], student_plays)
        await phone(pw, 'chromium_340')
        await phone(pw, 'android_phone')
        await super_admin(pw)
    K.total()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
