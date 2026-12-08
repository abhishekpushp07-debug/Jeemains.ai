"""TEST-ONLY (T1, 8 Dec 2026): Results page solutions say "Auto-generated", never "AI", on laptop / 390 px / 340 px, no clipped text.
Needs tests/t1_noai_results_bridge.py running (BRIDGE_OUT, BRIDGE_PORT). Run: BRIDGE_OUT=/tmp/t1noai BRIDGE_PORT=8790 python tests/t1_ui_noai_results.py"""
import asyncio
import json
import os
import re

from playwright.async_api import async_playwright

import signin_walk_kit as K
from signin_walk_kit import BASE, B, no_errors, open_dev, say, sign_in, total
from ui_no_ai_words1208 import SEEN, found

K.DEVICES['chrome_340'] = ('chromium', 340, 740, K.PHONE, True)
OUT = os.environ['BRIDGE_OUT']
R = json.load(open(OUT + '/results.json'))['body']
QS = {q['number']: q for q in R['questions']}
AID = B['attempt']
SHOT = '/app/.screenshots/t1_noai/'
os.makedirs(SHOT, exist_ok=True)
FINE = 'Auto-generated study explanation. It can make mistakes; the supplied key and your score are never changed by it.'
CLIP = """sel => { const root = document.querySelector(sel); if (!root) return ['missing ' + sel]; const out = [];
  const doc = document.documentElement; if (doc.scrollWidth > doc.clientWidth + 1) out.push('page scrolls sideways ' + doc.scrollWidth + '>' + doc.clientWidth);
  const rb = root.getBoundingClientRect();
  root.querySelectorAll('*').forEach(e => { const r = e.getBoundingClientRect(); if (!r.width || !r.height) return;
    const cs = getComputedStyle(e); if (cs.position === 'fixed') return;
    if (r.right > rb.right + 1 || r.left < rb.left - 1) out.push('outside ' + e.tagName + '.' + e.className + ' ' + (e.innerText || '').slice(0, 40));
    if (['hidden', 'clip'].includes(cs.overflowX) && e.scrollWidth > e.clientWidth + 1 && e.children.length === 0) out.push('clipped ' + e.tagName + ' ' + (e.innerText || '').slice(0, 40)); });
  const badge = root.querySelector('.ai-badge, .ai-solution-head h3'); return out.slice(0, 6); }"""
OVERLAP = """sel => { const h = document.querySelector(sel); if (!h) return []; const kids = [...h.children].map(e => e.getBoundingClientRect());
  const out = []; for (let i = 0; i < kids.length; i++) for (let j = i + 1; j < kids.length; j++) { const a = kids[i], b = kids[j];
  if (a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1) out.push(i + 'x' + j); } return out; }"""


async def open_q(page, n):
    q = QS[n]
    await page.goto(f"{BASE}/results/{AID}?view=solutions&question={q['id']}&subject={q['subject']}", wait_until='domcontentloaded')
    await page.get_by_test_id(f'solution-content-{n}').wait_for(timeout=45000)
    await page.wait_for_timeout(1500)
    return page.get_by_test_id(f'solution-content-{n}')


