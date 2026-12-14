"""TEST-ONLY (NeetLive Phase 38, JRN-310..313 + pocket T): the Library walked on the NEET bridge (disposable DB) at 390 and 1440.
Setup (owner API, TEST only): 3 never-Live Draft PYQs + 1 once-Live PYQ (bridge) to the Library (one group), 2 never-Live Draft written
mocks to the Library (another group). 390: counts, type filter, search, the once-Live group's "Delete all" is off with its reason, no
sideways scroll. 1440: the same, then restore one, ZIP one group and "Sab ZIP mein download karo" (the ZIPs hold the right tests),
royal red on destructive buttons, "Delete all" on the never-Live group only after the confirmation tick, "Restore all". Screens → p38_eye/."""
import asyncio, io, json, os, sys, zipfile
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin, SIDE  # noqa: E402
from p24_walk import api, unwrap  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

EYE = '/app/memory/neetlive/p38_eye/'; os.makedirs(EYE, exist_ok=True)
LIVE_PYQ = next(v for k, v in B['pyq'].items() if k.isdigit())
ROYAL = (176, 18, 27)   # --danger #B0121B (the shadcn destructive token renders 175, 18, 26)
red = lambda c: all(abs(int(x) - y) <= 3 for x, y in zip(c[c.index('(') + 1:c.index(')')].split(',')[:3], ROYAL))


async def seed(pg):
    ids = {}
    for y in (2019, 2018, 2017):
        ids[f'd{y}'] = unwrap(await api(pg, '/api/admin/master/types/neet-ug:pyq/written', {'title': f'TEST NEET walk draft {y}', 'year': y}, 'POST'))['id']
    for n in (1, 2):
        ids[f'm{n}'] = unwrap(await api(pg, '/api/admin/master/types/neet-ug:mocks/written', {'title': f'TEST NEET walk mock {n}'}, 'POST'))['id']
    r = unwrap(await api(pg, '/api/admin/library/archive', {'ids': [LIVE_PYQ, *ids.values()]}, 'POST'))
    return ids, r


async def zip_names(pg, testid):
    async with pg.expect_download(timeout=60000) as d:
        await pg.click(f'[data-testid="{testid}"]')
    path = await (await d.value).path()
    with zipfile.ZipFile(path) as z:
        return z.namelist()


async def look(pg, width):
    o = {}
    await pg.goto(BASE + '/super-admin/library', wait_until='domcontentloaded'); await pg.wait_for_selector('[data-testid=library-stats]', timeout=40000)
    o['count'] = await pg.inner_text('[data-testid=library-stat-tests]')
    o['types'] = await pg.locator('[data-testid^=library-type-filters-]').count()
    o['once_live_note'] = await pg.locator('[data-testid="library-once-live-neet-ug:pyq"]').count()
    o['pyq_delete_all_off'] = await pg.locator('[data-testid="library-delete-group-neet-ug:pyq"]').is_disabled()
    o['mocks_delete_all_on'] = not await pg.locator('[data-testid="library-delete-group-neet-ug:mocks"]').is_disabled()
    await pg.click('[data-testid="library-type-filters-pyq"]'); await pg.wait_for_timeout(300)
    o['pyq_filter_groups'] = await pg.locator('[data-testid^=library-group-toggle-]').count()
    await pg.click('[data-testid="library-type-filters-all"]')
    await pg.fill('[data-testid=library-search]', '2019'); await pg.wait_for_timeout(400)
    o['search_groups'] = await pg.locator('[data-testid^=library-group-toggle-]').count()
    if not await pg.locator('[data-testid^=library-item-]').count() and o['search_groups']:
        await pg.locator('[data-testid^=library-group-toggle-]').first.click(); await pg.wait_for_timeout(300)
    o['search_rows'] = await pg.locator('[data-testid^=library-item-]').count()
    await pg.screenshot(path=EYE + f'library_search_{width}.png'); await pg.fill('[data-testid=library-search]', '')
    await pg.wait_for_timeout(300); await pg.screenshot(path=EYE + f'library_{width}.png'); o['sideways'] = await pg.evaluate(SIDE)
    return o


