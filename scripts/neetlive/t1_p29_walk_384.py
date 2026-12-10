"""TEST-ONLY T1 iteration 384 (Phase 29, JRN-240/243/244): independent walk on the NEET bridge (its own disposable DB).
Seeds TEST High Chance items in the BRIDGE DB only, opens the 4 subjects as the bridge's TEST owner, then:
owner /super-admin/high-chance at 390/1440 (tabs, unit rows per panel (top-level testids only), NMC source, Tag Bank, no JEE words, sideways,
page errors, api 4xx/5xx); student /high-chance (4 boxes, exam=neet-ug on every HC call, no jee-main), ?subject=zoology unit list
'list dekh li', Random mock made from the UI.
Run: cd /app/backend && bash /root/p2/solo.sh bash /app/scripts/neetlive/neet_bridge_run.sh scripts/neetlive/t1_p29_walk_384.py"""
import asyncio, json, os, re, sys, time, uuid
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin, SIDE  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402

SUBJ = ('Physics', 'Chemistry', 'Botany', 'Zoology')
CODE = {'Physics': 'phy', 'Chemistry': 'chem', 'Botany': 'bot', 'Zoology': 'zoo'}
JEE = re.compile(r'\bMAT-|Mathematics|\bMaths\b|JEE Main|NTA JEE')
CH = {'Physics': ['Ray Optics and Optical Instruments', 'Kinetic Theory'], 'Chemistry': ['Biomolecules', 'Chemical Kinetics'],
      'Botany': ['Plant Kingdom', 'Photosynthesis in Higher Plants'], 'Zoology': ['Biomolecules', 'Human Reproduction']}


async def seed():
    dbn = os.environ['BRIDGE_DB']
    assert dbn.startswith('tejas_isolated_'), dbn
    env = dict(l.strip().split('=', 1) for l in open('/app/backend/.env') if l.startswith('MONGO_URL='))
    db = AsyncIOMotorClient(env['MONGO_URL'].strip('"'))[dbn]
    rows, n = [], 0
    for s in SUBJ:
        for c in CH[s]:
            for _ in range(4):
                n += 1
                iid = f'hc-{CODE[s]}-{n:012x}'
                rows.append({'_id': iid, 'id': iid, 'subject': s, 'import_id': 'TEST_imp384w', 'import_title': 'TEST 384 walk', 'source_number': n, 'position': n,
                             'removed': False, 'chapter': c, 'tag': '', 'score': None, 'level': None, 'added_at': time.time(), 'added_by': 'TEST',
                             'question': {'id': f'TEST_q384w_{n}', 'number': n, 'subject': s, 'section': s, 'type': 'mcq', 'render_mode': 'written',
                                          'text': f'TEST 384 {s} question {n}: pick one.', 'options': ['a', 'b', 'c', 'd'], 'answer': 'A'}})
    await db.tejas_hc_items.insert_many(rows)
    return len(rows)


async def owner_api(pg, method, path, body=None):
    return await pg.evaluate("([m, p, b]) => fetch(p, {method: m, headers: {'Content-Type': 'application/json'}, body: b ? JSON.stringify(b) : undefined, credentials: 'include'})"
                             ".then(async r => [r.status, await r.text()])", [method, path, body])


