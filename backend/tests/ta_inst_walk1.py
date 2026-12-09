"""TEST-ONLY (testing agent, iteration 1): independent walk of Run Your Institute against tests/institute_bridge.py (disposable DB).
Covers: PDF papers (complete / missing key / scanned with 0 then 2 AI pages), give DPP, student play 16/16, institute rank, isolation from
My Tests, timed test sealed + staff results + Excel, timetable clash, responsive 340/390."""
import asyncio, hashlib, re, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, owner_login  # noqa: E402
from ui_institute_p2 import toast  # noqa: E402
from ui_institute_p4 import pick, sign_in_as  # noqa: E402
from ui_institute_p7 import CHUNK, PARTS, STATE, item_id, open_dev, student_joins, teacher_claims  # noqa: E402
from ui_institute_p1 import start  # noqa: E402
from ui_institute_p2 import add  # noqa: E402
import uuid  # noqa: E402


async def owner_setup(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        iid = await start(page, 'TEST_TA Classes ' + uuid.uuid4().hex[:4], 'Kota', ['jee-main'])
        await page.goto(f'{BASE}/institute/{iid}/setup', wait_until='domcontentloaded')
        await add(page, 'course-add', 'JEE 2027'); await toast(page, 'JEE 2027 added.')
        await add(page, 'batch-add-jee-2027', 'Morning'); await toast(page, 'Morning added.')
        row = page.locator('[data-testid^="batch-row-"][data-testid$="-name"]').first
        bid = (await row.get_attribute('data-testid'))[len('batch-row-'):-len('-name')]
        STATE.update(iid=iid, bid=bid, code=await page.get_by_test_id('batch-code-value-' + bid).inner_text())
        await page.get_by_test_id('setup-pane-subjects').click(); await add(page, 'subject-add', 'Physics'); await toast(page, 'Physics added.')
        await page.get_by_test_id('institute-tab-people').click()
        await page.get_by_test_id('people-add-staff').click()
        await page.get_by_test_id('add-staff-phone').fill(B['phones'][1]); await page.get_by_test_id('add-staff-name').fill('Sharma Sir')
        await page.get_by_test_id('add-staff-save').click(); await toast(page, 'Added. Sharma Sir will see')
    finally:
        await br.close()
import institute_p8b_kit as PK  # noqa: E402

IST = timezone(timedelta(hours=5, minutes=30))
SH = Path('/root/ta_shots'); SH.mkdir(exist_ok=True)
PDIR = Path('/root/ta_pdfs'); PDIR.mkdir(exist_ok=True)
FILES = {'TA Full.pdf': PK.paper(), 'TA NoKey2.pdf': PK.paper(key=[k for k in PK.KEY if k[0] != 2]), 'TA Scan.pdf': PK.scanned()}
for n, raw in FILES.items():
    (PDIR / n).write_bytes(raw)
    for i in range(0, len(raw), CHUNK):
        PARTS[hashlib.sha256(raw[i:i + CHUNK]).hexdigest()] = (n, i // CHUNK, raw[i:i + CHUNK])


async def shot(page, name):
    await page.wait_for_timeout(400); await page.screenshot(path=str(SH / f'{name}.jpg'), quality=40, type='jpeg')


async def toasts(page):
    await page.wait_for_timeout(1500)
    return ' | '.join(await page.locator('[data-sonner-toast]').all_inner_texts())


async def new_paper(page, title):
    await page.goto(f"{BASE}/institute/{STATE['iid']}/papers", wait_until='domcontentloaded')
    await page.get_by_test_id('pp-new').click(); await page.get_by_test_id('pp-new-title').fill(title)
    await page.get_by_test_id('pp-new-save').click(); await page.get_by_test_id('pp-editor').wait_for(timeout=15000)
    return re.search(r'paper=([0-9a-f-]{36})', page.url).group(1)


async def read_into(page, fid):
    await page.get_by_test_id('pp-pdf-toggle').click(); await page.get_by_test_id('pp-pdf').wait_for(timeout=10000)
    await page.get_by_test_id('pp-pdf-q-pick').get_by_test_id('dv-browser-file-' + fid).click()
    await page.get_by_test_id('pp-pdf-q-chosen').wait_for(timeout=5000)
    await page.get_by_test_id('pp-pdf-read').click()


async def owner(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}", wait_until='domcontentloaded')
        await page.get_by_test_id('institute-space-name').wait_for(timeout=20000)
        tabs = [t for t in ('overview', 'timetable', 'work', 'attendance', 'drive', 'papers', 'people', 'setup')
                if await page.get_by_test_id('institute-tab-' + t).count()]
        say('header tabs present', len(tabs) == 8, tabs)
        # timetable clash
        day = (datetime.now(IST) + timedelta(days=1)).strftime('%Y-%m-%d')
        for n in range(2):
            await page.get_by_test_id('institute-tab-timetable').click()
            await page.get_by_test_id('tt-add-open').click(); await page.get_by_test_id('tt-add-dialog').wait_for(timeout=15000)
            await page.get_by_test_id('tt-add-repeat-once').click()
            await pick(page, 'tt-add-batch', 'Morning'); await pick(page, 'tt-add-subject', 'Physics'); await pick(page, 'tt-add-teacher', 'Sharma Sir')
            await page.get_by_test_id('tt-add-date').fill(day)
            await page.get_by_test_id('tt-add-start').fill('10:00'); await page.get_by_test_id('tt-add-end').fill('11:00')
            await page.get_by_test_id('tt-add-save').click()
            t = await toasts(page)
            dlg = await page.get_by_test_id('tt-add-dialog').inner_text() if await page.get_by_test_id('tt-add-dialog').count() else ''
            if n == 0:
                say('first class added', 'Class added' in t, t)
            else:
                say('clash refused with clear message', re.search(r'clash|already|busy', (t + dlg), re.I) is not None, (t + ' || ' + dlg)[:400])
                await shot(page, 'clash'); await page.keyboard.press('Escape')
        # drive upload
        await page.goto(f"{BASE}/institute/{STATE['iid']}/drive", wait_until='domcontentloaded')
        await page.get_by_test_id('drive-page').wait_for(timeout=20000)
        await page.get_by_test_id('dv-file-input').set_input_files([str(PDIR / n) for n in FILES])
        for n in FILES:
            await page.get_by_test_id('dv-up-' + n).get_by_text('In the Drive').wait_for(timeout=60000)
        STATE['ff'], STATE['fn'], STATE['fs'] = [await item_id(page, n) for n in FILES]
        say('3 PDFs uploaded to Drive', True)
        # complete PDF
        STATE['pid'] = await new_paper(page, 'TA PDF Full')
        await page.get_by_test_id('pp-pdf-toggle').click(); await page.get_by_test_id('pp-pdf').wait_for(timeout=10000)
        await page.get_by_test_id('pp-pdf-ai-none').wait_for(timeout=10000)
        say('AI pages 0: ai-none line, no AI switch', await page.get_by_test_id('pp-pdf-ai').count() == 0 and await page.get_by_test_id('pp-pdf-ai-none').count() == 1)
        await page.get_by_test_id('pp-pdf-toggle').click()
        await read_into(page, STATE['ff'])
        await page.get_by_test_id('pp-question-4').wait_for(timeout=60000)
        t = await toasts(page)
        say('toast: 4 questions added, all complete', '4 questions added from the PDF' in t and 'look complete' in t, t)
        await page.get_by_test_id('pp-question-1').click(); await page.get_by_test_id('pp-pdf-question').wait_for(timeout=10000)
        await page.locator('[data-testid="pp-pdf-pictures"] img').first.wait_for(timeout=20000)
        say('Q1 picture + cut into 4 option pictures', '4 option pictures' in await page.get_by_test_id('pp-pdf-cut').inner_text())
        say('Q1 key B', await page.get_by_test_id('pp-pdf-answer-B').get_attribute('aria-pressed') == 'true')
        await shot(page, 'pdf_q1')
        await page.get_by_test_id('pp-question-4').click(); await page.wait_for_timeout(600)
        say('Q4 numerical 60', await page.get_by_test_id('pp-pdf-answer-input').input_value() == '60')
        # give DPP
        await page.get_by_test_id('pp-give').click(); await page.get_by_test_id('wk-give-dialog').wait_for(timeout=10000)
        await page.get_by_test_id('wk-batch-' + STATE['bid']).click()
        await page.get_by_test_id('wk-give-save').click(); await toast(page, 'DPP given to Morning.')
        say('DPP given', True)
        # timed test of same paper, starting now
        await page.goto(f"{BASE}/institute/{STATE['iid']}/work", wait_until='domcontentloaded')
        await page.get_by_test_id('wk-given-list').wait_for(timeout=20000)
        await page.get_by_test_id('wk-give').click(); await page.get_by_test_id('wk-give-dialog').wait_for(timeout=10000)
        await page.get_by_test_id('wk-kind-test').click(); await page.get_by_test_id('wk-title').fill('TA Unit Test')
        await page.get_by_test_id('wk-batch-' + STATE['bid']).click(); await pick(page, 'wk-paper', 'TA PDF Full')
        await page.get_by_test_id('wk-start').fill(datetime.now(IST).strftime('%Y-%m-%dT%H:%M')); await page.get_by_test_id('wk-minutes').fill('30')
        await page.get_by_test_id('wk-give-save').click(); t = await toasts(page)
        say('timed test given', 'Timed test given' in t, t)
        # missing key
        STATE['p6'] = await new_paper(page, 'TA PDF NoKey')
        await read_into(page, STATE['fn'])
        await page.get_by_test_id('pp-question-4').wait_for(timeout=60000)
        t = await toasts(page)
        say('toast: 1 marked to fix', '1 marked to fix' in t, t)
        say('give disabled + reason', await page.get_by_test_id('pp-give').is_disabled() and await page.get_by_test_id('pp-problems').count() == 1,
            await page.get_by_test_id('pp-problems').all_inner_texts())
        await page.get_by_test_id('pp-question-2').click(); await page.get_by_test_id('pp-pdf-flag').wait_for(timeout=10000)
        say('Q2 flag: No answer key was found', 'No answer key was found' in await page.get_by_test_id('pp-pdf-flag').inner_text())
        await shot(page, 'pdf_flag')
        await page.get_by_test_id('pp-pdf-answer-B').click(); await page.get_by_test_id('pp-pdf-save').click()
        t = await toasts(page); await page.wait_for_timeout(800)
        say('Question 2 checked + give enabled', 'Question 2 checked.' in t and not await page.get_by_test_id('pp-give').is_disabled(), t)
        # scanned PDF, AI 0
        STATE['ps'] = await new_paper(page, 'TA PDF Scan')
        await read_into(page, STATE['fs'])
        await page.get_by_test_id('pp-pdf-status').wait_for(timeout=60000)
        await page.wait_for_function("() => !/Reading|reading/.test((document.querySelector('[data-testid=pp-pdf-status]')||{}).innerText||'')", timeout=60000)
        await page.wait_for_timeout(1500)
        msg = await page.get_by_test_id('pp-pdf-message').inner_text() if await page.get_by_test_id('pp-pdf-message').count() else ''
        t = await toasts(page)
        say('scanned + AI 0: honest failure', 'scanned pictures' in (msg + t) and 'no AI pages this month' in (msg + t), (msg + ' || ' + t)[:400])
        say('scanned: nothing added', await page.locator('[data-testid^="pp-question-"]').filter(has_text=re.compile(r'^\s*\d')).count() == 0
            and await page.get_by_test_id('pp-question-1').count() == 0)
        await shot(page, 'pdf_scan_fail')
        K.no_errors(page, 'owner laptop')
    finally:
        await br.close()


async def student(page):
    await page.goto(f"{BASE}/institute/{STATE['iid']}/work", wait_until='domcontentloaded')
    await page.get_by_test_id('wk-list').wait_for(timeout=20000)
    el = page.locator('[data-testid^="wk-item-"]', has_text='TA PDF Full').first; await el.wait_for(timeout=20000)
    rid = (await el.get_attribute('data-testid'))[len('wk-item-'):]
    await page.get_by_test_id('wk-start-' + rid).click(); await page.get_by_test_id('confirm-accept').click()
    await page.wait_for_url(re.compile(r'/attempts/'), timeout=30000)
    STATE['attempt_url'] = page.url
    await page.get_by_test_id('get-ready-begin').wait_for(timeout=45000)
    await page.wait_for_function("() => { const b = document.querySelector('[data-testid=get-ready-begin]'); return b && !b.disabled; }", timeout=90000)
    await page.get_by_test_id('get-ready-begin').click()
    await page.get_by_test_id('player-piece-stem').wait_for(timeout=30000)
    say('player: cut stem picture', await page.locator('[data-testid="player-piece-stem"] img, img[data-testid="player-piece-stem"]').count() >= 1)
    say('player: option buttons', await page.get_by_test_id('player-option-A').count() == 1)
    say('player: no report-wrong', await page.locator('[data-testid^="attempt-report-"]').count() == 0)
    await shot(page, 'player')
    for i, v in enumerate(['B', 'B', 'C', '60']):
        if await page.get_by_test_id('player-numerical-input').count():
            await page.get_by_test_id('player-numerical-input').fill(v)
        else:
            await page.get_by_test_id('player-option-' + v).click()
        await page.wait_for_timeout(400)
        if i < 3:
            await page.get_by_test_id('player-next').click(); await page.wait_for_timeout(400)
    await page.wait_for_timeout(1200)
    await page.get_by_test_id('player-submit-button').click(); await page.wait_for_timeout(600)
    await page.get_by_role('button', name=re.compile('Submit & see results')).click()
    await page.wait_for_url(re.compile(r'/results/'), timeout=30000); await page.wait_for_timeout(2500)
    STATE['result_url'] = page.url
    body = ' '.join((await page.locator('body').inner_text()).split())
    say('score 16 / 16', 'Your score 16 / 16' in body, body[:300])
    say('result links back to institute work', 'institute' in (await page.get_by_test_id('results-home').inner_text()).lower())
    say('no retry on institute result', re.search(r'\b(retry|re-attempt|reattempt|take again|try again)\b', body, re.I) is None, body[:600])
    await page.get_by_test_id('result-view-rank').click(); await page.get_by_test_id('result-institute-rank').wait_for(timeout=15000)
    await page.wait_for_function("() => !/Loading/.test(document.querySelector('[data-testid=result-institute-rank-text]').innerText)", timeout=15000)
    rk = await page.get_by_test_id('result-institute-rank-text').inner_text()
    body = await page.locator('body').inner_text()
    i = body.find('All India')
    say('institute rank, not All India', 'in the institute' in rk and i < 0, rk + ' || ' + body[max(0, i - 200):i + 100].replace('\n', ' / '))
    await shot(page, 'rank')
    # re-open attempt URL: should not restart
    await page.goto(STATE['attempt_url'], wait_until='domcontentloaded'); await page.wait_for_timeout(4000)
    say('re-opening attempt does not allow re-taking', await page.get_by_test_id('get-ready-begin').count() == 0
        or await page.get_by_test_id('get-ready-begin').is_disabled(), page.url)
    # isolation: profile (My Tests)
    await page.goto(BASE + '/profile', wait_until='domcontentloaded'); await page.wait_for_timeout(5000)
    pb = await page.locator('body').inner_text()
    say('isolation: institute paper not in My Tests/profile', 'TA PDF Full' not in pb and 'TA Unit Test' not in pb)
    await shot(page, 'profile')
    # timed test: sealed
    await page.goto(f"{BASE}/institute/{STATE['iid']}/work", wait_until='domcontentloaded')
    await page.get_by_test_id('wk-list').wait_for(timeout=20000)
    el = page.locator('[data-testid^="wk-item-"]', has_text='TA Unit Test').first; await el.wait_for(timeout=20000)
    tid = (await el.get_attribute('data-testid'))[len('wk-item-'):]
    STATE['test'] = tid
    await page.get_by_test_id('wk-start-' + tid).click(); await page.get_by_test_id('confirm-accept').click()
    await page.wait_for_url(re.compile(r'/attempts/'), timeout=30000)
    await page.get_by_test_id('get-ready-begin').wait_for(timeout=45000)
    await page.wait_for_function("() => { const b = document.querySelector('[data-testid=get-ready-begin]'); return b && !b.disabled; }", timeout=90000)
    await page.get_by_test_id('get-ready-begin').click(); await page.get_by_test_id('player-submit-button').wait_for(timeout=30000)
    await page.get_by_test_id('player-option-B').click(); await page.wait_for_timeout(1200)
    await page.get_by_test_id('player-submit-button').click(); await page.wait_for_timeout(600)
    await page.get_by_role('button', name=re.compile('Submit & see results')).click()
    await page.wait_for_url(re.compile(r'/results/'), timeout=30000)
    await page.get_by_test_id('results-embargoed').wait_for(timeout=20000)
    say('timed test sealed: open at', 'open at' in await page.get_by_test_id('results-release-time').inner_text())
    await shot(page, 'sealed')
    # attendance % for student (no marked class yet - just check tab loads)
    await page.goto(f"{BASE}/institute/{STATE['iid']}/attendance", wait_until='domcontentloaded'); await page.wait_for_timeout(4000)
    await shot(page, 'student_att')
    K.no_errors(page, 'student')


async def owner_results(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}/work", wait_until='domcontentloaded')
        await page.get_by_test_id('wk-given-list').wait_for(timeout=20000)
        row = page.locator('[data-testid^="wk-given-"]:not([data-testid="wk-given-list"]):not([data-testid*="count"])', has_text='TA Unit Test').first
        await row.click(); await page.get_by_test_id('wk-detail').wait_for(timeout=20000)
        st = await page.get_by_test_id('wk-students').inner_text()
        say('timed test staff results show student', 'Submitted' in st or '/ 16' in st, st[:300])
        say('question table rows = 4', await page.locator('[data-testid^="wk-q-"]').count() == 4)
        async with page.expect_download() as d:
            await page.get_by_test_id('wk-export').click()
        say('Excel export', (await d.value).suggested_filename.endswith('.xlsx'), (await d.value).suggested_filename)
        await shot(page, 'staff_results')
        K.no_errors(page, 'owner results')
    finally:
        await br.close()


async def super_limit(pw):
    br, ctx, page = await K.open_dev(pw, 'laptop')
    try:
        await owner_login(page)
        await page.goto(BASE + '/super-admin/institutes', wait_until='domcontentloaded')
        await page.get_by_test_id('institute-limits-' + STATE['iid']).click()
        await page.get_by_test_id('institute-limits-dialog').wait_for(timeout=10000)
        await shot(page, 'limits')
        await page.get_by_test_id('institute-limit-ai').fill('2')
        await page.get_by_test_id('institute-limits-save').click(); await page.wait_for_timeout(1500)
        say('SA set AI pages 2', await page.get_by_test_id('institute-limits-dialog').count() == 0)
    finally:
        await br.close()


async def phone(pw, dev, ai):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}/papers?paper={STATE['p6']}", wait_until='domcontentloaded')
        await page.get_by_test_id('pp-editor').wait_for(timeout=20000)
        await page.get_by_test_id('pp-question-1').click(); await page.locator('[data-testid="pp-pdf-pictures"] img').first.wait_for(timeout=20000)
        await page.wait_for_timeout(600); await no_sideways(page, f'{dev} pdf question'); await shot(page, f'{dev}_pdfq')
        clip = await page.evaluate("""() => [...document.querySelectorAll('[data-testid=pp-pdf-question] *')].filter(e => {const r=e.getBoundingClientRect(); return r.width>0 && (r.right > innerWidth+1 || r.left < -1);}).map(e=>e.getAttribute('data-testid')||e.tagName).slice(0,5)""")
        say(f'{dev} pdf question: nothing clipped', not clip, clip)
        await page.goto(f"{BASE}/institute/{STATE['iid']}/papers?paper={STATE['ps']}", wait_until='domcontentloaded')
        await page.get_by_test_id('pp-editor').wait_for(timeout=20000)
        if not await page.get_by_test_id('pp-pdf').count():
            await page.get_by_test_id('pp-pdf-toggle').click()
        await page.get_by_test_id('pp-pdf').wait_for(timeout=10000); await page.wait_for_timeout(800)
        if ai:
            txt = await page.get_by_test_id('pp-pdf-ai').inner_text() if await page.get_by_test_id('pp-pdf-ai').count() else ''
            say(f'{dev}: AI switch shows 2 of 2 left', 'Read scanned pages with AI' in txt and '2 of 2 left this month' in txt, txt)
        else:
            say(f'{dev}: ai-none line', await page.get_by_test_id('pp-pdf-ai-none').count() == 1 and await page.get_by_test_id('pp-pdf-ai').count() == 0)
        await no_sideways(page, f'{dev} pdf panel'); await shot(page, f'{dev}_panel')
        if ai:
            await new_paper(page, 'TA Fresh')
            await page.get_by_test_id('pp-pdf-toggle').click(); await page.get_by_test_id('pp-pdf').wait_for(timeout=10000)
            try:
                await page.get_by_test_id('pp-pdf-ai').wait_for(timeout=10000); ok = True
            except Exception:  # noqa: BLE001
                ok = False
            say(f'{dev}: fresh paper also shows AI switch', ok)
        for path, ready in (('work', 'wk-given-list'), ('drive', 'drive-page'), ('', 'td-staff')):
            await page.goto(f"{BASE}/institute/{STATE['iid']}/{path}", wait_until='domcontentloaded')
            await page.get_by_test_id(ready).wait_for(timeout=20000); await page.wait_for_timeout(1000)
            await no_sideways(page, f'{dev} {path or "today"}'); await shot(page, f'{dev}_{path or "today"}')
        K.no_errors(page, dev)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        await owner_setup(pw)
        await sign_in_as(pw, B['phones'][1], teacher_claims)
        await sign_in_as(pw, B['phones'][2], student_joins)
        await owner(pw)
        await sign_in_as(pw, B['phones'][2], student)
        await owner_results(pw)
        await phone(pw, 'chromium_340', False)
        await super_limit(pw)
        await phone(pw, 'android_phone', True)
    K.total()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)[:600]); K.total()
