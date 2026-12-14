"""TEST-ONLY browser walk (8 Dec 2026): Matched engine pockets 7–8 at 340px, 390px and a laptop. Preview frontend, /api routed to
tests/signin_bridge.py (disposable DB, TEST owner; its AI is blocked, so no paid call can happen). Seeds one TEST real paper (two read
questions, nothing matched yet) and one published TEST shift with its kind and section counts. Owner: "Naya Matched students ko" starts
Off, turns On and back Off; the paper's own controls are there. Student: the shift shows its kind, the section counts and at most 4 of ours.
Run: bash tests/runners/signin_ui.sh ui_bank_pub1208"""
import asyncio
import os
import re
import time

from motor.motor_asyncio import AsyncIOMotorClient
from playwright.async_api import async_playwright

import signin_walk_kit as K
from signin_walk_kit import B, BASE, no_errors, open_dev, say, total

DB = re.search(r'^READY (\S+)', open('/root/p2/bridge_ui_bank_pub1208.log').read(), re.M).group(1)
assert DB.startswith('tejas_isolated_'), DB   # only the bridge's own disposable DB
K.DEVICES['chrome_340'] = ('chromium', 340, 740, K.DEVICES['android_phone'][3], True)
SID = '2027-01-22-s2'


def ours(n, j, section):
    return {'text': f'QA our question {n}.{j}: a ball is thrown at 30 degrees with speed {10 + j} m/s; find the time of flight', 'images': [],
            'source': f'{section} · QA set {j}', 'tag': 'Same concept', 'question_key': f'YTEST{n:07d}{j:08d}', 'rung': 'D', 'score': 60,
            'locations': [{'section': section, 'label': f'{section} · QA set {j}', 'set_id': f'TEST_{j}', 'question_id': f'q{j}', 'number': j}]}


async def seed():
    db = AsyncIOMotorClient(os.environ['MONGO_URL'])[DB]
    t = time.time()
    await db.tejas_matched_papers.insert_one({'_id': 'TEST_real', 'on': True, 'origin': 'nta', 'date': '2027-01-21', 'shift': 1, 'questions': 2,
                                              'title': 'QA JEE Main 2027 · 21 Jan S1'})
    for n in (1, 2):
        await db.tejas_matched_reals.insert_one({'_id': f'TEST_real:q{n}', 'paper': 'TEST_real', 'number': n, 'subject': 'Physics', 'format': 'mcq', 'stage': 'done',
                                                 'read': {'stem': f'QA real question {n}', 'paths': [{'family': 'TEST Kinematics'}], 'fingerprint': {}, 'at': t}})
    secs = ['AITS', 'PYQ', 'High Chance', 'AITS', 'Chapter-wise']
    items = [{'n': 1, 'subject': 'Physics', 'chapter': 'TEST Kinematics', 'jee': {'text': 'QA the JEE question one, a projectile at 30 degrees'},
              'ours': [ours(1, j, secs[j]) for j in range(4)]},
             {'n': 2, 'subject': 'Physics', 'jee': {'text': 'QA the JEE question two'}, 'ours': [ours(2, 4, secs[4])]}]
    await db.tejas_matched_shifts.insert_one({'_id': SID, 'set_id': 'TEST_mem', 'published': True, 'published_at': t, 'updated_at': t, 'asked': 75, 'matched': 2,
                                              'engine': 'bank', 'headline': '75 mein se 2 sawaalon ki aatma pehle se hamare app par thi', 'items': items,
                                              'origin': 'memory', 'sections': {'AITS': 2, 'PYQ': 1, 'High Chance': 1, 'Chapter-wise': 1}, 'auto': False, 'revision': 1})