async def main():
    out = {'seeded': await seed()}
    async with async_playwright() as pw:
        for w in (390, 1440):
            br, ctx, pg = await context(pw, w, False)
            errs, bad, row = [], [], {}
            pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
            pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-80:]}') if '/api/' in r.url and r.status >= 400 else None)
            await signin(pg, '/api/auth/login', B['owner'])
            if w == 390:
                st, tx = await owner_api(pg, 'GET', '/api/admin/high-chance/neet-ug')
                rev = json.loads(tx).get('revision', 0) if st == 200 else 0
                st2, tx2 = await owner_api(pg, 'PUT', '/api/admin/high-chance/neet-ug/settings', {'open': {s: True for s in SUBJ}, 'expected_revision': rev})
                out['open'] = (st, st2, tx2[:120] if st2 != 200 else '')
            await pg.goto(BASE + '/super-admin/high-chance', wait_until='networkidle')
            body = ''
            row['tabs'] = await pg.locator('[data-testid^=hc-admin-tab-]').count()
            for s in SUBJ:
                k = s.lower()
                tab = pg.locator(f'[data-testid=hc-admin-tab-{k}]')
                if await tab.count():
                    await tab.first.click()
                p = pg.locator(f'[data-testid=hc-admin-subject-{k}]')
                try:
                    await p.locator('[data-testid^=hc-gaps-unit-]').first.wait_for(timeout=20000)
                except Exception as e:   # noqa: BLE001
                    row[k + '_wait'] = str(e)[:80]
                ids = await p.locator('[data-testid^=hc-gaps-unit-]').evaluate_all("els => els.map(e => e.dataset.testid)")
                top = [i for i in ids if re.fullmatch(r'hc-gaps-unit-\d+', i)]
                gtext = await p.locator('[data-testid=hc-gaps]').inner_text() if await p.locator('[data-testid=hc-gaps]').count() else ''
                row[k] = {'panel': await p.count(), 'units': len(top), 'nmc_source': 'NMC NEET UG syllabus' in gtext,
                          'tagbank': await p.locator('[data-testid^=hc-tagbank]').count(), 'items': await p.locator('[data-testid^=hc-admin-item-]').count()}
                if s == 'Zoology':
                    row['zoo_has_human_physiology'] = 'Human Physiology' in gtext and 'Plant Physiology' not in gtext
                body += await pg.inner_text('body')
            row['maths_panel'] = await pg.locator('[data-testid=hc-admin-subject-mathematics], [data-testid=hc-admin-tab-mathematics]').count()
            row['jee_words'] = sorted(set(JEE.findall(body)))
            row['sideways'], row['errors'], row['api_bad'] = await pg.evaluate(SIDE), errs, bad
            await pg.screenshot(path=f'/root/p2/t1_384_admin_hc_{w}.jpg', quality=40, type='jpeg')
            await br.close()
            # student
            br, ctx, pg = await context(pw, w, False)
            errs2, bad2, calls = [], [], []
            pg.on('pageerror', lambda e: errs2.append(str(e)[:160]))
            pg.on('response', lambda r: bad2.append(f'{r.status} {r.url[-80:]}') if '/api/' in r.url and r.status >= 400 else None)
            pg.on('request', lambda r: calls.append(r.url.split('/api/', 1)[1][:90]) if '/api/high-chance' in r.url or '/api/choice' in r.url else None)
            srow = {'login': await signin(pg, '/api/auth/phone', {'phone': B['phones'][0], 'pin': B['pin']})}
            await pg.goto(BASE + '/high-chance', wait_until='networkidle'); await pg.wait_for_timeout(1500)
            srow['boxes'] = await pg.locator('[data-testid^=hc-box-]').count()
            srow['box_ids'] = await pg.locator('[data-testid^=hc-box-]').evaluate_all("els => els.map(e => e.dataset.testid)")
            sb = await pg.inner_text('body')
            await pg.screenshot(path=f'/root/p2/t1_384_student_hc_{w}.jpg', quality=40, type='jpeg')
            await pg.goto(BASE + '/high-chance?subject=zoology', wait_until='networkidle'); await pg.wait_for_timeout(1500)
            cu = pg.locator('[data-testid=hc-cov-units]')
            srow['cov_units'] = await cu.count()
            srow['cov_text'] = (await cu.inner_text())[:200] if await cu.count() else ''
            sb += await pg.inner_text('body')
            srow['sideways_subject'] = await pg.evaluate(SIDE)
            await pg.screenshot(path=f'/root/p2/t1_384_student_zoo_{w}.jpg', quality=40, type='jpeg')
            if w == 1440:
                go = pg.locator('[data-testid=hc-random-go]')
                srow['go'] = await go.count()
                if await go.count():
                    await go.first.click()
                    mk = pg.locator('[role=dialog] [data-testid$=-make]')
                    await mk.first.wait_for(timeout=10000)
                    await mk.first.click()
                    try:
                        await pg.wait_for_url('**/sets/**', timeout=20000); srow['mock_made'] = pg.url.split('/sets/')[1][:40]
                        await pg.wait_for_timeout(2500)
                        srow['set_page_text'] = (await pg.inner_text('body'))[:300].replace('\n', ' | ')
                        await pg.screenshot(path='/root/p2/t1_384_student_set_1440.jpg', quality=40, type='jpeg')
                    except Exception as e:   # noqa: BLE001
                        srow['mock_made'] = 'NO ' + str(e)[:80]
                        await pg.screenshot(path='/root/p2/t1_384_student_go_fail.jpg', quality=40, type='jpeg')
            srow['jee_words'] = sorted(set(JEE.findall(sb)))
            await pg.goto(BASE + '/high-chance?cw=weightage', wait_until='networkidle'); await pg.wait_for_timeout(1500)
            cl = pg.locator('[data-testid^=hc-cw-chapter-]')
            cids = await cl.evaluate_all("els => els.map(e => e.dataset.testid)")
            srow['cw'] = {'page': await pg.locator('[data-testid=hc-cw-page]').count(), 'closed': await pg.locator('[data-testid=hc-cw-closed]').count(),
                          'chapters': len([c for c in cids if re.fullmatch(r'hc-cw-chapter-\d+', c)]), 'sideways': await pg.evaluate(SIDE),
                          'text_has_zoology': 'Zoology' in await pg.inner_text('body') or 'Human Reproduction' in await pg.inner_text('body')}
            sb += await pg.inner_text('body')
            await pg.screenshot(path=f'/root/p2/t1_384_student_cw_{w}.jpg', quality=40, type='jpeg')
            srow['jee_words'] = sorted(set(JEE.findall(sb)))
            srow['jee_calls'] = [c for c in calls if 'jee-main' in c]
            srow['neet_calls'] = sorted(set(c.split('?')[0] for c in calls if 'neet-ug' in c))
            srow['sideways'], srow['errors'], srow['api_bad'] = await pg.evaluate(SIDE), errs2, bad2
            row['student'] = srow
            await br.close()
            out[str(w)] = row
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    asyncio.run(main())
