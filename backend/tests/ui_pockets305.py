"""TEST-ONLY iteration 305 browser walk (testing agent): Student Choice no-limit + 180 cap words, owner Choice / High chance pages,
Class 11/12 tabs, AITS friend compare, PYQ Difficulty "Medium", store review account. /api routed to tests/pockets_bridge305.py (127.0.0.1:8805).
Run: cd /app/backend && bash tests/runners/solo.sh bash tests/runners/pockets_ui305.sh tests/ui_pockets305.py desk mob
"""
import asyncio
import json
import os
import re
import sys
from pathlib import Path

os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge305')
os.environ.setdefault('BRIDGE_PORT', '8805')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright
from ui_cut210 import BASE, RESULT, open_as, overflow, say

with open('/root/p2/uibridge305/bridge.json') as f:
    INFO = json.load(f)
SS = '/app/.screenshots/ui305'
os.makedirs(SS, exist_ok=True)
PHONE = re.compile(r'\b[6-9]\d{9}\b')


async def setup(pw, role, size):
    br, sp, bad, logs = await open_as(pw, role, size)
    await sp.context.route('https://tribeapp.pro/**', lambda r: r.fulfill(status=204, body=''))
    return br, sp, bad, logs


def helpers(sp, size):
    def S(t):
        return sp.locator(f'[data-testid="{t}"]')

    async def text(loc):
        return ' '.join((await loc.first.inner_text()).split()) if await loc.count() else ''

    async def shot(name):
        await sp.screenshot(path=f'{SS}/{size}_{name}.jpg', quality=40, type='jpeg')
    return S, text, shot


