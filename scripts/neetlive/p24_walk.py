"""TEST-ONLY (NeetLive Phase 24, JRN-199..206): preview frontend with /api/** routed to tests/neet_bridge22.py (disposable NEET DB with a
180-question TEST paper). Student: player at 340 / 390 / 1440 × light / dark (tabs, one part at 340, keyboard across parts, palette render),
result (/720, 4-subject split, Biology total), Choice / High chance / Score 650 pages. Owner: Level aur Tags + Score 650 coming soon,
PYQ warning Draft / Live. Pictures -> /root/p2/p24_*.jpg; numbers -> stdout (JSON)."""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin, text, SIDE  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

BAD = re.compile(r'\b(JEE|BITSAT|COMEDK|Mathematics|Maths)\b')
NOFOOT = "(() => { const c = document.body.cloneNode(true); c.querySelectorAll('footer').forEach(f => f.remove()); return c.textContent; })()"


async def words(pg):
    return sorted(set(BAD.findall(await pg.evaluate(NOFOOT))))


async def api(pg, path, body=None, method='GET'):
    return await pg.evaluate("([p, b, m]) => fetch(p, {method: m, headers: {'Content-Type': 'application/json'}, body: b ? JSON.stringify(b) : undefined, credentials: 'include'}).then(async r => ({s: r.status, j: await r.json().catch(() => null)}))", [path, body, method])


def unwrap(r):
    j = r['j'] or {}
    return j.get('data', j) if isinstance(j, dict) and 'error' in j else j


async def player(pw, width, dark, out, sid, who):
    br, ctx, pg = await context(pw, width, dark)
    tag = f"{width}_{'dark' if dark else 'light'}"
    res = {'login': await signin(pg, '/api/auth/phone', {'phone': B['phones'][who], 'pin': B['pin']})}
    await api(pg, f'/api/sets/{sid}/preflight', {}, 'POST')
    r = await api(pg, f'/api/sets/{sid}/start', {'start_key': f'p24-{tag}-' + os.urandom(4).hex(), 'device_checked': True}, 'POST')
    aid = unwrap(r).get('id')
    await pg.goto(BASE + f'/attempts/{aid}', wait_until='networkidle')
    if await pg.locator('[data-testid=get-ready-begin]').count():
        await pg.wait_for_selector('[data-testid=get-ready-begin]:not([disabled])', timeout=30000); await pg.click('[data-testid=get-ready-begin]')
    await pg.wait_for_selector('[data-testid=player-subject-tabs]', timeout=30000)
    res['palette_render'] = await pg.evaluate('window.__paletteRender')
    res['tabs'] = await pg.eval_on_selector_all('[data-testid=player-subject-tabs] button', 'es => es.map(e => e.dataset.testid.replace("player-subject-tab-", ""))')
    vis = await pg.eval_on_selector_all('[data-testid^=player-nav-part-]', 'es => es.filter(e => getComputedStyle(e).display !== "none").map(e => e.dataset.testid.replace("player-nav-part-", ""))')
    res['visible_parts'] = vis
    res['nav_buttons'] = await pg.locator('[data-testid^=player-question-nav-]').count()
    res['sideways'] = await pg.evaluate(SIDE)
    res['bad_words'] = await words(pg)
    if width == 1440 and not dark:   # keyboard across parts: Q45 (Physics) → ArrowRight → Q46 (Chemistry); A answers, M marks
        await pg.click('[data-testid=player-subject-tab-physics]'); await pg.click('[data-testid=player-question-nav-45]'); await pg.click('[data-testid=player-question-heading]')
        await pg.keyboard.press('a'); await pg.keyboard.press('ArrowRight'); await pg.wait_for_timeout(300)
        h = await pg.inner_text('[data-testid=player-question-heading]')
        cur = await pg.get_attribute('[data-testid=player-subject-tab-chemistry]', 'aria-pressed')
        await pg.keyboard.press('m'); await pg.keyboard.press('b'); await pg.wait_for_timeout(400)
        res['keyboard'] = {'after_arrow': h, 'chemistry_tab_current': cur, 'q45_answered': 'answered' in (await pg.get_attribute('[data-testid=player-question-nav-45]', 'class') or ''),
                           'q46_marked': 'marked' in (await pg.get_attribute('[data-testid=player-question-nav-46]', 'class') or '')}
        await pg.click('[data-testid=player-subject-tab-zoology]'); await pg.wait_for_timeout(200)
        res['zoology_tab_goes_to'] = await pg.inner_text('[data-testid=player-question-heading]')
    await pg.screenshot(path=f'/root/p2/p24_player_{tag}.jpg', quality=45, type='jpeg')
    out['player_' + tag] = res
    if width == 1440:
        a = unwrap(await api(pg, f'/api/attempts/{aid}'))
        for i, q in enumerate(a.get('questions', [])[:180]):
            if i % 3 == 0:
                await api(pg, f"/api/attempts/{aid}/answers/{q['id']}", {'value': 'ABCD'[i % 4], 'revision': 1, 'request_id': os.urandom(8).hex()}, 'PUT')
        await api(pg, f'/api/attempts/{aid}/submit', {'manual': True}, 'POST')
        for _ in range(40):
            if (unwrap(await api(pg, f'/api/attempts/{aid}/results')) or {}).get('summary'):
                break
            await pg.wait_for_timeout(300)
        sub = await api(pg, f'/api/attempts/{aid}/submit', {'manual': True}, 'POST')
        await pg.goto(BASE + f'/results/{aid}', wait_until='networkidle')
        try:
            await pg.wait_for_selector('[data-testid=results-subject-split]', timeout=30000)
        except Exception:   # noqa: BLE001
            out['result_' + tag] = {'missing': True, 'submit': sub['s'], 'url': pg.url, 'body': (await text(pg, 'body'))[:400]}
            await pg.screenshot(path=f'/root/p2/p24_result_{tag}.jpg', quality=45, type='jpeg'); await br.close(); return
        rr = {'out_of_720': '/ 720' in await text(pg, 'body'),
              'split': (await pg.inner_text('[data-testid=results-subject-split]')).split('\n') if await pg.locator('[data-testid=results-subject-split]').count() else None,
              'biology': await pg.inner_text('[data-testid=results-subject-biology-total]') if await pg.locator('[data-testid=results-subject-biology-total]').count() else None,
              'sideways': await pg.evaluate(SIDE), 'bad_words': await words(pg)}
        await pg.screenshot(path=f'/root/p2/p24_result_{tag}.jpg', quality=45, type='jpeg', full_page=False)
        out['result_' + tag] = rr
        await pg.goto(BASE + '/choice', wait_until='networkidle'); await pg.wait_for_timeout(800)
        out['choice_open_' + tag] = {'closed': await pg.locator('[data-testid=choice-closed]').count(),
                                     'text': (await text(pg, '[data-testid=choice-page]'))[:600], 'bad_words': await words(pg)}
        for path, sel in (('/choice', 'body'), ('/high-chance', 'body'), ('/score-200', '[data-testid=score-coming-soon]')):
            await pg.goto(BASE + path, wait_until='networkidle'); await pg.wait_for_timeout(800)
            out[f'page_{path}_{tag}'] = {'ok': await pg.locator(sel).count() > 0, 'bad_words': await words(pg), 'sideways': await pg.evaluate(SIDE)}
    out['errors_' + tag] = pg.errs
    await br.close()


