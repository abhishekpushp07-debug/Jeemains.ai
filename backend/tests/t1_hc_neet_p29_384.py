"""TEST-ONLY T1 iteration 384 (Phase 29, JRN-239..244): independent NEET-mode probes of High Chance units on a disposable DB (dropped).
- pure: alias / near-match mapping of common NEET book chapter names per NMC unit, no cross-subject leaks, label hold via understand()
- API (NEET site): gaps per subject (+Mathematics / jee-main refused), student bank / random mock / chapter-wise review+mock with exam
  neet-ug (the frontend's HOME_EXAM), coverage `units` beside unchanged `subjects`, fix-flow units, Tag Bank subjects.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/t1_hc_neet_p29_384.py
"""
import asyncio, json, os, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, client, RESULTS  # noqa: E402
from neet180_iso23 import J  # noqa: E402
from tejas import structure  # noqa: E402

OUT = {}
ADMIN = '/api/admin/high-chance/neet-ug'
N = [0]


def L(t, x, y, w=.1, h=.012):
    return {'text': t, 'rect': [x, y, x + w, y + h]}


def book(prefix, n=6):
    head = [L('TEJAS HIGH CHANCE', .08, .027)]
    q = list(head)
    for i in range(n):
        y = .15 + i * .13
        q += [L(f'{prefix}-{i + 1:03d}', .1, y), L('Single-correct MCQ', .77, y), L(f'TEST Q{i + 1} text', .1, y + .02, .7),
              L('A', .11, y + .05, .012), L('1', .13, y + .05), L('B', .51, y + .05, .012), L('2', .53, y + .05),
              L('C', .11, y + .07, .012), L('3', .13, y + .07), L('D', .51, y + .07, .012), L('4', .53, y + .07)]
    key = head + [L('QUESTION', .1, .1), L('KEY', .3, .1), L('RESULT', .45, .1), L('PAGE', .8, .1)]
    for i in range(n):
        y = .12 + i * .02
        key += [L(f'{prefix}-{i + 1:03d}', .1, y), L('B', .3, y, .03), L('ok', .45, y), L(str(3 + i), .8, y, .03)]
    sols = [head + [L('Concept', .064, .064), L(f'{prefix}-{i + 1:03d}', .064, .09), L('Some working', .064, .12, .6), L('Answer  (B)', .064, .46)] for i in range(n)]
    return [q, key, *sols]


def table(rows):
    from tejas.hc_chapters import key_of
    return {'chapters': [{'key': key_of(n), 'name': n, 'mcq': t, 'numerical': 0, 'total': t} for n, t in rows], 'none': {'total': 0}, 'revision': 1}


def item(subject, chapter):
    from tejas import high_chance as HC
    N[0] += 1
    iid = f'hc-{HC.CODE[subject]}-{N[0]:012x}'
    q = {'id': f'TEST_q384_{subject[:3]}_{N[0]}', 'number': N[0], 'subject': subject, 'section': subject, 'type': 'mcq', 'render_mode': 'written',
         'text': f'TEST 384 {subject} question {N[0]}: pick one.', 'options': ['a', 'b', 'c', 'd'], 'answer': 'A'}
    return {'_id': iid, 'id': iid, 'subject': subject, 'import_id': 'TEST_imp384', 'import_title': 'TEST 384', 'source_number': N[0], 'position': N[0],
            'removed': False, 'chapter': chapter, 'tag': '', 'score': None, 'level': None, 'question': q, 'added_at': time.time(), 'added_by': 'TEST'}


