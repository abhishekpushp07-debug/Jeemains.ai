"""TEST-ONLY walk: Run Your Institute stage 2 pocket 5 (parent access) in real browsers against tests/institute_bridge.py
with BRIDGE_EXTRA=parents_bridge_seed BRIDGE_PHONES=4 (the switch On, a fourth phone account for the parent).
Owner: makes a parent code from People. Parent (own phone account): links with it, opens the child's read-only page.
Student: Today lists the parent. Owner removes the link: the parent's page closes. Phones 340 px and Android: both pages fit.
Run: cd /app/backend && BRIDGE_EXTRA=parents_bridge_seed BRIDGE_PHONES=4 bash tests/runners/institute_ui.sh ui_institute_s2_parents"""
import asyncio, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, shot  # noqa: E402
from ui_institute_p2 import toast  # noqa: E402
from ui_institute_p4 import sign_in_as  # noqa: E402
from ui_institute_p7 import STATE, open_dev, owner_setup, student_joins, teacher_claims  # noqa: E402


async def words(page, tid):
    return ' '.join((await page.get_by_test_id(tid).inner_text()).split())


async def people(page):
    await page.goto(f"{BASE}/institute/{STATE['iid']}/people", wait_until='domcontentloaded')
    btn = page.locator('[data-testid^="member-parents-"]').first
    await btn.wait_for(timeout=20000)
    STATE['sid'] = (await btn.get_attribute('data-testid'))[len('member-parents-'):]
    return btn


async def owner_code(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        await (await people(page)).click(); await page.get_by_test_id('parents-dialog').wait_for(timeout=10000)
        say('Parents dialog: nobody linked yet', await page.get_by_test_id('parents-none').count() == 1)
        await page.get_by_test_id('parents-make-code').click(); await page.get_by_test_id('parents-code').wait_for(timeout=10000)
        STATE['pcode'] = (await page.get_by_test_id('parents-code').inner_text()).strip()
        say('a one-time 8-letter code shows with its 7-day date', len(STATE['pcode']) == 8 and 'works once' in await words(page, 'parents-code-box'), STATE['pcode'])
        await shot(page, 's2p_01_code')
        K.no_errors(page, 'owner parent code')
    finally:
        await br.close()


async def parent_links(page):
    await page.goto(BASE + '/institute', wait_until='domcontentloaded')
    await page.get_by_test_id('parent-claim').wait_for(timeout=20000)
    await page.get_by_test_id('parent-claim-code').fill(STATE['pcode'].lower()); await page.get_by_test_id('parent-claim-submit').click()
    await toast(page, 'Linked. You can now follow')
    card = page.get_by_test_id('parent-child-' + STATE['sid'])
    await card.wait_for(timeout=15000)
    say('parent sees the child card with the institute name', 'TEST_Drive Classes' in await words(page, 'parent-child-' + STATE['sid']))
    say('the parent is not a member: no "Your institutes" list', await page.get_by_test_id('institute-mine').count() == 0)
    await card.click(); await page.get_by_test_id('parent-child-page').wait_for(timeout=20000)
    await page.get_by_test_id('pc-attendance').wait_for(timeout=15000)
    say('child page: name, institute, today, attendance, results, notices', all([await page.get_by_test_id(t).count() == 1 for t in
        ('pc-child-name', 'pc-institute', 'pc-today', 'pc-attendance', 'pc-results', 'pc-notices')]))
    say('child page is read only: no attendance marking, no work start', await page.locator('[data-testid^="td-mark-"], [data-testid^="wk-start-"]').count() == 0)
    await shot(page, 's2p_02_child')
    K.no_errors(page, 'parent child page')


async def student_sees(page):
    await page.goto(f"{BASE}/institute/{STATE['iid']}", wait_until='domcontentloaded')
    await page.get_by_test_id('td-parents').wait_for(timeout=20000)
    say("student's Today names the linked parent", 'TEST Coach 4' in await words(page, 'td-parents'))
    K.no_errors(page, 'student parents line')


async def owner_removes(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        await (await people(page)).click(); await page.get_by_test_id('parents-list').wait_for(timeout=10000)
        say('owner sees the parent linked', 'TEST Coach 4' in await words(page, 'parents-list'))
        await page.locator('[data-testid^="parent-remove-"]').first.click(); await toast(page, 'Parent removed.')
        await page.get_by_test_id('parents-none').wait_for(timeout=10000)
        say('after removing: nobody linked, a new code can be made', await page.get_by_test_id('parents-make-code').count() == 1)
        K.no_errors(page, 'owner removes parent')
    finally:
        await br.close()


async def parent_lost(page):
    await page.goto(f"{BASE}/institute/parents/{STATE['iid']}/{STATE['sid']}", wait_until='domcontentloaded')
    await page.get_by_text('This child is not linked to your account.').first.wait_for(timeout=20000)
    say('removed parent: the child page says so and shows nothing', await page.get_by_test_id('pc-child-name').count() == 0)


async def phone(pw, dev):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page, B['phones'][3])
        await page.goto(f"{BASE}/institute/parents/{STATE['iid']}/{STATE['sid']}", wait_until='domcontentloaded')
        await page.get_by_test_id('pc-attendance').wait_for(timeout=20000)
        await no_sideways(page, f'{dev} parent page'); await shot(page, f's2p_{dev}_child')
        K.no_errors(page, f'{dev} parent page')
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        await owner_setup(pw)
        await sign_in_as(pw, B['phones'][1], teacher_claims)
        await sign_in_as(pw, B['phones'][2], student_joins)
        await owner_code(pw)
        await sign_in_as(pw, B['phones'][3], parent_links)
        await sign_in_as(pw, B['phones'][2], student_sees)
        await phone(pw, 'chromium_340')
        await phone(pw, 'android_phone')
        await owner_removes(pw)
        await sign_in_as(pw, B['phones'][3], parent_lost)
    K.total()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
