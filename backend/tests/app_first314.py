"""TEST-ONLY iteration 314: App-first on Android, the server side. Throw-away isolated DB (left in place, never dropped); storage/AI mocked.
S  the owner's switch: starts Off; anyone may read it; only the owner may turn it (student / reviewer / signed-out refused; an extra or a
   missing field refused); every turn is audited.
G  the glimpse reads: 404 while Off; while On they need no sign-in and give the same names, dates and counts a signed-in student sees,
   with no question, option, answer or solution, paper ids replaced by g1, g2 …, no attempt; restricted / QA-only / hidden-exam papers
   stay out; a glimpse read writes nothing; signed-in reads are unchanged; Off again closes them at once.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/app_first314.py
"""
import asyncio
import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import RESULTS, H, T, check, client, seed, staff, student  # noqa: E402
from attempt_iso264 import paper  # noqa: E402

from tejas import structure  # noqa: E402

READS = ['/pyq/jee-main', '/score200/home', '/attempt-papers/jan-2027', '/choice/home', '/catalog/exams', '/catalog/exams/jee-main']
SECRETS = ('TEST_SECRET_SOLUTION', 'what is', '"answer"', '"solution"', '"options"', '"questions":[', 'TEST_PYQ', 'TEST_ATT', 'TEST_P1', 'TEST_C1')


async def counts():
    return {n: await T[n].count_documents({}) for n in await T.list_collection_names() if n != 'tejas_audits'}


async def switch_part(own, rev, kid, anon):
    r = await anon.get('/api/app-first')
    check('S: starts Off, readable signed out', r.status_code == 200 and r.json() == {'on': False}, (r.status_code, r.text))
    for who, c in (('signed-out', anon), ('student', kid), ('reviewer', rev)):
        r = await c.put('/api/admin/app-first', json={'on': True})
        check(f'S: {who} cannot turn it', r.status_code in (401, 403), (r.status_code, r.text[:160]))
    check('S: still Off after the refusals', (await anon.get('/api/app-first')).json() == {'on': False})
    for body in ({'on': True, 'x': 1}, {}, {'on': 'yes'}):
        r = await own.put('/api/admin/app-first', json=body)
        check(f'S: owner body {json.dumps(body)} refused', r.status_code == 422, (r.status_code, r.text[:160]))
    r = await own.put('/api/admin/app-first', json={'on': True})
    check('S: owner turns it On', r.status_code == 200 and r.json()['on'] is True and 'On' in r.json()['message'], r.text)
    a = await T.tejas_audits.find({'action': 'App-first switch'}, {'_id': 0, 'detail': 1, 'resource': 1}).to_list(10)
    check('S: the turn is audited', a == [{'resource': 'app_first', 'detail': 'on'}], a)
    check('S: everyone now reads On', (await anon.get('/api/app-first')).json() == {'on': True})


