"""TEST-ONLY walk: Run Your Institute pocket 8b (questions from a PDF) in real browsers against tests/institute_bridge.py.
Owner: uploads two typed PDFs to the Drive, reads one into a paper (4 questions, cut pictures, keys), reads one with a missing key
(marked, giving blocked), fixes it, gives the first as a DPP. Student: plays the cut pictures and scores 16 / 16. Phones: 340 px and Android."""
import asyncio, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, owner_login, shot  # noqa: E402
from ui_institute_p2 import toast  # noqa: E402
from ui_institute_p4 import sign_in_as  # noqa: E402
from ui_institute_p7 import CHUNK, PARTS, STATE, item_id, open_dev, owner_setup, student_joins, teacher_claims  # noqa: E402
import hashlib  # noqa: E402
import institute_p8b_kit as PK  # noqa: E402

PDIR = Path('/root/p2/pdfwalk'); PDIR.mkdir(parents=True, exist_ok=True)
(PDIR / 'DPP 5.pdf').write_bytes(PK.paper())
(PDIR / 'DPP 6.pdf').write_bytes(PK.paper(key=[k for k in PK.KEY if k[0] != 2]))
for _n in ('DPP 5.pdf', 'DPP 6.pdf'):   # p7's browser re-sends Drive parts it knows byte-for-byte
    _raw = (PDIR / _n).read_bytes()
    for _i in range(0, len(_raw), CHUNK):
        PARTS[hashlib.sha256(_raw[_i:_i + CHUNK]).hexdigest()] = (_n, _i // CHUNK, _raw[_i:_i + CHUNK])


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


async def owner_pdf(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}/drive", wait_until='domcontentloaded')
        await page.get_by_test_id('drive-page').wait_for(timeout=20000)
        await page.get_by_test_id('dv-file-input').set_input_files([str(PDIR / 'DPP 5.pdf'), str(PDIR / 'DPP 6.pdf')])
        for n in ('DPP 5.pdf', 'DPP 6.pdf'):
            await page.get_by_test_id('dv-up-' + n).get_by_text('In the Drive').wait_for(timeout=60000)
        STATE['f5'], STATE['f6'] = await item_id(page, 'DPP 5.pdf'), await item_id(page, 'DPP 6.pdf')
        STATE['pid'] = await new_paper(page, 'PDF DPP 5')
        await page.get_by_test_id('pp-pdf-toggle').click(); await page.get_by_test_id('pp-pdf').wait_for(timeout=10000)
        say('PDF panel opens: free machine explained, nothing read yet', 'for free' in await page.get_by_test_id('pp-pdf').inner_text()
            and await page.get_by_test_id('pp-pdf-status').count() == 0)
        await page.get_by_test_id('pp-pdf-apart').click()
        say('separate key / solutions pickers appear on the switch', await page.get_by_test_id('pp-pdf-key-pick').count() == 1 and await page.get_by_test_id('pp-pdf-sol-pick').count() == 1)
        await page.get_by_test_id('pp-pdf-apart').click()
        await page.get_by_test_id('pp-pdf-guide-open').click()
        await page.wait_for_function("() => ['pp-pdf-guide-page1','pp-pdf-guide-page2'].every(t => { const i = document.querySelector(`[data-testid=${t}]`); return i && i.complete && i.naturalWidth > 0; })", timeout=15000)
        say('PDF guide: rules, both sample pages show, sample PDF to download', 'Answer Key' in await page.get_by_test_id('pp-pdf-guide-rules').inner_text()
            and await page.get_by_test_id('pp-pdf-sample').get_attribute('href') == '/downloads/institute-sample-dpp.pdf')
        await shot(page, 'p8b_00_guide')
        await page.get_by_test_id('pp-pdf-guide-open').click()
        await page.get_by_test_id('pp-pdf-toggle').click()
        await read_into(page, STATE['f5'])
        await toast(page, '4 questions added from the PDF.')
        await page.get_by_test_id('pp-question-4').wait_for(timeout=15000)
        say('read done: 4 questions in the list, panel closed', await page.get_by_test_id('pp-pdf').count() == 0)
        await page.get_by_test_id('pp-question-1').click(); await page.get_by_test_id('pp-pdf-question').wait_for(timeout=10000)
        await page.locator('[data-testid="pp-pdf-pictures"] img').first.wait_for(timeout=20000)
        say('Q1: its cut picture shows', await page.locator('[data-testid="pp-pdf-pictures"] img').count() == 1)
        say('Q1: cut into the question and 4 options', '4 option pictures' in await page.get_by_test_id('pp-pdf-cut').inner_text())
        say('Q1: key B picked, nothing to fix', await page.get_by_test_id('pp-pdf-answer-B').get_attribute('aria-pressed') == 'true'
            and await page.get_by_test_id('pp-pdf-flag').count() == 0)
        await shot(page, 'p8b_02_question')
        await page.get_by_test_id('pp-question-4').click(); await page.wait_for_timeout(500)
        say('Q4: numerical, answer 60', await page.get_by_test_id('pp-pdf-answer-input').input_value() == '60'
            and await page.get_by_test_id('pp-pdf-type-mcq').is_disabled())
        await page.get_by_test_id('pp-give').click(); await page.get_by_test_id('wk-give-dialog').wait_for(timeout=10000)
        await page.get_by_test_id('wk-batch-' + STATE['bid']).click()
        await page.get_by_test_id('wk-give-save').click(); await toast(page, 'DPP given to Morning.')
        STATE['p6'] = await new_paper(page, 'PDF DPP 6')
        await read_into(page, STATE['f6'])
        await toast(page, '1 marked to fix.')
        await page.get_by_test_id('pp-question-2').wait_for(timeout=15000)
        say('missing key: giving is blocked, the reason shows', await page.get_by_test_id('pp-give').is_disabled() and await page.get_by_test_id('pp-problems').count() == 1)
        await page.get_by_test_id('pp-question-2').click(); await page.get_by_test_id('pp-pdf-flag').wait_for(timeout=10000)
        say('Q2 marked: no answer key found', 'No answer key' in await page.get_by_test_id('pp-pdf-flag').inner_text())
        await shot(page, 'p8b_03_flagged')
        await page.get_by_test_id('pp-pdf-answer-B').click(); await page.get_by_test_id('pp-pdf-save').click()
        await toast(page, 'Question 2 checked.')
        await page.wait_for_timeout(800)
        say('fixed: paper can be given', not await page.get_by_test_id('pp-give').is_disabled() and await page.get_by_test_id('pp-problems').count() == 0)
        K.no_errors(page, 'owner pdf')
    finally:
        await br.close()


async def student_plays(page):
    await page.goto(f"{BASE}/institute/{STATE['iid']}/work", wait_until='domcontentloaded')
    await page.get_by_test_id('wk-list').wait_for(timeout=20000)
    el = page.locator('[data-testid^="wk-item-"]', has_text='PDF DPP 5').first
    await el.wait_for(timeout=20000)
    rid = (await el.get_attribute('data-testid'))[len('wk-item-'):]
    await page.get_by_test_id('wk-start-' + rid).click(); await page.get_by_test_id('confirm-accept').click()
    await page.wait_for_url(re.compile(r'/attempts/'), timeout=30000)
    await page.get_by_test_id('get-ready-begin').wait_for(timeout=45000)
    await page.wait_for_function("() => { const b = document.querySelector('[data-testid=get-ready-begin]'); return b && !b.disabled; }", timeout=90000)
    await page.get_by_test_id('get-ready-begin').click()
    await page.get_by_test_id('player-piece-stem').wait_for(timeout=30000)
    say('player shows the cut question picture', True)
    await shot(page, 'p8b_04_player')
    say('player: no report-wrong button on an institute PDF paper', await page.locator('[data-testid^="attempt-report-"]').count() == 0)
    for i, v in enumerate(['B', 'B', 'C', '60']):
        if await page.get_by_test_id('player-numerical-input').count():
            await page.get_by_test_id('player-numerical-input').fill(v)
        else:
            await page.get_by_test_id('player-option-' + v).click()
        await page.wait_for_timeout(400)
        if i < 3:
            await page.get_by_test_id('player-next').click(); await page.wait_for_timeout(400)
    await page.wait_for_timeout(1500)
    await page.get_by_test_id('player-submit-button').click(); await page.wait_for_timeout(600)
    await page.get_by_role('button', name=re.compile('Submit & see results')).click()
    await page.wait_for_url(re.compile(r'/results/'), timeout=30000); await page.wait_for_timeout(2500)
    body = ' '.join((await page.locator('body').inner_text()).split())
    say('PDF DPP: full result, 16 / 16', 'Your score 16 / 16' in body, body[:300])
    K.no_errors(page, 'student pdf play')


async def phone(pw, dev):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}/papers?paper={STATE['p6']}", wait_until='domcontentloaded')
        await page.get_by_test_id('pp-editor').wait_for(timeout=20000)
        await page.get_by_test_id('pp-question-1').click(); await page.locator('[data-testid="pp-pdf-pictures"] img').first.wait_for(timeout=20000)
        await page.wait_for_timeout(500)
        await no_sideways(page, f'{dev} pdf question'); await shot(page, f'{dev}_pdf_question')
        await page.get_by_test_id('pp-pdf-toggle').click(); await page.get_by_test_id('pp-pdf').wait_for(timeout=10000)
        await page.get_by_test_id('pp-pdf-status').wait_for(timeout=10000)
        if dev == 'chromium_340':
            say('no AI pages: plain line, no AI switch', await page.get_by_test_id('pp-pdf-ai').count() == 0
                and 'no AI pages' in await page.get_by_test_id('pp-pdf-ai-none').inner_text())
        else:
            say('AI pages given: the AI switch shows 2 of 2 left', '2 of 2 left this month' in await page.get_by_test_id('pp-pdf-ai').inner_text())
            await page.get_by_test_id('pp-pdf-ai').scroll_into_view_if_needed()
        await no_sideways(page, f'{dev} pdf panel'); await shot(page, f'{dev}_pdf_panel')
        K.no_errors(page, f'{dev} pdf')
    finally:
        await br.close()


async def super_limit(pw):
    br, ctx, page = await K.open_dev(pw, 'laptop')
    try:
        await owner_login(page)
        await page.goto(BASE + '/super-admin/institutes', wait_until='domcontentloaded')
        await page.get_by_test_id('institute-limits-' + STATE['iid']).click()
        await page.get_by_test_id('institute-limits-dialog').wait_for(timeout=10000)
        await page.get_by_test_id('institute-limit-ai').fill('2')
        await page.get_by_test_id('institute-limits-save').click(); await page.wait_for_timeout(1200)
        say('Super Admin gives this institute 2 AI pages a month', await page.get_by_test_id('institute-limits-dialog').count() == 0)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        await owner_setup(pw)
        await sign_in_as(pw, B['phones'][1], teacher_claims)
        await sign_in_as(pw, B['phones'][2], student_joins)
        await owner_pdf(pw)
        await sign_in_as(pw, B['phones'][2], student_plays)
        await phone(pw, 'chromium_340')
        await super_limit(pw)
        await phone(pw, 'android_phone')
    K.total()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
