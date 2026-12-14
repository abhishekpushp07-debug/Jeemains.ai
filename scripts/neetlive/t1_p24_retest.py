"""TEST-ONLY (T1 iteration 378, Phase 24 retest of iteration 377): Choice closed card + open state on NEET (owner opens Choice),
Choice requests use neet-ug, Super Admin Choice words, solution tab colours, player subject badge + current tab + 340 strip padding,
'Score 650' in admin nav and My Tests chip, quick regression. Prints JSON; pictures -> /root/p2/t1r_*.jpg."""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin, text, SIDE  # noqa: E402
from p24_walk import api, unwrap, words  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

BAD = re.compile(r'\b(JEE|BITSAT|COMEDK|Mathematics|Maths)\b')
SUBJ = ('physics', 'chemistry', 'botany', 'zoology')
CS = "([s, p]) => { const e = document.querySelector(s); if (!e) return null; const c = getComputedStyle(e); return p.map(k => k.startsWith('--') ? c.getPropertyValue(k).trim() : c[k]); }"


def watch(pg, bag):
    pg.on('request', lambda r: bag.append([r.method, r.url.replace(BASE, ''), (r.post_data or '')[:160]]) if '/choice' in r.url and '/api/' in r.url else None)


async def start(pg, sid, tag):
    await api(pg, f'/api/sets/{sid}/preflight', {}, 'POST')
    r = await api(pg, f'/api/sets/{sid}/start', {'start_key': f't1r-{tag}-' + os.urandom(4).hex(), 'device_checked': True}, 'POST')
    aid = unwrap(r).get('id')
    await pg.goto(BASE + f'/attempts/{aid}', wait_until='networkidle')
    if await pg.locator('[data-testid=get-ready-begin]').count():
        await pg.wait_for_selector('[data-testid=get-ready-begin]:not([disabled])', timeout=30000); await pg.click('[data-testid=get-ready-begin]')
    await pg.wait_for_selector('[data-testid=player-subject-tabs]', timeout=30000)
    return aid


async def closed(pw, out):
    br, ctx, pg = await context(pw, 390)
    r = {'login': await signin(pg, '/api/auth/phone', {'phone': B['phones'][0], 'pin': B['pin']})}
    reqs = []; watch(pg, reqs)
    await pg.goto(BASE + '/choice', wait_until='networkidle'); await pg.wait_for_timeout(800)
    r['closed'] = await pg.locator('[data-testid=choice-closed]').count()
    if r['closed']:
        r['text'] = await pg.inner_text('[data-testid=choice-closed]')
        r['href'] = await pg.get_attribute('[data-testid=choice-closed-chapters]', 'href')
    r['words_nofooter'] = await words(pg)
    r['words_all'] = sorted(set(BAD.findall(await text(pg, 'body'))))
    await pg.screenshot(path='/root/p2/t1r_choice_closed.jpg', quality=40, type='jpeg')
    if r['closed']:
        await pg.click('[data-testid=choice-closed-chapters]'); await pg.wait_for_timeout(1500)
        r['after_click'] = pg.url.replace(BASE, ''); r['after_words'] = await words(pg)
        r['after_snip'] = (await text(pg))[:200].replace('\n', ' | ')
    r['reqs'] = reqs; r['errors'] = pg.errs
    out['choice_closed'] = r
    await br.close()


