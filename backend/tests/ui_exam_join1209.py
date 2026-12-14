"""TEST-ONLY browser walk (9 Dec 2026): Matched Phase 3 at 340px, 390px and a laptop. Preview frontend, /api routed to
tests/signin_bridge.py (disposable DB, TEST owner; its AI is blocked, so no paid call can happen).
Matched > Exams: JEE Main, NEET UG and BITSAT each with its pack and own database, BITSAT "Card banao", NEET chapter list.
Matched > Yaad > a card: "Ek sawaal, do bhasha" join of its Hindi copy (look first, then "Haan"), "Alag karo", join again.
Run: bash tests/runners/signin_ui.sh ui_exam_join1209"""
import asyncio
import os
import re
import time

from motor.motor_asyncio import AsyncIOMotorClient
from playwright.async_api import async_playwright

import signin_walk_kit as K
from signin_walk_kit import B, BASE, no_errors, open_dev, say, total

DB = re.search(r'^READY (\S+)', open('/root/p2/bridge_ui_exam_join1209.log').read(), re.M).group(1)
assert DB.startswith('tejas_isolated_'), DB   # only the bridge's own disposable DB
K.DEVICES['chrome_340'] = ('chromium', 340, 740, K.DEVICES['android_phone'][3], True)
OPTS = {'A': '1', 'B': '2', 'C': '3', 'D': '4'}
OVER = "() => document.documentElement.scrollWidth - window.innerWidth"
EN = 'QA English: a ball is thrown straight up with speed u; find the greatest height it reaches above the hand.'
HI = 'QA Hindi: ek gend ko u veg se seedha upar phenka jata hai; haath se adhiktam oonchai gyat kijiye.'


def q(qid, subject, text):
    return {'id': qid, 'number': 1, 'subject': subject, 'type': 'mcq', 'text': text, 'options': OPTS, 'answer': 'B', 'topic': 'Kinematics', 'disposition': 'standard'}


def test(sid, exam, title, qs):
    return {'id': sid, 'title': title, 'display_title': title, 'exam': exam, 'status': 'published', 'test_kind': 'mock', 'published_at': time.time() - 3600, 'questions': qs}


def mongo():
    return AsyncIOMotorClient(os.environ['MONGO_URL'])[DB]


async def seed():
    await mongo().tejas_sets.insert_many([test('TEST_J1', 'JEE Main', 'QA JEE Mock English', [q('TEST_J1-q1', 'Physics', EN)]),
                                          test('TEST_J2', 'JEE Main', 'QA JEE Mock Hindi', [q('TEST_J2-q1', 'Physics', HI)]),
                                          test('TEST_B1', 'BITSAT', 'QA BITSAT Mock', [q('TEST_B1-q1', 'Physics', EN), q('TEST_B1-q2', 'English Proficiency', 'QA pick the synonym of brisk.')]),
                                          test('TEST_B2', 'BITSAT', 'QA BITSAT Mock Hindi', [q('TEST_B2-q1', 'Physics', HI)])])


async def ids(store='tejas_yaad_cards'):
    cs = {c['text'][:8]: c['_id'] async for c in mongo()[store].find({}, {'text': 1})}
    return cs.get('QA Engli'), cs.get('QA Hindi')


async def locs(page):
    return await page.locator('[data-testid="yaad-card-locations"] li').count()


