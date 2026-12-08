"""TEST-ONLY browser walk (9 Dec 2026): Matched Phase 2 owner screens at 340px, 390px and a laptop. Preview frontend, /api routed to
tests/signin_bridge.py (disposable DB, TEST owner; its AI is blocked, so no paid call can happen).
Card "Badlo" (owner level beats the formula, "Mera hatao" gives it back), the card Excel download, "AI wale level aur tags students ko"
(Off at first, flips and back), Super Admin > Solution > "Sirf mera hal dikhao" (Off at first, place list, flips and back).
Run: bash tests/runners/signin_ui.sh ui_card_phase2_1209"""
import asyncio
import os
import re
import time

from motor.motor_asyncio import AsyncIOMotorClient
from playwright.async_api import async_playwright

import signin_walk_kit as K
from signin_walk_kit import B, BASE, no_errors, open_dev, say, total

DB = re.search(r'^READY (\S+)', open('/root/p2/bridge_ui_card_phase2_1209.log').read(), re.M).group(1)
assert DB.startswith('tejas_isolated_'), DB   # only the bridge's own disposable DB
K.DEVICES['chrome_340'] = ('chromium', 340, 740, K.DEVICES['android_phone'][3], True)
OPTS = {'A': '1', 'B': '2', 'C': '3', 'D': '4'}
OVER = "() => document.documentElement.scrollWidth - window.innerWidth"
WHO = "() => [...document.querySelectorAll('body *')].filter(e => e.getBoundingClientRect().right > innerWidth + 1 && e.parentElement.getBoundingClientRect().right <= innerWidth + 1).slice(0, 8).map(e => e.tagName + '.' + String(e.className).slice(0, 40) + '#' + (e.dataset.testid || '') + ' w=' + Math.round(e.getBoundingClientRect().width) + ' parent=' + e.parentElement.tagName + '.' + String(e.parentElement.className).slice(0, 30) + ' ' + getComputedStyle(e.parentElement).display)"


def q(qid, n, subject, text, topic=''):
    return {'id': qid, 'number': n, 'subject': subject, 'type': 'mcq', 'text': text, 'options': OPTS, 'answer': 'B', 'topic': topic, 'disposition': 'standard'}


async def seed():
    db = AsyncIOMotorClient(os.environ['MONGO_URL'])[DB]
    await db.tejas_sets.insert_one({'id': 'TEST_A1', 'title': 'QA AITS Mock 1', 'display_title': 'QA AITS Mock 1', 'exam': 'JEE Main', 'status': 'published',
                                    'test_kind': 'mock', 'published_at': time.time() - 3600,
                                    'questions': [q('TEST_A1-q1', 1, 'Physics', 'QA AITS lens question with a rather long stem that must wrap on a small phone screen')]})
    await db.tejas_matched_rows.insert_one({'_id': 'TEST_rowA', 'values': {'concept_depth': 40, 'reasoning_load': 50, 'execution_load': 30, 'recall_demand': 20,
                                                                           'interpretation': 60, 'trap_risk': 10, 'path1_chapter': 'TEST Ray Optics',
                                                                           'path1_topic': 'Lenses', 'path1_subtopic': 'Thin lens formula'}})
    fp = {'F1': 'thin lens image distance', 'F2': 'object before a convex lens', 'F3': 'NUMBERS', 'F4': 'image position', 'F5': 'VALUE', 'F6': 'lens formula',
          'F7': 'apply the lens formula', 'F8': 'one over f', 'F9': 'none', 'F10': 'STANDARD'}
    await db.tejas_matched_cards.insert_one({'_id': 'TEST-M01-Q01', 'link': {'state': 'attached', 'set_id': 'TEST_A1', 'qid': 'TEST_A1-q1'},
                                             'sources': {'A': {'row': 'TEST_rowA'}}, 'read': {'state': 'done', 'fingerprint': fp, 'paths': []}})


async def flip(page, name, switch, state, label):
    s, st = page.get_by_test_id(switch), page.get_by_test_id(state)
    say(f'{name}: {label} Off at first', (await st.inner_text()).startswith('Off'), await st.inner_text())
    await s.click()
    await page.wait_for_function(f"() => (document.querySelector('[data-testid={state}]')?.textContent || '').startsWith('On')", timeout=20000)
    await s.click()
    await page.wait_for_function(f"() => (document.querySelector('[data-testid={state}]')?.textContent || '').startsWith('Off')", timeout=20000)
    say(f'{name}: {label} flips On and back Off', True)