async def owner(pw, out):
    br, ctx, pg = await context(pw, 1440)
    res = {'login': await signin(pg, '/api/auth/login', B['owner'])}
    g = unwrap(await api(pg, '/api/admin/choice/neet-ug'))
    st = g.get('settings') or {}
    put = await api(pg, '/api/admin/choice/neet-ug', {'expected_revision': g.get('revision', st.get('revision', 0)) or 0, 'pick': True, 'random': True, 'max_questions': 180, 'max_per_subject': 45,
                    'minutes_per_question': st.get('minutes_per_question') or st.get('minutes') or {k: 1 for k in ('Physics', 'Chemistry', 'Botany', 'Zoology')}}, 'PUT')
    res['choice_open_put'] = (put['s'], str(put['j'])[:200] if put['s'] != 200 else '')
    await pg.goto(BASE + '/super-admin/choice', wait_until='networkidle'); await pg.wait_for_timeout(800)
    res['admin_choice_words'] = await words(pg)
    for path, sel in (('/super-admin/levels', 'levels-coming-soon'), ('/super-admin/score-200', 'score-admin-coming-soon')):
        await pg.goto(BASE + path, wait_until='networkidle')
        res[path] = await pg.locator(f'[data-testid={sel}]').count()
    await pg.goto(BASE + '/super-admin/exam/neet-ug/neet-ug:pyq', wait_until='networkidle'); await pg.wait_for_selector('[data-testid=master-type-title]', timeout=20000)
    await pg.click('[data-testid=type-write]')
    for y in ('2024', '2025', '2026'):
        await pg.fill('[data-testid=write-year]', y); await pg.wait_for_timeout(150)
        w = pg.locator('[data-testid=write-year-warning]')
        res['pyq_' + y] = (await w.get_attribute('data-state'), await w.inner_text()) if await w.count() else None
    res['errors'] = pg.errs
    out['owner'] = res
    await br.close()


async def main():
    out = {}
    sid = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json')).get('n180')
    async with async_playwright() as pw:
        await owner(pw, out)
        who = 0
        for width in (340, 390, 1440):
            for dark in (False, True):
                await player(pw, width, dark, out, sid, who); who += 1
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    asyncio.run(main())
