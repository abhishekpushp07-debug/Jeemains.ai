"""TEST-ONLY iteration 320 (High Chance 900, Chapter gaps): which official JEE Main syllabus units and which of the owner's chapters have
too few questions (a number the owner sets, 10 at the start), chapters with MCQs but no numerical, chapters that match no unit listed
apart, owner only, reads only. Isolated test DB (kept), no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_gaps320.py
"""
import asyncio
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hc_upload311 import ADMIN, DB, H, J, RESULTS, check, client, mkstaff  # noqa: E402
from tejas import hc_gaps as G  # noqa: E402
from tejas import structure  # noqa: E402
from tejas.hc_chapters import key_of  # noqa: E402
from tejas.hc_syllabus import UNITS  # noqa: E402

N = [0]
CODE = {'Physics': 'phy', 'Chemistry': 'chem', 'Mathematics': 'maths'}


def item(subject, chapter, kind='mcq'):
    N[0] += 1
    iid = f'hc-{CODE[subject]}-{N[0]:012x}'
    base = {'id': f'TEST_q320g_{N[0]}', 'number': N[0], 'subject': subject, 'section': subject, 'type': kind, 'render_mode': 'written',
            'text': f'TEST 320 gaps question {N[0]}: pick one.'}
    q = {**base, 'options': ['a', 'b', 'c', 'd'], 'answer': 'A'} if kind == 'mcq' else {**base, 'answer': '5'}
    return {'_id': iid, 'id': iid, 'subject': subject, 'import_id': 'TEST_imp320g', 'import_title': 'TEST 320 gaps', 'source_number': N[0], 'position': N[0],
            'removed': False, 'chapter': chapter, 'tag': '', 'score': None, 'level': None, 'question': q, 'added_at': time.time(), 'added_by': 'TEST'}


def pure():
    check('syllabus: the official 2026 unit counts (Physics 20, Chemistry 20, Mathematics 14), numbered in order',
          [len(UNITS[s]) for s in ('Physics', 'Chemistry', 'Mathematics')] == [20, 20, 14]
          and all([n for n, _, _ in UNITS[s]] == list(range(1, len(UNITS[s]) + 1)) for s in UNITS))
    want = {'Physics': {'Ray Optics': 16, 'Wave Optics': 16, 'Motion in a Straight Line': 2, 'Centre of Mass': 5, 'Thermal Properties of Matter': 7,
                        'Simple Harmonic Motion': 10, 'Electric Charges and Fields': 11, 'Semiconductor Electronics': 19, 'Current Electricity': 12,
                        'KINEMATICS': 2, 'units and measurement': 1, 'Electro statics': 11, 'Gravity': 6, 'Modern Physics': None, 'Rotation': None,
                        'Rotational Mechanics': 5, 'Waves on a String': 10, 'Electrostatic Potential': 11, 'Magnetic Effects of Electric Current': 13,
                        'Atomic Structure': 18, 'Error Analysis': 1, 'Vernier Calipers': 20, 'Electric Current': 12},
            'Chemistry': {'Thermodynamics': 4, 'Ionic Equilibrium': 6, 'GOC': 14, 'p-Block Elements': 10, 'd and f Block Elements': 11,
                          's-Block Elements': None, 'Haloalkanes and Haloarenes': 16, 'Aldehydes, Ketones and Carboxylic Acids': 17, 'Amines': 18,
                          'Hydrocarbons': 15, 'Polymers': None, 'Mole Concept': 1, 'Atomic Structure': 2, 'Periodic Classification': 9, 'd-Block': 11,
                          'f-Block': 11, 'd and f Block': 11, 'Nitrogen Containing Compounds': 18, 'Classification of Elements and Periodicity': 9},
            'Mathematics': {'Matrices': 3, 'Definite Integration': 8, 'Parabola': 10, 'Inverse Trigonometric Functions': 14, 'Trigonometric Functions': 14,
                            'Limits': 7, 'Application of Derivatives': 7, 'Vectors': 12, '3D Geometry': 11, 'Probability': 13, 'Sequences and Series': 6,
                            'Binomial Theorem': 5, 'Complex Numbers': 2, 'Functions': 1, 'Sets and Relations': 1, 'P&C': 4, 'Permutation': 4, 'AP GP HP': 6,
                            'Limits and Continuity': 7, 'Trigonometric Ratios': 14, 'Probability Distribution': 13}}
    wrong = [(s, name, G.unit_of(s, key_of(name)), n) for s, rows in want.items() for name, n in rows.items() if G.unit_of(s, key_of(name)) != n]
    check('matching: usual book names count under the right unit (Ray + Wave Optics -> Optics, ITF -> Trigonometry, s-Block and Modern Physics -> none)', not wrong, wrong)


async def seed():
    rows = ([item('Physics', 'Ray Optics') for _ in range(6)] + [item('Physics', 'Wave Optics') for _ in range(2)] + [item('Physics', 'Wave Optics', 'integer')]
            + [item('Physics', 'Kinematics') for _ in range(8)] + [item('Physics', 'Kinematics', 'integer') for _ in range(4)]
            + [item('Physics', 'Modern Physics') for _ in range(4)] + [item('Physics', 'Current Electricity') for _ in range(2)]
            + [item('Physics', '') for _ in range(2)])
    await DB.tejas_hc_items.insert_many(rows)


