"""TEST-ONLY (T1 iteration 377, Phase 24): independent walk through the disposable NEET bridge (routing from p22_walk.py).
Checks: set paper line, 340 tab switching shows only current part, tab colours light/dark, result split numbers + Biology sum,
/score-200/:series coming soon, Choice/High chance counts, owner openapi counts. Prints JSON; pictures -> /root/p2/t1p24_*.jpg."""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin, text, SIDE  # noqa: E402
from p24_walk import api, unwrap  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

BAD = re.compile(r'\b(JEE|BITSAT|COMEDK|Mathematics|Maths)\b')
VIS = 'es => es.filter(e => getComputedStyle(e).display !== "none").map(e => e.dataset.testid.replace("player-nav-part-", ""))'
TONE = "s => getComputedStyle(document.querySelector(s)).borderBottomColor"


async def start(pg, sid, tag):
    await api(pg, f'/api/sets/{sid}/preflight', {}, 'POST')
    r = await api(pg, f'/api/sets/{sid}/start', {'start_key': f't1p24-{tag}-' + os.urandom(4).hex(), 'device_checked': True}, 'POST')
    aid = unwrap(r).get('id')
    await pg.goto(BASE + f'/attempts/{aid}', wait_until='networkidle')
    if await pg.locator('[data-testid=get-ready-begin]').count():
        await pg.wait_for_selector('[data-testid=get-ready-begin]:not([disabled])', timeout=30000); await pg.click('[data-testid=get-ready-begin]')
    await pg.wait_for_selector('[data-testid=player-subject-tabs]', timeout=30000)
    return aid


async def small(pw, width, dark, out, sid, who):
    br, ctx, pg = await context(pw, width, dark)
    tag = f"{width}_{'dark' if dark else 'light'}"
    r = {'login': await signin(pg, '/api/auth/phone', {'phone': B['phones'][who], 'pin': B['pin']})}
    await pg.goto(BASE + f'/sets/{sid}', wait_until='networkidle'); await pg.wait_for_timeout(600)
    r['paper_line'] = await pg.inner_text('[data-testid=set-paper-line]') if await pg.locator('[data-testid=set-paper-line]').count() else None
    await start(pg, sid, tag)
    r['tabs'] = await pg.eval_on_selector_all('[data-testid=player-subject-tabs] button', 'es => es.map(e => e.innerText.replace(/\\n/g, " "))')
    r['tone'] = {s: await pg.evaluate(TONE, f'[data-testid=player-subject-tab-{s}]') for s in ('physics', 'chemistry', 'botany', 'zoology')}
    r['parts_start'] = await pg.eval_on_selector_all('[data-testid^=player-nav-part-]', VIS)
    steps = []
    for s in ('chemistry', 'botany', 'zoology', 'physics'):
        await pg.click(f'[data-testid=player-subject-tab-{s}]'); await pg.wait_for_timeout(250)
        steps.append({'tab': s, 'heading': await pg.inner_text('[data-testid=player-question-heading]'),
                      'pressed': await pg.get_attribute(f'[data-testid=player-subject-tab-{s}]', 'aria-pressed'),
                      'visible': await pg.eval_on_selector_all('[data-testid^=player-nav-part-]', VIS),
                      'visible_buttons': await pg.eval_on_selector_all('[data-testid^=player-question-nav-]', 'es => es.filter(e => e.offsetParent).length')})
        if s == 'zoology':
            await pg.screenshot(path=f'/root/p2/t1p24_player_{tag}_zoo.jpg', quality=40, type='jpeg')
    r['steps'] = steps
    r['tab_overflow'] = await pg.evaluate("(() => { const e = document.querySelector('[data-testid=player-subject-tabs]'); return [e.scrollWidth, e.clientWidth]; })()")
    r['sideways'] = await pg.evaluate(SIDE)
    r['errors'] = pg.errs
    out['small_' + tag] = r
    await br.close()


