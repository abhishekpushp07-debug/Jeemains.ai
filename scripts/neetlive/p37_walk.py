"""TEST-ONLY (NeetLive Phase 37, JRN-300, 302, 303 + O / P / U walks): on the NEET bridge with BRIDGE_PYQ=1 (disposable DB: two Live TEST PYQs 2025 +
2024, a Draft PYQ for the key tab, a Draft written mock). Owner (1440): WriteEditor › Answer key — a key with an 'E' and two differences: the E row
refused, both differences listed, the owner picks printed / imported and saves. WriteEditor › One question: two questions written one at a time, the
first with a picture. Owner (390): the same screens. Student (390 + 1440): the PYQ list by year, the 2025 filter; one PYQ started and submitted.
Screens → memory/neetlive/p37_eye/. No sideways scroll, no page errors, no JEE words."""
import asyncio, json, os, sys, uuid
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin, SIDE  # noqa: E402
from p24_walk import api, unwrap  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

EYE = '/app/memory/neetlive/p37_eye/'; os.makedirs(EYE, exist_ok=True)
P = B['pyq']; BAD = ('JEE', 'BITSAT', 'Mathematics', 'Shift')
FIG = '/tmp/p37_fig.png'


def figure():
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (320, 160), 'white'); d = ImageDraw.Draw(im); d.rectangle((20, 20, 300, 140), outline='black', width=3); d.text((40, 70), 'TEST figure', fill='black')
    im.save(FIG)


def key_text():
    rows = []
    for n in range(1, 181):
        k = 'ABCD'[(n * 7) % 4]
        if n in (5, 77):
            k = 'ABCD'[('ABCD'.index(k) + 1) % 4]
        rows.append(f'{n}, {"E" if n == 9 else k}')
    return '\n'.join(rows)


async def shot(pg, name):
    await pg.wait_for_timeout(800); await pg.screenshot(path=EYE + name)
    t = await pg.inner_text('body')
    return {'sideways': await pg.evaluate(SIDE), 'bad': [w for w in BAD if w in t]}


