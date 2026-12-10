"""TEST-ONLY browser walk (10 Dec 2026): Matched › Yaad › "Database ki padhai" with the no-hands reading's status card (plan Phase 1
pocket 4) at 340px, an Android phone and a laptop. Preview frontend, /api routed to tests/signin_bridge.py (disposable DB, TEST owner;
its AI is blocked, so no paid call can happen). Seeds cards, a passed machine check and a paused paced run in the bridge's own DB.
Run: bash tests/runners/signin_ui.sh ui_yaad_auto1210"""
import asyncio
import os
import re
import time

from motor.motor_asyncio import AsyncIOMotorClient
from playwright.async_api import async_playwright

import signin_walk_kit as K
from signin_walk_kit import B, BASE, no_errors, open_dev, say, total

DB = re.search(r'^READY (\S+)', open('/root/p2/bridge_ui_yaad_auto1210.log').read(), re.M).group(1)
assert DB.startswith('tejas_isolated_'), DB   # only the bridge's own disposable DB
K.DEVICES['chrome_340'] = ('chromium', 340, 740, K.DEVICES['android_phone'][3], True)
CHECKS = [{'key': 'full', 'name': 'Har card poora bhara', 'ok': True, 'value': 100, 'need': 98, 'n': 96},
          {'key': 'chapter', 'name': 'Chapter (Chapter-wise, PYQ) mila', 'ok': True, 'value': 94, 'need': 90, 'n': 31},
          {'key': 'level', 'name': 'Level sheet se ek kadam ke andar', 'ok': True, 'value': 88, 'need': 80, 'n': 17},
          {'key': 'stuck', 'name': '5 se zyada card na ruke', 'ok': True, 'value': 4, 'need': 5, 'n': 100},
          {'key': 'key', 'name': 'Answer key aur subject nahi badle', 'ok': True, 'value': None, 'need': None, 'n': 96}]


async def seed():
    db = AsyncIOMotorClient(os.environ['MONGO_URL'])[DB]
    t = time.time()
    cards = [{'_id': f'Y{i:020x}', 'gone': False, 'subject': 'Physics', 'sections': ['PYQ'], 'card': {'state': 'full' if i < 40 else 'needs_ai'},
              **({'ai_read': {'state': 'done'}} if i < 40 else {'ai_read': {'state': 'failed', 'why': 'TEST'}} if i < 43 else {})} for i in range(120)]
    await db.tejas_yaad_cards.insert_many(cards)
    await db.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'filled_at': t, 'reader': 'db'}}, upsert=True)
    await db.tejas_yaad_settings.update_one({'_id': 'auto'}, {'$set': {'stage': 'full', 'passed': True, 'tries': 1, 'judged': {'pass': True, 'checks': CHECKS},
                                                                       'line': 'Sample pass: chapter 94%, level 88%, poore 100%, ruke 4.',
                                                                       'note': '77 card padhe ja rahe hain, 20 Dec tak ki raftaar se.', 'at': t}}, upsert=True)
    await db.tejas_yaad_runs.insert_many([
        {'_id': 'TEST_run_sample', 'kind': 'sample', 'ids': [], 'state': 'done', 'by': 'auto', 'started_at': t - 7200, 'cards': 100, 'read': 96, 'held': 1, 'failed': 3,
         'calls': 99, 'cost': 11.88, 'seconds': 2000, 'note': '', 'estimate': {'cards': 100, 'cost': 12.0, 'cap': 14.4}, 'cap_x': 1.2, 'auto': True},
        {'_id': 'TEST_run_full', 'kind': 'full', 'ids': [], 'state': 'paused', 'by': 'auto', 'started_at': t - 3600, 'cards': 80, 'read': 3, 'held': 0, 'failed': 0,
         'calls': 3, 'cost': 0.36, 'seconds': 60, 'estimate': {'cards': 80, 'cost': 9.6, 'cap': 11.52}, 'cap_x': 1.2, 'pace': True, 'auto': True,
         'note': 'Aaj ka hissa (8 card) poora: 20 Dec tak ki raftaar se. Kal apne aap aage chalegi.'}])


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
            card = page.get_by_test_id('padhai-auto')
            await card.wait_for(timeout=45000)
            await card.scroll_into_view_if_needed()
            stage = await page.get_by_test_id('padhai-auto-stage').inner_text()
            say(f'{name}: while Band the no-hands card says so (not "padha ja raha hai")', 'band hai' in stage, stage)
            nums = [await page.get_by_test_id(f'padhai-auto-{k}').inner_text() for k in ('total', 'full', 'left', 'stuck')]
            say(f'{name}: cards: 120 in all, 40 full, 77 left, 3 stuck', [x.split()[0] for x in nums] == ['120', '40', '77', '3'], nums)
            money = await page.get_by_test_id('padhai-auto-money').inner_text()
            say(f'{name}: money so far ($12.24) and the 1.2x cap on the rest', '$12.24' in money and '1.2 guna' in money, money)
            pace = await page.get_by_test_id('padhai-auto-pace').inner_text()
            say(f'{name}: the day\'s share and the finish day', '20 Dec' in pace and 'khatam' in pace, pace)
            checks = await page.get_by_test_id('padhai-auto-checks').inner_text()
            say(f'{name}: the five checks with their numbers', '94% (chahiye 90%)' in checks and '4 ruke (seema 5)' in checks and 'haan' in checks
                and await page.locator('[data-testid^="padhai-auto-check-"]').count() == 5, checks)
            say(f'{name}: the run\'s own reason', 'Aaj ka hissa' in await page.get_by_test_id('padhai-run-note').inner_text())
            m = await page.get_by_test_id('padhai-master-state').inner_text()
            say(f'{name}: the Padhai switch is always there, Band (never turned On)', m == 'Band' and await page.get_by_test_id('padhai-master-switch').is_visible(), m)
            types = page.locator("[data-testid^='padhai-type-switch-']")
            await page.get_by_test_id('padhai-control').scroll_into_view_if_needed()
            await page.screenshot(path=f'/root/p2/yaad_control_{name}.png')
            say(f'{name}: seven types, each with its toggle and cards left', await types.count() == 7
                and '77 card baaki' in await page.get_by_test_id('padhai-type-left-pyq').inner_text(), await page.get_by_test_id('padhai-types').inner_text())
            if name == 'laptop':
                await page.get_by_test_id('padhai-type-switch-mocks').click()
                await page.get_by_text('Mocks: nahi padha jayega.').first.wait_for(timeout=10000)
                say(f'{name}: Mocks toggled to Na padho', 'Na padho' in await page.get_by_test_id('padhai-type-mocks').inner_text()
                    and await page.get_by_test_id('padhai-type-switch-mocks').get_attribute('aria-checked') == 'false')
                await page.get_by_test_id('padhai-master-switch').click()
                c = await page.get_by_test_id('padhai-master-confirm').inner_text()
                say(f'{name}: turning On asks first, with the price', '77 card' in c and 'Haan, chalu karo' in c, c)
                await page.get_by_test_id('padhai-master-no').click()
                say(f'{name}: Nahi keeps it Band', await page.get_by_test_id('padhai-master-state').inner_text() == 'Band')
                say(f'{name}: Band: the sample button is off', await page.get_by_test_id('padhai-sample-start').is_disabled())
            ow = await page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
            say(f'{name}: no sideways scroll', ow <= 1, ow)
            await page.screenshot(path=f'/root/p2/yaad_auto_{name}.png')
            no_errors(page, name)
            await br.close()
    total()


if __name__ == '__main__':
    asyncio.run(main())
