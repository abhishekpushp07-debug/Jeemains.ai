"""TEST-ONLY (NeetLive Phase 36, JRN-292..296, 298 + P/Q walks): on the NEET bridge with BRIDGE_CHAPTERS=1 BRIDGE_CHAPTERS_OFF=1 (a disposable DB:
the four chapter-wise TEST books split, Botany + Chemistry chapter 1 Live, the Chapter-wise switch Off). Never the preview's own switch.
Student (switch Off): no Chapter-wise card, the address says "not available". Owner (1440): turns it On in Master (eye button), marks the Physics
starts in ChapterSplit by clicks, fixes the Botany wrong chapter by renaming. Owner (390): ChapterSplit + Chapter-wise Tests. Student (390 + 1440):
the chapter list by subject, starts the Botany test (timer 8 min), submits, result 35 / 40. Browser repeat load straight from the app (no preview
proxy): a second fetch of every part comes from the disk cache. Screens → memory/neetlive/p36_eye/. No sideways scroll, no page errors."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, API, B, context, signin, SIDE  # noqa: E402
from p24_walk import api, unwrap  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

EYE = '/app/memory/neetlive/p36_eye/'; os.makedirs(EYE, exist_ok=True)
CH = B['chapters']; BAD = ('JEE', 'BITSAT', 'Mathematics')
PHYS = [('Units and Measurements', 2, 4), ('Motion in a Straight Line', 5, 7), ('Motion in a Plane', 8, 10)]


async def look(pg, path, shot, wait=None):
    await pg.goto(BASE + path, wait_until='domcontentloaded')
    missing = False
    if wait:
        try:
            await pg.wait_for_selector(wait, timeout=30000)
        except Exception:  # noqa: BLE001  recorded, the walk goes on
            missing = True
    await pg.wait_for_timeout(1200); await pg.screenshot(path=EYE + shot)
    t = await pg.inner_text('body')
    return {'sideways': await pg.evaluate(SIDE), 'bad': [w for w in BAD if w in t], **({'missing': wait, 'body': t[:300]} if missing else {})}


async def hub_cards(pg):
    await pg.goto(BASE + '/exams/neet-ug', wait_until='domcontentloaded'); await pg.wait_for_selector('[data-testid=exam-hub-card-grid]', timeout=30000)
    cards = await pg.eval_on_selector_all('[data-testid=exam-hub-card-grid] a[data-testid]', 'es => es.map(e => e.dataset.testid)')
    return [c.replace('exam-hub-card-', '') for c in cards if not c.endswith(('-title', '-description', '-action'))]


async def pick(pg, trigger, option):
    await pg.click(trigger); await pg.get_by_role('option', name=option, exact=True).click()


async def student_off(pw):
    br, ctx, pg = await context(pw, 1440); out = {}
    try:
        await signin(pg, '/api/auth/phone', {'phone': B['phones'][1], 'pin': B['pin']})
        out['hub'] = await hub_cards(pg); await pg.screenshot(path=EYE + 'off_hub_1440.png')
        out['section'] = await look(pg, '/exams/neet-ug/chapters', 'off_chapters_1440.png')
        out['not_available'] = 'This section is not available.' in await pg.inner_text('body')
        out['errors'] = pg.errs
    finally:
        await br.close()
    return out


async def owner(pw):
    br, ctx, pg = await context(pw, 1440); out = {}
    try:
        await signin(pg, '/api/auth/login', B['owner'])
        await pg.goto(BASE + '/super-admin/exam/neet-ug', wait_until='domcontentloaded'); await pg.wait_for_selector('[data-testid=master-type-hide-chapters]', timeout=30000)
        out['eye_label_before'] = await pg.get_attribute('[data-testid=master-type-hide-chapters]', 'aria-label')
        await pg.click('[data-testid=master-type-hide-chapters]'); await pg.wait_for_timeout(1500)
        out['eye_label_after'] = await pg.get_attribute('[data-testid=master-type-hide-chapters]', 'aria-label')
        await pg.screenshot(path=EYE + 'owner_switch_on_1440.png')
        # P: Physics has no headings — the owner marks the starts by clicks and names the chapters
        out['split_physics'] = await look(pg, f"/super-admin/chapters/{CH['Physics']['book']}", 'split_physics_marker_1440.png', '[data-testid=chapter-marker]')
        for i, (name, q, k) in enumerate(PHYS):
            await pg.click(f'[data-testid=chapter-page-open-{q}]'); await pg.wait_for_selector(f'[data-testid=chapter-mark-form-{q}]')
            await pg.click('[data-testid=chapter-mark-role-question]'); await pg.click('[data-testid=chapter-mark-save]')
            await pg.click(f'[data-testid=chapter-page-open-{k}]'); await pg.wait_for_selector(f'[data-testid=chapter-mark-form-{k}]')
            await pg.click('[data-testid=chapter-mark-role-key]'); await pick(pg, '[data-testid=chapter-mark-chapter]', f'{i + 1}. Unnamed chapter'); await pg.click('[data-testid=chapter-mark-save]')
            await pg.fill(f'[data-testid=chapter-plan-title-{i}]', name)
            await pick(pg, f'[data-testid=chapter-plan-subject-{i}]', 'Physics')
        out['marker_ready'] = await pg.inner_text('[data-testid=chapter-marker-ready]') if await pg.locator('[data-testid=chapter-marker-ready]').count() else await pg.inner_text('[data-testid=chapter-marker-problem]')
        await pg.screenshot(path=EYE + 'split_physics_marked_1440.png')
        await pg.click('[data-testid=chapter-marker-save]')
        await pg.wait_for_selector('[data-testid=chapter-table]', timeout=90000)
        for _ in range(30):
            states = [await pg.inner_text(f'[data-testid=chapter-state-{n}]') for n in (1, 2, 3) if await pg.locator(f'[data-testid=chapter-state-{n}]').count()]
            if len(states) == 3 and all('ready' in s for s in states):
                break
            await pg.wait_for_timeout(2000); await pg.reload(wait_until='domcontentloaded'); await pg.wait_for_timeout(1500)
        out['physics_states'] = states
        out['physics_titles'] = [await pg.input_value(f'[data-testid=chapter-title-{n}]') for n in (1, 2, 3) if await pg.locator(f'[data-testid=chapter-title-{n}]').count()]
        await pg.screenshot(path=EYE + 'split_physics_done_1440.png')
        # V: the wrong chapter in the Botany book is renamed; the unknown one stays to fix
        await look(pg, f"/super-admin/chapters/{CH['Botany']['book']}", 'split_botany_before_1440.png', '[data-testid=chapter-table]')
        out['botany_before'] = [await pg.inner_text(f'[data-testid=chapter-state-{n}]') for n in (1, 2, 3)]
        await pg.fill('[data-testid=chapter-title-2]', 'Plant Kingdom'); await pg.click('[data-testid=chapter-details-save]')
        for _ in range(20):
            await pg.wait_for_timeout(2000); await pg.reload(wait_until='domcontentloaded'); await pg.wait_for_selector('[data-testid=chapter-table]', timeout=30000)
            if 'ready' in await pg.inner_text('[data-testid=chapter-state-2]'):
                break
        out['botany_after'] = [await pg.inner_text(f'[data-testid=chapter-state-{n}]') for n in (1, 2, 3)]
        await pg.screenshot(path=EYE + 'split_botany_fixed_1440.png')
        out['type_page'] = await look(pg, '/super-admin/exam/neet-ug/neet-ug:chapters', 'chapter_type_1440.png', '[data-testid=master-type-title]')
        out['errors'] = pg.errs
    finally:
        await br.close()
    return out


async def owner_390(pw):
    br, ctx, pg = await context(pw, 390); out = {}
    try:
        await signin(pg, '/api/auth/login', B['owner'])
        out['split'] = await look(pg, f"/super-admin/chapters/{CH['Botany']['book']}", 'split_botany_390.png', '[data-testid=chapter-table]')
        out['type_page'] = await look(pg, '/super-admin/exam/neet-ug/neet-ug:chapters', 'chapter_type_390.png', '[data-testid=master-type-title]')
        out['errors'] = pg.errs
    finally:
        await br.close()
    return out


async def student_on(pw, width, sit):
    br, ctx, pg = await context(pw, width); out = {}
    try:
        await signin(pg, '/api/auth/phone', {'phone': B['phones'][2 if sit else 3], 'pin': B['pin']})
        out['hub'] = await hub_cards(pg); await pg.screenshot(path=EYE + f'on_hub_{width}.png')
        out['subjects'] = await look(pg, '/exams/neet-ug/chapters', f'on_subjects_{width}.png', '[data-testid=chapters-subject-grid]')
        out['subject_links'] = await pg.eval_on_selector_all('[data-testid=chapters-subject-grid] a', 'es => es.map(e => e.textContent.trim().slice(0, 60))')
        out['botany'] = await look(pg, '/exams/neet-ug/chapters?subject=Botany', f'on_botany_{width}.png', '[data-testid=exam-result-count]')
        out['botany_count'] = await pg.inner_text('[data-testid=exam-result-count]')
        if sit:
            sid = CH['Botany']['live_set']
            await api(pg, f'/api/sets/{sid}/preflight', {}, 'POST')
            aid = unwrap(await api(pg, f'/api/sets/{sid}/start', {'start_key': 'p36-' + os.urandom(4).hex(), 'device_checked': True}, 'POST')).get('id')
            await pg.goto(BASE + f'/attempts/{aid}', wait_until='domcontentloaded')
            await pg.wait_for_selector('[data-testid=get-ready-screen], [data-testid=player-timer]', timeout=30000)
            if await pg.locator('[data-testid=get-ready-begin]').count():
                await pg.wait_for_selector('[data-testid=get-ready-begin]:not([disabled])', timeout=30000); await pg.click('[data-testid=get-ready-begin]')
            await pg.wait_for_selector('[data-testid=player-timer]', timeout=30000)
            out['timer'] = await pg.inner_text('[data-testid=player-timer]'); out['player_sideways'] = await pg.evaluate(SIDE)
            await pg.screenshot(path=EYE + f'player_{width}.png')
            a = unwrap(await api(pg, f'/api/attempts/{aid}'))
            out['minutes'] = round(((a.get('deadline') or 0) - (a.get('started_at') or 0)) / 60, 2)
            keys = B['chapters']['Botany'].get('keys') or {}   # the bridge's own TEST record of the picks (9 keyed, Q1 wrong)
            for q in a.get('questions', []):
                v = keys.get(q['id'])
                if v:
                    await api(pg, f"/api/attempts/{aid}/answers/{q['id']}", {'value': v, 'revision': 1, 'request_id': os.urandom(8).hex()}, 'PUT')
            out['submit'] = (await api(pg, f'/api/attempts/{aid}/submit', {'manual': True}, 'POST'))['s']
            for _ in range(40):
                r = unwrap(await api(pg, f'/api/attempts/{aid}/results')) or {}
                if r.get('summary'):
                    break
                await pg.wait_for_timeout(500)
            out['score'] = (r.get('summary') or {}).get('score'); out['maximum'] = (r.get('summary') or {}).get('maximum')
            out['result'] = await look(pg, f'/results/{aid}', f'result_{width}.png', 'text=35 / 40')
            out['result_text'] = '35 / 40' in await pg.inner_text('body')
            out['cache'] = await repeat_load(pg, aid)
        out['errors'] = pg.errs
    finally:
        await br.close()
    return out


async def repeat_load(pg, aid):
    """Every part of the paper fetched twice straight from the app (no preview proxy), in a page of the app's own origin."""
    links = unwrap(await api(pg, f'/api/attempts/{aid}/assets/links'))
    parts = [p if p.startswith('/') else '/' + p.split('/', 3)[3] for p in links.get('parts', [])]
    plain = await pg.context.browser.new_context()   # no request routing here: Playwright turns the HTTP cache off in a routed context
    page = await plain.new_page(); await page.goto(API + '/api/health')
    cdp = await plain.new_cdp_session(page); await cdp.send('Network.enable'); seen = []
    cdp.on('Network.responseReceived', lambda e: seen.append(e['response'].get('fromDiskCache', False)) if '/api/media/pack/' in e['response']['url'] else None)
    res = []
    for n in (1, 2):
        seen.clear()
        await page.evaluate('ps => Promise.all(ps.map(p => fetch(p, {credentials: "omit"}).then(r => r.arrayBuffer())))', parts); await page.wait_for_timeout(500)
        res.append({'load': n, 'parts': len(seen), 'from_disk_cache': sum(seen), 'from_network': len(seen) - sum(seen)})
    hdr = await page.evaluate('p => fetch(p, {credentials: "omit", cache: "no-store"}).then(r => r.headers.get("cache-control"))', parts[0]) if parts else None
    await plain.close()
    return {'loads': res, 'cache_control': hdr}