# common NEET coaching / NCERT names -> expected NMC unit number per subject
NAMES = {
    'Physics': [('Units and Measurement', 1), ('Physical World and Measurement', 1), ('Kinetic Theory of Gases', 9), ('Ray Optics', 16), ('Wave Optics', 16),
                ('Electrostatics', 11), ('Electromagnetic Induction', 14), ('Electromagnetic Waves', 15), ('Waves', 10), ('Semiconductors', 19),
                ('Dual Nature', 17), ('Atoms', 18), ('Nuclei', 18), ('Rotational Motion', 5), ('Projectile Motion', 2), ('Gravity', 7 - 1),
                ('Mechanical Properties of Fluids', 7), ('Thermodynamics', 8), ('Magnetism and Matter', 13), ('Alternating Current', 14)],
    'Chemistry': [('Mole Concept', 1), ('Structure of Atom', 2), ('Atomic Structure', 2), ('Chemical Bonding', 3), ('Thermodynamics', 4), ('Electrochemistry', 7),
                  ('Redox Reactions', 7), ('Haloalkanes and Haloarenes', 16), ('Alcohols Phenols and Ethers', 17), ('Aldehydes Ketones and Carboxylic Acids', 17),
                  ('Amines', 18), ('GOC', 14), ('Biomolecules', 19), ('p-Block Elements', 10), ('d and f Block Elements', 11), ('Coordination Compounds', 12),
                  ('Chemical Kinetics', 8), ('Hydrocarbons', 15), ('Solutions', 5), ('Equilibrium', 6)],
    'Botany': [('Plant Kingdom', 1), ('The Living World', 1), ('Cell: The Unit of Life', 3), ('Cell Cycle and Cell Division', 3), ('Photosynthesis in Higher Plants', 4),
               ('Plant Physiology', 4), ('Principles of Inheritance and Variation', 7), ('Molecular Basis of Inheritance', 7), ('Ecosystem', 10),
               ('Microbes in Human Welfare', 8), ('Morphology of Flowering Plants', 2), ('Sexual Reproduction in Flowering Plants', 6)],
    'Zoology': [('Animal Kingdom', 1), ('Biomolecules', 3), ('Human Reproduction', 6), ('Reproductive Health', 6), ('Evolution', 7), ('Human Health and Disease', 8),
                ('Biotechnology and its Applications', 9), ('Body Fluids and Circulation', 5), ('Human Physiology', 5), ('Structural Organisation in Animals', 2)],
}
# names that belong to ANOTHER subject: must not be counted in this one
LEAKS = {'Botany': ['Animal Kingdom', 'Human Reproduction', 'Biomolecules', 'Evolution', 'Body Fluids and Circulation'],
         'Zoology': ['Plant Kingdom', 'Photosynthesis in Higher Plants', 'Ecosystem', 'Cell Cycle and Cell Division', 'Morphology of Flowering Plants'],
         'Physics': ['Chemical Kinetics', 'Coordination Compounds', 'Human Physiology'], 'Chemistry': ['Ray Optics', 'Plant Kingdom', 'Gravitation']}