async def big(pw, out, sid, who, dark=False):
    br, ctx, pg = await context(pw, 1440, dark)
    tag = 'dark' if dark else 'light'
    r = {'login': await signin(pg, '/api/auth/phone', {'phone': B['phones'][who], 'pin': B['pin']})}
    aid = await start(pg, sid, 'big' + tag)
    r['palette_render'] = await pg.evaluate('window.__paletteRender')
    r['visible'] = await pg.eval_on_selector_all('[data-testid^=player-nav-part-]', VIS)
    r['tone'] = {s: await pg.evaluate(TONE, f'[data-testid=player-subject-tab-{s}]') for s in ('physics', 'chemistry', 'botany', 'zoology')}
    # keyboard: ArrowLeft from Q46 back to Q45 (Physics)
    await pg.click('[data-testid=player-question-nav-46]'); await pg.click('[data-testid=player-question-heading]')
    await pg.keyboard.press('ArrowLeft'); await pg.wait_for_timeout(300)
    r['arrow_left_from_46'] = [await pg.inner_text('[data-testid=player-question-heading]'), await pg.get_attribute('[data-testid=player-subject-tab-physics]', 'aria-pressed')]
    # answer via the UI: Q1 click A, then tab counter
    await pg.click('[data-testid=player-question-nav-1]'); await pg.wait_for_timeout(200)
    await pg.get_by_test_id('player-option-A').locator('xpath=..').click(); await pg.wait_for_timeout(1200)
    r['physics_tab_after_answer'] = await pg.inner_text('[data-testid=player-subject-tab-physics]')
    a = unwrap(await api(pg, f'/api/attempts/{aid}'))
    qs = a.get('questions', [])
    r['subjects_seq'] = [(k, sum(1 for q in qs if q.get('subject') == k)) for k in ('Physics', 'Chemistry', 'Botany', 'Zoology')]
    for i, q in enumerate(qs[:180]):
        if i % 5 == 0 and i:
            await api(pg, f"/api/attempts/{aid}/answers/{q['id']}", {'value': 'ABCD'[i % 4], 'revision': 1, 'request_id': os.urandom(8).hex()}, 'PUT')
    await api(pg, f'/api/attempts/{aid}/submit', {'manual': True}, 'POST')
    res = {}
    for _ in range(40):
        res = unwrap(await api(pg, f'/api/attempts/{aid}/results')) or {}
        if res.get('summary'):
            break
        await pg.wait_for_timeout(300)
    summ = res.get('summary') or {}
    r['api_summary'] = {k: summ.get(k) for k in ('score', 'maximum', 'max_score', 'total')}
    r['api_subjects'] = summ.get('subjects') or summ.get('by_subject')
    await pg.goto(BASE + f'/results/{aid}', wait_until='networkidle')
    try:
        await pg.wait_for_selector('[data-testid=results-subject-split]', timeout=30000)
        r['split_rows'] = {s: await pg.inner_text(f'[data-testid=results-subject-{s}]') for s in ('physics', 'chemistry', 'botany', 'zoology', 'biology-total')}
        r['split_order'] = await pg.eval_on_selector_all('[data-testid=results-subject-split] > div', 'es => es.map(e => e.dataset.testid)')
        r['has_720'] = '/ 720' in await text(pg, 'body')
        r['result_bad'] = sorted(set(BAD.findall(await text(pg, 'body'))))
        r['result_side'] = await pg.evaluate(SIDE)
        await pg.locator('[data-testid=results-subject-split]').scroll_into_view_if_needed()
        await pg.screenshot(path=f'/root/p2/t1p24_result_{tag}.jpg', quality=40, type='jpeg')
    except Exception as e:  # noqa: BLE001
        r['result_fail'] = str(e)[:200]
    for v in ('analysis', 'solutions'):
        await pg.goto(BASE + f'/results/{aid}?view={v}', wait_until='networkidle'); await pg.wait_for_timeout(2500)
        t = await text(pg, 'body')
        r['view_' + v] = {'bad': sorted(set(BAD.findall(t))), 'side': await pg.evaluate(SIDE),
                          'order': sorted([(t.find(x), x) for x in ('Physics', 'Chemistry', 'Botany', 'Zoology') if x in t]),
                          'sol_tabs': await pg.eval_on_selector_all('.solution-subject-tabs [role=tab], .solution-subject-tabs button', 'es => es.map(e => e.innerText.replace(/\\n/g, " "))')}
        await pg.screenshot(path=f'/root/p2/t1p24_view_{v}_{tag}.jpg', quality=40, type='jpeg')
    for path in ('/choice', '/high-chance', '/score-200', '/score-200/neet-series-x', '/misfire', '/profile'):
        await pg.goto(BASE + path, wait_until='networkidle'); await pg.wait_for_timeout(900)
        t = await text(pg, 'body')
        r[path] = {'bad': sorted(set(BAD.findall(t))), 'side': await pg.evaluate(SIDE), 'has180': '180' in t, 'has45': '45' in t,
                   'coming': await pg.locator('[data-testid=score-coming-soon]').count(),
                   'subjects': [s for s in ('Physics', 'Chemistry', 'Botany', 'Zoology') if s in t], 'snip': t[:300].replace('\n', ' | ')}
        await pg.screenshot(path=f"/root/p2/t1p24_{path.strip('/').replace('/', '_')}_{tag}.jpg", quality=40, type='jpeg')
    if not dark:
        await pg.goto(BASE + '/score-200', wait_until='networkidle'); await pg.click('[data-testid=score-coming-soon-back]'); await pg.wait_for_timeout(800)
        r['coming_back_url'] = pg.url.replace(BASE, '')
    r['errors'] = pg.errs
    out['big_' + tag] = r
    await br.close()


