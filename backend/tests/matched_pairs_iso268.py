"""TEST-ONLY iteration 268: Matched, count v2, pocket 1 (Phase 2). Every match is a named pair with a match %: the server's score of the
AI's seven verdicts for a pair the AI checked, the tags' % (never above 50) for one it did not; in one mock an AITS question keeps one
pair and a real question is used once. The old count is not changed and nothing is written.
Throw-away isolated DB (dropped at the end); storage mocked; the AI is a script (no paid call, ever).
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/matched_pairs_iso268.py
"""
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from attempt_iso264 import RESULTS, H, T, check, client, err, paper, staff, student
from matched_intake_iso266 import SCRIPT, SITE, auto, fake, q, snap
from matched_iso246 import SAME, settle

from tejas import matched_ai as A
from tejas import matched_grade as G
from tejas import matched_pairs as MP
from tejas import matched_rubric as R
from tejas import matched_store as S
from tejas import structure

MINE = tuple('tejas_matched_' + n for n in ('papers', 'reals', 'pairs', 'cards', 'settings', 'issues', 'history'))
PAIRS, PAPERS = '/api/admin/matched/mocks/{}/pairs', '/api/admin/matched/papers'
TAGS = {}   # a real question's words -> (chapter family, topic, subtopic family, its idea in words)
OTHER = {**dict.fromkeys(G.WEIGHTS, 'DIFFERENT'), 'asked': 'SAME', 'structure': 'SAME'}     # another idea; the server's score is 20
CLOSE = {**dict.fromkeys(G.WEIGHTS, 'DIFFERENT'), 'concept': 'CLOSE', 'structure': 'SAME'}  # a close idea; the server's score is 15


def scripted(system, text, images):
    """The scripted model of matched_intake_iso266, with each real question's own tags and idea words."""
    value, meta = fake(system, text, images)
    mine = TAGS.get(json.loads(text).get('question_text')) if system == A.READ_REAL else None
    if mine and isinstance(value, dict):
        value = {**value, 'paths': [{'family': mine[0], 'topic': mine[1], 'subtopic_family': mine[2], 'is_new': False}], 'fingerprint': {'F1': mine[3], 'F7': 'omega'}}
    return value, meta


def card(mock, n, subject, fam, topic, sub, words):
    return {'_id': R.card_key(mock, n), 'mock': mock, 'q': n, 'aits_id': R.aits_id(mock, n), 'revision': 0, 'flags': [], 'link': {'state': 'waiting'},
            'brief': {'subject': subject, 'format': 'mcq', 'printed_answer': 'B'}, 'family': {'family': fam, 'subject': subject},
            'paths': [[fam, topic, sub]], 'words': words.split()}


CARDS = [card(1, 1, 'Physics', 'Ray Optics', 'Lenses', 'Thin lens formula', 'alpha beta gamma delta omega test'),
         card(1, 2, 'Physics', 'Ray Optics', 'Lenses', 'Thin lens formula', 'kappa lambda sigma zeta epsilon upsilon'),
         card(1, 3, 'Physics', 'Ray Optics', 'Mirrors', 'Mirror formula', 'mirror concave focal'),
         card(1, 4, 'Physics', 'Electrostatics', 'Coulomb law', 'Force between charges', 'charge force coulomb'),
         card(1, 5, 'Physics', 'Waves', 'Beats', 'Beat frequency', 'beats frequency tuning fork omega test'),
         card(1, 26, 'Chemistry', 'Mole Concept', 'Stoichiometry', 'Limiting reagent', 'moles reagent'),
         card(1, 51, 'Mathematics', 'Matrices', 'Determinants', 'Expansion', 'determinant expansion cofactor minor omega test'),
         card(2, 1, 'Physics', 'Ray Optics', 'Lenses', 'Thin lens formula', 'alpha beta gamma delta omega test')]


