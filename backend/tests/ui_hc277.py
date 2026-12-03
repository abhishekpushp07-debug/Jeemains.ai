"""TEST-ONLY iteration 277 browser walk (Phase 3, charan 7): High chance on the website. Owner: Super Admin › High chance (switches,
list, order, take off / put back), Level aur Tags row. Student: JEE Main strip (big button, Physics 300 / Chemistry 300 / Math 300), a subject's
Random and "Sawaal khud chuno", the sheet, the paper page, start, hand in, marks at once, "Is test par Rank nahi banta".
Desk: the owner opens Chemistry; mob: the owner opens Mathematics too (all three: the big button opens).
/api is routed to tests/hc_bridge277.py (127.0.0.1:8797). Run: cd /app/backend && python tests/ui_hc277.py [desk] [mob]
"""
import asyncio, json, os, re, sys
from pathlib import Path
os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge277'); os.environ.setdefault('BRIDGE_PORT', '8797')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as as _open_as, overflow, BASE, say, RESULT  # noqa: E402

SS = '/app/.screenshots/ui277'; os.makedirs(SS, exist_ok=True)
SECRET = 'TEST_HC_SECRET_SOLUTION'


def tags_sheet():
    import io
    from openpyxl import Workbook
    wb = Workbook(); ws = wb.active
    ws.append(['number', 'chapter', 'tag', 'score']); ws.append([9, 'TEST UI Waves', 'TEST ui tag', 55])
    out = io.BytesIO(); wb.save(out)
    return out.getvalue()


async def open_as(pw, role, size):
    br, page, bad, logs = await _open_as(pw, role, size)
    await page.route('https://tribeapp.pro/**', lambda route: route.fulfill(status=204, body=''))
    return br, page, bad, logs


async def txt(page, tid):
    return ' '.join((await page.get_by_test_id(tid).inner_text()).split())


async def owner_walk(op, size, open_now):
    O = op.get_by_test_id
    await op.goto(BASE + '/super-admin/high-chance'); await O('hc-admin-page').wait_for(timeout=30000); await O('hc-admin-settings').wait_for(timeout=30000)
    say(f'{size}: owner: High chance page, Physics switch On, the others as left, stats shown', await O('hc-admin-open-physics').get_attribute('aria-checked') == 'true'
        and await O('hc-admin-stats').count() == 1, await O('hc-admin-open-physics').get_attribute('aria-checked'))
    rows = op.locator('[data-testid^="hc-admin-item-text-"]')
    say(f'{size}: owner: the Physics list shows 12 questions with chapter, key and level', await rows.count() == 12 and 'TEST Kinematics' in await txt(op, 'hc-admin-list')
        and 'key A' in await txt(op, 'hc-admin-list') and 'score 20' in await txt(op, 'hc-admin-list'), (await rows.count()))
    say(f'{size}: owner: High Chance\'s own PDF upload (main machine): Chapter-wise chosen, Mock-wise offered, no link away, old form gone',
        await O('hc-admin-machine').count() >= 1 and await O('hc-admin-upload-pick').count() == 1 and await O('hc-admin-upload-file').count() == 1
        and await O('hc-admin-kind-chapters').get_attribute('aria-pressed') == 'true' and await O('hc-admin-kind-mocks').get_attribute('aria-pressed') == 'false'
        and await O('hc-admin-machine-open').count() == 0 and await O('hc-admin-upload-send').count() == 0, await O('hc-admin-machine').count())
    await O('hc-admin-kind-mocks').click()
    say(f'{size}: owner: Mock-wise can be chosen', await O('hc-admin-kind-mocks').get_attribute('aria-pressed') == 'true', '')
    await O('hc-admin-kind-chapters').click()

    await op.screenshot(path=f'{SS}/{size}_owner.jpg', quality=40, type='jpeg')
    if size == 'mob':
        await overflow(op, size + ' owner High chance')
    if size == 'desk':
        ids = [(await r.get_attribute('data-testid')).replace('hc-admin-item-text-', '') for r in await rows.all()]
        await O('hc-admin-down-' + ids[0]).click(); await op.wait_for_timeout(1200)
        now = [(await r.get_attribute('data-testid')).replace('hc-admin-item-text-', '') for r in await rows.all()]
        say(f'{size}: owner: "Neeche" moves Q 1 to Q 2', now[:2] == [ids[1], ids[0]], now[:3])
        await O('hc-admin-remove-' + ids[5]).click(); await op.wait_for_timeout(1200)
        off = await O('hc-admin-item-' + ids[5]).get_attribute('class')
        say(f'{size}: owner: "Hatao" takes it off (still shown, greyed, "Wapas lao")', 'is-off' in off and 'Wapas lao' in await txt(op, 'hc-admin-remove-' + ids[5]), off)
        await O('hc-admin-remove-' + ids[5]).click(); await op.wait_for_timeout(1200)
        say(f'{size}: owner: "Wapas lao" puts it back', 'is-off' not in (await O('hc-admin-item-' + ids[5]).get_attribute('class')))
        await O('hc-admin-tags-file').set_input_files({'name': 'TEST_ui_tags.xlsx', 'mimeType': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'buffer': tags_sheet()})
        await O('hc-admin-tags-dry').wait_for(timeout=15000)
        msg, lv = await txt(op, 'hc-admin-tags-dry-message'), await txt(op, 'hc-admin-tags-dry-levels')
        say(f'{size}: owner: tags sheet dry run first: "1 rows sahi", Hard 1, nothing applied yet', 'Dry run theek: 1 rows' in msg and 'Hard 1' in lv
            and 'TEST UI Waves' not in await txt(op, 'hc-admin-list'), (msg, lv))
        await op.screenshot(path=f'{SS}/{size}_owner_dry.jpg', quality=40, type='jpeg')
        await O('hc-admin-tags-apply').click(); await op.wait_for_timeout(1500)
        say(f'{size}: owner: "Lagao" applies it (Q 9 now TEST UI Waves, score 55)', await O('hc-admin-tags-dry').count() == 0 and 'TEST UI Waves' in await txt(op, 'hc-admin-list')
            and 'score 55' in await txt(op, 'hc-admin-list'), (await txt(op, 'hc-admin-list'))[:200])
    sw = O('hc-admin-open-' + open_now)
    if await sw.get_attribute('aria-checked') != 'true':
        await sw.click()
    async with op.expect_response(lambda r: '/admin/high-chance/jee-main/settings' in r.url and r.request.method == 'PUT', timeout=15000) as resp:
        await O('hc-admin-save').click()
    r = await resp.value
    say(f'{size}: owner: {open_now} switched On and saved', r.status == 200, r.status)
    await op.goto(BASE + '/super-admin/levels'); await op.wait_for_timeout(2500)
    body = ' '.join((await op.locator('body').inner_text()).split())
    say(f'{size}: owner: Level aur Tags has the High chance row ("tags sheet ke score se")', 'High chance' in body and await O('level-counts-high_chance').count() == 1, body[:200])