async def owner(pw, out, dark=False):
    br, ctx, pg = await context(pw, 1440, dark)
    r = {'login': await signin(pg, '/api/auth/login', B['owner'])}
    oa = await pg.evaluate("fetch('/api/openapi.json', {credentials: 'include'}).then(async r => { const j = await r.json(); const p = j.paths || {}; return [r.status, Object.keys(p).length, Object.values(p).reduce((n, v) => n + Object.keys(v).filter(k => ['get','post','put','patch','delete'].includes(k)).length, 0)]; })")
    r['openapi'] = oa
    for path, sel in (('/super-admin/levels', 'levels-coming-soon'), ('/super-admin/score-200', 'score-admin-coming-soon')):
        await pg.goto(BASE + path, wait_until='networkidle'); await pg.wait_for_timeout(500)
        r[path] = [await pg.locator(f'[data-testid={sel}]').count(), (await text(pg))[:200].replace('\n', ' | ')]
        await pg.screenshot(path=f"/root/p2/t1p24_owner_{path.split('/')[-1]}_{'dark' if dark else 'light'}.jpg", quality=40, type='jpeg')
    await pg.goto(BASE + '/super-admin/exam/neet-ug/neet-ug:pyq', wait_until='networkidle'); await pg.wait_for_selector('[data-testid=master-type-title]', timeout=20000)
    await pg.wait_for_timeout(500)
    r['pyq_list'] = re.findall(r'[^\n]*20\d\d[^\n]*', await text(pg))[:12]
    await pg.click('[data-testid=type-write]'); await pg.wait_for_timeout(300)
    for y in ('2023', '2024', '2025', '2026', '20'):
        await pg.fill('[data-testid=write-year]', y); await pg.wait_for_timeout(200)
        w = pg.locator('[data-testid=write-year-warning]')
        r['write_' + y] = (await w.get_attribute('data-state'), await w.inner_text()) if await w.count() else None
    r['write_create_enabled_2025'] = None
    await pg.fill('[data-testid=write-year]', '2025'); await pg.wait_for_timeout(200)
    r['write_create_enabled_2025'] = await pg.is_enabled('[data-testid=write-create]')
    await pg.screenshot(path=f"/root/p2/t1p24_owner_pyq_{'dark' if dark else 'light'}.jpg", quality=40, type='jpeg')
    await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
    if await pg.locator('[data-testid=type-upload]').count():
        await pg.click('[data-testid=type-upload]'); await pg.wait_for_timeout(400)
        for y in ('2025', '2022'):
            await pg.fill('[data-testid=upload-year]', y); await pg.wait_for_timeout(200)
            w = pg.locator('[data-testid=upload-year-warning]')
            r['upload_' + y] = (await w.get_attribute('data-state'), await w.inner_text()) if await w.count() else None
    r['errors'] = pg.errs
    out['owner_' + ('dark' if dark else 'light')] = r
    await br.close()


async def main():
    out = {}
    sid = B.get('n180')
    async with async_playwright() as pw:
        for fn, args in ((owner, (out,)), (owner, (out, True)), (small, (340, False, out, sid, 0)), (small, (340, True, out, sid, 1)),
                         (small, (390, False, out, sid, 2)), (big, (out, sid, 3)), (big, (out, sid, 4, True))):
            try:
                await fn(pw, *args)
            except Exception as e:  # noqa: BLE001
                out[f'fail_{fn.__name__}_{len(out)}'] = str(e)[:300]
    print(json.dumps(out, indent=1, ensure_ascii=False))


asyncio.run(main())
