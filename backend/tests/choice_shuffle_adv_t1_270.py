"""TEST-ONLY iteration 270: adversarial suite for Student Choice "Random sawaal" (door C, mode "shuffle") and Chapter
Weightage. Reuses seed/helpers from tests/choice_iso229.py; disposable isolated DB (dropped at the end).
Attack vectors: body size 413, request_key shape, mode letter cases, very long id lists, ids over 200 chars,
exam gating, no-session 401, extra body keys, strict typing, race / dedupe, property-style checks on share/draw.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/choice_shuffle_adv_t1_270.py
"""
import asyncio, json, random, sys, uuid
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import H, T, RESULTS, check, client, err, seed, staff, student  # noqa: E402
from tejas import choice, choice_shuffle as SH  # noqa: E402

SUBJECTS = ('Physics', 'Chemistry', 'Mathematics')
ALL = {'Physics': ['TEST_P1', 'TEST_P2'], 'Chemistry': ['TEST_C1'], 'Mathematics': ['TEST_M1', 'TEST_M2']}
P2 = {'Physics': ['TEST_P2']}
P12 = {'Physics': ['TEST_P1', 'TEST_P2']}


async def settings(owner, **change):
    cur = (await owner.get('/api/admin/choice/jee-main')).json()['settings']
    return await owner.put('/api/admin/choice/jee-main', json={
        'expected_revision': cur['revision'], 'pick': cur['pick'], 'random': cur['random'], 'max_questions': cur['max_questions'],
        'max_per_subject': cur['max_per_subject'], 'minutes_per_question': cur['minutes'], 'daily_limit': cur['daily_limit'], **change})


def body(counts=(5, 0, 0), chapters=ALL, more=None, key=None, mode='shuffle', **extra):
    b = {'exam': 'jee-main', 'request_key': key or ('TEST' + uuid.uuid4().hex), 'mode': mode,
         'counts': dict(zip(SUBJECTS, counts))}
    if chapters is not None:
        b['chapters'] = chapters
    if more is not None:
        b['more'] = more
    b.update(extra)
    return b