async def student_walk(sp, size, all_open):
    S = sp.get_by_test_id
    await sp.goto(BASE + '/exams/jee-main'); await S('hc-strip').wait_for(timeout=30000); await sp.wait_for_timeout(1500)
    state = await txt(sp, 'hc-strip-state')
    tags = {s: await S('hc-strip-' + s).evaluate('e => e.tagName') for s in ('physics', 'chemistry', 'mathematics')}
    want = {'physics': 'A', 'chemistry': 'A', 'mathematics': 'A' if all_open else 'SPAN'}
    say(f'{size}: student: JEE Main shows the High chance strip; open boxes are links, the rest "Jald aa raha hai"; big button {"MOCK BANAO" if all_open else "JALD AA RAHA HAI"}',
        tags == want and state == ('MOCK BANAO' if all_open else 'JALD AA RAHA HAI') and 'physics 300' in (await txt(sp, 'hc-strip')).lower(), (tags, state))
    await S('hc-strip').scroll_into_view_if_needed(); await sp.screenshot(path=f'{SS}/{size}_strip.jpg', quality=40, type='jpeg')
    if size == 'mob':
        await overflow(sp, size + ' JEE Main with the strip')
    if all_open:
        await S('hc-strip-big').click(); await S('hc-all').wait_for(timeout=20000)
        await S('hc-all-quick-15').click()
        say(f'{size}: big button: 15 = 5 + 5 + 5, 36 min', 'Physics 5 · Chemistry 5 · Maths 5' in await txt(sp, 'hc-all-share') and '36 min' in await txt(sp, 'hc-all-note'),
            (await txt(sp, 'hc-all-share'), await txt(sp, 'hc-all-note')))
        await S('hc-all-go').click(); await S('hc-all-sheet').wait_for(timeout=10000)
        async with sp.expect_response(lambda r: '/high-chance/papers' in r.url and r.request.method == 'POST', timeout=20000) as resp:
            await S('hc-all-sheet-make').click()
        r = await resp.value
        sent = json.loads(r.request.post_data or '{}')
        say(f'{size}: big button: asked as random 5/5/5 and made', r.status == 200 and sent.get('mode') == 'random' and sent.get('counts') == {'Physics': 5, 'Chemistry': 5, 'Mathematics': 5}, (r.status, sent))
        await sp.wait_for_url(re.compile(r'/sets/'), timeout=20000); await S('set-question-count').wait_for(timeout=20000)
        say(f'{size}: three-subject mock page: 15 Q, 36 min, 60 marks', await txt(sp, 'set-question-count') == '15' and await txt(sp, 'set-duration') == '36'
            and await txt(sp, 'set-maximum-marks') == '60')
    await sp.goto(BASE + '/exams/jee-main'); await S('hc-strip-physics').wait_for(timeout=30000)
    await S('hc-strip-physics').click(); await S('hc-tab-random').wait_for(timeout=20000)
    say(f'{size}: Physics 300 opens the Physics page with Random (10 = 24 min · 40 marks)', await txt(sp, 'hc-random-count-value') == '10' and '24 min' in await txt(sp, 'hc-random-note')
        and '40 marks' in await txt(sp, 'hc-random-note'), await txt(sp, 'hc-random-note'))
    await S('hc-random-count-plus-5').click()
    say(f'{size}: + 5 stops at the list\'s 12', await txt(sp, 'hc-random-count-value') == '12', await txt(sp, 'hc-random-count-value'))
    await S('hc-random-count-minus-5').click(); await S('hc-random-count-minus-1').click()
    if size == 'mob':
        await overflow(sp, size + ' Physics Random')
    await S('hc-random-go').click(); await S('hc-random-sheet').wait_for(timeout=10000)
    await sp.screenshot(path=f'{SS}/{size}_sheet.jpg', quality=40, type='jpeg')
    rule = await txt(sp, 'hc-random-sheet-rule')
    async with sp.expect_response(lambda r: '/high-chance/papers' in r.url and r.request.method == 'POST', timeout=20000) as resp:
        await S('hc-random-sheet-make').click()
    r = await resp.value
    sent = json.loads(r.request.post_data or '{}')
    say(f'{size}: 10 +5 -5 -1 = 6; the sheet says 24 marks, 15 min, no rank; asked as Physics 6 only', r.status == 200 and sent.get('counts') == {'Physics': 6, 'Chemistry': 0, 'Mathematics': 0}
        and '24 marks' in rule and '15 min' in rule and 'Rank nahi' in rule, (r.status, sent, rule))
    await sp.wait_for_url(re.compile(r'/sets/'), timeout=20000); await S('set-detail-page').wait_for(timeout=20000); await S('set-question-count').wait_for(timeout=20000)
    eyebrow = (await sp.locator('.eyebrow').first.inner_text()).upper()
    say(f'{size}: paper page: HIGH CHANCE MOCK, 6 Q, 15 min, 24 marks, back to High chance', 'HIGH CHANCE MOCK' in eyebrow and await txt(sp, 'set-question-count') == '6'
        and await txt(sp, 'set-duration') == '15' and await txt(sp, 'set-maximum-marks') == '24' and 'High chance' in await txt(sp, 'set-back'),
        (eyebrow, await txt(sp, 'set-question-count'), await txt(sp, 'set-duration'), await txt(sp, 'set-maximum-marks'), await txt(sp, 'set-back')))
    await sp.screenshot(path=f'{SS}/{size}_paper.jpg', quality=40, type='jpeg')
    if size == 'desk':
        await S('set-preflight-start-button').click(); await sp.wait_for_url(re.compile(r'/attempts/'), timeout=30000)
        await S('get-ready-begin').wait_for(timeout=30000)
        await sp.wait_for_function("() => { const b = document.querySelector('[data-testid=get-ready-begin]'); return !b || /Begin now/.test(b.innerText); }", timeout=30000)
        if await S('get-ready-begin').count():
            await S('get-ready-begin').click()
        await S('player-submit-button').wait_for(timeout=30000)
        body = await sp.locator('body').inner_text()
        say(f'{size}: the player opens; no key or solution on screen', SECRET not in body, body[:120])
        await S('player-submit-button').click(); await sp.wait_for_timeout(800)
        await sp.get_by_role('button', name=re.compile('Submit & see results')).click()
        await sp.wait_for_url(re.compile(r'/results|/result'), timeout=30000); await sp.wait_for_timeout(2500)
        body = ' '.join((await sp.locator('body').inner_text()).split())
        say(f'{size}: handed in: marks shown at once ("Your score 0 / 24")', 'Your score 0 / 24' in body and '/results/' in sp.url, (sp.url, body[:300]))
        await sp.screenshot(path=f'{SS}/{size}_result.jpg', quality=40, type='jpeg')
        await S('result-view-rank').click(); await S('result-choice-no-rank').wait_for(timeout=15000)
        say(f'{size}: the Rank view says "Is test par Rank nahi banta" (High chance mock)', 'High chance mock' in await txt(sp, 'result-choice-no-rank'), await txt(sp, 'result-choice-no-rank'))
    await sp.goto(BASE + '/high-chance?subject=physics'); await S('hc-tab-pick').wait_for(timeout=20000)
    await S('hc-tab-pick').click(); await S('hc-pick').wait_for(timeout=20000)
    cards = sp.locator('.hc-pick .ch-q')
    await cards.first.wait_for(timeout=20000)
    body = await txt(sp, 'hc-pick')
    say(f'{size}: "Sawaal khud chuno": the list under its chapters, never options or solutions', await cards.count() >= 11 and 'TEST KINEMATICS' in body
        and SECRET not in body and 'One' not in body and 'Three' not in body, (await cards.count(), body[:160]))
    await cards.nth(0).click(); await cards.nth(2).click()
    say(f'{size}: two ticked: "2 / 75 sawaal"', '2 / 75' in await txt(sp, 'hc-pick-bar-count'), await txt(sp, 'hc-pick-bar-count'))
    await sp.screenshot(path=f'{SS}/{size}_pick.jpg', quality=40, type='jpeg')
    if size == 'mob':
        await overflow(sp, size + ' Physics pick list')
    await S('hc-pick-bar-go').click(); await S('hc-pick-sheet').wait_for(timeout=10000)
    async with sp.expect_response(lambda r: '/high-chance/papers' in r.url and r.request.method == 'POST', timeout=20000) as resp:
        await S('hc-pick-sheet-make').click()
    r = await resp.value
    sent = json.loads(r.request.post_data or '{}')
    say(f'{size}: pick: asked with mode pick, Physics, 2 ids; made', r.status == 200 and sent.get('mode') == 'pick' and sent.get('subject') == 'Physics' and len(sent.get('question_ids') or []) == 2,
        (r.status, sent))
    await sp.wait_for_url(re.compile(r'/sets/'), timeout=20000); await S('set-question-count').wait_for(timeout=20000)
    say(f'{size}: pick paper page: 2 Q, 5 min', await txt(sp, 'set-question-count') == '2' and await txt(sp, 'set-duration') == '5')
    if not all_open:
        await sp.goto(BASE + '/high-chance?subject=mathematics'); await S('hc-subject-closed').wait_for(timeout=20000)
        say(f'{size}: a closed subject\'s page says "Jald aa raha hai"', 'Jald aa raha hai' in await txt(sp, 'hc-subject-closed'))