async def rev(own):
    return J(await own.get(ADMIN))['revision']


async def gaps(own, stu):
    r0 = await rev(own)
    r = await own.get(f'{ADMIN}/gaps?subject=Physics')
    g = J(r)
    u = {x['number']: x for x in g.get('units', [])}
    check('gaps: 200, starts at 10, the source said', r.status_code == 200 and g.get('few') == 10 and 'NTA JEE Main 2026' in g.get('source', ''), r.text[:200])
    check('gaps: Optics = Ray Optics 6 + Wave Optics 3 = 9 -> "few" (under 10), its chapters named', u[16]['total'] == 9 and u[16]['state'] == 'few'
          and u[16]['chapters'] == ['Ray Optics', 'Wave Optics'] and u[16]['numerical'] == 1 and not u[16]['no_numerical'], u.get(16))
    check('gaps: Kinematics 12 -> fine; Current Electricity 2 -> few and "Numerical nahi"', u[2]['state'] == 'ok' and u[12]['state'] == 'few' and u[12]['no_numerical'], (u[2], u[12]))
    check('gaps: 17 units with no question at all, 2 with too few', g.get('missing') == 17 and g.get('few_units') == 2 and u[20]['state'] == 'none', (g.get('missing'), g.get('few_units')))
    check('gaps: your chapters under 10, fewest first', [c['name'] for c in g.get('below', [])] == ['Current Electricity', 'Wave Optics', 'Modern Physics', 'Ray Optics'], g.get('below'))
    check('gaps: MCQ but no numerical flagged apart', sorted(g.get('no_numerical') or []) == sorted(['Ray Optics', 'Modern Physics', 'Current Electricity']), g.get('no_numerical'))   # order: syllabus order since Phase 27
    check('gaps: a chapter matching no unit is listed apart, never counted as a gap', g.get('unmatched') == ['Modern Physics'] and g.get('without_chapter') == 2, g.get('unmatched'))
    check('gaps: reads only (the page revision did not move)', await rev(own) == r0)
    c = J(await own.get(f'{ADMIN}/gaps?subject=Chemistry'))
    check('gaps: an empty subject -> every one of its 20 units "Koi sawaal nahi"', c.get('missing') == 20 and c.get('chapters') == 0, c.get('missing'))
    check('gaps: owner only (student 401/403), a wrong subject 404', (await stu.get(f'{ADMIN}/gaps?subject=Physics')).status_code in (401, 403)
          and (await own.get(f'{ADMIN}/gaps?subject=Biology')).status_code == 404)


async def few(own, stu):
    for name, body, code in (('an old page (409)', {'few': 5, 'expected_revision': await rev(own) - 1 if await rev(own) else 99}, 409),
                             ('0 (422)', {'few': 0, 'expected_revision': await rev(own)}, 422), ('301 (422)', {'few': 301, 'expected_revision': await rev(own)}, 422),
                             ('words (422)', {'few': '5', 'expected_revision': await rev(own)}, 422), ('true (422)', {'few': True, 'expected_revision': await rev(own)}, 422)):
        r = await own.put(f'{ADMIN}/gaps', json=body)
        check(f'too-few number refused: {name}', r.status_code == code, (r.status_code, r.text[:120]))
    check('too-few number: owner only', (await stu.put(f'{ADMIN}/gaps', json={'few': 5, 'expected_revision': await rev(own)})).status_code in (401, 403))
    r = await own.put(f'{ADMIN}/gaps', json={'few': 5, 'expected_revision': await rev(own)})
    check('too-few number saved (5), the page back, audited', r.status_code == 200 and 'revision' in J(r) and '5 se kam' in J(r).get('message', '')
          and await DB.tejas_audits.count_documents({'action': 'High chance gaps: too few', 'detail': '5'}) == 1, r.text[:200])
    g = J(await own.get(f'{ADMIN}/gaps?subject=Physics'))
    u = {x['number']: x for x in g['units']}
    check('after 5: Optics 9 is fine, Current Electricity 2 still few; chapters under 5 only', g['few'] == 5 and u[16]['state'] == 'ok' and u[12]['state'] == 'few'
          and [c['name'] for c in g['below']] == ['Current Electricity', 'Wave Optics', 'Modern Physics'], (u[16]['state'], g['below']))
    check('the same number for all three subjects', J(await own.get(f'{ADMIN}/gaps?subject=Mathematics')).get('few') == 5)


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    pure()
    await structure.seed()
    own, _ = await mkstaff('owner', 'hc320g')
    stu = client()
    r = await stu.post('/api/auth/phone/signup', json={'phone': '96' + str(uuid.uuid4().int)[:8], 'pin': '4826', 'confirm_pin': '4826'})
    check('student signup (isolated)', r.status_code == 200, r.text[:150])
    await seed()
    await gaps(own, stu)
    await few(own, stu)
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
            kept.write(f'{H.TEST_DB} hc_gaps320 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