async def student_walk(pw, size):
    br, sp, bad, logs = await setup(pw, 'student', size)
    S, text, shot = helpers(sp, size)
    try:
        # UI 1: Home card + Student Choice page
        await sp.goto(BASE + '/home')
        await sp.wait_for_timeout(4000)
        card = await text(S('home-choice-card'))
        today = await text(S('home-choice-today'))
        say(f'{size}: Home Choice card (if shown) has no "x / N" daily count', (not card) or ('/' not in today and ('aaj' in today or not today)), (card, today))
        await sp.goto(BASE + '/choice')
        try:
            await sp.wait_for_selector('[data-testid=choice-today]', timeout=25000)
        except Exception:  # noqa: BLE001
            pass
        t, note = await text(S('choice-today')), await text(S('choice-time-note'))
        say(f'{size}: choice-today says "Roz ki koi had nahi" and no "/ 5"', 'Roz ki koi had nahi' in t and not re.search(r'\d+\s*/\s*\d+', t), t)
        say(f'{size}: choice-time-note: 25 + 25 + 25 = 3 ghante, never above the cap', '25 + 25 + 25 sawaal' in note and '3 ghante' in note.split('Koi bhi')[0]
            and 'Koi bhi paper' in note and 'se lamba nahi hota' in note, note)
        await shot('choice')
        if size == 'mob':
            await overflow(sp, size + ' /choice')
        # the exact ids of the class tests
        ids = {}

        # UI 3: Class tabs
        await sp.goto(BASE + '/exams/jee-main/chapters?subject=Physics')
        await sp.wait_for_selector('[data-testid=chapters-class-tabs]', timeout=30000)
        tabs = [await text(S(f'chapters-class-tab-{k}')) for k in ('all', '11', '12')]
        say(f'{size}: class tabs Sab 3 / Class 11 2 / Class 12 1', tabs == ['Sab 3', 'Class 11 2', 'Class 12 1'], tabs)
        rows_all = await S('chapters-chapter-list').locator('[data-testid^=exams-set-card-]').count()
        ids['all'] = sorted([(await e.get_attribute('data-testid'))[15:] for e in await S('chapters-chapter-list').locator('[data-testid^=exams-set-card-]').all()])
        await S('chapters-class-tab-12').click()
        await sp.wait_for_timeout(600)
        r12, c12 = await S('chapters-chapter-list').locator('[data-testid^=exams-set-card-]').count(), await text(S('exam-result-count'))
        ids['12'] = [(await e.get_attribute('data-testid'))[15:] for e in await S('chapters-chapter-list').locator('[data-testid^=exams-set-card-]').all()]
        say(f'{size}: Class 12 shows TEST_P2 only', ids['12'] == ['TEST_P2'], ids)
        say(f'{size}: Class 12 tab filters to 1 row, count says 1, URL ?class=12', rows_all == 3 and r12 == 1 and c12.startswith('1 ') and 'class=12' in sp.url
            and await S('chapters-class-tab-12').get_attribute('aria-selected') == 'true', (rows_all, r12, c12, sp.url))
        await S('chapters-class-tab-11').click()
        await sp.wait_for_timeout(600)
        r11, c11 = await S('chapters-chapter-list').locator('[data-testid^=exams-set-card-]').count(), await text(S('exam-result-count'))
        say(f'{size}: Class 11 tab: 2 rows, count 2, ?class=11', r11 == 2 and c11.startswith('2 ') and 'class=11' in sp.url, (r11, c11, sp.url))
        await sp.reload()
        await sp.wait_for_selector('[data-testid=chapters-class-tabs]', timeout=30000)
        await sp.wait_for_timeout(500)
        say(f'{size}: Class 11 survives reload', await S('chapters-class-tab-11').get_attribute('aria-selected') == 'true'
            and await S('chapters-chapter-list').locator('[data-testid^=exams-set-card-]').count() == 2)
        await shot('class_tabs')
        await S('chapters-class-tab-all').click()
        await sp.wait_for_timeout(500)
        say(f'{size}: Sab clears ?class and shows 3', 'class=' not in sp.url and await S('chapters-chapter-list').locator('[data-testid^=exams-set-card-]').count() == 3, sp.url)
        if size == 'mob':
            await overflow(sp, size + ' chapters class tabs')

        # UI 4: friend compare
        await sp.goto(BASE + '/series/all-india-jee/analysis?tab=series')
        await sp.wait_for_selector('[data-testid=series-board]', timeout=30000)
        h = INFO['arjun_handle']
        btn = S(f'series-board-top-row-compare-{h}')
        if not await btn.count():
            btn = S(f'series-board-around-row-compare-{h}')
        you_rows = await sp.locator('[data-testid^=series-board-top-row-] tr.you, tr.you').count()
        your_btn = await sp.locator('tr.you [data-testid*="-compare-"]').count()
        say(f'{size}: arjun row has a Compare button; your own row has none', await btn.count() == 1 and you_rows >= 1 and your_btn == 0, (await btn.count(), you_rows, your_btn))
        await btn.first.scroll_into_view_if_needed()
        await btn.first.click()
        await sp.wait_for_selector('[data-testid=friend-compare-table]', timeout=20000)
        panel = await text(S('friend-compare'))
        say(f'{size}: panel says "Aap vs <name>"', 'Aap vs' in panel, panel[:200])
        tally = [await text(S(k)) for k in ('friend-compare-both', 'friend-compare-ahead', 'friend-compare-behind', 'friend-compare-totals')]
        say(f'{size}: tally both 2 din, ahead 1, behind 1, totals 210 · 250', tally == ['2 din', '1 din', '1 din', '210 · 250'], tally)
        d1 = (await text(S('friend-compare-you-1')), await text(S('friend-compare-them-1')))
        d2 = (await text(S('friend-compare-you-2')), await text(S('friend-compare-them-2')))
        d3 = (await text(S('friend-compare-you-3')), await text(S('friend-compare-them-3')))
        say(f'{size}: day cells: d1 120 #1 vs 100 #2, d2 90 #2 vs 150 #1, d3 — vs 60 #1',
            d1[0].startswith('120') and '#1' in d1[0] and d1[1].startswith('100') and '#2' in d1[1] and d2[0].startswith('90') and '#2' in d2[0]
            and d2[1].startswith('150') and '#1' in d2[1] and d3[0] == '—' and d3[1].startswith('60') and '#1' in d3[1], (d1, d2, d3))
        body = await sp.inner_text('body')
        say(f'{size}: no phone number on the series board / compare page', not PHONE.search(body), PHONE.findall(body)[:3])
        await sp.wait_for_timeout(900)
        await shot('compare')
        if size == 'mob':
            await overflow(sp, size + ' friend compare')
        await S('friend-compare-close').click()
        await sp.wait_for_timeout(400)
        say(f'{size}: close hides the compare panel', await S('friend-compare').count() == 0)

        # UI 5: PYQ difficulty
        await sp.goto(f"{BASE}/results/{INFO['pyq_attempt']}?a=difficulty")
        try:
            await sp.wait_for_selector('[data-testid=a2-section-difficulty]', timeout=40000)
            await sp.wait_for_selector('[data-testid=a2-difficulty-medium]', timeout=20000)
        except Exception:  # noqa: BLE001
            pass
        med = await text(S('a2-difficulty-medium'))
        sec = await text(S('a2-section-difficulty'))
        say(f'{size}: PYQ Difficulty says "1 sawaal ka level abhi Moderate (Medium) maana gaya hai"; no unlock, no "Not rated"',
            '1 sawaal ka level abhi Moderate (Medium) maana gaya hai' in med and await S('a2-difficulty-unlock').count() == 0 and 'Not rated' not in sec, (med, sec[:300]))
        await shot('pyq_difficulty')
        if size == 'mob':
            await overflow(sp, size + ' pyq difficulty')
    except Exception as e:  # noqa: BLE001
        say(f'{size}: student walk', False, repr(e)[:500])
        await shot('student_err')
    finally:
        # /series/.../history 500 = bridge seed rows have no 'title' (harness only, see report); /dream 503 known in bridges
        failed = [b for b in bad if b[0] >= 500 and '/dream' not in b[1] and '/series/all-india-jee/history' not in b[1]]
        print('   failed calls:', bad[:10], '| console:', logs[:4], flush=True)
        say(f'{size}: student: no 5xx call, no page error', not failed and not [x for x in logs if 'PAGEERROR' in x], (failed[:4], logs[:3]))
        await br.close()