async def walk(pw, size):
    obr, op, obad, ologs = await open_as(pw, 'owner', size)
    sbr, sp, sbad, slogs = await open_as(pw, 'student', size)
    try:
        await owner_walk(op, size, 'chemistry' if size == 'desk' else 'mathematics')
        await student_walk(sp, size, size == 'mob')
    except Exception as e:
        say(f'{size}: walk', False, repr(e)[:500])
        await sp.screenshot(path=f'{SS}/{size}_err_student.jpg', quality=40, type='jpeg'); await op.screenshot(path=f'{SS}/{size}_err_owner.jpg', quality=40, type='jpeg')
    finally:
        both = [b for b in sbad + obad if '/dream' not in b[1] and '/mission' not in b[1] and '/app/' not in b[1] and '/collect/' not in b[1]]
        print('   failed calls:', both[:8], '| console:', [l for l in slogs + ologs if 'dream' not in l and '503' not in l][:4], flush=True)
        say(f'{size}: no failed High chance call and no server error', not [b for b in both if b[0] >= 500 or 'high-chance' in b[1]], both[:6])
        await obr.close(); await sbr.close()


async def main():
    sizes = [s for s in ('desk', 'mob') if s in sys.argv] or ['desk', 'mob']
    async with async_playwright() as pw:
        for size in sizes:
            await walk(pw, size)
    ok = sum(1 for r in RESULT if r[1])
    print('TOTAL', len(RESULT), 'PASS', ok, 'FAIL', len(RESULT) - ok)

asyncio.run(main())