async def owner(pw, out, dark=False):
    br, ctx, pg = await context(pw, 1440, dark)
    r = {'login': await signin(pg, '/api/auth/login', B['owner'])}
    reqs = []; watch(pg, reqs)
    if not dark:
        g = unwrap(await api(pg, '/api/admin/choice/neet-ug')); st = g.get('settings') or {}
        r['get_keys'] = sorted(g.keys())[:20]
        r['subjects_in_get'] = [s for s in ('Physics', 'Chemistry', 'Botany', 'Zoology', 'Mathematics') if s in json.dumps(g)]
        body = {'expected_revision': st.get('revision', g.get('revision', 0)) or 0, 'pick': True, 'random': True, 'max_questions': 180, 'max_per_subject': 45,
                'minutes_per_question': {k: 1 for k in ('Physics', 'Chemistry', 'Botany', 'Zoology')}}
        put = await api(pg, '/api/admin/choice/neet-ug', body, 'PUT')
        r['put'] = [put['s'], str(put['j'])[:300]]
        r['jee_get'] = (await api(pg, '/api/admin/choice/jee-main'))['s']
    await pg.goto(BASE + '/super-admin/choice', wait_until='networkidle'); await pg.wait_for_timeout(1200)
    r['admin_page'] = await pg.locator('[data-testid=admin-choice-page]').count()
    r['admin_words_nofooter'] = await words(pg)
    r['admin_words_main'] = sorted(set(BAD.findall(await text(pg))))
    r['admin_revision'] = await pg.inner_text('[data-testid=admin-choice-revision]') if await pg.locator('[data-testid=admin-choice-revision]').count() else None
    r['pick_on'] = await pg.get_attribute('[data-testid=admin-choice-pick-switch]', 'aria-checked') if await pg.locator('[data-testid=admin-choice-pick-switch]').count() else None
    await pg.screenshot(path=f"/root/p2/t1r_admin_choice_{'dark' if dark else 'light'}.jpg", quality=40, type='jpeg')
    if not dark and await pg.locator('[data-testid=admin-choice-save]').count():   # UI save round-trip (no change) -> must hit neet-ug
        if await pg.is_enabled('[data-testid=admin-choice-save]'):
            await pg.click('[data-testid=admin-choice-save]'); await pg.wait_for_timeout(1500)
        r['ui_save_enabled'] = await pg.is_enabled('[data-testid=admin-choice-save]')
    r['nav_score'] = await pg.inner_text('[data-testid=admin-nav-score-200]') if await pg.locator('[data-testid=admin-nav-score-200]').count() else None
    r['nav_all'] = await pg.eval_on_selector_all('[data-testid^=admin-nav-]', 'es => es.map(e => e.innerText.trim())')
    for path, sel in (('/super-admin/levels', 'levels-coming-soon'), ('/super-admin/score-200', 'score-admin-coming-soon')):
        await pg.goto(BASE + path, wait_until='networkidle'); await pg.wait_for_timeout(400)
        r[path] = await pg.locator(f'[data-testid={sel}]').count()
    if not dark:
        oa = await pg.evaluate("fetch('/api/openapi.json', {credentials: 'include'}).then(async r => { const j = await r.json(); const p = j.paths || {}; return [r.status, Object.keys(p).length, Object.values(p).reduce((n, v) => n + Object.keys(v).filter(k => ['get','post','put','patch','delete'].includes(k)).length, 0)]; })")
        r['openapi'] = oa
        await pg.goto(BASE + '/super-admin/exam/neet-ug/neet-ug:pyq', wait_until='networkidle'); await pg.wait_for_selector('[data-testid=master-type-title]', timeout=20000)
        await pg.click('[data-testid=type-write]'); await pg.wait_for_timeout(300)
        for y in ('2024', '2025', '2026'):
            await pg.fill('[data-testid=write-year]', y); await pg.wait_for_timeout(200)
            w = pg.locator('[data-testid=write-year-warning]')
            r['pyq_' + y] = await w.get_attribute('data-state') if await w.count() else None
    r['reqs'] = reqs; r['errors'] = pg.errs
    out['owner_' + ('dark' if dark else 'light')] = r
    await br.close()


