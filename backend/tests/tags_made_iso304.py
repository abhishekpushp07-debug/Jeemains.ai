"""TEST-ONLY iteration 304: the tags door for papers students make (Student Choice, Misfire Mock, High chance) and the paper's
highlight cards (from published Matched shifts). Builds on levels_iso271 / chapter_iso275's world in an isolated test DB (kept after the run,
its name written to /root/p2/kept_test_dbs.txt). Storage in memory; no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/tags_made_iso304.py
"""
import asyncio
import json
import os
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chapter_iso275 import TAG_KEYS, seed_aits, seed_rows
from choice_iso229 import client, results
from levels_iso271 import FIRST, MOCK, QID, RESULTS, SET, H, T, build, check, flip, sha

from tejas import choice
from tejas import high_chance as HC
from tejas import matched_publish as MP
from tejas import matched_rubric as R
from tejas import matched_store as S
from tejas import question_tags as QT

OUT = '/root/p2/tags_made304'
STAMP = int(time.time())
KEYS = {'updated_at', 'questions', 'question_id', 'tags', 'notes', 'title', 'text', 'matched', 'shift', 'n', 'tag', 'cards', 'question_ids'} | TAG_KEYS
S1, S2, S3 = '2027-01-25-s1', '2027-01-22-s2', '2026-01-21-s1'


def q(n):
    return QID(f'{SET}-q{n}')


def keys_of(x):
    if isinstance(x, dict):
        return set(x) | set().union(*[keys_of(v) for k, v in x.items() if k != 'tags'] or [set()]) | (set(x['tags']) if isinstance(x.get('tags'), dict) else set())
    return set().union(*[keys_of(v) for v in x] or [set()]) if isinstance(x, list) else set()


async def door(sid, c=None):
    QT._cache.clear()
    MP._cache.clear()
    r = await (c or client()).get('/api/question-tags/' + sid)
    return r.status_code, (r.json() if r.status_code == 200 else {}), r


def by_id(d):
    return {i['question_id']: i for i in d.get('questions') or []}


def shape_ok(d, ids):
    """Words only, every id a question of that paper, cards within the app's limits."""
    cards = d.get('cards', [])
    return (keys_of(d) <= KEYS and set(by_id(d)) <= set(ids) and len(cards) <= 2
            and all(len(c['title']) <= 40 and len(c['text']) <= 120 and c['question_ids'] and set(c['question_ids']) <= set(by_id(d)) for c in cards)
            and not any(w in json.dumps(d) for w in ('"level"', '"difficulty"', '"score"', 'concept_depth')))


async def paper(sid):
    return await T.tejas_choice_papers.find_one({'id': sid}, {'_id': 0})


async def seed_hc():
    """Three High chance Physics questions copied from TEST_P1 (Q6-Q8): a long tag, no tag, and 'unknown'. Physics open."""
    p1 = (await T.tejas_sets.find_one({'id': 'TEST_P1'}, {'_id': 0, 'questions': 1}))['questions']
    tags = ['TEST repeated concept of rotational motion and a few more words', '', 'unknown']
    rows = []
    for k, (src, tag) in enumerate(zip(p1[5:8], tags), 1):
        iid = HC.item_id('Physics', 'TEST_imp304', src['id'])
        rows.append({'_id': iid, 'id': iid, 'subject': 'Physics', 'import_id': 'TEST_imp304', 'import_title': 'TEST 304', 'source_number': src['number'], 'position': k,
                     'removed': False, 'chapter': 'TEST HC chapter', 'tag': tag, 'score': 50, 'level': 'medium',
                     'question': {**src, 'subject': 'Physics', 'section': 'Physics'}, 'added_at': STAMP, 'added_by': 'TEST'})
    await T.tejas_hc_items.insert_many(rows)
    await T.tejas_hc_settings.insert_one({'_id': 'jee-main', 'open': {'Physics': True, 'Chemistry': False, 'Mathematics': False}, 'revision': 1, 'updated_at': STAMP + 7})
    HC.forget()
    return [r['id'] for r in rows]


