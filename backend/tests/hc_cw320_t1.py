"""TEST-ONLY iteration 320 T1 (independent review of Phase 3 chapter-wise + Chapter gaps): extra checks the main suites do not hold.
Same isolated harness (hc_upload311: test DB kept, storage in memory, no AI). Nothing published, no preview/live DB.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_cw320_t1.py
"""
import asyncio
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hc_upload311 import ADMIN, DB, H, J, RESULTS, check, client, mkstaff  # noqa: E402
from tejas import hc_gaps as G  # noqa: E402
from tejas import high_chance as HC  # noqa: E402
from tejas import structure  # noqa: E402
from tejas.hc_chapters import key_of  # noqa: E402

N = [0]
CODE = {'Physics': 'phy', 'Chemistry': 'chem', 'Mathematics': 'maths'}
DOOR = '/api/high-chance'
INFO = []


def item(subject, chapter, kind='mcq'):
    N[0] += 1
    iid = f'hc-{CODE[subject]}-{N[0] + 900000:012x}'
    base = {'id': f'TEST_q320t1_{N[0]}', 'number': N[0], 'subject': subject, 'section': subject, 'type': kind, 'render_mode': 'written',
            'text': f'TEST 320t1 {subject} question {N[0]}: pick one.'}
    q = {**base, 'options': ['a', 'b', 'c', 'd'], 'answer': 'A'} if kind == 'mcq' else {**base, 'answer': '5'}
    return {'_id': iid, 'id': iid, 'subject': subject, 'import_id': 'TEST_imp320t1', 'import_title': 'TEST 320t1', 'source_number': N[0], 'position': N[0],
            'removed': False, 'chapter': chapter, 'tag': '', 'score': None, 'level': None, 'question': q, 'added_at': time.time(), 'added_by': 'TEST'}


def ch(s, name):
    return {'subject': s, 'key': name.lower()}


def ask(chapters, **kw):
    return {'exam': 'jee-main', 'mode': kw.pop('mode', 'weightage'), 'chapters': chapters, **kw}


async def rev(own):
    return J(await own.get(ADMIN))['revision']


def names():
    """More real chapter names (coaching / NCERT / short forms): a WRONG unit is a failure; no unit at all is only listed (info)."""
    want = {'Physics': {'Units and Dimensions': 1, 'Newton Laws of Motion': 3, 'Laws of Motion': 3, 'Work Power Energy': 4, 'Circular Motion': 2,
                        'Rotational Mechanics': 5, 'Gravitation': 6, 'Fluid Mechanics': 7, 'Calorimetry': 7, 'Kinetic Theory of Gases': 9, 'Thermodynamics': 8,
                        'Sound Waves': 10, 'Waves on a String': 10, 'Capacitor': 11, 'Capacitors': 11, 'Electrostatic Potential': 11, 'Magnetic Effect of Current': 13,
                        'Magnetic Effects of Electric Current': 13, 'Alternating Current': 14, 'Electromagnetic Wave': 15, 'EM Waves': 15, 'Photoelectric Effect': 17,
                        'Nuclear Physics': 18, 'Atomic Structure': 18, 'Semiconductors': 19, 'Error Analysis': 1, 'Vernier Calipers': 20, 'Electric Current': 12,
                        'Magnetic Field': 13, 'Electric Field': 11, 'Communication Systems': None, 'Heat': None, 'Modern Physics': None, 'Wave': 10},
            'Chemistry': {'Mole Concept': 1, 'Atomic Structure': 2, 'Periodic Table': 9, 'Periodic Classification': 9, 'States of Matter': None,
                          'Thermochemistry': 4, 'Chemical Equilibrium': 6, 'Redox': 7, 'Solution': 5, 'Surface Chemistry': None, 'Solid State': None,
                          'Hydrogen': None, 'p-Block': 10, 'd-Block': 11, 'f-Block': 11, 'd and f Block': 11, 'Coordination Compound': 12, 'Metallurgy': None,
                          'Salt Analysis': 20, 'General Organic Chemistry': 14, 'Isomerism': 14, 'Hydrocarbon': 15, 'Alkyl Halides': 16,
                          'Alcohol Phenol Ether': 17, 'Aldehydes Ketones': 17, 'Amines': 18, 'Nitrogen Containing Compounds': 18, 'Biomolecules': 19,
                          'Polymers': None, 'Practical Organic Chemistry': 13, 'Practical Chemistry': 20, 'Classification of Elements and Periodicity': 9,
                          'Chemical Thermodynamics': 4, 'Electrochemistry': 7, 'Chemical Kinetics': 8},
            'Mathematics': {'Sets and Relations': 1, 'Relations and Functions': 1, 'Quadratic Equations': 2, 'Determinants': 3, 'P&C': 4,
                            'Permutation': 4, 'Sequence and Series': 6, 'AP GP HP': 6, 'Limits and Continuity': 7, 'Differentiation': 7,
                            'Indefinite Integration': 8, 'Area under the Curve': 8, 'Differential Equation': 9, 'Straight Line': 10, 'Circle': 10,
                            'Ellipse': 10, 'Hyperbola': 10, 'Conic Section': 10, 'Vector Algebra': 12, 'Three Dimensional Geometry': 11, 'Statistics': 13,
                            'Trigonometric Ratios': 14, 'Trigonometric Equations': 14, 'Heights and Distances': None, 'Mathematical Reasoning': None,
                            'Mathematical Induction': None, 'Matrix': 3, 'Probability Distribution': 13, 'Integration': 8}}
    wrong, missed, extra = [], [], []
    for s, rows in want.items():
        for name, n in rows.items():
            got = G.unit_of(s, key_of(name))
            if got == n:
                continue
            if got is None:
                missed.append((s, name, n))
            elif n is None:
                extra.append((s, name, got))
            else:
                wrong.append((s, name, got, n))
    check('more names: none lands under a WRONG unit', not wrong, wrong)
    check('more names: a dropped-from-syllabus chapter never lands under a unit', not extra, extra)
    INFO.append(('names that match no unit (listed apart as "unmatched", not a gap; owner may expect them under the unit shown)', missed))
    print('INFO unmatched-but-expected:', missed)