async def choice_open(pw, out, width, dark, who):
    br, ctx, pg = await context(pw, width, dark)
    tag = f"{width}_{'dark' if dark else 'light'}"
    r = {'login': await signin(pg, '/api/auth/phone', {'phone': B['phones'][who], 'pin': B['pin']})}
    reqs = []; watch(pg, reqs)
    await pg.goto(BASE + '/choice', wait_until='networkidle'); await pg.wait_for_timeout(1000)
    r['closed'] = await pg.locator('[data-testid=choice-closed]').count()
    r['not_ready'] = await pg.locator('[data-testid=choice-not-ready]').count()
    t = await text(pg, '[data-testid=choice-page]')
    r['kicker_intro'] = t[:260].replace('\n', ' | ')
    r['facts'] = await pg.inner_text('[data-testid=choice-facts]') if await pg.locator('[data-testid=choice-facts]').count() else None
    r['subjects'] = [s for s in ('Physics', 'Chemistry', 'Botany', 'Zoology') if s in t]
    r['words_nofooter'] = await words(pg); r['side'] = await pg.evaluate(SIDE)
    await pg.screenshot(path=f'/root/p2/t1r_choice_open_{tag}.jpg', quality=40, type='jpeg')
    if not dark and width == 1440:
        await pg.goto(BASE + '/choice?step=chapters', wait_until='networkidle'); await pg.wait_for_timeout(900)
        tc = await text(pg, '[data-testid=choice-page]')
        r['chapters_step'] = {'subjects': [s for s in ('Physics', 'Chemistry', 'Botany', 'Zoology', 'Mathematics') if s in tc], 'words': await words(pg), 'snip': tc[:300].replace('\n', ' | ')}
        await pg.screenshot(path='/root/p2/t1r_choice_chapters.jpg', quality=40, type='jpeg')
        await pg.goto(BASE + '/choice', wait_until='networkidle'); await pg.wait_for_timeout(700)
        if await pg.locator('[data-testid=choice-way-random]').count():
            await pg.click('[data-testid=choice-way-random]'); await pg.wait_for_timeout(600)
            r['random_sheet'] = await pg.locator('[data-testid=choice-random-sheet]').count()
            r['random_rule'] = await pg.inner_text('[data-testid=choice-random-rule]') if await pg.locator('[data-testid=choice-random-rule]').count() else None
            r['random_quick'] = await pg.eval_on_selector_all('[data-testid^=choice-random-quick-]', 'es => es.map(e => e.innerText)')
            await pg.fill('[data-testid=choice-random-input]', '4'); await pg.wait_for_timeout(300)
            await pg.click('[data-testid=choice-random-make]', force=True); await pg.wait_for_timeout(4000)
            r['random_after_url'] = pg.url.replace(BASE, '')
            r['random_error'] = await pg.inner_text('[data-testid=choice-random-error]') if await pg.locator('[data-testid=choice-random-error]').count() else None
    r['reqs'] = reqs; r['errors'] = pg.errs
    out['choice_open_' + tag] = r
    await br.close()


async def player(pw, out, width, dark, who, sid):
    br, ctx, pg = await context(pw, width, dark)
    tag = f"{width}_{'dark' if dark else 'light'}"
    r = {'login': await signin(pg, '/api/auth/phone', {'phone': B['phones'][who], 'pin': B['pin']})}
    await start(pg, sid, tag)
    box = await pg.evaluate("(() => { const s = document.querySelector('[data-testid=player-subject-tabs]'); const t = [...s.querySelectorAll('button')]; const a = t[0].getBoundingClientRect(), z = t[t.length-1].getBoundingClientRect(), b = s.getBoundingClientRect(); return {strip: [Math.round(b.left), Math.round(b.right)], first_left: Math.round(a.left), last_right: Math.round(z.right), vw: innerWidth, sw: s.scrollWidth, cw: s.clientWidth, pad: getComputedStyle(s).paddingLeft + ' ' + getComputedStyle(s).paddingRight}; })()")
    r['strip'] = box
    per = {}
    for s in SUBJ:
        await pg.click(f'[data-testid=player-subject-tab-{s}]'); await pg.wait_for_timeout(250)
        bsel = '[data-testid=player-question-subject]' if await pg.locator('[data-testid=player-question-subject]').count() else '.question-topline .badge'
        badge = await pg.evaluate(CS, [bsel, ['color', 'borderTopColor', 'backgroundColor', 'className']])
        cur = await pg.evaluate(CS, [f'[data-testid=player-subject-tab-{s}]', ['backgroundColor', 'borderTopColor', 'fontWeight', 'boxShadow']])
        other = await pg.evaluate(CS, [f"[data-testid=player-subject-tab-{'physics' if s != 'physics' else 'chemistry'}]", ['backgroundColor', 'borderTopColor', 'fontWeight']])
        per[s] = {'badge_testid': bsel.startswith('[data'), 'badge_text': await pg.inner_text(bsel), 'badge': badge, 'current': cur, 'other': other,
                  'pressed': await pg.get_attribute(f'[data-testid=player-subject-tab-{s}]', 'aria-pressed'),
                  'visible_parts': await pg.eval_on_selector_all('[data-testid^=player-nav-part-]', 'es => es.filter(e => getComputedStyle(e).display !== "none").length')}
        if s == 'zoology':
            await pg.screenshot(path=f'/root/p2/t1r_player_{tag}_zoo.jpg', quality=40, type='jpeg')
    r['per'] = per; r['side'] = await pg.evaluate(SIDE); r['words'] = await words(pg); r['errors'] = pg.errs
    out['player_' + tag] = r
    await br.close()


