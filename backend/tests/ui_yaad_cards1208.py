"""TEST-ONLY browser walk (8 Dec 2026): Matched › Yaad › "Card ke khaane" and "Card dekho" (engine pockets 2–3) at 340px, 390px and a
laptop. Preview frontend, /api routed to tests/signin_bridge.py (disposable DB, TEST owner; its AI is blocked, so no paid call can happen).
Seeds a few TEST questions in the bridge's own DB, presses "Card banao", reads the counts, opens a card and its sources and places.
Run: bash tests/runners/signin_ui.sh ui_yaad_cards1208"""
import asyncio
import os
import re
import time

from motor.motor_asyncio import AsyncIOMotorClient
from playwright.async_api import async_playwright

import signin_walk_kit as K
from signin_walk_kit import B, BASE, no_errors, open_dev, say, total

DB = re.search(r'^READY (\S+)', open('/root/p2/bridge_ui_yaad_cards1208.log').read(), re.M).group(1)
assert DB.startswith('tejas_isolated_'), DB   # only the bridge's own disposable DB
K.DEVICES['chrome_340'] = ('chromium', 340, 740, K.DEVICES['android_phone'][3], True)
OPTS = {'A': '1', 'B': '2', 'C': '3', 'D': '4'}
SHARED = 'QA a convex lens of focal length 20 cm, object at 30 cm: image distance? ' + 'More words to make it a long question line. ' * 3


def q(qid, n, subject, text, topic=''):
    return {'id': qid, 'number': n, 'subject': subject, 'type': 'mcq', 'text': text, 'options': OPTS, 'answer': 'B', 'topic': topic, 'disposition': 'standard'}


def tset(sid, title, kind, qs):
    return {'id': sid, 'title': title, 'display_title': title, 'exam': 'JEE Main', 'status': 'published', 'test_kind': kind, 'published_at': time.time() - 3600,
            'questions': qs}


async def seed():
    db = AsyncIOMotorClient(os.environ['MONGO_URL'])[DB]
    await db.tejas_sets.insert_many([
        tset('TEST_A1', 'QA AITS Mock 1', 'mock', [q('TEST_A1-q1', 1, 'Physics', 'QA AITS lens question with a rather long stem that must wrap on a small phone screen')]),
        tset('TEST_PYQ1', 'QA 2025 Jan 22 Shift 1', 'pyq', [q('TEST_PYQ1-q1', 1, 'Physics', SHARED)]),
        tset('TEST_CH1', 'QA Ray Optics chapter', 'chapter', [q('TEST_CH1-q1', 1, 'Physics', SHARED), q('TEST_CH1-q3', 2, 'Physics', 'QA projectile range', 'TEST Kinematics')])])
    await db.tejas_matched_rows.insert_one({'_id': 'TEST_rowA', 'values': {'concept_depth': 40, 'reasoning_load': 50, 'execution_load': 30, 'recall_demand': 20,
                                                                           'interpretation': 60, 'trap_risk': 10, 'path1_chapter': 'TEST Ray Optics',
                                                                           'path1_topic': 'Lenses', 'path1_subtopic': 'Thin lens formula'}})
    fp = {'F1': 'thin lens image distance', 'F2': 'object before a convex lens', 'F3': 'NUMBERS', 'F4': 'image position', 'F5': 'VALUE', 'F6': 'lens formula',
          'F7': 'apply the lens formula', 'F8': 'one over f', 'F9': 'none', 'F10': 'STANDARD'}
    await db.tejas_matched_cards.insert_one({'_id': 'TEST-M01-Q01', 'link': {'state': 'attached', 'set_id': 'TEST_A1', 'qid': 'TEST_A1-q1'},
                                             'sources': {'A': {'row': 'TEST_rowA'}}, 'read': {'state': 'done', 'fingerprint': fp, 'paths': []}})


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
            await page.goto(BASE + '/super-admin/matched?tab=yaad', wait_until='domcontentloaded')
            box = page.get_by_test_id('yaad-cards')
            await box.wait_for(timeout=45000)
            if name == 'chrome_340':
                say(f'{name}: before the first press nothing is built', 'abhi tak bane nahi' in await page.get_by_test_id('yaad-cards-total').inner_text())
                await page.get_by_test_id('yaad-cards-build').click()
                await page.wait_for_function("() => (document.querySelector('[data-testid=yaad-cards-total]')?.textContent || '').startsWith('3 card')", timeout=60000)
            t = await page.get_by_test_id('yaad-cards-total').inner_text()
            say(f'{name}: 3 cards (the shared question once), 1 full', t.startswith('3 card · 1 poore · 2 mein khaane baaki'), t)
            row = await page.get_by_test_id('yaad-cards-row-chapter-wise').inner_text()
            say(f'{name}: Chapter-wise row: 2 cards', row.split('\t')[:2] == ['Chapter-wise', '2'] or row.split()[:2] == ['Chapter-wise', '2'], row)
            src = await page.get_by_test_id('yaad-cards-from-level').inner_text()
            say(f'{name}: level sources in words', 'formula (sheet ke score) 1' in src, src)
            await page.get_by_test_id('yaad-card-filter-state').select_option('full')
            await page.wait_for_function("() => (document.querySelector('[data-testid=yaad-card-list-total]')?.textContent || '').startsWith('1 card')", timeout=30000)
            await page.locator('[data-testid^="yaad-card-row-"]').first.click()
            view = page.get_by_test_id('yaad-card-view')
            await view.wait_for(timeout=30000)
            ch = await page.get_by_test_id('yaad-card-field-chapter').inner_text()
            lv = await page.get_by_test_id('yaad-card-field-level').inner_text()
            f1 = await page.get_by_test_id('yaad-card-field-f1').inner_text()
            say(f'{name}: card opens: chapter from the AITS sheet, level Easy by formula, F1 from the AITS reading',
                'TEST Ray Optics' in ch and 'AITS sheet' in ch and 'Easy' in lv and 'formula' in lv and 'thin lens image distance' in f1 and 'AITS ki padhai' in f1, (ch, lv, f1))
            locs = await page.get_by_test_id('yaad-card-locations').inner_text()
            say(f'{name}: its place listed', 'AITS · QA AITS Mock 1 · Q 1' in locs, locs)
            ow = await page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
            say(f'{name}: no sideways scroll', ow <= 1, ow)
            await view.scroll_into_view_if_needed()
            await page.screenshot(path=f'/root/p2/yaad_cards_{name}.png')
            await box.scroll_into_view_if_needed()
            await page.screenshot(path=f'/root/p2/yaad_cards_top_{name}.png')
            no_errors(page, name)
            await br.close()
    total()


if __name__ == '__main__':
    asyncio.run(main())