def pure():
    from tejas import hc_syllabus as U, hc_gaps as G, hc_fix
    from tejas.hc_chapters import key_of
    from tejas.hc_label_read import understand
    check('site is NEET (hc_syllabus.NEET true, LABELS 4)', U.NEET and list(U.LABELS) == ['PHY', 'CHE', 'BOT', 'ZOO'], (U.NEET, U.LABELS))
    wrong = []
    for s, rows in NAMES.items():
        for name, want in rows:
            got = G.unit_of(s, key_of(name))
            if got != want:
                wrong.append((s, name, want, got))
    OUT['alias_wrong'] = wrong
    check('JRN-241 common NEET book names count under the right NMC unit (all 4 subjects)', not wrong, wrong)
    leaks = [(s, n, G.unit_of(s, key_of(n))) for s, ns in LEAKS.items() for n in ns if G.unit_of(s, key_of(n)) is not None]
    OUT['leaks'] = leaks
    check('no cross-subject leak (a Zoology chapter is not counted in a Botany unit, etc.)', not leaks, leaks)
    v = G.view('Botany', table([('Plant Kingdom', 4), ('Animal Kingdom', 7), ('TEST Xyz Unknown', 2)]), 10)
    held = {h['name']: h['reason'] for h in v['held']}
    check('Botany gap view: Animal Kingdom + unknown unmatched and held with a reason', sorted(v['unmatched']) == ['Animal Kingdom', 'TEST Xyz Unknown']
          and all(held.get(n) for n in v['unmatched']), (v['unmatched'], held))
    check('Botany gap view: 8 units, Diversity unit counts 4, version + NMC source', len(v['units']) == 8 and v['units'][0]['total'] == 4 and v['version'] == U.VERSION
          and v['source'].startswith('NMC'), (len(v['units']), v['units'][0], v['source']))
    check('label_reason handles None / lowercase / empty prefix without crash', isinstance(U.label_reason(None), str) and U.label_reason('zoo', 'Zoology') == ''
          and U.label_subject('') is None, (U.label_reason(None), U.label_reason('zoo', 'Zoology')))
    res = {}
    for prefix, subject in (('ZOO', 'Zoology'), ('BOT', 'Botany'), ('PHY', 'Physics'), ('CHE', 'Chemistry'), ('MAT', 'Physics'), ('XYZ', 'Botany'), ('BOT', 'Zoology')):
        card, qs = understand(book(prefix), subject)
        res[f'{prefix}/{subject}'] = (card['questions'], card['ready'], bool(card.get('held')), all(q['why'] for q in qs))
    OUT['label_read'] = res
    okl = all(res[k][0] == 6 and res[k][1] == 6 and not res[k][2] for k in ('ZOO/Zoology', 'BOT/Botany', 'PHY/Physics', 'CHE/Chemistry'))
    held_ok = all(res[k][1] == 0 and res[k][2] and res[k][3] for k in ('MAT/Physics', 'XYZ/Botany', 'BOT/Zoology'))
    check('JRN-241 understand(): PHY/CHE/BOT/ZOO books ready 6/6', okl, res)
    check('JRN-241 understand(): MAT- / XYZ- / BOT- on Zoology -> card.held, ready 0, every row why', held_ok, res)
    fx = {s: hc_fix.units(s) for s in ('Physics', 'Chemistry', 'Botany', 'Zoology', 'Mathematics')}
    check('JRN-242 fix-flow units: 20/20/8/8 NMC, Mathematics none', [len(fx[s]) for s in fx] == [20, 20, 8, 8, 0] and fx['Physics'][0] == 'Physics and Measurement',
          {k: len(v) for k, v in fx.items()})