def pure():
    check('rule: same chapter 20 to 29, same topic 30 to 39, same subtopic 40 to 50; never above 50, never under its range',
          [MP.tag_pct(r, x) for r in 'FTS' for x in (0, 1)] == [20, 29, 30, 39, 40, 50] and MP.tag_pct('S', 7) == 50 and MP.tag_pct('F', -1) == 20 and MP.tag_pct('T', 0.5) == 35)
    a = [('a', 'b', 'c')]
    check('rule: the tags two questions share: subtopic, topic, chapter, nothing; a missing topic is never "the same topic"',
          [MP.rung(a, [x]) for x in (('a', 'b', 'c'), ('a', 'b', 'x'), ('a', 'x', 'c'), ('z', 'b', 'c'))] == ['S', 'T', 'F', None]
          and MP.rung([('a', '', '')], [('a', '', '')]) == 'F' and MP.rung([('', 'b', 'c')], [('', 'b', 'c')]) is None and MP.rung(a + [('k', 'l', 'm')], [('a', 'x', 'y'), ('k', 'l', 'm')]) == 'S')
    check("rule: a checked pair has the server's score (half up); its tags lift it only when higher and the idea was not called different",
          MP.pct_of(None, 44) == (44, 'tags') and MP.pct_of(None, 0) is None and MP.pct_of((82.5, False), 44) == (83, 'ai') and MP.pct_of((15.0, False), 44) == (44, 'tags')
          and MP.pct_of((15.0, True), 44) == (15, 'ai') and MP.pct_of((44.0, False), 44) == (44, 'ai'))
    c = [(90, 'ai', 'c1', 'r1', 1), (80, 'tags', 'c2', 'r1', 2), (70, 'ai', 'c2', 'r2', 3), (45, 'tags', 'c3', 'r2', 4), (45, 'ai', 'c3', 'r3', 5), (19, 'ai', 'c4', 'r4', 6), (30, 'tags', 'c5', 'r1', 7)]
    got = MP.choose(c)
    check('rule: highest first; a card keeps one pair, a real question is used once; at the same % the checked pair first; under 20 is no match',
          [(x[2], x[3], x[0]) for x in got] == [('c1', 'r1', 90), ('c2', 'r2', 70), ('c3', 'r3', 45)], got)
    check('rule: lowering the bar never changes a pair above it', all([x for x in got if x[0] >= b] == MP.choose([x for x in c if x[0] >= b]) for b in MP.BARS))


async def pairs(c, mock=1):
    r = await c.get(PAIRS.format(mock))
    assert r.status_code == 200, r.text
    return r.json()


def line(d):
    return [(p['card'], p['number'], p['pct'], p['by']) for p in d['pairs']]