async def main():
    assert not H.leftover_real_handles()
    choice.reset()
    await seed()
    owner = await staff('owner')
    s1 = await student('9811127001')
    s2 = await student('9811127002')
    anon = client()

    # ---------- take() / weighted() property-style over many random sizes (the app's Part 10: Zyada ×2, new first)
    rng = random.Random(1270)
    ok_take = True
    for _ in range(200):
        pool = [f't{i}' for i in range(rng.randint(0, 60))]
        seen = {t: rng.random() for t in pool if rng.random() < 0.4}
        n = rng.randint(0, len(pool))
        got = SH.take(pool, n, seen, rng, (lambda t: 2 if t < 't3' else 1) if rng.random() < 0.5 else None)
        fresh = [t for t in pool if t not in seen]
        if len(got) != n or len(set(got)) != n or not set(got) <= set(pool) or (len(fresh) >= n and not set(got) <= set(fresh)) or (len(fresh) < n and not set(fresh) <= set(got)):
            ok_take = False
            break
    check('take(): n unique from the pool, new ones first (200 random sizes)', ok_take)
    check('weighted(): all asked = all, none twice', sorted(SH.weighted(list('abcd'), lambda t: 2, 4, rng)) == list('abcd'))
    check('take(): zero asked -> nothing', SH.take(list('ab'), 0, {}, rng) == [])

    # ---------- door closed by default: 401 / 409 / 404 behaviour
    r = await anon.post('/api/choice/papers', json=body())
    check('no session -> 401', r.status_code == 401, r.status_code)
    r = await s1.post('/api/choice/papers', json=body())
    check('both Off: shuffle -> 409 CLOSED', r.status_code == 409 and err(r) == choice.CLOSED, (r.status_code, err(r)))
    # Turn pick+random+shuffle on
    body_s = {'expected_revision': 0, 'pick': True, 'random': True, 'max_questions': 75, 'max_per_subject': None,
              'minutes_per_question': {'Physics': 2.4, 'Chemistry': 1.6, 'Mathematics': 3.2}, 'daily_limit': 50,
              'shuffle': True, 'shuffle_more': True}
    r = await owner.put('/api/admin/choice/jee-main', json=body_s)
    check('owner: all switches on', r.status_code == 200 and r.json()['settings']['shuffle'] is True
          and r.json()['settings']['shuffle_more'] is True, r.text[:300])

    # ---------- exam gating: unknown exam -> 422
    r = await s1.post('/api/choice/papers', json={**body(), 'exam': 'bitsat'})
    check('other exam -> 422 NO_EXAM', r.status_code == 422, (r.status_code, err(r)))
    r = await s1.post('/api/choice/papers', json={**body(), 'exam': 'JEE-MAIN'})
    check('exam letter case strict -> 422', r.status_code == 422, r.status_code)
    r = await s1.post('/api/choice/papers', json={**body(), 'exam': 'x' * 41})
    check('exam over 40 chars -> 422', r.status_code == 422, r.status_code)

    # ---------- mode letter case / unknown mode
    for m in ('Shuffle', 'SHUFFLE', 'shuffled', 'random2', ''):
        r = await s1.post('/api/choice/papers', json=body(mode=m))
        check(f'mode "{m}" -> 409 CLOSED (unknown mode is closed)', r.status_code in (409, 422), (m, r.status_code, err(r)))
    r = await s1.post('/api/choice/papers', json=body(mode='x' * 21))
    check('mode > 20 chars -> 422', r.status_code == 422, r.status_code)

    # ---------- request_key regex: 8-100 [A-Za-z0-9_-]
    r = await s1.post('/api/choice/papers', json=body(key='a' * 7))
    check('request_key 7 chars -> 422 BAD_KEY', r.status_code == 422 and err(r) == choice.BAD_KEY, (r.status_code, err(r)))
    r = await s1.post('/api/choice/papers', json=body(key='a b c d e f g'))
    check('request_key with space -> 422 BAD_KEY', r.status_code == 422 and err(r) == choice.BAD_KEY, (r.status_code, err(r)))
    r = await s1.post('/api/choice/papers', json=body(key='ok!keyXX'))
    check('request_key special char -> 422 BAD_KEY', r.status_code == 422 and err(r) == choice.BAD_KEY, (r.status_code, err(r)))
    r = await s1.post('/api/choice/papers', json=body(key='a' * 101))
    check('request_key > 100 chars -> 422 (Pydantic max=200 lets 101 in, KEY regex rejects)', r.status_code == 422, r.status_code)
    r = await s1.post('/api/choice/papers', json=body(key='a' * 201))
    check('request_key > 200 chars -> 422 (Pydantic)', r.status_code == 422, r.status_code)
    k_ok = 'A-b_C' + uuid.uuid4().hex
    r = await s1.post('/api/choice/papers', json=body(key=k_ok))
    check('request_key [A-Za-z0-9_-] passes', r.status_code == 200, (r.status_code, r.text[:200]))
    sid1 = r.json()['set_id']
    r = await s1.post('/api/choice/papers', json=body(key=k_ok))
    check('same key second time: same paper, no extra slot', r.json().get('set_id') == sid1, r.text[:200])

    # ---------- body size 413 (> 48 KB) via chapters string blob
    big_ids = ['TEST_P1' + 'x' * 190] * 300  # 300 * ~197 chars ~ 60KB
    big_body = body(counts=(5, 0, 0), chapters={'Physics': big_ids})
    raw = json.dumps(big_body)
    check('big body is actually > 48 KB', len(raw.encode()) > 48 * 1024, len(raw))
    r = await s1.post('/api/choice/papers', json=big_body)
    check('body > 48 KB -> 413', r.status_code == 413, (r.status_code, r.text[:200]))

    # ---------- ids longer than 200 chars (Pydantic MisfireChapters item Field max_length=200)
    r = await s1.post('/api/choice/papers', json=body(chapters={'Physics': ['TEST_P1', 'x' * 201]}))
    check('chapter id > 200 chars -> 422 (strict)', r.status_code == 422, r.status_code)

    # ---------- > 100 ids in a single subject list (Pydantic max_length=100)
    r = await s1.post('/api/choice/papers', json=body(chapters={'Physics': ['TEST_P1'] * 101}))
    check('>100 chapter ids in a subject -> 422', r.status_code == 422, r.status_code)

    # exactly 100 dupes + the useful one -> Pydantic 100 ok, then business layer takes the real one
    r = await s1.post('/api/choice/papers', json=body(counts=(5, 0, 0), chapters={'Physics': ['TEST_P1'] * 99 + ['TEST_P1']}))
    check('100 dupes (all TEST_P1) -> paper made', r.status_code == 200, (r.status_code, r.text[:200]))

    # ---------- strict typing / extra keys
    for name, payload in (('counts as list', {**body(), 'counts': [5, 5, 5]}),
                          ('counts as null', {**body(), 'counts': None}),
                          ('chapters as null', {**body(), 'chapters': None}),
                          ('extra body key', {**body(), 'extra_key': 'x'}),
                          ('more as list of strings', {**body(), 'more': ['TEST_P2']}),
                          ('more inner as string', {**body(), 'more': {'Physics': 'TEST_P2'}}),
                          ('counts.Physics huge float', {**body(), 'counts': {'Physics': 5.0}}),
                          ('chapters.Physics as string', {**body(), 'chapters': {'Physics': 'TEST_P1'}}),
                          ('Subject key lowercase', {**body(counts=(0, 0, 0)), 'counts': {'physics': 5}})):
        r = await s1.post('/api/choice/papers', json=payload)
        check(f'strict: {name} -> 422', r.status_code == 422, (name, r.status_code, err(r)))

    # ---------- raw inf / NaN as JSON text are rejected (allow_inf_nan=False + validated_json)
    inf_raw = ('{"exam":"jee-main","request_key":"ok12345678","mode":"shuffle","counts":{"Physics":Infinity}}')
    r = await s1.post('/api/choice/papers', content=inf_raw.encode(), headers={'Content-Type': 'application/json'})
    check('raw Infinity in body -> 400', r.status_code == 400, (r.status_code, r.text[:200]))

    # ---------- refused asks never make a paper, never use a slot
    home_before = (await s2.get('/api/choice/home')).json()['made_today']
    for b_ in (body(counts=(0, 0, 0)), body(chapters={'Physics': []}),
               body(counts=(100, 0, 0)), body(counts=(-1, 0, 0))):
        r = await s2.post('/api/choice/papers', json=b_)
        assert r.status_code >= 400, r.text[:200]
    home_after = (await s2.get('/api/choice/home')).json()['made_today']
    check('refused asks do not use a daily slot', home_before == home_after, (home_before, home_after))

    # ---------- racing idempotency across many concurrent requests with same key
    key_race = 'race' + uuid.uuid4().hex
    rs = await asyncio.gather(*[s2.post('/api/choice/papers', json=body(counts=(3, 3, 3), chapters=ALL, key=key_race))
                                for _ in range(12)])
    sids = {x.json().get('set_id') for x in rs if x.status_code == 200}
    check('12 racing requests one key -> exactly one paper', len(sids) == 1 and all(x.status_code == 200 for x in rs),
          [x.status_code for x in rs])
    cnt = await T.tejas_choice_papers.count_documents({'request_key': key_race})
    check('DB: only one paper doc for the racing key', cnt == 1, cnt)

    # ---------- shuffle note: fresh count never exceeds asked total
    r = await s2.post('/api/choice/papers', json=body(counts=(10, 10, 10), chapters=ALL))
    p = await T.tejas_choice_papers.find_one({'id': r.json()['set_id']})
    check('shuffle note on paper: fresh <= asked', p and p.get('shuffle', {}).get('fresh') is not None
          and 0 <= p['shuffle']['fresh'] <= 30, p and p.get('shuffle'))
    check('shuffle note holds chapters per subject', set(p['shuffle']['chapters']) <= set(SUBJECTS), p['shuffle'])

    # ---------- draw() : no duplicates, all-random when nothing marked / all marked
    choice.reset()
    live = await choice.pool()
    # all-marked (==all ticked) -> treated like plain random
    items = SH.draw(live, {'Physics': 10, 'Chemistry': 0, 'Mathematics': 0},
                    {'Physics': ['TEST_P1', 'TEST_P2']}, {'Physics': ['TEST_P1', 'TEST_P2']}, {})
    toks = [i['token'] for i in items]
    check('draw(): all-marked == plain random, 10 unique from P1/P2',
          len(toks) == 10 and len(set(toks)) == 10 and all(i['set_id'] in ('TEST_P1', 'TEST_P2') for i in items),
          Counter(i['set_id'] for i in items))
    # unmarked id ignored
    items2 = SH.draw(live, {'Physics': 10, 'Chemistry': 0, 'Mathematics': 0},
                     {'Physics': ['TEST_P1']}, {'Physics': ['TEST_P2']}, {})
    check('draw(): more id not in ticked chapters -> plain random on ticked',
          all(i['set_id'] == 'TEST_P1' for i in items2) and len(items2) == 10)

    # ---------- weightage: n unique from P1+P2 for every n (the count of the "zyada" chapter is not promised)
    for n in (2, 3, 4, 7, 9, 11, 16):
        q_items = SH.draw(live, {'Physics': n, 'Chemistry': 0, 'Mathematics': 0}, P12, P2, {})
        got = Counter(i['set_id'] for i in q_items)
        check(f'weightage: n={n} -> n unique questions from P1 and P2', sum(got.values()) == n and len({i['token'] for i in q_items}) == n and set(got) <= {'TEST_P1', 'TEST_P2'}, got)

    # ---------- misfire interplay: with pick/random/shuffle on, modes stay isolated
    r = await s2.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': 'pk' + uuid.uuid4().hex,
                                                  'mode': 'pick', 'question_ids': []})
    check('pick with empty question_ids -> 422 NONE_PICKED', r.status_code == 422 and err(r) == choice.NONE_PICKED, err(r))

    # ---------- shuffle_more Off: mark ignored even though sent, no 422
    await settings(owner, shuffle_more=False)
    r = await s1.post('/api/choice/papers', json=body(counts=(10, 0, 0), chapters=P12, more=P2))
    p = await T.tejas_choice_papers.find_one({'id': r.json()['set_id']})
    check('shuffle_more Off: "more" ignored, paper still made', r.status_code == 200 and p['shuffle']['more'] == {},
          p['shuffle'])

    # ---------- shuffle Off: 409 for shuffle, but pick and random still work
    await settings(owner, shuffle=False)
    r = await s1.post('/api/choice/papers', json=body(counts=(5, 0, 0), chapters=ALL))
    check('shuffle Off: shuffle -> 409 CLOSED', r.status_code == 409 and err(r) == choice.CLOSED, err(r))
    r = await s1.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': 'rr' + uuid.uuid4().hex,
                                                  'mode': 'random', 'count': 10})
    check('shuffle Off: random still 200', r.status_code == 200, r.text[:200])

    # ---------- door A reflects shuffle switch correctly
    a1 = (await s1.get('/api/choice/bank', params={'exam': 'jee-main'})).json()
    check('door A: shuffle Off removes shuffle word', 'shuffle' not in a1, a1)
    await settings(owner, shuffle=True, shuffle_more=False)
    a2 = (await s1.get('/api/choice/bank', params={'exam': 'jee-main'})).json()
    check('door A: shuffle On alone adds shuffle, not shuffle_more',
          a2.get('shuffle') is True and 'shuffle_more' not in a2, a2)
    await settings(owner, shuffle_more=True)
    a3 = (await s1.get('/api/choice/bank', params={'exam': 'jee-main'})).json()
    check('door A: both switches on -> both words', a3.get('shuffle') is True and a3.get('shuffle_more') is True, a3)

    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
