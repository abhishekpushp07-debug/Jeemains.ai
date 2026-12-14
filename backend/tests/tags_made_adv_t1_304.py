"""TEST-ONLY iteration 304 (testing agent T1, adversarial): the tags door for made papers on edges the main suite does not walk.
Isolated DB through the same harness (levels_iso271.build). Storage in memory; no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/tags_made_adv_t1_304.py
"""
import asyncio
import json
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chapter_iso275 import seed_aits, seed_rows
from choice_iso229 import client
from levels_iso271 import QID, RESULTS, SET, H, T, build, check, flip, sha, sit_n
from misfire_iso240 import mk, settings, synced
from tags_made_iso304 import by_id, door, paper, seed_hc, shape_ok

from tejas import choice
from tejas import high_chance as HC
from tejas import question_tags as QT


def q(n):
    return QID(f'{SET}-q{n}')


# Misfire Mock made from a High chance mock's skipped questions: its copies carry source_hc_id
async def misfire_from_hc(x, own, riya):
    ids = await seed_hc()
    r = await riya.post('/api/high-chance/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'pick', 'subject': 'Physics', 'question_ids': ids})
    hp = r.json().get('set_id') if r.status_code == 200 else None
    check('M. HC mock made', bool(hp), r.text[:200])
    hp_aid, _ = await sit_n(riya, hp)   # all left: they become Misfire entries
    r = await settings(own, pick=True, misfire=True, misfire_daily_limit=20)
    check('M. settings raised daily limit', r.status_code == 200, r.text[:200])
    await synced(riya)
    m = (await riya.get('/api/my/misfire', params={'status': 'open'})).json()
    mine = [i for i in m.get('items') or [] if i.get('attempt_id') == hp_aid]
    check('M. HC mock left questions are in Misfire', len(mine) == 3, len(mine))
    r = await mk(riya, counts={'Physics': 25, 'Chemistry': 0, 'Mathematics': 0})
    check('M. Misfire Mock (Physics) can be made when the pool holds High chance misfires', r.status_code == 200, (r.status_code, r.text[:300]))
    try:
        home = await riya.get('/api/my/misfire/mock-home')
        hs = home.status_code
    except Exception as e:  # noqa: BLE001  the in-process client re-raises a server crash
        hs = repr(e)
    check('M. the website Mock tab (mock-home) answers while the pool holds High chance misfires', hs == 200, hs)
    try:
        from tejas import misfire_mock as MM
        uid = (await T.tejas_attempts.find_one({'id': hp_aid}))['user_id']
        await MM.pool_of(uid)
        check('M. pool_of runs', True)
    except Exception as e:  # noqa: BLE001
        check('M. pool_of runs (RCA)', False, repr(e))
    if r.status_code != 200:
        # the door itself on a Misfire Mock shaped exactly as copy_of() would make it from an HC sealed question
        mm = 'TEST-mf-' + uuid.uuid4().hex[:12]
        hp_doc = await paper(hp)
        qs = [{**z, 'id': 'TEST-tok-' + z['id'][:8], 'source_set_id': hp, 'source_question_id': z['id']} for z in hp_doc['questions']]
        await T.tejas_choice_papers.insert_one({'_id': mm, 'id': mm, 'exam': 'JEE Main', 'mode': 'misfire', 'test_kind': 'misfire', 'user_id': 'TEST', 'questions': qs})
    else:
        mm = r.json()['set_id']
    p = await paper(mm)
    hc_copies = [z for z in p['questions'] if z.get('source_hc_id')]
    check('M. Misfire copies of HC questions carry source_hc_id', len(hc_copies) == 3, [(z.get('source_hc_id'), z.get('source_question_id')) for z in p['questions']])
    code, d, _ = await door(mm)
    tagged = [z['id'] for z in hc_copies if z['source_hc_id'] == ids[0]]
    got = by_id(d)
    check('M. door on that Misfire Mock: HC copy with a tag shows {concept}, untagged/unknown absent',
          code == 200 and set(tagged) <= set(got) and all(got[t]['tags'].get('concept', '').startswith('TEST repeated concept') for t in tagged)
          and not ({z['id'] for z in hc_copies} - set(tagged)) & set(got) and shape_ok(d, [z['id'] for z in p['questions']]), (code, d))
    return hp, mm


# Old Student Choice papers without test_kind, other exams, and shapes
async def old_and_other(x):
    p = await paper(x['cset'])
    old_id, bits_id = 'TEST-old-' + uuid.uuid4().hex[:12], 'TEST-bits-' + uuid.uuid4().hex[:12]
    base = {k: v for k, v in p.items() if k not in ('test_kind', 'id', '_id')}
    await T.tejas_choice_papers.insert_many([{**base, '_id': old_id, 'id': old_id}, {**base, '_id': bits_id, 'id': bits_id, 'exam': 'BITSAT', 'test_kind': 'choice'}])
    c1, d1, _ = await door(x['cset'])
    c2, d2, _ = await door(old_id)
    check('N. an old Student Choice paper without test_kind answers exactly like a new one', c2 == 200 and d2 == d1, (c1, c2))
    c3, _, _ = await door(bits_id)
    check('N. a made paper of another exam is 404', c3 == 404, c3)
    # pre-start item rows without a question_id and a token-less row are skipped, not 500
    bad = 'TEST-bad-' + uuid.uuid4().hex[:12]
    await T.tejas_choice_papers.insert_one({'_id': bad, 'id': bad, 'exam': 'JEE Main', 'test_kind': 'choice', 'user_id': 'TEST',
                                            'items': [{'token': choice.token_of(SET, q(1)), 'set_id': SET, 'question_id': q(1)}, {'set_id': SET, 'question_id': q(2)},
                                                      {'token': 'TEST-x', 'set_id': SET}]})
    c4, d4, r4 = await door(bad)
    check('N. odd pre-start items (no token / no question_id) do not crash the door', c4 == 200 and set(by_id(d4)) == {choice.token_of(SET, q(1))}, (c4, r4.text[:200]))
    # duplicate question in a paper
    dup = 'TEST-dup-' + uuid.uuid4().hex[:12]
    t1 = choice.token_of(SET, q(1))
    await T.tejas_choice_papers.insert_one({'_id': dup, 'id': dup, 'exam': 'JEE Main', 'test_kind': 'choice', 'user_id': 'TEST',
                                            'questions': [{'id': t1, 'source_question_id': q(1)}, {'id': 'TEST-y', 'source_question_id': q(1)}]})
    c5, d5, r5 = await door(dup)
    check('N. two copies of the same source question: both answered', c5 == 200 and set(by_id(d5)) == {t1, 'TEST-y'}, (c5, r5.text[:200]))
    return [old_id, bits_id, bad, dup]


# Highlight card words on edges
def card_edges():
    m = lambda qid, *shifts: {'question_id': qid, 'matched': [{'shift': s, 'n': 1} for s in shifts]}
    a, b, c = '2027-01-25-s1', '2027-01-24-s2', '2027-01-23-s1'
    got = QT.cards_for([m('q1', a, b), m('q2', a), m('q3', c)])
    check('O. 3 shifts, q1 in S1+S2: card 1 = S1 (q1,q2); card 2 only the rest not already shown (q3), single shift named, singular grammar',
          got == [{'title': 'JEE Main 2027 mein aaye', 'text': 'Is test ke 2 sawaal 25 Jan · Shift 1 mein aaye', 'question_ids': ['q1', 'q2']},
                  {'title': 'JEE Main 2027 mein aaya', 'text': 'Is test ka 1 aur sawaal 23 Jan · Shift 1 mein aaya', 'question_ids': ['q3']}], got)
    got = QT.cards_for([m('q1', a, b), m('q2', a, c)])
    check('O. 3 shifts, every other-shift question already in card 1: only one card', got == [{'title': 'JEE Main 2027 mein aaye', 'text': 'Is test ke 2 sawaal 25 Jan · Shift 1 mein aaye', 'question_ids': ['q1', 'q2']}], got)
    got = QT.cards_for([m('q1', a, b)])
    check('O. 2 shifts both with the same question: 2 cards, both listing it (newest first)', [g['question_ids'] for g in got] == [['q1'], ['q1']] and '25 Jan' in got[0]['text'], got)
    long = 'x' * 200
    got = QT.cards_for([m('q1', long)])
    check('O. a very long shift id: text within 120, title within 40', len(got[0]['text']) <= 120 and len(got[0]['title']) <= 40, got)
    many = [m(f'q{i}', f'2027-01-{10 + i:02d}-s1') for i in range(15)]
    got = QT.cards_for(many)
    check('O. 15 shifts: exactly 2 cards, ids cover all 15 questions once', len(got) == 2 and sorted(got[0]['question_ids'] + got[1]['question_ids']) == sorted(f'q{i}' for i in range(15)), got)
    got = QT.cards_for([m('q1', '2026-01-25-s1'), m('q2', '2027-01-25-s1'), m('q3', '2027-01-24-s1')])
    check('O. mixed years in the combined card: no year in its title', got[1]['title'] == 'JEE Main mein aaye' and got[0]['question_ids'] == ['q2'], got)


async def main():
    assert not H.leftover_real_handles()
    x = await build()
    await seed_rows()
    await seed_aits()
    own, riya = x['own'], x['riya']
    r = await flip(own, 'tags', True)
    assert r.status_code == 200, r.text[:200]
    before = sha([await T.tejas_sets.find_one({'id': SET}, {'_id': 0}), await paper(x['cset']), await paper(x['mset'])])
    await misfire_from_hc(x, own, riya)
    await old_and_other(x)
    card_edges()
    anon = client()
    r = await anon.get('/api/question-tags/' + x['cset'])
    check('P. public: no sign-in needed; JSON envelope carries only words', r.status_code == 200 and '"level"' not in json.dumps(r.json()), r.status_code)
    check('P. door wrote nothing to TEST_C2 or the made papers', sha([await T.tejas_sets.find_one({'id': SET}, {'_id': 0}), await paper(x['cset']), await paper(x['mset'])]) == before)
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
            kept.write(f'{H.TEST_DB} tags_made_adv_t1_304 {int(time.time())}\n')
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