async def main():
    await seed()
    async with async_playwright() as pw:
        for i, name in enumerate(('chrome_340', 'android_phone', 'laptop')):
            br, ctx, page = await open_dev(pw, name)
            await page.goto(BASE + '/owner-login', wait_until='domcontentloaded')
            await page.get_by_test_id('login-email-input').fill(B['owner']['email'])
            await page.get_by_test_id('login-password-input').fill(B['owner']['password'])
            await page.get_by_test_id('login-submit-button').click()
            await page.wait_for_url('**/super-admin**', timeout=45000)
            await page.goto(BASE + '/super-admin/matched?tab=yaad', wait_until='domcontentloaded')
            box = page.get_by_test_id('yaad-cards')
            await box.wait_for(timeout=45000)
            if i == 0:
                await page.get_by_test_id('yaad-cards-build').click()
                await page.wait_for_function("() => (document.querySelector('[data-testid=yaad-cards-total]')?.textContent || '').startsWith('1 card')", timeout=60000)
            await page.locator('[data-testid^="yaad-card-row-"]').first.click()
            await page.get_by_test_id('yaad-card-view').wait_for(timeout=30000)
            lv = await page.get_by_test_id('yaad-card-field-level').inner_text()
            if i == 0:
                say(f'{name}: level by formula before the edit', 'Easy' in lv and 'formula' in lv, lv)
                await page.get_by_test_id('yaad-card-edit-open').click()
                await page.get_by_test_id('yaad-card-edit').wait_for(timeout=20000)
                await page.screenshot(path=f'/root/p2/card_p2_edit_{name}.png')
                await page.get_by_test_id('yaad-edit-level').select_option('hard')
                await page.get_by_test_id('yaad-edit-save').click()
                await page.wait_for_function("() => /Hard/.test(document.querySelector('[data-testid=yaad-card-field-level]')?.textContent || '')", timeout=20000)
                lv = await page.get_by_test_id('yaad-card-field-level').inner_text()
                say(f'{name}: owner level Hard beats the formula, source in words', 'Hard' in lv and 'aapka badlaav' in lv, lv)
            elif i == 1:
                say(f'{name}: the owner level is kept', 'Hard' in lv and 'aapka badlaav' in lv, lv)
                await page.get_by_test_id('yaad-card-edit-open').click()
                await page.get_by_test_id('yaad-edit-clear-level').click()
                await page.wait_for_function("() => /Easy/.test(document.querySelector('[data-testid=yaad-card-field-level]')?.textContent || '')", timeout=20000)
                lv = await page.get_by_test_id('yaad-card-field-level').inner_text()
                say(f'{name}: "Mera hatao" gives the level back to the formula', 'Easy' in lv and 'formula' in lv, lv)
            else:
                say(f'{name}: back to the formula level', 'Easy' in lv and 'formula' in lv, lv)
            say(f'{name}: no sideways scroll on the card', await page.evaluate(OVER) <= 1, (await page.evaluate(OVER), await page.evaluate(WHO)))
            await page.get_by_test_id('card-sheet').scroll_into_view_if_needed()
            async with page.expect_download(timeout=30000) as dl:
                await page.get_by_test_id('card-sheet-download').click()
            d = await dl.value
            say(f'{name}: card Excel downloads', d.suggested_filename.endswith('.xlsx'), d.suggested_filename)
            await page.get_by_test_id('yaad-students').scroll_into_view_if_needed()
            await flip(page, name, 'yaad-students-switch', 'yaad-students-state', '"AI wale level aur tags students ko"')
            st = await page.get_by_test_id('yaad-students-state').inner_text()
            say(f'{name}: students switch counts AI-filled cards', 'aaj 1 card' in st, st)
            await page.screenshot(path=f'/root/p2/card_p2_students_{name}.png')
            await page.goto(BASE + '/super-admin/solution', wait_until='domcontentloaded')
            await page.get_by_test_id('one-solution').wait_for(timeout=30000)
            say(f'{name}: one-solution card lists its two places', await page.locator('[data-testid^="one-solution-place-"]').count() == 2, '')
            await flip(page, name, 'one-solution-switch', 'one-solution-state', '"Sirf mera hal dikhao"')
            await page.get_by_test_id('one-solution').scroll_into_view_if_needed()
            say(f'{name}: no sideways scroll on Solution', await page.evaluate(OVER) <= 1, await page.evaluate(OVER))
            await page.screenshot(path=f'/root/p2/card_p2_solution_{name}.png')
            no_errors(page, name)
            await br.close()
    total()


if __name__ == '__main__':
    asyncio.run(main())