async def main():
    async with async_playwright() as pw:
        for name in ('laptop', 'android_phone', 'chrome_340'):
            br, ctx, page = await open_dev(pw, name)
            await sign_in(page)
            # Analysis (default view): Overview kicker + whole page words
            await page.goto(f'{BASE}/results/{AID}', wait_until='domcontentloaded')
            await page.wait_for_timeout(6000)
            body = await page.inner_text('body')
            say(f'{name} results analysis: Overview kicker says KOI ANDAZA NAHI', 'SIRF AAPKE DATA SE · KOI ANDAZA NAHI' in body.upper().replace('\n', ' '), body[:300])
            hit = found(await page.evaluate(SEEN))
            say(f'{name} results analysis view: no "AI" word', not hit, hit[:4])
            await page.screenshot(path=f'{SHOT}{name}_analysis.png', quality=40, type='jpeg')
            # Q1 ready
            sec = await open_q(page, 1)
            badge = page.get_by_test_id('ai-solution-badge-1')
            say(f'{name} Q1 badge "Auto-generated"', await badge.count() and (await badge.inner_text()).strip() == 'Auto-generated', await badge.count())
            t = await sec.inner_text()
            say(f'{name} Q1 fine print exact', FINE in t, t[-300:])
            nw = page.get_by_test_id('no-worked-solution-1')
            say(f'{name} Q1 key-only line says auto-generated solution shown below', 'An auto-generated step-by-step solution is shown below.' in (await nw.inner_text() if await nw.count() else ''), '')
            notice = page.get_by_test_id('results-answer-keys-only-disclosure')
            ntext = await notice.inner_text() if await notice.count() else ''
            say(f'{name} answer-keys-only notice says "Saved owner or auto-generated explanations"', 'Saved owner or auto-generated explanations' in ntext, ntext)
            hit = found(await page.evaluate(SEEN))
            say(f'{name} Q1 solutions page: no "AI" word', not hit, hit[:4])
            clip = await page.evaluate(CLIP, '[data-testid="ai-solution-1"]')
            say(f'{name} Q1 solution: nothing cut off / outside', not clip, clip)
            ov = await page.evaluate(OVERLAP, '.ai-solution-head')
            say(f'{name} Q1 solution header: badge / title / difficulty do not overlap', not ov, ov)
            await page.get_by_test_id('ai-solution-1').scroll_into_view_if_needed()
            await page.screenshot(path=f'{SHOT}{name}_q1.png', quality=40, type='jpeg')
            # Q11 under review
            await open_q(page, 11)
            p = page.get_by_test_id('ai-solution-pending-11')
            pt = await p.inner_text() if await p.count() else ''
            say(f'{name} Q11 under review text', 'The auto-generated solution for this question is being double-checked' in pt, pt)
            hit = found(await page.evaluate(SEEN))
            say(f'{name} Q11 page: no "AI" word', not hit, hit[:4])
            clip = await page.evaluate(CLIP, '[data-testid="solution-content-11"]')
            say(f'{name} Q11: nothing cut off', not clip, clip)
            await p.scroll_into_view_if_needed()
            await page.screenshot(path=f'{SHOT}{name}_q11.png', quality=40, type='jpeg')
            # Q13 none saved
            await open_q(page, 13)
            p = page.get_by_test_id('ai-solution-pending-13')
            pt = await p.inner_text() if await p.count() else ''
            say(f'{name} Q13 none-saved text', 'No saved auto-generated solution is available for this question' in pt, pt)
            nw = page.get_by_test_id('no-worked-solution-13')
            say(f'{name} Q13 key-only line (no worked solution)', 'No worked solution was supplied' in (await nw.inner_text() if await nw.count() else ''))
            hit = found(await page.evaluate(SEEN))
            say(f'{name} Q13 page: no "AI" word', not hit, hit[:4])
            await p.scroll_into_view_if_needed()
            await page.screenshot(path=f'{SHOT}{name}_q13.png', quality=40, type='jpeg')
            # Q14 key_wrong: ready with owner flag
            await open_q(page, 14)
            say(f'{name} Q14 (owner flagged key) badge Auto-generated + flag', await page.get_by_test_id('ai-solution-badge-14').count() == 1 and await page.get_by_test_id('ai-solution-flag-14').count() == 1)
            hit = found(await page.evaluate(SEEN))
            say(f'{name} Q14 page: no "AI" word', not hit, hit[:4])
            clip = await page.evaluate(CLIP, '[data-testid="ai-solution-14"]')
            say(f'{name} Q14: nothing cut off', not clip, clip)
            await page.get_by_test_id('ai-solution-14').scroll_into_view_if_needed()
            await page.screenshot(path=f'{SHOT}{name}_q14.png', quality=40, type='jpeg')
            # other result tabs
            for v in ('progress', 'accuracy', 'rank'):
                await page.goto(f'{BASE}/results/{AID}?view={v}', wait_until='domcontentloaded')
                await page.wait_for_timeout(3500)
                hit = found(await page.evaluate(SEEN))
                say(f'{name} results {v} view: no "AI" word', not hit, hit[:4])
            no_errors(page, name)
            await br.close()
    total()


if __name__ == '__main__':
    asyncio.run(main())