async def seed_shifts():
    """Three published Matched shifts: S1 matched TEST_C2 Q1 and Q2's cards, S2 Q7's, S3 (2026) Q3's."""
    mine = lambda *pairs: [{'card': R.card_key(MOCK, FIRST + n - 1), 'n': jn, 'tag': 'Same concept'} for n, jn in pairs]
    await S.col('shifts').insert_many([{'_id': S1, 'published': True, 'updated_at': STAMP + 100, 'mine': mine((1, 12), (2, 13))},
                                      {'_id': S2, 'published': True, 'updated_at': STAMP + 90, 'mine': mine((7, 4))},
                                      {'_id': S3, 'published': True, 'updated_at': STAMP + 50, 'mine': mine((3, 1))}])


async def made_tags(x, own, riya, anon):
    cset, mset = x['cset'], x['mset']
    c0, _, _ = await door(cset)
    m0, _, _ = await door(mset)
    check('A. tags switch Off (as it starts): a Student Choice paper and a Misfire Mock are 404', c0 == 404 and m0 == 404, (c0, m0))
    r = await flip(own, 'tags', True)
    assert r.status_code == 200, r.text[:200]
    code, base, _ = await door(SET)
    check('A. the chapter test\'s own door (TEST_C2) still answers as before, no cards while no shift is published', code == 200 and 'cards' not in base
          and set(by_id(base)) == {q(n) for n in range(1, 9)}, (code, sorted(by_id(base))))
    want = by_id(base)

    p = await paper(cset)
    pid = [z['id'] for z in p['questions']]
    res = (await results(riya, x['caid'])).json()
    code, d, r = await door(cset, anon)
    got = by_id(d)
    t1, t7 = choice.token_of(SET, q(1)), choice.token_of(SET, q(7))
    check('B. Student Choice paper: 200 under its own id, with no sign-in', code == 200, r.text[:200])
    check('B. its ids are the ids its own result gives (Q1 and Q7 of TEST_C2; Q9 another subject and TEST_P1 Q1 with no card: none)',
          set(got) == {t1, t7} and set(got) <= {z['id'] for z in res['questions']}, (sorted(got), [z['id'] for z in res['questions']]))
    check('B. each question shows exactly the tags and notes of the question it was copied from (source chip included)',
          {k: (v['tags'], v.get('notes')) for k, v in got.items()} == {t1: (want[q(1)]['tags'], want[q(1)].get('notes')), t7: (want[q(7)]['tags'], want[q(7)].get('notes'))}, got)
    check('B. in the paper\'s own order, words only, within the app\'s limits', [i['question_id'] for i in d['questions']] == [i for i in pid if i in got] and shape_ok(d, pid), d)
    newest = max([int(c.get('updated_at') or 0) async for c in S.col('cards').find({'_id': {'$in': [R.card_key(MOCK, FIRST), R.card_key(MOCK, FIRST + 6)]}}, {'updated_at': 1})])
    check('B. updated_at is the newest card shown', d['updated_at'] == newest > 0, (d.get('updated_at'), newest))

    m = await paper(mset)
    mid = [z['id'] for z in m['questions']]
    code, d, r = await door(mset)
    exp = {z['id']: (want[z['source_question_id']]['tags'], want[z['source_question_id']].get('notes')) for z in m['questions'] if z.get('source_question_id') in want}
    check('C. Misfire Mock: 200; its TEST_C2 copies with a card show that card\'s tags, its PYQ copies show none', code == 200 and exp
          and {k: (v['tags'], v.get('notes')) for k, v in by_id(d).items()} == exp and shape_ok(d, mid), (code, len(exp), sorted(by_id(d)), r.text[:200]))

    old = (await S.col('cards').find_one({'_id': R.card_key(MOCK, FIRST)}, {'updated_at': 1}))['updated_at']
    await S.col('cards').update_one({'_id': R.card_key(MOCK, FIRST)}, {'$set': {'overrides.path1_topic': {'state': 'set', 'value': 'TEST Topic changed later'}, 'updated_at': STAMP + 500}})
    _, d, _ = await door(cset)
    check('D. tags live on the question: the owner changes Q1\'s topic, the paper made earlier shows the new one, and updated_at moves',
          by_id(d)[t1]['tags'].get('topic') == 'TEST Topic changed later' and d['updated_at'] == STAMP + 500, (by_id(d).get(t1), d.get('updated_at')))
    await S.col('cards').update_one({'_id': R.card_key(MOCK, FIRST)}, {'$unset': {'overrides.path1_topic': ''}, '$set': {'updated_at': old}})

    r = await riya.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'pick',
                                                    'question_ids': [choice.token_of(SET, q(n)) for n in (2, 3)]})
    fresh = r.json().get('set_id') if r.status_code in (200, 201) else None
    before = await paper(fresh) if fresh else {}
    code, d, _ = await door(fresh) if fresh else (0, {}, None)
    check('E. a Student Choice paper not started yet answers from what it will copy (its items), with the same ids', code == 200 and 'questions' not in before
          and set(by_id(d)) == {choice.token_of(SET, q(2)), choice.token_of(SET, q(3))}, (code, sorted(by_id(d))))
    r = await riya.post(f'/api/sets/{fresh}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    check('E. on Start its questions carry those same ids', r.status_code == 200 and set(by_id(d)) <= {z['id'] for z in r.json()['questions']}, r.text[:200])
    x['fresh'], x['tokens'] = fresh, (t1, t7)


async def high_chance(x, riya):
    ids = await seed_hc()
    r = await riya.post('/api/high-chance/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'pick', 'subject': 'Physics', 'question_ids': ids})
    hp = r.json().get('set_id') if r.status_code == 200 else None
    check('F. a High chance mock is made (pick, Physics)', bool(hp), r.text[:200])
    p = await paper(hp)
    code, d, _ = await door(hp)
    tok = HC.token_of(ids[0])
    c = by_id(d).get(tok, {}).get('tags', {}).get('concept', '')
    check('F. High chance: its own tag from the tags sheet, as concept, cut at a word to 40 letters; no tag and "unknown" show nothing',
          code == 200 and set(by_id(d)) == {tok} and 0 < len(c) <= 40 and c.startswith('TEST repeated concept') and not c.endswith(' ')
          and set(by_id(d)[tok]['tags']) == {'concept'}, (code, d))
    check('F. its updated_at is when the owner last saved High chance, ids are the mock\'s own', d.get('updated_at') == STAMP + 7 and shape_ok(d, [z['id'] for z in p['questions']]), d)
    await T.tejas_hc_items.update_one({'_id': ids[1]}, {'$set': {'tag': 'TEST second tag'}})
    await T.tejas_hc_settings.update_one({'_id': 'jee-main'}, {'$set': {'updated_at': STAMP + 9}})
    _, d, _ = await door(hp)
    check('F. a tag given later shows on the mock made earlier, and updated_at moves', by_id(d).get(HC.token_of(ids[1]), {}).get('tags') == {'concept': 'TEST second tag'}
          and d['updated_at'] == STAMP + 9, d)
    x['hp'] = hp


async def cards(x, own, riya):
    t1, t7 = x['tokens']
    await seed_shifts()
    code, d, _ = await door(SET)
    check('G. chapter test with 3 shifts: card 1 the shift with the most (S1: Q1, Q2), card 2 the other two shifts together, words made by the website',
          code == 200 and d.get('cards') == [{'title': 'JEE Main 2027 mein aaye', 'text': 'Is test ke 2 sawaal 25 Jan · Shift 1 mein aaye', 'question_ids': [q(1), q(2)]},
                                             {'title': 'JEE Main mein aaye', 'text': 'Is test ke 2 aur sawaal 2 aur shift mein aaye', 'question_ids': [q(7), q(3)]}], d.get('cards'))
    check('G. the pointers are under the questions, updated_at is the newest shift', by_id(d)[q(1)]['matched'] == [{'shift': S1, 'n': 12, 'tag': 'Same concept'}]
          and by_id(d)[q(3)]['matched'] == [{'shift': S3, 'n': 1, 'tag': 'Same concept'}] and d['updated_at'] == STAMP + 100 and shape_ok(d, [q(n) for n in range(1, 14)]), d)
    code, d, _ = await door(x['cset'])
    check('H. Student Choice paper: one card a shift (both one question; the newest first), and the pointer under each copy',
          code == 200 and d.get('cards') == [{'title': 'JEE Main 2027 mein aaya', 'text': 'Is test ka 1 sawaal 25 Jan · Shift 1 mein aaya', 'question_ids': [t1]},
                                             {'title': 'JEE Main 2027 mein aaya', 'text': 'Is test ka 1 sawaal 22 Jan · Shift 2 mein aaya', 'question_ids': [t7]}]
          and by_id(d)[t7]['matched'] == [{'shift': S2, 'n': 4, 'tag': 'Same concept'}] and d['updated_at'] == STAMP + 100, d)
    code, d, _ = await door(x['hp'])
    check('H. High chance mock: no Matched card (its questions are not AITS cards)', code == 200 and 'cards' not in d, d)

    r = await flip(own, 'tags', False)
    assert r.status_code == 200, r.text[:200]
    code, d, _ = await door(x['cset'])
    check('I. tags switch Off: no tags or notes, but the JEE questions and the cards stay (they follow Matched\'s publish)',
          code == 200 and all(i['tags'] == {} and 'notes' not in i for i in d['questions']) and set(by_id(d)) == {t1, t7} and len(d.get('cards', [])) == 2, d)
    h, _, _ = await door(x['hp'])
    check('I. tags switch Off: the High chance mock is 404 again', h == 404, h)

    await S.col('shifts').update_one({'_id': S1}, {'$set': {'published': False, 'updated_at': STAMP + 200}})
    _, d, _ = await door(SET)
    check('J. S1 taken back: its card and pointers go at once, two cards left, one a shift (the newer first)',
          d.get('cards') == [{'title': 'JEE Main 2027 mein aaya', 'text': 'Is test ka 1 sawaal 22 Jan · Shift 2 mein aaya', 'question_ids': [q(7)]},
                             {'title': 'JEE Main 2026 mein aaya', 'text': 'Is test ka 1 sawaal 21 Jan · Shift 1 mein aaya', 'question_ids': [q(3)]}]
          and q(1) not in by_id(d) and d['updated_at'] == STAMP + 200, d)
    await S.col('shifts').update_many({}, {'$set': {'published': False}})
    codes = [(await door(k))[0] for k in (SET, x['cset'], x['mset'], x['hp'])]
    check('J. every shift taken back and tags Off: every one of these doors is 404 again', codes == [404, 404, 404, 404], codes)


async def edges(anon):
    codes = [(await door(k, anon))[0] for k in ('TEST_none', str(uuid.uuid4()))]
    check('K. an unknown id is 404, a bad id refused', codes == [404, 404] and (await anon.get('/api/question-tags/..%2Fx')).status_code in (404, 422), codes)
    check('K. the highlight words: one card a shift, a bad shift id kept as it is, never longer than the limits',
          QT.cards_for([{'question_id': 'a', 'matched': [{'shift': 'bad', 'n': 1}]}]) == [{'title': 'JEE Main mein aaya', 'text': 'Is test ka 1 sawaal bad mein aaya', 'question_ids': ['a']}]
          and QT.cards_for([]) == [] and QT.shift_words('2027-13-01-s1') == ('', '2027-13-01-s1'))
    many = [{'question_id': f'q{i}', 'matched': [{'shift': f'2027-01-{20 + i:02d}-s1', 'n': i}]} for i in range(6)]
    got = QT.cards_for(many)
    check('K. six shifts of one question each: two cards, the newest shift first, the other five shifts together',
          len(got) == 2 and got[0]['question_ids'] == ['q5'] and got[1]['text'] == 'Is test ke 5 aur sawaal 5 aur shift mein aaye' and len(got[1]['question_ids']) == 5, got)


async def main():
    os.makedirs(OUT, exist_ok=True)
    assert not H.leftover_real_handles()
    x = await build()
    await seed_rows()
    await seed_aits()
    own, riya, anon = x['own'], x['riya'], client()
    watch = lambda: [T.tejas_sets.find_one({'id': SET}, {'_id': 0}), paper(x['cset']), paper(x['mset'])]
    before = sha([await w for w in watch()])
    await made_tags(x, own, riya, anon)
    await high_chance(x, riya)
    hc_before = sha([await T.tejas_hc_items.find({}, {'_id': 0}).sort('id', 1).to_list(10), await paper(x['hp'])])
    await cards(x, own, riya)
    await edges(anon)
    check('L. the door wrote nothing: TEST_C2 and the made papers are as they were', sha([await w for w in watch()]) == before)
    check('L. nor the High chance list or mock', sha([await T.tejas_hc_items.find({}, {'_id': 0}).sort('id', 1).to_list(10), await paper(x['hp'])]) == hc_before)
    check('no real DB handle touched', not H.leftover_real_handles())
    Path(OUT + '/results.json').write_text(json.dumps(RESULTS, default=str)[:200000])


def keep_db():
    with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
        kept.write(f'{H.TEST_DB} tags_made_iso304 {int(time.time())}\n')
    print('TEST DB KEPT:', H.TEST_DB)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        keep_db()
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