async def owner_walk(pw, size):
    br, sp, bad, logs = await setup(pw, 'owner', size)
    S, text, shot = helpers(sp, size)
    try:
        # UI 2: Student Choice admin
        await sp.goto(BASE + '/super-admin/choice')
        await sp.wait_for_selector('[data-testid=admin-choice-daily]', timeout=30000)
        daily = S('admin-choice-daily')
        say(f'{size}: admin-choice-daily shows "No limit" and no input', 'No limit' in await text(daily) and await daily.locator('input').count() == 0, await text(daily))
        prev = await text(S('admin-choice-preview'))
        say(f'{size}: admin-choice-preview mentions "180 min at most"', '180 min at most' in prev, prev)
        say(f'{size}: Misfire daily input still exists', await S('admin-misfire-daily').count() >= 1)
        rev0 = await text(S('admin-choice-revision'))
        await S('admin-choice-save').click()
        try:
            await sp.wait_for_selector('[data-sonner-toast]', timeout=10000)
        except Exception:  # noqa: BLE001
            pass
        await sp.wait_for_timeout(800)
        toast = await text(sp.locator('[data-sonner-toast]'))
        rev1 = await text(S('admin-choice-revision'))
        say(f'{size}: Student Choice Save shows a toast and the revision moves', bool(toast) and rev1 != rev0, (toast, rev0, rev1))
        await shot('admin_choice')
        if size == 'mob':
            await overflow(sp, size + ' admin choice')

        # High chance admin
        await sp.goto(BASE + '/super-admin/high-chance')
        await sp.wait_for_selector('[data-testid=hc-admin-settings]', timeout=30000)
        hd = S('hc-admin-daily')
        say(f'{size}: hc-admin-daily is text "Roz ki koi had nahi" (no input)', 'Roz ki koi had nahi' in await text(hd) and await S('hc-admin-settings').locator('input[type=number]').count() == 0,
            await text(hd))
        r0 = await text(S('hc-admin-revision'))
        await S('hc-admin-save').click()
        await sp.wait_for_timeout(2000)
        r1 = await text(S('hc-admin-revision'))
        toast = await text(sp.locator('[data-sonner-toast]'))
        say(f'{size}: High chance Save works (toast / revision moves)', bool(toast) and r1 != r0, (toast, r0, r1))
        await shot('admin_hc')

        # UI 6: store review account
        rid = INFO['review_id']
        await sp.goto(BASE + '/super-admin/students')
        await sp.wait_for_selector(f'[data-testid=student-row-{rid}]', timeout=30000)
        on = S(f'student-review-on-{rid}')
        say(f'{size}: review button "Store review account" is there', await on.count() == 1 and 'Store review account' in await text(on))
        await on.click()
        await sp.wait_for_selector(f'[data-testid=student-review-{rid}]', timeout=10000)
        chip = await text(S(f'student-review-{rid}'))
        toast = await text(sp.locator('[data-sonner-toast]'))
        say(f'{size}: chip "Store review · delete se nahi mitega" + toast; button turns into review-off', 'Store review · delete se nahi mitega' in chip and bool(toast)
            and await S(f'student-review-off-{rid}').count() == 1, (chip, toast))
        await shot('review_on')
        if size == 'mob':
            await overflow(sp, size + ' admin students')
        await S(f'student-review-off-{rid}').click()
        await sp.wait_for_timeout(1500)
        say(f'{size}: review-off removes the chip', await S(f'student-review-{rid}').count() == 0 and await S(f'student-review-on-{rid}').count() == 1)
    except Exception as e:  # noqa: BLE001
        say(f'{size}: owner walk', False, repr(e)[:500])
        await shot('owner_err')
    finally:
        failed = [b for b in bad if b[0] >= 500]
        print('   owner failed calls:', bad[:10], '| console:', logs[:4], flush=True)
        say(f'{size}: owner: no 5xx call, no page error', not failed and not [x for x in logs if 'PAGEERROR' in x], (failed[:4], logs[:3]))
        await br.close()


async def main():
    sizes = [s for s in ('desk', 'mob') if s in sys.argv] or ['desk', 'mob']
    async with async_playwright() as pw:
        for size in sizes:
            await student_walk(pw, size)
            await owner_walk(pw, size)
    ok = sum(1 for r in RESULT if r[1])
    print('TOTAL', len(RESULT), 'PASS', ok, 'FAIL', len(RESULT) - ok)

asyncio.run(main())