async def api():
    from tejas import high_chance as HC
    own, _ = await mkstaff('owner', 't1p29')
    got = {}
    for s in ('Physics', 'Chemistry', 'Botany', 'Zoology'):
        r = await own.get(ADMIN + '/gaps', params={'subject': s}); d = J(r) or {}
        got[s] = (r.status_code, len(d.get('units') or []), d.get('version'), (d.get('source') or '')[:20])
    OUT['gaps'] = got
    check('JRN-240 gaps API 200 for 4 subjects with 20/20/8/8 units + version', [got[s][:2] for s in got] == [(200, 20), (200, 20), (200, 8), (200, 8)]
          and all(g[2] for g in got.values()), got)
    r1 = await own.get(ADMIN + '/gaps', params={'subject': 'Mathematics'})
    r2 = await own.get('/api/admin/high-chance/jee-main/gaps', params={'subject': 'Physics'})
    check('JRN-240 Mathematics 4xx and exam jee-main 4xx on NEET', 400 <= r1.status_code < 500 and 400 <= r2.status_code < 500, (r1.status_code, r2.status_code, r1.text[:100]))
    r = await own.get(ADMIN); page = J(r) or {}
    subj = [x.get('name') for x in page.get('subjects', [])] if isinstance(page.get('subjects'), list) else list(page.get('subjects') or {})
    OUT['admin_subjects'] = subj
    check('JRN-243 owner High Chance page: 4 NEET subjects (Tag Bank per subject)', r.status_code == 200 and subj == ['Physics', 'Chemistry', 'Botany', 'Zoology'], (r.status_code, subj))
    pu = page.get('units') or {}
    check('JRN-242 owner page `units` (fix dropdown) = NMC units per subject 20/20/8/8, no Mathematics', {k: len(v) for k, v in pu.items()} == {'Physics': 20, 'Chemistry': 20, 'Botany': 8, 'Zoology': 8}
          and 'Human Physiology' in pu.get('Zoology', []), {k: len(v) for k, v in pu.items()})
    hid = 'TEST_held384_' + uuid.uuid4().hex[:8]
    await H.TDB.tejas_hc_held.insert_one({'_id': hid, 'book_id': 'TEST_nobook384', 'subject': 'Zoology', 'type': 'mcq', 'boxes': [[1, [0.1, 0.1, 0.9, 0.3]]],
                                          'page': 1, 'number': 1, 'text': 'TEST 384 held', 'options': ['a', 'b', 'c', 'd'], 'why': 'TEST'})
    fx = {}
    for chap in ('Plant Physiology', 'Integral Calculus', 'Human Physiology'):
        rr = await own.post(f'{ADMIN}/held/{hid}/fix', json={'answer': 'B', 'chapter': chap, 'expected_revision': page.get('revision', 0)})
        fx[chap] = (rr.status_code, (J(rr) or {}).get('detail', '')[:60] if rr.status_code != 200 else '')
    OUT['fix'] = fx
    check('JRN-242 Theek karo on a Zoology held row: Botany unit / JEE unit refused 422 "syllabus ki list"; NEET Zoology unit passes the chapter check',
          fx['Plant Physiology'][0] == 422 and fx['Integral Calculus'][0] == 422 and not (fx['Human Physiology'][0] == 422 and 'syllabus' in str(fx['Human Physiology'][1])), fx)
    rows = ([item('Physics', 'Ray Optics and Optical Instruments') for _ in range(4)] + [item('Physics', 'Kinetic Theory') for _ in range(3)]
            + [item('Chemistry', 'Biomolecules') for _ in range(3)] + [item('Chemistry', 'Chemical Kinetics') for _ in range(3)]
            + [item('Botany', 'Plant Kingdom') for _ in range(3)] + [item('Botany', 'Photosynthesis in Higher Plants') for _ in range(3)]
            + [item('Zoology', 'Biomolecules') for _ in range(3)] + [item('Zoology', 'Human Reproduction') for _ in range(3)])
    await H.TDB.tejas_hc_items.insert_many(rows)
    r = await own.put(ADMIN + '/settings', json={'open': {s: True for s in ('Physics', 'Chemistry', 'Botany', 'Zoology')}, 'expected_revision': (J(await own.get(ADMIN)) or {}).get('revision', 0)})
    check('setup: owner opens the 4 NEET subjects', r.status_code == 200, r.text[:200])
    r = await own.get(ADMIN + '/gaps', params={'subject': 'Zoology'}); d = J(r) or {}
    zu = {u['name']: u['total'] for u in d.get('units', [])}
    check('JRN-241 live gap report Zoology: Biomolecules -> Cell Structure and Function 3, Human Reproduction -> Reproduction 3', zu.get('Cell Structure and Function') == 3
          and zu.get('Reproduction') == 3 and not d.get('unmatched'), (zu, d.get('unmatched')))
    stu = client()
    r = await stu.post('/api/auth/phone/signup', json={'phone': '60000' + str(uuid.uuid4().int)[:5], 'pin': '4821', 'confirm_pin': '4821'})
    check('TEST student signup', r.status_code == 200, r.text[:150])
    r = await stu.get('/api/high-chance/bank', params={'exam': 'neet-ug'}); b = J(r) or {}
    OUT['bank'] = (r.status_code, {k: v.get('count') for k, v in (b.get('subjects') or {}).items()})
    check('JRN-244 student bank exam=neet-ug: 200, 4 subjects with counts', r.status_code == 200 and OUT['bank'][1] == {'Physics': 7, 'Chemistry': 6, 'Botany': 6, 'Zoology': 6}, OUT['bank'])
    rj = await stu.get('/api/high-chance/bank', params={'exam': 'jee-main'})
    check('student bank exam=jee-main refused on NEET (old hard-coded slug would break)', 400 <= rj.status_code < 500, rj.status_code)
    r = await stu.post('/api/high-chance/papers', json={'exam': 'neet-ug', 'request_key': 'TEST384r' + uuid.uuid4().hex[:8], 'mode': 'random',
                                                        'counts': {'Physics': 2, 'Chemistry': 1, 'Botany': 1, 'Zoology': 1}})
    pid = (J(r) or {}).get('set_id')
    check('regression: student Random High Chance mock with exam neet-ug (4 subjects) made', r.status_code == 200 and pid, r.text[:250])
    if pid:
        rs = await stu.post(f'/api/sets/{pid}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
        check('regression: the High Chance mock starts', rs.status_code == 200, rs.text[:200])
    r = await stu.get('/api/high-chance/coverage', params={'exam': 'neet-ug'}); c = J(r) or {}
    OUT['coverage'] = c
    subs, units = c.get('subjects') or {}, c.get('units') or {}
    check('JRN-244 coverage: `subjects` unchanged shape (total/seen/percent) for 4 subjects', r.status_code == 200 and set(subs) == {'Physics', 'Chemistry', 'Botany', 'Zoology'}
          and all(set(v) == {'total', 'seen', 'percent'} for v in subs.values()) and sum(v['seen'] for v in subs.values()) == 5, subs)
    zun = {u['name']: (u['total']) for u in units.get('Zoology', [])}
    pun = {u['name']: (u['total']) for u in units.get('Physics', [])}
    check('JRN-244 coverage `units` per NMC unit (Zoology: Cell Structure and Function 3, Reproduction 3; Physics: Optics 4, Kinetic Theory of Gases 3)',
          zun == {'Cell Structure and Function': 3, 'Reproduction': 3} and pun == {'Kinetic Theory of Gases': 3, 'Optics': 4}
          and sum(u['seen'] for x in units.values() for u in x) == 5, (zun, pun))
    rv = await stu.post('/api/high-chance/chapterwise/review', json={'exam': 'neet-ug', 'mode': 'weightage', 'total': 4,
                                                                    'chapters': [{'subject': 'Botany', 'key': 'plant kingdom'}, {'subject': 'Zoology', 'key': 'human reproduction'}]})
    dv = J(rv) or {}
    OUT['cw_review'] = (rv.status_code, dv.get('count'), [x.get('name') for x in dv.get('rows', [])])
    check('regression: chapter-wise review exam neet-ug (Botany + Zoology) 200', rv.status_code == 200 and dv.get('count') == 4, (rv.status_code, rv.text[:250]))
    if rv.status_code == 200:
        body = {'exam': 'neet-ug', 'mode': 'weightage', 'total': 4, 'chapters': [{'subject': 'Botany', 'key': 'plant kingdom'}, {'subject': 'Zoology', 'key': 'human reproduction'}],
                'expected': [{k: x[k] for k in ('subject', 'key', 'n')} for x in dv['rows']], 'request_key': 'TEST384cw' + uuid.uuid4().hex[:8]}
        rp = await stu.post('/api/high-chance/chapterwise/papers', json=body)
        check('regression: chapter-wise mock made with exam neet-ug', rp.status_code == 200 and (J(rp) or {}).get('set_id'), rp.text[:250])
    doors = {}
    for path in ('/api/high-chance/my-mocks', '/api/high-chance/chapters', '/api/high-chance/chapterwise/open'):
        rr = await stu.get(path, params={'exam': 'neet-ug'}); doors[path] = rr.status_code
    rq = await stu.get('/api/high-chance/subjects/Zoology/questions', params={'page': 1}); doors['zoology questions'] = rq.status_code
    OUT['doors'] = doors
    check('regression: student HC doors with exam neet-ug (my-mocks, chapters, chapterwise/open, Zoology questions) all 200', all(v == 200 for v in doors.values()), doors)
    rcj = await stu.get('/api/high-chance/coverage', params={'exam': 'jee-main'})
    check('coverage exam=jee-main refused on NEET', 400 <= rcj.status_code < 500, rcj.status_code)


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet()
    await H.tdbmod.indexes(); await structure.seed()
    pure()
    await api()


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('MEASURED', json.dumps(OUT, default=str)[:3500], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
