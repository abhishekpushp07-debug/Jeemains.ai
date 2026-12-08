"""TEST-ONLY browser walk (8 Dec 2026): Matched › Real papers › "Ek paper padho (trial)". Preview frontend, /api routed to
tests/signin_bridge.py (disposable DB, TEST owner; its Matched AI is blocked, so no paid call can happen). Seeds two TEST PYQ papers in the
bridge's own DB, checks the card, the paper list, a finished report, then presses Start and sees the run end with its reason on the screen.
Run: bash tests/runners/signin_ui.sh ui_matched_trial1208"""
import asyncio
import os
import re

from motor.motor_asyncio import AsyncIOMotorClient
from playwright.async_api import async_playwright

from signin_walk_kit import B, BASE, no_errors, open_dev, say, total

DB = re.search(r'^READY (\S+)', open('/root/p2/bridge_ui_matched_trial1208.log').read(), re.M).group(1)
assert DB.startswith('tejas_isolated_'), DB   # only the bridge's own disposable DB


async def seed():
    db = AsyncIOMotorClient(os.environ['MONGO_URL'])[DB]
    for pid, date, read in (('TEST_PYQ_A', '2026-01-28', 2), ('TEST_PYQ_B', '2026-01-29', 4)):
        qs = [{'id': f'{pid}-q{i}', 'number': i, 'type': 'mcq', 'subject': 'Physics', 'text': f'TEST {pid} q{i}', 'answer': 'B'} for i in range(1, 5)]
        await db.tejas_sets.insert_one({'id': pid, 'test_kind': 'pyq', 'exam': 'JEE Main', 'catalog_section_id': 'jee-main:pyq', 'title': f'TEST {date} Shift 2',
                                        'display_title': f'TEST {date} Shift 2', 'pyq_date': date, 'pyq_shift': 2, 'questions': qs})
        await db.tejas_matched_papers.insert_one({'_id': pid, 'origin': 'nta', 'on': False, 'title': f'TEST {date} Shift 2', 'date': date, 'shift': 2, 'questions': 4, 'created_at': 1.0})
        await db.tejas_matched_reals.insert_many([{'_id': f'{pid}-r{q["number"]}', 'paper': pid, 'set_id': pid, 'qid': q['id'], 'number': q['number'], 'subject': 'Physics',
                                                   'format': 'mcq', 'answer': 'B', 'stage': 'read' if q['number'] <= read else 'queued', 'tries': 0, 'created_at': 1.0,
                                                   **({'read': {'at': 1.0, 'stem': 'TEST stem long enough'}} if q['number'] <= read else {})} for q in qs])
    await db.tejas_matched_settings.insert_one({'_id': 'trial', 'paper': 'TEST_PYQ_B', 'state': 'done', 'by': 'TEST', 'started_at': 1.0, 'finished_at': 2.0, 'todo': 4,
                                                'read': 4, 'failed': 0, 'calls': 4, 'cost': 0.4632, 'seconds': 85, 'note': '',
                                                'gate': {'ready': 3, 'held': {'key': 1}, 'misses': {}}})


async def main():
    await seed()
    async with async_playwright() as pw:
        for name in ('android_phone', 'desktop'):
            br, ctx, page = await open_dev(pw, name)
            await page.goto(BASE + '/owner-login', wait_until='domcontentloaded')
            await page.get_by_test_id('login-email-input').fill(B['owner']['email'])
            await page.get_by_test_id('login-password-input').fill(B['owner']['password'])
            await page.get_by_test_id('login-submit-button').click()
            await page.wait_for_url('**/super-admin**', timeout=45000)
            await page.goto(BASE + '/super-admin/matched?tab=papers', wait_until='domcontentloaded')
            card = page.get_by_test_id('matched-trial')
            await card.wait_for(timeout=45000)
            text = await card.inner_text()
            say(f'{name}: the trial card says what it reads and what it does not, and the money', 'AITS cards aur jodiyan nahi' in text and '$0.12' in text, text[:300])
            opts = await page.eval_on_selector_all('[data-testid="matched-trial-paper"] option', 'os => os.map(o => [o.value, o.textContent, o.disabled])')
            say(f'{name}: paper list: A has 2 left (pickable), B fully read (greyed)', ['TEST_PYQ_A', 'TEST 2026-01-28 Shift 2 · padhe 2/4 · baaki 2', False] in opts
                and ['TEST_PYQ_B', 'TEST 2026-01-29 Shift 2 · padhe 4/4', True] in opts, opts)
            counts = await page.get_by_test_id('matched-trial-counts').inner_text()
            gate = await page.get_by_test_id('matched-trial-gate').inner_text()
            say(f'{name}: last report: 4 / 4, 4 calls, $0.46, 1 min 25 s (~21 s a question); gate 3 ready, 1 held for the key',
                counts == 'Padhe 4 / 4 · nahi padh saka 0 · AI calls 4 · kharcha $0.46 · samay 1 min 25 s (~21 s ek sawaal)'
                and gate == 'Is paper ke padhe sawaal mein Google page ke liye taiyaar: 3 · ruke: AI ka jawab key se alag 1', (counts, gate))
            say(f'{name}: Start is off until a paper is chosen', await page.get_by_test_id('matched-trial-start').is_disabled())
            ow = await page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
            say(f'{name}: no sideways scroll', ow <= 1, ow)
            await card.scroll_into_view_if_needed()
            await page.screenshot(path=f'/root/p2/matched_trial_{name}.png')
            if name == 'desktop':
                await page.get_by_test_id('matched-trial-paper').select_option('TEST_PYQ_A')
                await page.get_by_test_id('matched-trial-start').click()
                await page.wait_for_function("() => (document.querySelector('[data-testid=matched-trial-state]')?.textContent || '') === 'ruk gaya'", timeout=30000)
                st = await page.get_by_test_id('matched-trial-state').inner_text()
                note = await page.get_by_test_id('matched-trial-note').inner_text()
                say('desktop: Start runs and the screen shows the end and its reason (the bridge blocks the paid AI, so it stops)', st == 'ruk gaya' and 'Dobara chalaiye' in note, (st, note))
                db = AsyncIOMotorClient(os.environ['MONGO_URL'])[DB]
                left = await db.tejas_matched_reals.count_documents({'paper': 'TEST_PYQ_A', 'stage': 'queued', 'tries': 0})
                say('desktop: nothing was marked failed by the blocked AI; both still wait', left == 2, left)
            no_errors(page, name)
            await br.close()
    total()


if __name__ == '__main__':
    asyncio.run(main())
