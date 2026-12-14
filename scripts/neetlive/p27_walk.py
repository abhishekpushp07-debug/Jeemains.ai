"""TEST-ONLY (NeetLive Phase 27, JRN-224 / 225 / 229): preview frontend with /api/** routed to tests/neet_bridge22.py (disposable NEET DB).
Student at 390 / 1440 × light / dark: Chapter-wise subject grid (P C B Z) and a subject page (no JEE chapters, no sideways, no page errors);
the word 'shift' searched on the NEET student screens. Owner: Level aur Tags opens (four subjects, 82 chapters), a class is changed in the
unchanged control and survives a reload. Pictures -> /root/p2/p27_*.jpg; numbers -> stdout (JSON)."""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin, SIDE  # noqa: E402
from p24_walk import api, unwrap, NOFOOT  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

SHIFT = re.compile(r'(?i)\bshifts?\b')
JEE = re.compile(r'\b(JEE|Maths|Mathematics|Kinematics|Calculus)\b')
PAGES = ('/', '/exams/neet-ug', '/exams/neet-ug/chapters', '/exams/neet-ug/chapters?subject=Botany', '/exams/neet-ug/mocks', '/exams/neet-ug/pyq', '/choice', '/high-chance', '/score-200', '/tests', '/profile')


async def student(pw, w, dark, out, who):
    br, ctx, pg = await context(pw, w, dark)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    tag = f"{w}_{'dark' if dark else 'light'}"
    await signin(pg, '/api/auth/phone', {'phone': B['phones'][who], 'pin': B['pin']})
    res = {'shift': {}, 'jee': {}}
    for path in PAGES:
        await pg.goto(BASE + path, wait_until='networkidle'); await pg.wait_for_timeout(700)
        body = await pg.evaluate(NOFOOT)
        res['shift'][path] = sorted(set(SHIFT.findall(body)))
        res['jee'][path] = sorted(set(JEE.findall(body)))
        if path == '/exams/neet-ug/chapters':
            res['subject_cards'] = await pg.eval_on_selector_all('[data-testid=chapters-subject-grid] a', 'es => es.map(e => e.innerText.split("\\n")[0])')
            res['sideways_grid'] = await pg.evaluate(SIDE)
            await pg.screenshot(path=f'/root/p2/p27_chapters_{tag}.jpg', quality=45, type='jpeg')
        if path.endswith('subject=Botany'):
            res['botany_count'] = await pg.locator('[data-testid=exam-result-count]').inner_text() if await pg.locator('[data-testid=exam-result-count]').count() else None
            res['sideways_subject'] = await pg.evaluate(SIDE)
            await pg.screenshot(path=f'/root/p2/p27_botany_{tag}.jpg', quality=45, type='jpeg')
    res['errors'] = errs
    out['student_' + tag] = res
    await br.close()


async def owner(pw, out):
    br, ctx, pg = await context(pw, 1440, False)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    res = {'login': await signin(pg, '/api/auth/login', B['owner'])}
    await pg.goto(BASE + '/super-admin/levels', wait_until='networkidle')
    try:
        await pg.wait_for_selector('[data-testid=level-page]', timeout=20000); await pg.wait_for_selector('[data-testid=level-syllabus]', timeout=20000)
    except Exception as e:   # noqa: BLE001
        res['wait'] = str(e)[:120]
    res['coming_soon'] = await pg.locator('[data-testid=levels-coming-soon]').count()
    res['subjects'] = await pg.eval_on_selector_all('[data-testid^=level-syllabus-] summary', 'es => es.map(e => e.innerText)')
    res['kicker'] = await pg.locator('.lt-head .ch-kicker').inner_text() if await pg.locator('.lt-head .ch-kicker').count() else None
    await pg.screenshot(path='/root/p2/p27_levels.jpg', quality=45, type='jpeg', full_page=False)
    res['text'] = (await pg.inner_text('body'))[:600]
    res['errors'] = errs
    out['owner'] = res
    if not await pg.locator('[data-testid=class-levels-toggle]').count():
        await br.close(); return
    await pg.click('[data-testid=class-levels-toggle]')
    await pg.wait_for_selector('[data-testid=class-levels-list], [data-testid=class-levels-empty]', timeout=15000)
    sel = pg.locator('[data-testid^=class-select-]').first
    res['class_rows'] = await pg.locator('[data-testid^=class-row-]').count()
    if await sel.count():
        sid = (await sel.get_attribute('data-testid')).replace('class-select-', '')
        res['row_text'] = await pg.locator(f'[data-testid=class-row-{sid}]').inner_text()
        before = await sel.input_value()
        await sel.select_option('12' if before == '11' else '11'); await pg.wait_for_timeout(1200)
        await pg.reload(wait_until='networkidle'); await pg.click('[data-testid=class-levels-toggle]')
        await pg.wait_for_selector(f'[data-testid=class-select-{sid}]', timeout=15000)
        res['class_change'] = (before, await pg.locator(f'[data-testid=class-select-{sid}]').input_value())
    res['sideways'] = await pg.evaluate(SIDE)
    await pg.screenshot(path='/root/p2/p27_levels.jpg', quality=45, type='jpeg', full_page=False)
    res['errors'] = errs
    out['owner'] = res
    await br.close()


async def main():
    out = {}
    async with async_playwright() as pw:
        await owner(pw, out)
        for i, (w, dark) in enumerate(((390, False), (390, True), (1440, False), (1440, True))):
            await student(pw, w, dark, out, i)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    asyncio.run(main())
