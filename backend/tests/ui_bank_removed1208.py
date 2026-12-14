"""TEST-ONLY browser walk (8 Dec 2026): Matched › Poora database › "Hataye hue" at 340px, 390px and a laptop. Preview frontend, /api
routed to tests/signin_bridge.py (disposable DB, TEST owner; its AI is blocked, so no paid call can happen). Seeds one TEST paper taken
off the students' page, one whole question and one match removed. 340px: all three show, the match is put back; 390px: the whole
question is put back; laptop: the paper is put back and the log says it is empty. No sideways scroll anywhere.
Run: bash tests/runners/signin_ui.sh ui_bank_removed1208"""
import asyncio
import os
import re
import time

from motor.motor_asyncio import AsyncIOMotorClient
from playwright.async_api import async_playwright

import signin_walk_kit as K
from signin_walk_kit import B, BASE, no_errors, open_dev, say, total

DB = re.search(r'^READY (\S+)', open('/root/p2/bridge_ui_bank_removed1208.log').read(), re.M).group(1)
assert DB.startswith('tejas_isolated_'), DB   # only the bridge's own disposable DB
K.DEVICES['chrome_340'] = ('chromium', 340, 740, K.DEVICES['android_phone'][3], True)
CARD = 'Y0000000000000000abc1'
M_ID, W_ID = f'bank-removed-match-TEST_real:q1-{CARD}', 'bank-removed-match-TEST_real:q2-all'


async def seed():
    db = AsyncIOMotorClient(os.environ['MONGO_URL'])[DB]
    t = time.time()
    await db.tejas_matched_papers.insert_one({'_id': 'TEST_real', 'on': True, 'origin': 'nta', 'date': '2027-01-21', 'shift': 1, 'questions': 2,
                                              'title': 'QA JEE Main 2027 · 21 Jan S1', 'student_hidden': True, 'hidden_at': t})
    for n in (1, 2):
        await db.tejas_matched_reals.insert_one({'_id': f'TEST_real:q{n}', 'paper': 'TEST_real', 'number': n, 'subject': 'Physics', 'format': 'mcq', 'stage': 'done',
                                                 'read': {'stem': f'QA real question {n}', 'paths': [{'family': 'TEST Kinematics'}], 'fingerprint': {}, 'at': t}})
    await db.tejas_yaad_cards.insert_one({'_id': CARD, 'exam': 'jee-main', 'subject': 'Physics', 'text': 'QA a long question about a ball thrown at 30 degrees '
                                          'with speed 10 m/s from the top of a tower of height 20 m; find where it lands and how long it stays in the air',
                                          'locations': [{'section': 'AITS', 'label': 'AITS · QA set 1 · Q4', 'set_id': 'TEST_1', 'question_id': 'q4', 'number': 4}],
                                          'read': {'state': 'done'}})
    await db.tejas_bank_pairs.insert_one({'_id': f'TEST_real:q1|{CARD}', 'paper': 'TEST_real', 'real': 'TEST_real:q1', 'card': CARD, 'grade': 'D'})
    await db.tejas_bank_removed.insert_many([
        {'_id': f'TEST_real:q1|{CARD}', 'paper': 'TEST_real', 'real': 'TEST_real:q1', 'card': CARD, 'on': True, 'by': 'TEST', 'at': t - 60},
        {'_id': 'TEST_real:q2|*', 'paper': 'TEST_real', 'real': 'TEST_real:q2', 'card': '*', 'on': True, 'by': 'TEST', 'at': t - 30}])


async def gone(page, tid):
    await page.wait_for_function(f"() => !document.querySelector('[data-testid=\"{tid}\"]')", timeout=30000)
    return True


async def main():
    await seed()
    async with async_playwright() as pw:
        for name in ('chrome_340', 'android_phone', 'laptop'):
            br, ctx, page = await open_dev(pw, name)
            await page.goto(BASE + '/owner-login', wait_until='domcontentloaded')
            await page.get_by_test_id('login-email-input').fill(B['owner']['email'])
            await page.get_by_test_id('login-password-input').fill(B['owner']['password'])
            await page.get_by_test_id('login-submit-button').click()
            await page.wait_for_url('**/super-admin**', timeout=45000)
            await page.goto(BASE + '/super-admin/matched?tab=bank', wait_until='domcontentloaded')
            await page.get_by_test_id('bank-removed-open').click()
            counts = page.get_by_test_id('bank-removed-counts')
            await counts.wait_for(timeout=45000)
            c = await counts.inner_text()
            if name == 'chrome_340':
                say(f'{name}: the log counts all three', c.startswith('1 poore paper · 1 poore sawaal · 1 match'), c)
                p = await page.get_by_test_id('bank-removed-paper-TEST_real').inner_text()
                say(f'{name}: the whole paper shows its name, shift and kind', 'QA JEE Main 2027' in p and '21 Jan' in p and 'Asli (NTA)' in p, p)
                m = await page.get_by_test_id(M_ID).inner_text()
                say(f'{name}: the match shows number, grade, source and words', 'Q1' in m and 'Same concept' in m and 'AITS · QA set 1 · Q4' in m and 'tower' in m, m)
                w = await page.get_by_test_id(W_ID).inner_text()
                say(f'{name}: the whole question is named as such', 'Q2' in w and 'saare match' in w, w)
                order = await page.evaluate("() => [...document.querySelectorAll('[data-testid^=\"bank-removed-match-\"]')].map(e => e.dataset.testid)")
                say(f'{name}: newest first', order == [W_ID, M_ID], order)
                await page.screenshot(path=f'/root/p2/bank_removed_{name}.png', full_page=True)
                await page.get_by_test_id(f'bank-removed-undo-TEST_real:q1-{CARD}').click()
                say(f'{name}: "Wapas lo" on the match takes it off the log', await gone(page, M_ID))
            elif name == 'android_phone':
                say(f'{name}: the put-back match stays off the log', c.startswith('1 poore paper · 1 poore sawaal · 0 match'), c)
                await page.screenshot(path=f'/root/p2/bank_removed_{name}.png', full_page=True)
                await page.get_by_test_id('bank-removed-undo-TEST_real:q2-all').click()
                say(f'{name}: "Wapas lo" on the whole question', await gone(page, W_ID))
            else:
                say(f'{name}: only the paper is left', c.startswith('1 poore paper · 0 poore sawaal · 0 match'), c)
                await page.get_by_test_id('bank-removed-paper-undo-TEST_real').click()
                await page.get_by_test_id('bank-removed-empty').wait_for(timeout=30000)
                say(f'{name}: paper put back, the log says it is empty', True)
                await page.screenshot(path=f'/root/p2/bank_removed_{name}.png', full_page=True)
            ow = await page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
            say(f'{name}: no sideways scroll', ow <= 1, ow)
            await page.get_by_test_id('bank-removed-back').click()
            await page.get_by_test_id('bank-removed-open').wait_for(timeout=30000)
            say(f'{name}: back to all shifts', True)
            no_errors(page, name)
            await br.close()
    db = AsyncIOMotorClient(os.environ['MONGO_URL'])[DB]
    left = await db.tejas_bank_removed.count_documents({'on': True}) + await db.tejas_matched_papers.count_documents({'student_hidden': True})
    say('after the walk nothing is left removed in the bridge DB', left == 0, left)
    total()


if __name__ == '__main__':
    asyncio.run(main())