async def glimpse_part(own, kid, anon):
    before = await counts()
    seen = {}
    for p in READS:
        r = await anon.get('/api/glimpse' + p)
        seen[p] = r.json() if r.status_code == 200 else None
        check(f'G: {p} opens signed out', r.status_code == 200, (r.status_code, r.text[:200]))
        raw = r.text
        check(f'G: {p} carries no question, option, answer, solution or real paper id', not [s for s in SECRETS if s in raw],
              [s for s in SECRETS if s in raw])
    mine = {p: (await kid.get('/api/' + p.lstrip('/'))).json() for p in READS}
    pyq, mpyq = seen['/pyq/jee-main'], mine['/pyq/jee-main']
    check('G: PYQ: the same names, dates and counts the student sees', pyq and [(x['title'], x['exam_date'], x['count']) for x in pyq['items']]
          == [(x['title'], x['exam_date'], x['count']) for x in mpyq['items']] and pyq['total'] == mpyq['total'] == 1, (pyq, mpyq))
    check('G: PYQ: restricted and QA-only papers stay out', pyq and [x['exam_date'] for x in pyq['items']] == ['2024-01-27'],
          pyq and [(x['title'], x['exam_date']) for x in pyq['items']])
    check('G: PYQ: stand-in ids, no attempt', pyq and all(x['id'].startswith('g') and x['attempt'] is None and x['latest_result_id'] is None
                                                         and x['attempt_count'] == 0 for x in pyq['items']), pyq)
    att, matt = seen['/attempt-papers/jan-2027'], mine['/attempt-papers/jan-2027']
    check('G: 2027: the same paper names and counts, stand-in ids', att and [(x['title'], x['count']) for x in att['items']]
          == [(x['title'], x['count']) for x in matt['items']] and len(att['items']) == 1 and att['items'][0]['id'] == 'g1', (att, matt))
    ch, mch = seen['/choice/home'], mine['/choice/home']
    flat = lambda d: [(s['subject'] if 'subject' in s else s.get('name'), c['title'], c['count']) for s in d['subjects'] for c in s['chapters']]  # noqa: E731
    check('G: CHOICE: the same chapters and counts, stand-in ids, no attempt, made_today 0', ch and flat(ch) == flat(mch) and len(flat(ch)) >= 6
          and all(c['id'].startswith('g') and c['attempt'] is None for s in ch['subjects'] for c in s['chapters']) and ch['made_today'] == 0,
          (ch and flat(ch)[:3], mch and flat(mch)[:3]))
    s2 = seen['/score200/home']
    check('G: SCORE 200: the same series cards', s2 == mine['/score200/home'], (s2, mine['/score200/home']))
    ex = seen['/catalog/exams']
    check('G: exams: shown exams only, same as a student', ex and ex == mine['/catalog/exams'] and 'TEST_HIDDEN' not in json.dumps(ex)
          and all(e.get('shown', True) for e in ex['items']), ex)
    r = await anon.get('/api/glimpse/catalog/exams/' + HIDDEN)
    check('G: a hidden exam stays closed', r.status_code == 404, (r.status_code, r.text[:160]))
    check('G: JEE Main exam page: the same sections a student sees', seen['/catalog/exams/jee-main'] == mine['/catalog/exams/jee-main'])
    for bad in ('/glimpse/attempt-papers/BAD%20SLUG', '/glimpse/catalog/exams/x..y'):
        r = await anon.get('/api' + bad)
        check(f'G: odd slug {bad} refused', r.status_code in (404, 422), (r.status_code, r.text[:120]))
    for m in ('post', 'put', 'delete'):
        r = await getattr(anon, m)('/api/glimpse/pyq/jee-main')
        check(f'G: glimpse is read-only ({m.upper()} refused)', r.status_code in (403, 404, 405), (r.status_code, r.text[:120]))
    check('G: a glimpse read wrote nothing', await counts() == before)
    for p in ('/pyq/jee-main', '/choice/home', '/attempt-papers/jan-2027'):
        r = await anon.get('/api' + p)
        check(f'G: the real {p} still needs sign-in', r.status_code == 401, r.status_code)
    r = await own.put('/api/admin/app-first', json={'on': False})
    check('S: owner turns it Off', r.status_code == 200 and r.json()['on'] is False, r.text)
    shut = [(p, (await anon.get('/api/glimpse' + p)).status_code) for p in READS]
    check('G: Off closes every glimpse read at once (404)', all(c == 404 for _, c in shut), shut)
    check('S: everyone reads Off again', (await anon.get('/api/app-first')).json() == {'on': False})


HIDDEN = ''


async def main():
    global HIDDEN
    await seed()
    phone = '9' + str(uuid.uuid4().int)[:9]
    await T.tejas_sets.insert_many([paper('TEST_PYQ_A', '2024-01-27', 1, 'nta', catalog_section_id='jee-main:pyq', pyq_year=2024),
                                    paper('TEST_PYQ_R', '2024-01-29', 2, 'nta', catalog_section_id='jee-main:pyq', pyq_year=2024,
                                          audience='restricted', allowed_phones=['91' + phone]),
                                    paper('TEST_PYQ_Q', '2024-01-30', 1, 'nta', catalog_section_id='jee-main:pyq', pyq_year=2024, qa_only=True),
                                    paper('TEST_ATT_1', '2027-01-22', 1, 'memory')])
    other = await T.tejas_catalog_exams.find_one({'slug': {'$ne': 'jee-main'}}, {'slug': 1})
    HIDDEN = other['slug']
    await T.tejas_catalog_exams.update_one({'slug': HIDDEN}, {'$set': {'shown': False}})
    await structure.visibility(force=True)
    own, rev, kid, anon = await staff('owner'), await staff('reviewer'), await student(phone), client()
    await switch_part(own, rev, kid, anon)
    await glimpse_part(own, kid, anon)
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        print('left in place (not dropped):', H.TEST_DB)
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