async def main():
    await seed()
    async with async_playwright() as pw:
        for name in ('chrome_340', 'android_phone', 'laptop'):
            br, ctx, page = await open_dev(pw, name)
            await page.goto(BASE + f'/matched/{SID}', wait_until='domcontentloaded')
            await page.get_by_test_id('matched-shift-summary').wait_for(timeout=45000)
            og = await page.get_by_test_id('matched-origin').inner_text()
            sc = await page.get_by_test_id('matched-sections').inner_text()
            say(f'{name}: student shift shows its kind and the section counts', og == 'Memory-based paper' and 'AITS 2' in sc and 'Chapter-wise 1' in sc, (og, sc))
            n1 = await page.locator('[data-testid^="matched-ours-1-"]:not([data-testid*="-q-"])').count()
            say(f'{name}: at most 4 of ours for a question', n1 == 4, n1)
            body = (await page.locator('body').inner_text()).replace('JEELIVE.AI', '')   # the brand stays
            say(f'{name}: no "AI" word on the student page', not re.search(r'(?<![A-Za-z.])AI(?![A-Za-z])', body), re.findall(r'.{0,20}(?<![A-Za-z])AI(?![A-Za-z]).{0,20}', body)[:2])
            ow = await page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
            say(f'{name}: student page, no sideways scroll', ow <= 1, ow)
            await page.screenshot(path=f'/root/p2/bank_pub_student_{name}.png')
            await page.goto(BASE + '/matched', wait_until='domcontentloaded')
            card = page.get_by_test_id(f'matched-shift-origin-{SID}')
            await card.wait_for(timeout=45000)
            say(f'{name}: the list card shows the kind too', await card.inner_text() == 'Memory-based paper')

            await page.goto(BASE + '/owner-login', wait_until='domcontentloaded')
            await page.get_by_test_id('login-email-input').fill(B['owner']['email'])
            await page.get_by_test_id('login-password-input').fill(B['owner']['password'])
            await page.get_by_test_id('login-submit-button').click()
            await page.wait_for_url('**/super-admin**', timeout=45000)
            await page.goto(BASE + '/super-admin/matched?tab=bank', wait_until='domcontentloaded')
            st = page.get_by_test_id('bank-auto-state')
            await st.wait_for(timeout=45000)
            if name == 'chrome_340':
                say(f'{name}: the switch starts Off', await st.inner_text() == 'Off')
                await page.get_by_test_id('bank-auto-switch').click()
                await page.wait_for_function("() => document.querySelector('[data-testid=bank-auto-state]')?.textContent === 'On'", timeout=30000)
                note = page.get_by_test_id('bank-auto-note-TEST_real')
                await note.wait_for(timeout=30000)
                say(f'{name}: On: a shift that is not green does not go, and says why', 'Pakki jaanch' in await note.inner_text(), await note.inner_text())
                await page.get_by_test_id('bank-auto-switch').click()
                await page.wait_for_function("() => document.querySelector('[data-testid=bank-auto-state]')?.textContent === 'Off'", timeout=30000)
                say(f'{name}: and back Off', True)
            ow = await page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
            say(f'{name}: owner list, no sideways scroll', ow <= 1, ow)
            await page.get_by_test_id('bank-auto').scroll_into_view_if_needed()
            await page.screenshot(path=f'/root/p2/bank_pub_owner_{name}.png')
            await page.get_by_test_id('bank-open-TEST_real').click()
            hide = page.get_by_test_id('bank-hide')
            await hide.wait_for(timeout=30000)
            one = page.get_by_test_id('bank-one-ai')
            say(f'{name}: the paper\'s own controls are there', await hide.inner_text() == 'Poora paper students se hatao' and await one.inner_text() == 'Sirf ek AI se bhejo')
            if name == 'laptop':
                await hide.click()
                await page.get_by_test_id('bank-hidden-badge').wait_for(timeout=30000)
                say(f'{name}: "Poora paper hatao" marks it and offers it back', await page.get_by_test_id('bank-hide').inner_text() == 'Paper students ko wapas do')
                await page.get_by_test_id('bank-hide').click()
                await page.wait_for_function("() => document.querySelector('[data-testid=bank-hide]')?.textContent === 'Poora paper students se hatao'", timeout=30000)
            ow = await page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
            say(f'{name}: owner shift view, no sideways scroll', ow <= 1, ow)
            await page.screenshot(path=f'/root/p2/bank_pub_shift_{name}.png')
            no_errors(page, name)
            await br.close()
    total()


if __name__ == '__main__':
    asyncio.run(main())