async def results(pw, out, sid, who):
    aid = None
    for dark in (False, True):
        br, ctx, pg = await context(pw, 1440, dark)
        tag = 'dark' if dark else 'light'
        r = {'login': await signin(pg, '/api/auth/phone', {'phone': B['phones'][who], 'pin': B['pin']})}
        if aid is None:
            aid = await start(pg, sid, 'res')
            a = unwrap(await api(pg, f'/api/attempts/{aid}'))
            for i, q in enumerate(a.get('questions', [])[:180]):
                if i % 4 == 0:
                    await api(pg, f"/api/attempts/{aid}/answers/{q['id']}", {'value': 'ABCD'[i % 4], 'revision': 1, 'request_id': os.urandom(8).hex()}, 'PUT')
            await api(pg, f'/api/attempts/{aid}/submit', {'manual': True}, 'POST')
            for _ in range(40):
                if (unwrap(await api(pg, f'/api/attempts/{aid}/results')) or {}).get('summary'):
                    break
                await pg.wait_for_timeout(300)
        await pg.goto(BASE + f'/results/{aid}', wait_until='networkidle')
        try:
            await pg.wait_for_selector('[data-testid=results-subject-split]', timeout=30000)
            r['split'] = (await pg.inner_text('[data-testid=results-subject-split]')).split('\n')
            r['has720'] = '/ 720' in await text(pg, 'body')
        except Exception as e:  # noqa: BLE001
            r['split_fail'] = str(e)[:150]
        await pg.goto(BASE + f'/results/{aid}?view=solutions', wait_until='networkidle'); await pg.wait_for_timeout(2500)
        tabs = {}
        for s in SUBJ:
            sel = f'[data-testid=solution-subject-{s}]'
            if not await pg.locator(sel).count():
                tabs[s] = None; continue
            idle = await pg.evaluate(CS, [sel, ['--tab-accent', 'backgroundColor', 'color', 'borderTopColor', 'borderBottomColor']])
            await pg.click(sel); await pg.wait_for_timeout(900)
            act = await pg.evaluate(CS, [sel, ['--tab-accent', 'backgroundColor', 'color', 'borderTopColor', 'borderBottomColor']])
            tabs[s] = {'idle': idle, 'active': act}
        r['sol_tabs'] = tabs
        await pg.click('[data-testid=solution-subject-zoology]'); await pg.wait_for_timeout(300)
        await pg.locator('[data-testid=solution-subject-tabs]').scroll_into_view_if_needed()
        await pg.screenshot(path=f'/root/p2/t1r_solutions_{tag}.jpg', quality=40, type='jpeg')
        await pg.goto(BASE + '/profile', wait_until='networkidle'); await pg.wait_for_timeout(1200)
        r['kinds'] = await pg.eval_on_selector_all('[data-testid^=my-tests-kind-]:not([data-testid*=count])', 'es => es.map(e => e.innerText.replace(/\\n/g, " "))')
        for path in ('/score-200', '/score-200/neet-series-x'):
            await pg.goto(BASE + path, wait_until='networkidle'); await pg.wait_for_timeout(500)
            r[path] = await pg.locator('[data-testid=score-coming-soon]').count()
        r['errors'] = pg.errs
        out['results_' + tag] = r
        await br.close()


async def main():
    out = {}
    sid = B.get('n180')
    async with async_playwright() as pw:
        steps = ((closed, (out,)), (owner, (out,)), (owner, (out, True)), (choice_open, (out, 1440, False, 1)), (choice_open, (out, 390, True, 2)),
                 (choice_open, (out, 340, False, 2)), (player, (out, 340, False, 3, sid)), (player, (out, 340, True, 4, sid)),
                 (player, (out, 390, False, 5, sid)), (results, (out, sid, 6)))
        only = os.environ.get('T1_ONLY')
        for fn, args in steps:
            if only and fn.__name__ not in only.split(','):
                continue
            try:
                await fn(pw, *args)
            except Exception as e:  # noqa: BLE001
                out[f'fail_{fn.__name__}_{len(out)}'] = str(e)[:300]
    print(json.dumps(out, indent=1, ensure_ascii=False))


asyncio.run(main())
