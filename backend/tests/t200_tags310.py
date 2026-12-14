"""TEST-ONLY iteration 310 (pocket 4): Score 200 tags on the tags door, on an isolated DB (dropped afterwards).
Bloodline = PDF + Bloodline_Final_DNA.xlsx, Wing Fire = PDF + Wing_Fire_Source_Text.txt. Dry run -> Lagao -> crop job -> Mock 01 Live, then
GET /api/question-tags/<paper>: 404 while the owner's "Tags students ko" is Off; with it On, all 75 questions carry topic / subtopic / concept
(primary chapter / topic / subtopic), type (question style), skill (largest of F01-F05) and source (the bank's name), each <= 40 characters,
exactly as the DNA file says.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/t200_tags310.py bloodline   (or wingfire)
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t200_iso306 import RESULTS, SRC, A, H, T, check, staff, upload, wait  # noqa: E402

SERIES = sys.argv[1] if len(sys.argv) > 1 else 'bloodline'
FILES = {'bloodline': ('Bloodline_Question_Bank.pdf', 'xlsx', 'Bloodline_Final_DNA.xlsx'),
         'wingfire': ('Wing_Fire_Question_Bank.pdf', 'text', 'Wing_Fire_Source_Text.txt')}
FIVE = (('F01 /85', 'Concept'), ('F02 /85', 'Reasoning'), ('F03 /85', 'Calculation'), ('F04 /85', 'Recall'), ('F05 /85', 'Interpretation'))


def expected(rec, name, short):
    t, f = rec['tags'], rec['factors']
    scores = [(float(f[k]), n) for k, n in FIVE if f.get(k) is not None]
    best = max(scores, key=lambda x: x[0])[1] if scores else ''
    want = {'topic': short(t.get('Primary chapter')), 'subtopic': short(t.get('Primary topic')), 'concept': short(t.get('Primary subtopic')),
            'type': short(t.get('Question style')), 'skill': best, 'source': name}
    return {k: v for k, v in want.items() if v}


async def main():
    assert not H.leftover_real_handles()
    from tejas import structure, t200_meta
    from tejas.question_tags import short
    from tejas.t200_papers import token_of
    from tejas.t200_read import NAME
    await H.tdbmod.indexes()
    await structure.seed()
    own = await staff('owner')
    pdf_name, role, meta_name = FILES[SERIES]
    pdf, _ = await upload(own, SERIES, 'pdf', SRC / pdf_name)
    meta, _ = await upload(own, SERIES, role, SRC / meta_name)
    iid = (await own.post(A + '/imports', json={'series': SERIES, 'pdf': pdf, 'meta': meta})).json()['id']
    v = (await wait(lambda: own.get(f'{A}/imports/{iid}'), lambda r: r.json()['state'] in ('ready', 'failed'), 300)).json()
    check('dry run ready', v['state'] == 'ready', v.get('say'))
    check('Lagao', (await own.post(f'{A}/imports/{iid}/apply')).status_code == 200)
    st = await wait(lambda: own.get(A), lambda r: (r.json()['series'][SERIES]['crop'] or {}).get('state') in ('done', 'failed'), 400, 3)
    check('crop job done', (st.json()['series'][SERIES]['crop'] or {}).get('state') == 'done')
    rows = await T.tejas_t200_items.find({'series': SERIES}, {'_id': 0, 'style': 1, 'skill': 1}).to_list(None)
    check('Lagao gave every item its type and skill', len(rows) == 1800 and all(x.get('style') and x.get('skill') for x in rows),
          sum(1 for x in rows if not (x.get('style') and x.get('skill'))))
    await own.post(f'{A}/{SERIES}/mocks/1/crop-check', json={'ok': True, 'note': 'TEST'})
    r = await own.post(f'{A}/{SERIES}/mocks/1/live', json={'on': True})
    pid = r.json().get('paper_id')
    check('Mock 01 Live', r.status_code == 200 and pid, r.text[:200])
    anon = H.client_anon if hasattr(H, 'client_anon') else own
    check('tags door 404 while "Tags students ko" is Off', (await anon.get(f'/api/question-tags/{pid}')).status_code == 404)
    lv = (await own.get('/api/admin/levels/jee-main')).json()
    r = await own.put('/api/admin/levels/jee-main/switch', json={'home': 'tags', 'on': True, 'expected_revision': lv.get('revision', 0)})
    check('owner turns "Tags students ko" On', r.status_code == 200, r.text[:200])
    d = (await anon.get(f'/api/question-tags/{pid}')).json()
    ids = (await T.tejas_t200_mocks.find_one({'_id': f'{SERIES}:1'}))['ids']
    dna = t200_meta.read_meta((SRC / meta_name).read_bytes(), meta_name)['items']
    got = {x['question_id']: x['tags'] for x in d.get('questions') or []}
    want = {token_of(SERIES, q): expected(dna[q], NAME[SERIES], short) for q in ids}
    diff = [(q, got.get(token_of(SERIES, q)), want[token_of(SERIES, q)]) for q in ids if got.get(token_of(SERIES, q)) != want[token_of(SERIES, q)]]
    check('all 75 questions carry exactly the DNA tags', len(got) == 75 and not diff, diff[:2])
    check('six tags each, every one 40 characters at most', all(len(t) == 6 and all(len(v) <= 40 for v in t.values()) for t in got.values()))
    check('skill is one of the five AITS words', {t['skill'] for t in got.values()} <= {n for _, n in FIVE}, {t.get('skill') for t in got.values()})
    print('sample', next(iter(got.values()), None))
    f = [x for x in RESULTS if not x[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


async def run():
    try:
        await main()
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # this run's throw-away DB only
        print('dropped', H.TEST_DB, flush=True)

asyncio.run(run())