async def exams(page, name, i):
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)[:400]))
    page.on('console', lambda m: errs.append(m.text[:400]) if m.type == 'error' else None)
    await page.goto(BASE + '/super-admin/matched?tab=exams', wait_until='domcontentloaded')
    try:
        await page.get_by_test_id('matched-exams').wait_for(timeout=45000)
    except Exception:
        await page.screenshot(path='/root/p2/exam_dbg.png')
        print('DEBUG', page.url, (await page.locator('body').inner_text())[:300], errs)
        raise
    names = [await page.get_by_test_id(f'exam-{e}-name').inner_text() for e in ('jee-main', 'neet-ug', 'bitsat')]
    say(f'{name}: Exams shows JEE Main, NEET UG and BITSAT', names == ['JEE Main', 'NEET UG', 'BITSAT'], names)
    sub = await page.get_by_test_id('exam-neet-ug-subjects').inner_text()
    say(f'{name}: NEET subjects with Botany and Zoology', sub == 'Physics, Chemistry, Botany, Zoology', sub)
    if i == 0:
        say(f'{name}: BITSAT has no cards before "Card banao"', (await page.get_by_test_id('exam-bitsat-cards').inner_text()).startswith('0 card'))
        await page.get_by_test_id('exam-bitsat-build').click()
        await page.wait_for_function("() => (document.querySelector('[data-testid=exam-bitsat-cards]')?.textContent || '').startsWith('3 card')", timeout=30000)
    c = await page.get_by_test_id('exam-bitsat-cards').inner_text()
    say(f'{name}: BITSAT has its own 3 cards (Mocks 3)', c.startswith('3 card') and 'Mocks 3' in c, c)
    say(f'{name}: JEE Main cards stay in Yaad', 'Yaad' in await page.get_by_test_id('exam-jee-main-reader').inner_text())
    await page.get_by_test_id('exam-neet-ug-chapters-toggle').click()
    lst = await page.get_by_test_id('exam-neet-ug-chapter-list').inner_text()
    say(f'{name}: NEET chapter list opens (Botany and Zoology chapters)', 'Photosynthesis in Higher Plants' in lst and 'Human Reproduction' in lst)
    say(f'{name}: no sideways scroll on Exams', await page.evaluate(OVER) <= 1, await page.evaluate(OVER))
    await page.get_by_test_id('exam-neet-ug').scroll_into_view_if_needed()
    await page.screenshot(path=f'/root/p2/exam_p3_exams_{name}.png')
    if i == 2:
        en, hi = await ids('tejas_exam_cards')
        await page.get_by_test_id('exam-bitsat-cards-toggle').click()
        await page.wait_for_function("() => (document.querySelector('[data-testid=exam-bitsat-card-total]')?.textContent || '').startsWith('3 card')", timeout=30000)
        await page.get_by_test_id('exam-bitsat-card-search').fill('QA English')
        await page.wait_for_function("() => (document.querySelector('[data-testid=exam-bitsat-card-total]')?.textContent || '').startsWith('1 card')", timeout=30000)
        await page.get_by_test_id('exam-card-row-' + en).click()
        await page.get_by_test_id('yaad-join').wait_for(timeout=30000)
        say(f'{name}: a BITSAT card opens with one place', await page.locator('[data-testid="exam-card-locations"] li').count() == 1)
        await page.get_by_test_id('yaad-join-other').fill(hi)
        await page.get_by_test_id('yaad-join-look').click()
        await page.get_by_test_id('yaad-join-peek').wait_for(timeout=20000)
        await page.get_by_test_id('yaad-join-yes').click()
        await page.get_by_test_id('yaad-join-copy-' + hi).wait_for(timeout=30000)
        await page.wait_for_function("() => document.querySelectorAll('[data-testid=exam-card-locations] li').length === 2", timeout=20000)
        say(f'{name}: BITSAT Hindi copy joined: both places on one card', True)
        say(f'{name}: no sideways scroll on the BITSAT card', await page.evaluate(OVER) <= 1, await page.evaluate(OVER))
        await page.get_by_test_id('yaad-join').scroll_into_view_if_needed()
        await page.screenshot(path=f'/root/p2/exam_p3_bitsat_join_{name}.png')


async def open_card(page, yid):
    await page.goto(BASE + '/super-admin/matched?tab=yaad', wait_until='domcontentloaded')
    await page.get_by_test_id('yaad-cards').wait_for(timeout=45000)
    await page.get_by_test_id('yaad-card-row-' + yid).click()
    await page.get_by_test_id('yaad-join').wait_for(timeout=30000)


async def join(page, name, hi):
    await page.get_by_test_id('yaad-join-other').fill(hi)
    await page.get_by_test_id('yaad-join-look').click()
    await page.get_by_test_id('yaad-join-peek').wait_for(timeout=20000)
    say(f'{name}: "Pehle dekho" shows the Hindi copy first', 'QA Hindi' in await page.get_by_test_id('yaad-join-peek').inner_text())
    await page.get_by_test_id('yaad-join-yes').click()
    await page.get_by_test_id('yaad-join-copy-' + hi).wait_for(timeout=30000)
    await page.wait_for_function("() => document.querySelectorAll('[data-testid=yaad-card-locations] li').length === 2", timeout=20000)
    say(f'{name}: joined: the card has both places', await locs(page) == 2)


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
            await exams(page, name, i)
            if i == 0:
                await page.goto(BASE + '/super-admin/matched?tab=yaad', wait_until='domcontentloaded')
                await page.get_by_test_id('yaad-cards-build').click()
                await page.wait_for_function("() => (document.querySelector('[data-testid=yaad-cards-total]')?.textContent || '').startsWith('2 card')", timeout=60000)
            en, hi = await ids()
            say(f'{name}: the English and Hindi copies are two JEE cards (BITSAT ones not among them)', bool(en and hi) and await mongo().tejas_yaad_cards.count_documents({}) == 2, (en, hi))
            await open_card(page, en)
            if i == 0:
                say(f'{name}: before the join: one place', await locs(page) == 1)
                await join(page, name, hi)
            elif i == 1:
                say(f'{name}: the join is kept', await locs(page) == 2 and await page.get_by_test_id('yaad-join-copy-' + hi).count() == 1)
                await page.get_by_test_id('yaad-join-split-' + hi).click()
                await page.get_by_test_id('yaad-join-form').wait_for(timeout=30000)
                await page.wait_for_function("() => document.querySelectorAll('[data-testid=yaad-card-locations] li').length === 1", timeout=20000)
                say(f'{name}: "Alag karo": back to one place, no copy', await page.get_by_test_id('yaad-join-copy-' + hi).count() == 0)
            else:
                await join(page, name, hi)
            await page.get_by_test_id('yaad-join').scroll_into_view_if_needed()
            say(f'{name}: no sideways scroll on the card', await page.evaluate(OVER) <= 1, await page.evaluate(OVER))
            await page.screenshot(path=f'/root/p2/exam_p3_join_{name}.png')
            no_errors(page, name)
            await br.close()
    total()


if __name__ == '__main__':
    asyncio.run(main())