async def owner(pw, width):
    br, ctx, pg = await context(pw, width); out = {}
    try:
        await signin(pg, '/api/auth/login', B['owner'])
        await pg.goto(BASE + f"/super-admin/write/{P['key_draft']}", wait_until='domcontentloaded'); await pg.wait_for_selector('[data-testid=write-tab-key]', timeout=30000)
        await pg.click('[data-testid=write-tab-key]'); await pg.wait_for_selector('[data-testid=key-text]')
        if width == 1440:
            await pg.fill('[data-testid=key-text]', key_text()); await pg.click('[data-testid=key-check]')
            await pg.wait_for_selector('[data-testid=key-mismatches]', timeout=30000)
            out['refused_9'] = await pg.inner_text('[data-testid=key-refused-9]') if await pg.locator('[data-testid=key-refused-9]').count() else ''
            out['mismatch_rows'] = await pg.eval_on_selector_all('[data-testid^=key-mismatch-]', 'es => es.map(e => e.dataset.testid)')
            out['key_report'] = await shot(pg, f'key_report_{width}.png')
            await pg.click('[data-testid=key-use-imported-5]'); await pg.click('[data-testid=key-use-printed-77]'); await pg.click('[data-testid=key-decide]')
            await pg.wait_for_selector('[data-testid=key-summary]:has-text("2 decided")', timeout=30000)
            out['summary'] = await pg.inner_text('[data-testid=key-summary]')
            out['key_done'] = await shot(pg, f'key_decided_{width}.png')
            d = unwrap(await api(pg, f"/api/admin/master/written/{P['key_draft']}"))
            out['answers'] = {n: d['questions'][n - 1]['answer'] for n in (5, 77)}
        else:
            out['key_tab'] = await shot(pg, f'key_tab_{width}.png')
        # One question at a time, the first with a picture
        await pg.goto(BASE + f"/super-admin/write/{P['mock']}", wait_until='domcontentloaded'); await pg.wait_for_selector('[data-testid=question-form]', timeout=30000)
        if width == 1440:
            for n, (subj, pic) in enumerate([('Physics', True), ('Botany', False)], 1):
                await pg.click('[data-testid=question-subject]'); await pg.get_by_role('option', name=subj, exact=True).click()
                await pg.fill('[data-testid=question-text]', f'TEST walk {subj} question {n}')
                for L in 'ABCD':
                    await pg.fill(f'[data-testid=question-option-text-{L}]', f'option {L}')
                await pg.click('[data-testid=question-correct-B]')
                if pic:
                    seen = []; pg.on('request', lambda r: seen.append((r.method, r.url[-60:])) if '/images' in r.url else None)
                    pg.on('console', lambda m: seen.append(('console', m.type, m.text[:160])) if m.type in ('error', 'warning') else None)
                    out['photo_requests'] = seen

                    async def body(r):
                        if '/images' in r.url and r.request.method == 'POST':
                            seen.append(('resp', r.status, (await r.text())[:300], r.request.headers.get('content-type', '')[:60], len(r.request.post_data_buffer or b'')))
                    pg.on('response', lambda r: asyncio.ensure_future(body(r)))
                    # the owner picks a photo file; built in the page because the TEST proxy cannot read a disk file's upload body
                    import base64
                    await pg.evaluate('''b64 => {const raw = Uint8Array.from(atob(b64), c => c.charCodeAt(0)); const f = new File([raw], 'fig.png', {type: 'image/png'});
                        const dt = new DataTransfer(); dt.items.add(f); const i = document.querySelector('[data-testid=question-photo-input]'); i.files = dt.files;
                        i.dispatchEvent(new Event('change', {bubbles: true}));}''', base64.b64encode(open(FIG, 'rb').read()).decode())
                    try:
                        await pg.wait_for_selector('[data-testid=question-photo-remove]', timeout=30000); await pg.wait_for_timeout(1500)
                    except Exception:  # noqa: BLE001
                        out['photo_toast'] = [t for t in (await pg.inner_text('body')).split('\n') if 'hoto' in t or 'chuniye' in t or 'rror' in t][:6]
                        out['photo_probe'] = await pg.evaluate('''async id => {const c = document.createElement('canvas'); c.width = 40; c.height = 20;
                            const b = await new Promise(r => c.toBlob(r, 'image/png')); const f = new FormData(); f.append('file', b, 'x.png');
                            const r = await fetch('/api/admin/master/written/' + id + '/images', {method: 'POST', body: f, credentials: 'include'}); return [r.status, (await r.text()).slice(0, 200)];}''', P['mock'])
                    out['photo_shown'] = await pg.locator('[data-testid=question-photo-img]').count(); out['photo_error'] = await pg.locator('[data-testid=question-photo-img-error]').count()
                    await pg.screenshot(path=EYE + 'write_photo_1440.png')
                await pg.click('[data-testid=question-save]'); await pg.wait_for_selector(f'[data-testid=question-pick-{n}]', timeout=30000)
                await pg.click('[data-testid=question-new]'); await pg.wait_for_timeout(600)
            await pg.click('[data-testid=question-pick-1]'); await pg.wait_for_timeout(800)
            d = unwrap(await api(pg, f"/api/admin/master/written/{P['mock']}"))
            out['written'] = [(q['subject'], q['answer'], len(q['q_refs'])) for q in d['questions']]
        out['write'] = await shot(pg, f'write_{width}.png')
        out['errors'] = pg.errs
    finally:
        await br.close()
    return out