async def seed():
    rows = ([item('Physics', 'TEST Kin') for _ in range(10)] + [item('Physics', 'TEST Opt') for _ in range(6)]
            + [item('Chemistry', 'TEST Atom') for _ in range(8)] + [item('Mathematics', 'TEST Calc') for _ in range(6)])
    await DB.tejas_hc_items.insert_many(rows)
    by = {}
    for r in rows:
        by.setdefault((r['subject'], r['chapter']), []).append(r['id'])
    return by


async def make(stu, body, key):
    rv = J(await stu.post(f'{DOOR}/chapterwise/review', json=body))
    return await stu.post(f'{DOOR}/chapterwise/papers', json={**body, 'request_key': key,
                                                            'expected': [{k: x[k] for k in ('subject', 'key', 'n')} for x in rv.get('rows', [])]})


async def day_doc(uid):
    return await DB.tejas_choice_days.find_one({'_id': {'$regex': f'^{uid}:.*:hc$'}}) or {}


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    names()
    await structure.seed()
    own, _ = await mkstaff('owner', 'hc320t1')
    stu, phone = client(), '93' + str(uuid.uuid4().int)[:8]
    r = await stu.post('/api/auth/phone/signup', json={'phone': phone, 'pin': '4826', 'confirm_pin': '4826'})
    check('student signup (isolated)', r.status_code == 200, r.text[:150])
    by = await seed()
    r = await own.put(ADMIN + '/settings', json={'open': {'Physics': True, 'Chemistry': True, 'Mathematics': False}, 'expected_revision': await rev(own)})
    check('setup: Physics + Chemistry open, Maths closed', r.status_code == 200, r.text[:150])
    # switch "test": the test account can MAKE a mock, not only read the list
    await own.put(f'{ADMIN}/chapterwise', json={'state': 'test', 'expected_revision': await rev(own)})
    p = await DB.tejas_phone_profiles.find_one({'phone': {'$regex': phone + '$'}})
    uid = p['id']
    await DB.tejas_phone_profiles.update_one({'id': uid}, {'$set': {'test_account': True, 'test_pass': True}})
    r = await make(stu, ask([ch('Physics', 'TEST Kin')], total=2), 'TESTt1test' + uuid.uuid4().hex[:6])
    check('switch "test": the test account makes a chapter-wise mock (200)', r.status_code == 200 and J(r).get('set_id'), r.text[:150])
    await DB.tejas_phone_profiles.update_one({'id': uid}, {'$unset': {'test_account': '', 'test_pass': ''}})
    r = await stu.post(f'{DOOR}/chapterwise/papers', json={**ask([ch('Physics', 'TEST Kin')], total=2), 'request_key': J(r).get('set_id') and 'TESTt1x'})
    check('switch "test", test flag gone: 403 even to make', r.status_code == 403, r.status_code)
    await own.put(f'{ADMIN}/chapterwise', json={'state': 'all', 'expected_revision': await rev(own)})

    # one request key across doors: Random first, then chapter-wise -> same set, counted once
    key, d0 = 'TESTt1cross' + uuid.uuid4().hex[:6], (await day_doc(uid)).get('count', 0)
    a = await stu.post(f'{DOOR}/papers', json={'exam': 'jee-main', 'request_key': key, 'mode': 'random', 'counts': {'Physics': 2, 'Chemistry': 0, 'Mathematics': 0}})
    b = await stu.post(f'{DOOR}/chapterwise/papers', json={**ask([ch('Chemistry', 'TEST Atom')], total=3), 'request_key': key})
    pdoc = await DB.tejas_choice_papers.find_one({'id': J(a).get('set_id')}) or {}
    check('same key Random then chapter-wise: same set_id, still the Random mock, daily count +1 once', a.status_code == 200 and J(a).get('set_id') == J(b).get('set_id')
          and pdoc.get('mode') == 'random' and (await day_doc(uid)).get('count', 0) == d0 + 1, (a.text[:100], b.text[:100], pdoc.get('mode')))

    # three at once with one key: one mock, counted once
    key, d0 = 'TESTt1race' + uuid.uuid4().hex[:6], (await day_doc(uid)).get('count', 0)
    body = {**ask([ch('Physics', 'TEST Kin'), ch('Physics', 'TEST Opt')], total=8), 'request_key': key}
    rs = await asyncio.gather(*[stu.post(f'{DOOR}/chapterwise/papers', json=body) for _ in range(3)])
    ids = {J(x).get('set_id') for x in rs}
    check('3 makes at once with one key: all 200, one set_id, one paper, daily +1', all(x.status_code == 200 for x in rs) and len(ids) == 1
          and await DB.tejas_choice_papers.count_documents({'request_key': key, 'user_id': uid}) == 1 and (await day_doc(uid)).get('count', 0) == d0 + 1,
          ([x.status_code for x in rs], ids))

    # Zyada of an unticked chapter ignored; the same chapter ticked twice counts once
    d = J(await stu.post(f'{DOOR}/chapterwise/review', json=ask([ch('Physics', 'TEST Kin'), ch('Physics', 'TEST Kin'), ch('Physics', 'TEST Opt')], total=8,
                                                                 more=[ch('Chemistry', 'TEST Atom')])))
    check('review: a twice-ticked chapter is one row; "Zyada" on an unticked chapter ignored (10/6 for 8 -> 5/3)',
          [(x['name'], x['n'], x['more']) for x in d.get('rows', [])] == [('TEST Kin', 5, False), ('TEST Opt', 3, False)], d.get('rows'))
    # Zyada per subject with counts
    d = J(await stu.post(f'{DOOR}/chapterwise/review', json=ask([ch('Physics', 'TEST Kin'), ch('Physics', 'TEST Opt'), ch('Chemistry', 'TEST Atom')],
                                                                 counts={'Physics': 8, 'Chemistry': 2}, more=[ch('Physics', 'TEST Opt')])))
    check('review per subject + Zyada: Physics 10/(6x2) for 8 -> 4/4 (tie to Zyada... largest remainder), Chemistry 2',
          {x['name']: x['n'] for x in d.get('rows', [])} == {'TEST Kin': 4, 'TEST Opt': 4, 'TEST Atom': 2}, d.get('rows'))
    for name, b, code in (('counts all zero (422)', ask([ch('Physics', 'TEST Kin')], counts={'Physics': 0}), 422),
                          ('"Khud chuno" with a closed subject chapter (422)', ask([ch('Mathematics', 'TEST Calc')], mode='chapter_pick',
                                                                                  question_ids=by[('Mathematics', 'TEST Calc')][:1]), 422),
                          ('wrong exam on the chapter list', None, 422),
                          ('subject not of the three (422)', ask([{'subject': 'Biology', 'key': 'x'}], total=1), 422),
                          ('total 0 (422)', ask([ch('Physics', 'TEST Kin')], total=0), 422),
                          ('total true (422)', ask([ch('Physics', 'TEST Kin')], total=True), 422),
                          ('no chapters (422)', ask([], total=1), 422)):
        r = await (stu.get(f'{DOOR}/chapters?exam=neet') if b is None else stu.post(f'{DOOR}/chapterwise/review', json=b))
        check(f'refused: {name}', r.status_code == code, (r.status_code, r.text[:150]))
    r = await stu.post(f'{DOOR}/chapterwise/review', json=ask([ch('Physics', 'TEST Kin')], total=2, question_ids=['x' * 40] * 400, more=[ch('Physics', 'k' * 120)] * 300) | {'pad': 'p' * 4000})
    check('a body over 64 KB is refused (413) before any work', r.status_code == 413, (r.status_code, r.text[:120]))
    r = await stu.post(f'{DOOR}/chapterwise/review', json=ask([ch('Physics', 'TEST Kin')], mode='chapter_pick', total=3,
                                                               question_ids=by[('Physics', 'TEST Kin')][:2]))
    INFO.append(('"Khud chuno" with a stray total (ignored, not refused)', (r.status_code, J(r).get('count'))))

    # a changed chapter (owner's question moved to another chapter) after the review -> 409 and fresh counts
    body = ask([ch('Physics', 'TEST Opt')], total=6)
    rv = J(await stu.post(f'{DOOR}/chapterwise/review', json=body))
    await DB.tejas_hc_items.update_one({'id': by[('Physics', 'TEST Opt')][0]}, {'$set': {'chapter': 'TEST Kin'}})
    await HC.claim(await rev(own), {'id': 'TEST_t1'}, {})
    r = await stu.post(f'{DOOR}/chapterwise/papers', json={**body, 'request_key': 'TESTt1moved', 'expected': [{k: x[k] for k in ('subject', 'key', 'n')} for x in rv['rows']]})
    check('a question moved out of a ticked chapter after the review: 6 asked of 5 now -> clear 422/409, nothing made', r.status_code in (409, 422)
          and not await DB.tejas_choice_papers.find_one({'request_key': 'TESTt1moved'}), (r.status_code, r.text[:150]))
    d = J(await stu.get(f'{DOOR}/chapters'))
    phy = {c['name']: c['total'] for s in d['subjects'] if s['name'] == 'Physics' for c in s['chapters']}
    check('fresh counts at once after the change: Kin 11, Opt 5', phy == {'TEST Kin': 11, 'TEST Opt': 5}, phy)

    # daily safety limit shared with High chance
    await DB.tejas_choice_days.update_one({'_id': (await day_doc(uid))['_id']}, {'$set': {'count': HC.CEILING}})
    r = await make(stu, ask([ch('Physics', 'TEST Kin')], total=1), 'TESTt1full')
    check("daily ':hc' limit full: chapter-wise refused 429, nothing made", r.status_code == 429 and not await DB.tejas_choice_papers.find_one({'request_key': 'TESTt1full'}),
          (r.status_code, r.text[:120]))
    r = await stu.post(f'{DOOR}/papers', json={'exam': 'jee-main', 'request_key': 'TESTt1fullr', 'mode': 'random', 'counts': {'Physics': 1, 'Chemistry': 0, 'Mathematics': 0}})
    check("and Random is refused by the same count (429)", r.status_code == 429, r.status_code)

    # gaps: chapters key stays out of student and the owner page shape
    g = J(await own.get(f'{ADMIN}/gaps?subject=Physics'))
    check('gaps: owner chapters "TEST Kin/Opt" match no unit -> unmatched, units untouched', set(g.get('unmatched', [])) == {'TEST Kin', 'TEST Opt'}
          and g.get('missing') == 20, (g.get('unmatched'), g.get('missing')))
    r = await own.get('/api/admin/high-chance/neet/gaps?subject=Physics')
    check('gaps: another exam 404', r.status_code == 404, r.status_code)
    r = await own.put(f'{ADMIN}/gaps', json={'few': 7, 'expected_revision': await rev(own), 'extra': 1})
    check('gaps PUT: unknown field refused (422)', r.status_code == 422, r.status_code)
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
            kept.write(f'{H.TEST_DB} hc_cw320_t1 {int(time.time())}\n')
        for k, v in INFO:
            print('INFO', k, v)
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
