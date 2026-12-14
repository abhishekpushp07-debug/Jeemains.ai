"""TEST-ONLY (4 Dec): Score 200 type / skill for a bank applied before the tags door. Live (deployer read, 4 Dec) has 1,800 items a series with
primary chapter / topic / subtopic but no style / skill, so the app and website never get the "type" and "skill" tags. This builds the same
state on an isolated DB (real PDF + real DNA file, Lagao, then style / skill taken off every item), shows the door without them, then one
15-minute upkeep run fills both from the bank's own DNA file: every item exactly as the DNA says, nothing else changed (no version, crop or
mock change), the second run does nothing, a broken fill never stops the upkeep.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/t200_fill1e.py bloodline   (or wingfire)
"""
import asyncio
import sys
import time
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


def bare(x):
    return {k: v for k, v in x.items() if k not in ('style', 'skill')}


async def upkeep():
    from tejas import jobs
    await T.tejas_operations.update_one({'id': 'maintenance'}, {'$set': {'last_run': 1}}, upsert=True)
    await jobs.maintenance()


async def main():
    assert not H.leftover_real_handles()
    from tejas import question_tags as QT
    from tejas import structure, t200_meta
    from tejas import t200_store as S
    from tejas.t200_check import skill_of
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
    await own.post(f'{A}/{SERIES}/mocks/1/crop-check', json={'ok': True, 'note': 'TEST'})
    r = await own.post(f'{A}/{SERIES}/mocks/1/live', json={'on': True})
    pid = r.json().get('paper_id')
    check('Mock 01 Live', r.status_code == 200 and pid, r.text[:200])
    lv = (await own.get('/api/admin/levels/jee-main')).json()
    r = await own.put('/api/admin/levels/jee-main/switch', json={'home': 'tags', 'on': True, 'expected_revision': lv.get('revision', 0)})
    check('owner turns "Tags students ko" On', r.status_code == 200, r.text[:200])

    # the bank as it is on live: applied before 1 Dec, no style / skill on any item
    await T.tejas_t200_items.update_many({'series': SERIES}, {'$unset': {'style': 1, 'skill': 1}})
    before = {x['_id']: x async for x in T.tejas_t200_items.find({'series': SERIES})}
    bank0 = await T.tejas_t200_banks.find_one({'_id': SERIES})
    mocks0 = {m['_id']: m async for m in T.tejas_t200_mocks.find({'series': SERIES})}
    QT.forget()
    d = (await own.get(f'/api/question-tags/{pid}')).json()
    got = [x['tags'] for x in d.get('questions') or []]
    check('live today: 75 questions with topic, but no type and no skill (the owner\'s report)',
          len(got) == 75 and all(t.get('topic') and 'type' not in t and 'skill' not in t for t in got), got[:1])

    # one 15-minute upkeep run fills them from the bank's own DNA file
    await upkeep()
    ok = await wait(lambda: T.tejas_t200_items.count_documents({'series': SERIES, 'style': {'$exists': False}}), lambda n: n == 0, 120, 1)
    check('one upkeep run: every one of the 1,800 items has its type and skill', ok == 0 and len(before) == 1800, ok)
    dna = t200_meta.read_meta((SRC / meta_name).read_bytes(), meta_name)['items']
    after = {x['_id']: x async for x in T.tejas_t200_items.find({'series': SERIES})}
    wrong = [k for k, x in after.items() if (x.get('style'), x.get('skill')) != (str(t200_meta.tag(dna[x['qid']], 'Question style') or ''), skill_of(dna[x['qid']]))]
    check('each exactly as its DNA record says', not wrong and all(x.get('style') and x.get('skill') for x in after.values()), wrong[:3])
    changed = [k for k in before if bare(after[k]) != bare(before[k])]
    check('no other field of any item changed (rev, version, crop, hold, release ...)', not changed, changed[:3])
    bank1 = await T.tejas_t200_banks.find_one({'_id': SERIES})
    check('bank version, crop and history unchanged', all(bank1.get(k) == bank0.get(k) for k in ('version', 'crop', 'history', 'applied_at', 'live', 'weightage_on')),
          {k: (bank0.get(k), bank1.get(k)) for k in ('version', 'applied_at')})
    check('bank remembers the file it filled from', bank1.get('tags_from') == bank0.get('meta_file') and bank1.get('tags_filled') == 1800, (bank1.get('tags_from'), bank1.get('tags_filled')))
    mocks1 = {m['_id']: m async for m in T.tejas_t200_mocks.find({'series': SERIES})}
    check('no mock changed (status, ids, version)', mocks1 == mocks0)

    QT.forget()
    d = (await own.get(f'/api/question-tags/{pid}')).json()
    ids = (await T.tejas_t200_mocks.find_one({'_id': f'{SERIES}:1'}))['ids']
    got = {x['question_id']: x['tags'] for x in d.get('questions') or []}
    want = {token_of(SERIES, q): expected(dna[q], NAME[SERIES], QT.short) for q in ids}
    diff = [q for q in want if got.get(q) != want[q]]
    check('tags door: all 75 questions now carry all six DNA tags, type and skill included', len(got) == 75 and not diff, diff[:2])

    # once per file: the next run reads nothing
    keep = S.source_bytes

    async def never(fid):
        raise AssertionError('TEST: the DNA file was read again')
    S.source_bytes = never
    try:
        n = await S.fill_tags()
    finally:
        S.source_bytes = keep
    check('second run: nothing to do, the file is not read again', n == 0)

    # a broken fill: never raises, the bank is tried again next time
    await T.tejas_t200_items.update_one({'_id': next(iter(after))}, {'$unset': {'style': 1, 'skill': 1}})
    await T.tejas_t200_banks.update_one({'_id': SERIES}, {'$unset': {'tags_from': 1}})

    async def gone(fid):
        raise LookupError('TEST: DNA file missing')
    S.source_bytes = gone
    try:
        n = await S.fill_tags()
    finally:
        S.source_bytes = keep
    b = await T.tejas_t200_banks.find_one({'_id': SERIES})
    check('DNA file unreadable: no error, nothing marked done (tried again next run)', n == 0 and 'tags_from' not in b)
    check('... and the next run fills the one item', await S.fill_tags() == 1)

    real_fill = S.fill_tags

    async def broken():
        raise RuntimeError('TEST: fill broken')
    S.fill_tags = broken
    try:
        await upkeep()
        await asyncio.sleep(0.3)
    finally:
        S.fill_tags = real_fill
    m = await T.tejas_operations.find_one({'id': 'maintenance'})
    check('fenced: a broken fill does not stop the upkeep (its record is written)', (m or {}).get('last_run', 0) > 1, (m or {}).get('last_run'))
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} t200_fill1e_{SERIES} {int(time.time())}\n')
        f = [x for x in RESULTS if not x[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')

asyncio.run(run())