async def act(pg, ids):
    o = {}
    color = lambda t, p='color': pg.eval_on_selector(f'[data-testid="{t}"]', f'e => getComputedStyle(e).{p}')
    o['delete_all_red'] = await color('library-delete-group-neet-ug:mocks')
    na = next(i['id'] for i in unwrap(await api(pg, '/api/admin/library'))['items'] if i['title'].startswith('TEST_NA1'))   # the bridge's once-Live mock
    if not await pg.locator(f'[data-testid="library-item-{na}"]').count():
        await pg.click('[data-testid="library-group-toggle-neet-ug:mocks"]')
    await pg.wait_for_selector(f'[data-testid="library-restore-{na}"]', timeout=20000)
    await pg.click(f'[data-testid="library-restore-{na}"]'); await pg.click('[data-testid=library-restore-confirm]')
    await pg.wait_for_selector(f'[data-testid="library-item-{na}"]', state='detached', timeout=30000)
    o['after_restore_one'] = await pg.inner_text('[data-testid=library-stat-tests]')
    o['mocks_on_after'] = not await pg.locator('[data-testid="library-delete-group-neet-ug:mocks"]').is_disabled()
    await pg.check('[data-testid="library-select-group-neet-ug:pyq"]')   # many chosen with a once-Live paper = Delete all: off, with the reason
    o['batch_delete_off'] = await pg.locator('[data-testid=library-delete-selected]').is_disabled()
    o['batch_note'] = await pg.locator('[data-testid=library-batch-once-live]').count()
    await pg.click('[data-testid=library-clear-selection]')
    o['zip_group'] = await zip_names(pg, 'library-zip-neet-ug:pyq')
    o['zip_all'] = await zip_names(pg, 'library-zip-all')
    await pg.click('[data-testid="library-delete-group-neet-ug:mocks"]'); await pg.wait_for_selector('[data-testid=library-delete-dialog]')
    o['confirm_off_before_tick'] = await pg.locator('[data-testid=library-delete-confirm]').is_disabled()
    await pg.check('[data-testid=library-delete-sure]')
    o['confirm_red'] = await color('library-delete-confirm', 'backgroundColor')
    await pg.screenshot(path=EYE + 'library_delete_confirm_1440.png')
    await pg.click('[data-testid=library-delete-confirm]')
    await pg.wait_for_selector('[data-testid="library-group-neet-ug:mocks"]', state='detached', timeout=30000)
    o['after_delete_all'] = await pg.inner_text('[data-testid=library-stat-tests]')
    o['pyq_refused_api'] = (await api(pg, '/api/admin/library/delete', {'ids': [LIVE_PYQ, ids['d2018']], 'confirm': 'DELETE', 'group': True}, 'POST'))
    await pg.click('[data-testid="library-restore-group-neet-ug:pyq"]'); await pg.click('[data-testid=library-restore-confirm]')
    await pg.wait_for_selector('[data-testid=library-empty]', timeout=30000)
    await pg.screenshot(path=EYE + 'library_empty_1440.png')
    return o


async def main():
    out = {}
    async with async_playwright() as pw:
        br, ctx, pg = await context(pw, 390)
        try:
            await signin(pg, '/api/auth/login', B['owner'])
            ids, out['archived'] = await seed(pg)
            out['w390'] = await look(pg, 390); out['errors390'] = pg.errs
        finally:
            await br.close()
        br, ctx, pg = await context(pw, 1440)
        try:
            await signin(pg, '/api/auth/login', B['owner'])
            out['w1440'] = await look(pg, 1440); out['act'] = await act(pg, ids); out['errors1440'] = pg.errs
        finally:
            await br.close()
    a, w3, w14 = out['act'], out['w390'], out['w1440']
    refused = a['pyq_refused_api']
    tests = lambda names: sum(n.endswith('.json') and n != 'manifest.json' for n in names)
    checks = {
        'counts: 7 in the Library at 390 and 1440 (6 TEST walk papers + the bridge once-Live mock)': w3['count'] == w14['count'] == '7',
        'type filter + search (one row for "2019")': w3['types'] >= 3 and w3['pyq_filter_groups'] == 1 and w3['search_rows'] == w14['search_rows'] == 1,
        'once-Live groups: Delete all off with the reason (PYQ, and Mock Tests while the once-Live mock is in it); on once it is restored': all(w[k] for w in (w3, w14) for k in ('once_live_note', 'pyq_delete_all_off')) and not w3['mocks_delete_all_on'] and a['mocks_on_after'],
        'restore one (the once-Live mock): 6 left': a['after_restore_one'] == '6',
        'ZIP one group holds its 4 PYQ tests, Sab ZIP all 6': tests(a['zip_group']) == 4 and tests(a['zip_all']) == 6,
        'royal red: Delete all words and the confirm button': all(red(a[k]) for k in ('delete_all_red', 'confirm_red')),
        'batch: many chosen with a once-Live paper → Chune hue delete karo is off with the reason': a['batch_delete_off'] is True and a['batch_note'] == 1,
        'confirmation: Delete is off until the tick': a['confirm_off_before_tick'] is True,
        'Delete all on the never-Live group (after the tick): 4 left': a['after_delete_all'] == '4',
        'API: Delete all with a once-Live paper refused': 'kabhi Live nahi' in json.dumps(refused),
        'Restore all: the Library is empty': True,
        'no sideways scroll': not w3['sideways'] and not w14['sideways'],
        'no page errors': not out['errors390'] and not out['errors1440'],
    }
    print(json.dumps({'checks': checks, 'out': out}, default=str)[:4000])
    print('P38 LIBRARY WALK', 'OK' if all(checks.values()) else 'FAIL', [k for k, v in checks.items() if not v])


asyncio.run(main())