async def main():
    async with async_playwright() as pw:
        out = {'student_off': await student_off(pw), 'owner': await owner(pw), 'owner_390': await owner_390(pw)}
        out['student_390'] = await student_on(pw, 390, False)
        out['student_1440'] = await student_on(pw, 1440, True)
    o, s4 = out['owner'], out['student_1440']
    checks = {
        'off: no chapter card, address not available': 'chapters' not in out['student_off']['hub'] and out['student_off']['not_available'],
        'owner turned it On (eye: dikhao → chhupao)': 'dikhao' in (o.get('eye_label_before') or '') and 'chhupao' in (o.get('eye_label_after') or ''),
        'Physics marked by clicks → 3 ready chapters with the names': o.get('physics_titles') == [n for n, _, _ in PHYS] and len(o.get('physics_states', [])) == 3,
        'Botany wrong chapter fixed, unknown still to fix': 'ready' in o['botany_after'][1] and 'fix' in o['botany_after'][2] and 'fix' in o['botany_before'][1],
        'on: chapter card in the hub at 390 and 1440': 'chapters' in out['student_390']['hub'] and 'chapters' in s4['hub'],
        'list by subject: Botany and Chemistry': any('Botany' in x for x in s4['subject_links']) and any('Chemistry' in x for x in s4['subject_links']),
        'timer 8 minutes': s4.get('minutes') == 8.0,
        'score 35 / 40 (9 right, 1 wrong), on the API and on the result page': (s4.get('score'), s4.get('maximum')) == (35, 40) and s4.get('result_text') is True,
        'repeat load: second fetch of every part from the disk cache': s4['cache']['loads'][1]['from_network'] == 0 and s4['cache']['loads'][1]['parts'] > 0,
        'no sideways scroll anywhere': not any(v.get('sideways') for k in ('owner', 'owner_390', 'student_390', 'student_1440') for v in out[k].values() if isinstance(v, dict) and 'sideways' in v)
                                        and not s4.get('player_sideways'),
        'no page errors': not any(out[k].get('errors') for k in out),
        'no JEE words': not any(v.get('bad') for k in out for v in out[k].values() if isinstance(v, dict) and 'bad' in v),
    }
    print(json.dumps({'checks': checks, 'out': out}, default=str)[:6000])
    print('P36 WALK', 'OK' if all(checks.values()) else 'FAIL', [k for k, v in checks.items() if not v])


asyncio.run(main())