async def main():
    A.call_model = scripted   # before any request: the app may start its worker by itself
    pure()
    await structure.seed()
    await S.col('cards').insert_many(CARDS)
    own, kid, anon = await staff('owner'), await student('9812300268'), client()
    add = T.tejas_sets.insert_one

    # A. nothing yet; owner only
    d = await pairs(own)
    check('A. before any real paper: no pair, every bar 0, the mock\'s 7 cards seen', d['pairs'] == [] and d['at'] == [{'bar': b, 'pairs': 0} for b in (60, 50, 40, 30, 20)]
          and d['questions'] == 7 and d['papers'] == 0 and d['mock'] == 1, d)
    check('A. owner only: a student 403, no sign-in 401', (await kid.get(PAIRS.format(1))).status_code == 403 and (await anon.get(PAIRS.format(1))).status_code == 401)
    check('A. a mock outside 1 to 50 is 404; not a number 422', [(await own.get(PAIRS.format(x))).status_code for x in (0, 51, 'abc')] == [404, 404, 422])

    # B. one NTA paper; the AI reads it once
    TAGS.update({q('TEST_N1', 3): ('Ray Optics', 'Lenses', 'Thin lens formula', 'alpha beta gamma delta'), q('TEST_N1', 6): ('Ray Optics', 'Lenses', 'Lens maker formula', 'kappa lambda sigma theta'),
                 q('TEST_N1', 9): ('Electrostatics', 'Gauss law', 'Flux through a surface', 'gauss flux charge enclosed'),
                 q('TEST_N1', 1): ('Mole Concept', 'Stoichiometry', 'Limiting reagent', 'moles limiting reagent excess'),
                 q('TEST_N1', 2): ('Matrices', 'Determinants', 'Expansion', 'determinant expansion cofactor minor')})
    SCRIPT['pick'] = {q('TEST_N1', 3): 'AITS-M01-Q01', q('TEST_N1', 1): 'AITS-M01-Q26', q('TEST_N1', 2): 'AITS-M01-Q51'}
    SCRIPT['verdict'] = {'AITS-M01-Q01': (SAME, True, 'DIRECT'), 'AITS-M01-Q26': (OTHER, False, 'NO'), 'AITS-M01-Q51': (CLOSE, False, 'NO')}
    await add(paper('TEST_N1', '2027-01-22', 1, 'nta', n=9))
    await auto(own)
    await settle()
    d = await pairs(own)
    rows = {p['card']: p for p in d['pairs']}
    check('B. a pair the AI checked: its name and the server\'s score as %', rows.get('M01-Q01', {}).get('name') == 'Mock 01 · Q1 ↔ 22 Jan 2027 · Shift 1 · Q3 · 100%'
          and rows['M01-Q01']['by'] == 'ai' and rows['M01-Q01']['paper'] == 'TEST_N1' and rows['M01-Q01']['origin'] == 'nta', rows.get('M01-Q01'))
    check('B. the whole mock, highest % first: 100 (AI), 50 (tags), 35 (tags), 22 (tags), 20 (AI)', line(d) == [('M01-Q01', 3, 100, 'ai'), ('M01-Q51', 2, 50, 'tags'), ('M01-Q02', 6, 35, 'tags'),
                                                                                                         ('M01-Q04', 9, 22, 'tags'), ('M01-Q26', 1, 20, 'ai')], line(d))
    check('B. a real question is used once in a mock: Q2 shares the subtopic of real Q3 (40%) but Q1 holds it, so Q2 takes its next best (same topic, 35%)',
          rows['M01-Q02']['number'] == 6 and rows['M01-Q02']['name'].endswith('· Q6 · 35%'), rows['M01-Q02'])
    check('B. an AITS question with no free real question, or no shared chapter, has no pair', 'M01-Q03' not in rows and 'M01-Q05' not in rows, list(rows))
    check('B. the AI called the idea different: the pair stays at the AI\'s 20%, the same subtopic does not lift it', (rows['M01-Q26']['pct'], rows['M01-Q26']['by']) == (20, 'ai'), rows['M01-Q26'])
    check('B. the AI called the idea close but scored 15: the tags (same subtopic, same words) give 50, marked as tags', (rows['M01-Q51']['pct'], rows['M01-Q51']['by']) == (50, 'tags'), rows['M01-Q51'])
    check('B. how many pairs stand at each bar', d['at'] == [{'bar': 60, 'pairs': 1}, {'bar': 50, 'pairs': 2}, {'bar': 40, 'pairs': 2}, {'bar': 30, 'pairs': 3}, {'bar': 20, 'pairs': 5}]
          and d['papers'] == 1 and d['reals'] == 9, (d['at'], d['papers'], d['reals']))
    d2 = await pairs(own, 2)
    check('B. the same real question may stand in another mock too: once per mock', line(d2) == [('M02-Q01', 3, 50, 'tags')] and d2['pairs'][0]['name'] == 'Mock 02 · Q1 ↔ 22 Jan 2027 · Shift 1 · Q3 · 50%'
          and d2['questions'] == 1, d2)
    check('B. no rung name in a pair: only %', not any(n in p['name'] for p in d['pairs'] for n in G.NAMES.values()))

    # C. reads only; the old count as it was
    site, mine = await snap(SITE), await snap(MINE)
    old = (await own.get('/api/admin/matched/ladder')).json()
    for m in (1, 2, 50):
        await pairs(own, m)
    new = (await own.get('/api/admin/matched/ladder')).json()
    check('C. looking at the pairs writes nothing: not the website, not Matched', await snap(SITE) == site and await snap(MINE) == mine)
    check('C. the old count (seedhi) answers as before', {k: v for k, v in old.items() if k != 'at'} == {k: v for k, v in new.items() if k != 'at'} and old['mocks'][0]['each']['A'] == 1, old['mocks'][0])

    # D. the owner says no to a pair
    p = await S.col('pairs').find_one({'card': 'M01-Q01'})
    want = [('M01-Q51', 2, 50, 'tags'), ('M01-Q02', 3, 40, 'tags'), ('M01-Q01', 6, 33, 'tags'), ('M01-Q04', 9, 22, 'tags'), ('M01-Q26', 1, 20, 'ai')]
    r = await own.put(f"/api/admin/matched/pairs/{p['_id']}", json={'status': 'REMOVED', 'expected_revision': p['revision']})
    d = await pairs(own)
    check('D. "Hatao": that pair is not counted, by its tags either; Q2 now takes real Q3 and Q1 its next best', r.status_code == 200 and line(d) == want, (err(r), line(d)))
    r = await own.put(f"/api/admin/matched/pairs/{p['_id']}", json={'status': 'CONFIRMED', 'owner_grade': 'E', 'expected_revision': p['revision'] + 1})
    check('D. the owner\'s "Not a match" does the same', r.status_code == 200 and line(await pairs(own)) == want, err(r))
    r = await own.put(f"/api/admin/matched/pairs/{p['_id']}", json={'status': 'CONFIRMED', 'expected_revision': p['revision'] + 2})
    d = await pairs(own)
    check('D. passed again: the pair is back at 100%', r.status_code == 200 and line(d)[0] == ('M01-Q01', 3, 100, 'ai') and len(d['pairs']) == 5, (err(r), line(d)))

    # E. one paper per shift; a second shift; off the count; a corrected question
    await add(paper('TEST_M1', '2027-01-22', 1, 'memory', n=3))
    await auto(own)
    await settle()
    e = await pairs(own)
    check('E. the memory-based paper of a shift that has its NTA paper adds nothing', line(e) == line(d) and e['papers'] == 1 and e['reals'] == 9, (line(e), e['papers']))
    TAGS[q('TEST_N2', 3)] = ('Ray Optics', 'Mirrors', 'Mirror formula', 'mirror concave focal')
    await add(paper('TEST_N2', '2027-01-23', 2, 'nta', n=3))
    await auto(own)
    await settle()
    e = await pairs(own)
    rows = {p['card']: p for p in e['pairs']}
    check('E. a second shift: Q3 finds its pair there (same subtopic, 48%); the pairs above it stay as they were', rows.get('M01-Q03', {}).get('name') == 'Mock 01 · Q3 ↔ 23 Jan 2027 · Shift 2 · Q3 · 48%'
          and [x for x in line(e) if x[0] != 'M01-Q03'] == line(d) and e['papers'] == 2 and e['at'][2] == {'bar': 40, 'pairs': 3}, (line(e), e['at']))
    r = await own.put(PAPERS + '/TEST_N2', json={'on': False})
    check('E. "Count se hatao" on that paper: its pair leaves', r.status_code == 200 and line(await pairs(own)) == line(d), err(r))
    await own.put(PAPERS + '/TEST_N2', json={'on': True})
    check('E. "Count mein lao": its pair is back', 'M01-Q03' in [x[0] for x in line(await pairs(own))])
    await T.tejas_sets.update_one({'id': 'TEST_N2', 'questions.id': 'TEST_N2-q3'}, {'$set': {'questions.$.text': q('TEST_N2', 3) + ' corrected'}, '$inc': {'revision': 1}})
    await auto(own)
    await settle()
    check('E. a question corrected on the website is not paired by its old read', line(await pairs(own)) == line(d) and await S.col('reals').count_documents({'paper': 'TEST_N2', 'stage': 'gone'}) == 1,
          line(await pairs(own)))

    # F. an old PYQ paper (2026) is our database: it cannot be added by hand as a real paper, and nothing pairs with it as one
    old = paper('TEST_OLD', '2026-01-21', 1, 'memory', n=3, catalog_section_id='jee-main:pyq', pyq_year=2026)
    old.pop('attempt_origin')
    TAGS[q('TEST_OLD', 3)] = ('Waves', 'Beats', 'Beat frequency', 'beats frequency tuning fork')
    await add(old)
    r = await own.post(PAPERS, json={'set_id': 'TEST_OLD', 'origin': 'memory'})
    await settle()
    rows = {p['card']: p for p in (await pairs(own))['pairs']}
    check('F. a 2026 PYQ cannot be added as a real paper (owner, 5 Dec): no paper, no pair with it',
          r.status_code == 422 and 'database ka hissa' in (err(r) or '') and not await S.col('papers').find_one({'_id': 'TEST_OLD'})
          and not any('21 Jan 2026' in (p.get('name') or '') for p in rows.values()), (err(r), rows.get('M01-Q05')))

    # Z. students see nothing; the real database was never touched
    await structure.visibility(force=True)
    r = await kid.get('/api/attempt-papers/jan-2027')
    check('Z. the students\' paper list answers as before and carries nothing of Matched', r.status_code == 200 and [i['id'] for i in r.json()['items']] == ['TEST_N2', 'TEST_N1']
          and not any(k in i for i in r.json()['items'] for k in ('pct', 'pairs', 'by')), r.text[:300])
    check('Z. no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        others = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
        if others:   # whatever the app started by itself (the AI worker) ends before its database goes
            _, late = await asyncio.wait(others, timeout=10)
            for t in late:
                t.cancel()
            await asyncio.gather(*late, return_exceptions=True)
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # the throw-away test DB only
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