async def student(pw, width, sit):
    br, ctx, pg = await context(pw, width); out = {}
    try:
        await signin(pg, '/api/auth/phone', {'phone': B['phones'][1 if sit else 2], 'pin': B['pin']})
        await pg.goto(BASE + '/exams/neet-ug/pyq', wait_until='domcontentloaded'); await pg.wait_for_selector('[data-testid=exam-year-filter]', timeout=30000)
        out['years'] = await pg.eval_on_selector_all('[data-testid=exam-year-filter] button', 'es => es.map(e => e.textContent.trim())')
        out['count_all'] = await pg.inner_text('[data-testid=exam-result-count]')
        out['list'] = await shot(pg, f'pyq_list_{width}.png')
        await pg.click('[data-testid=exam-year-2025]'); await pg.wait_for_selector('[data-testid=exam-result-count]'); await pg.wait_for_timeout(1200)
        out['count_2025'] = await pg.inner_text('[data-testid=exam-result-count]'); out['url'] = pg.url
        out['filtered'] = await shot(pg, f'pyq_2025_{width}.png')
        if sit:
            sid = P['2025']
            await api(pg, f'/api/sets/{sid}/preflight', {}, 'POST')
            aid = unwrap(await api(pg, f'/api/sets/{sid}/start', {'start_key': 'p37-' + uuid.uuid4().hex[:8], 'device_checked': True}, 'POST')).get('id')
            await pg.goto(BASE + f'/attempts/{aid}', wait_until='domcontentloaded'); await pg.wait_for_selector('[data-testid=get-ready-screen], [data-testid=player-timer]', timeout=30000)
            if await pg.locator('[data-testid=get-ready-begin]').count():
                await pg.wait_for_selector('[data-testid=get-ready-begin]:not([disabled])', timeout=30000); await pg.click('[data-testid=get-ready-begin]')
            await pg.wait_for_selector('[data-testid=player-timer]', timeout=30000)
            out['timer'] = await pg.inner_text('[data-testid=player-timer]'); out['player'] = await shot(pg, f'pyq_player_{width}.png')
            out['submit'] = (await api(pg, f'/api/attempts/{aid}/submit', {'manual': True}, 'POST'))['s']
            await pg.wait_for_timeout(2500)
            await pg.goto(BASE + f'/results/{aid}', wait_until='domcontentloaded'); await pg.wait_for_selector('text=/ 720', timeout=30000)
            out['result'] = await shot(pg, f'pyq_result_{width}.png')
        out['errors'] = pg.errs
    finally:
        await br.close()
    return out


async def main():
    figure()
    async with async_playwright() as pw:
        out = {'owner_1440': await owner(pw, 1440), 'owner_390': await owner(pw, 390), 'student_390': await student(pw, 390, False), 'student_1440': await student(pw, 1440, True)}
    o, s = out['owner_1440'], out['student_1440']
    checks = {
        "key tab: the 'E' row refused with its reason": "Key 'E' is not A–D" in o.get('refused_9', ''),
        'key tab: both differences listed (Q5, Q77)': o.get('mismatch_rows') == ['key-mismatch-5', 'key-mismatch-77'],
        "key tab: the owner's picks saved (Q5 imported, Q77 printed)": '2 decided' in o.get('summary', '') and o.get('answers', {}).get(77) == 'ABCD'[(77 * 7) % 4]
                                                                      and o.get('answers', {}).get(5) == 'ABCD'[('ABCD'.index('ABCD'[(5 * 7) % 4]) + 1) % 4],
        'one question at a time: 2 saved, the first with its picture (shown to the owner)': o.get('written') == [('Physics', 'B', 1), ('Botany', 'B', 0)] and o.get('photo_shown') == 1,
        'student list by year: All years, 2025, 2024': s.get('years') == ['All years', '2025', '2024'] and out['student_390'].get('years') == ['All years', '2025', '2024'],
        'year filter 2025: fewer papers than All years, in the address': s.get('count_2025') and s.get('count_2025') != s.get('count_all') and 'year=2025' in s.get('url', ''),
        'PYQ start → submit → result': s.get('submit') in (200, 202) and 'result' in s,
        'no sideways scroll': not any(v.get('sideways') for k in out for v in out[k].values() if isinstance(v, dict) and 'sideways' in v),
        'no page errors': not any(out[k].get('errors') for k in out),
        'no JEE / shift words': not any(v.get('bad') for k in out for v in out[k].values() if isinstance(v, dict) and 'bad' in v),
    }
    print(json.dumps({'checks': checks, 'out': out}, default=str)[:5000])
    print('P37 WALK', 'OK' if all(checks.values()) else 'FAIL', [k for k, v in checks.items() if not v])


asyncio.run(main())
