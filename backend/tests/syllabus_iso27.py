"""TEST-ONLY Phase 27 (REQ-245..252, JRN-223..230): the NEET UG syllabus pack + Level aur Tags for NEET, on a disposable DB (storage + AI mocked).
Counts 29 / 21 / 17 / 15 = 82, removed chapters absent, practical chapters last, Class 11 / 12 per chapter (owner edit persists), Level aur Tags
opens for NEET (no 404), chapter lists for Chapter-wise / Choice / High chance / Matched / analysis / Chapter split, aliases, Biomolecules
by subject, unknown names held with suggestions (Excel rows and a chapter-wise book upload), no 'shift' for students.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/syllabus_iso27.py   (drops only its own disposable database)
"""
import asyncio, io, json, os, sys, time
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS, upload, complete, drain  # noqa: E402
from structure_iso173 import mkset  # noqa: E402
from analysis_fixture195 import student  # noqa: E402
from neet180_iso23 import J  # noqa: E402
from tejas import structure  # noqa: E402
import fitz  # noqa: E402

DB = H.TDB
OUT = {}


def chapter_book():
    doc = fitz.open()
    chapters = [('KINETIC THEORY OF GASES', ['A gas at fixed volume is heated. Its pressure', 'Mean free path depends on', 'Degrees of freedom of a diatomic gas']),
                ('QUANTUM GRAVITY', ['TEST unknown one', 'TEST unknown two', 'TEST unknown three'])]
    for n, (name, qs) in enumerate(chapters, 1):
        p = doc.new_page(); p.insert_text((40, 60), f'CHAPTER {n} \u2014 {name}', fontsize=15); y = 100
        for i, q in enumerate(qs, 1):
            p.insert_text((40, y), f'{i}. {q}', fontsize=11); y += 20
            for lab, o in zip('ABCD', ['rises', 'falls', 'stays', 'zero']):
                p.insert_text((60, y), f'({lab}) {o}', fontsize=11); y += 18
            y += 22
    for n in (1, 2):
        p = doc.new_page(); p.insert_text((40, 60), f'Answer Key \u2013 Chapter {n}', fontsize=13); y = 100
        for i, a in enumerate('BCA', 1):
            p.insert_text((40, y), f'Q{i}. ({a})', fontsize=11); y += 20
    raw = doc.tobytes(); doc.close()
    return raw


def unit():
    from tejas import syllabus as SY, chapter_name as CN, analysis
    from collections import Counter
    ch = SY.chapters()
    n = Counter(c['subject'] for c in ch)
    check('JRN-223 pack: 82 chapters = Physics 29, Chemistry 21, Botany 17, Zoology 15', (len(ch), n['Physics'], n['Chemistry'], n['Botany'], n['Zoology']) == (82, 29, 21, 17, 15), (len(ch), dict(n)))
    check('JRN-223 subject order P → C → B → Z', list(dict.fromkeys(c['subject'] for c in ch)) == ['Physics', 'Chemistry', 'Botany', 'Zoology'], list(dict.fromkeys(c['subject'] for c in ch)))
    names = {c['name'].casefold() for c in ch}
    check('JRN-223 removed NCERT chapters absent (Transport in Plants, Mineral Nutrition, Digestion and Absorption)',
          not any(x.casefold() in names for x in SY.REMOVED) and not any(SY.resolve(x, s) for x in SY.REMOVED for s in ('Botany', 'Zoology')), SY.REMOVED)
    last = {s: [c['name'] for c in ch if c['subject'] == s][-1] for s in ('Physics', 'Chemistry')}
    check('O Experimental Skills last in Physics, Principles Related to Practical Chemistry last in Chemistry', last == {'Physics': 'Experimental Skills', 'Chemistry': 'Principles Related to Practical Chemistry'}, last)
    check('E every chapter has Class 11 or 12 (chapter_name.CLASS from the pack)', all(c['class'] in (11, 12) for c in ch) and all(CN.class_of(c['subject'], c['number']) == c['class'] for c in ch),
          [c for c in ch if c['class'] not in (11, 12)][:3])
    spot = {(s, x): CN.class_of(s, k) for s, x, k in (('Physics', 'Waves', 14), ('Physics', 'Electric Charges and Fields', 15), ('Chemistry', 'Solutions', 8), ('Chemistry', 'Hydrocarbons', 16),
                                                     ('Botany', 'Plant Growth and Development', 10), ('Botany', 'Sexual Reproduction in Flowering Plants', 11), ('Zoology', 'Biomolecules', 3), ('Zoology', 'Human Reproduction', 10))}
    check('Q NCERT class spot checks (Waves 11, Electric Charges 12, Solutions 12, Hydrocarbons 11, Plant Growth 11, Sexual Reproduction 12, Zoology Biomolecules 11, Human Reproduction 12)',
          list(spot.values()) == [11, 12, 12, 11, 11, 12, 11, 12], spot)
    bz, bc = SY.resolve('Biomolecules', 'Zoology'), SY.resolve('Biomolecules', 'Chemistry')
    check('JRN-227 Biomolecules is keyed by subject + name: Zoology and Chemistry are two chapters; no subject = no guess',
          bz and bc and bz['key'] == 'Zoology|Biomolecules' and bc['key'] == 'Chemistry|Biomolecules' and (bz['class'], bc['class']) == (11, 12) and SY.resolve('Biomolecules') is None, (bz, bc))
    al = {x: (SY.resolve(x, s) or {}).get('name') for x, s in (('Kinetic Theory of Gases', 'Physics'), ('Ray Optics', 'Physics'), ('Cell The Unit of Life', 'Botany'), ('GOC', 'Chemistry'), ('Thermodynamics', 'Chemistry'), ('Thermodynamics', 'Physics'))}
    check('M aliases map by subject (Kinetic Theory, Ray Optics and Optical Instruments, Cell: The Unit of Life, GOC, Chemistry vs Physics Thermodynamics)',
          al == {'Kinetic Theory of Gases': 'Kinetic Theory', 'Ray Optics': 'Ray Optics and Optical Instruments', 'Cell The Unit of Life': 'Cell: The Unit of Life', 'GOC': 'Some Basic Principles of Organic Chemistry',
                 'Thermodynamics': 'Thermodynamics'} and (SY.resolve('Thermodynamics', 'Chemistry') or {}).get('name') == 'Chemical Thermodynamics', al)
    check('CLASSES length = chapter count per subject (positional classes cannot drift)', SY.check_classes() == {}, SY.check_classes())
    cs = {(x, s): (SY.resolve(x, s) or {}).get('key') for x, s in (('Kinetic Theory of Gases', 'physics'), ('Kinetic Theory of Gases', ' Physics '), ('Ecosystem', 'Biology'), ('Biomolecules', 'Biology'), ('Biomolecules', 'chemistry'))}
    check("subject cells: case / spaces ignored; 'Biology' = Botany or Zoology by the name (Biomolecules under Biology = Zoology)",
          list(cs.values()) == ['Physics|Kinetic Theory', 'Physics|Kinetic Theory', 'Botany|Ecosystem', 'Zoology|Biomolecules', 'Chemistry|Biomolecules'], cs)
    r1, r2 = SY.held_reason('Biomolecules'), SY.held_reason('Quantum Gravity', 'Astronomy')
    check('held reasons: Biomolecules without a subject says it is in Chemistry and Zoology; an unknown subject names the four and still gives closest chapters',
          'Chemistry and Zoology' in r1 and 'set the subject' in r1 and "Subject 'Astronomy'" in r2 and 'Gravitation' in r2, (r1, r2))
    rs = SY.held_reason('Quantum Gravity', 'Physics')
    check('N unknown name → a reason naming the closest matches', 'not in the NEET UG syllabus' in rs and 'Gravitation' in rs, rs)
    rows = [{'subject': 'Physics', 'type': 'mcq', 'state': 'correct', 'outcome': 'correct', 'marks': 4, 'max': 4, 'seconds': 30}, {'subject': 'Physics', 'type': 'mcq', 'state': 'wrong', 'outcome': 'incorrect', 'marks': -1, 'max': 4, 'seconds': 30}]
    try:
        perf = analysis.performance([{**r, 'id': str(i), 'correct': r['state'] == 'correct', 'wrong': r['state'] == 'wrong', 'skipped': False} for i, r in enumerate(rows)],
                                    [{'topic': 'Kinetic Theory of Gases'}, {'topic': 'Kinetic Theory'}])
        chs = [c.get('name') for g in perf for c in g.get('chapters', [])]
    except Exception as e:   # noqa: BLE001
        chs = repr(e)[:200]
    check('L analysis: an alias and the pack name count as one chapter (Kinetic Theory)', chs == ['Kinetic Theory'], chs)
    p = SY.pack()
    OUT['pack'] = {k: p[k] for k in ('id', 'version', 'sha256')}
    check('X pack version recorded (neet-ug v1 + sha256)', p['id'] == 'neet-ug' and p['version'] == 1 and len(p['sha256']) == 16, OUT['pack'])
    pk = json.loads((Path(__file__).resolve().parents[1] / 'tejas/exam_packs/neet-ug.json').read_text())
    check('pack shifts = ["Single paper"] (root, Phase 75b: NEET has no shifts) stays in the pack (owner data); students never get it (walk)', pk['shifts'] == ['Single paper'], pk['shifts'])


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet()
    await H.tdbmod.indexes(); await structure.seed()
    unit()
    own, _ = await mkstaff('owner', 'own27')
    t = time.time()
    live = {'live_enabled': True, 'start_at': t - 3600, 'end_at': t + 86400, 'exam': 'NEET UG'}
    bot = await mkset('S27B', test_kind='chapter', chapter_book_id='TEST_CB27', chapter_subject='Botany', chapter_number=11, catalog_section_id='neet-ug:chapters', **live)
    phy = await mkset('S27P', test_kind='chapter', chapter_book_id='TEST_CB27', chapter_subject='Physics', chapter_number=12, catalog_section_id='neet-ug:chapters', **live)
    await structure.visibility(force=True)
    # ---- JRN-224 Level aur Tags for NEET
    r = await own.get('/api/admin/levels/neet-ug'); d = J(r) or {}
    sy = (d.get('syllabus') or {}).get('chapters') or []
    OUT['levels'] = (r.status_code, (d.get('exam') or {}), len(sy), [h.get('key') for h in d.get('homes') or []])
    check('JRN-224 Level aur Tags opens for NEET (200, no 404) with four subjects and 82 chapters', r.status_code == 200 and (d.get('exam') or {}).get('slug') == 'neet-ug'
          and list(dict.fromkeys(c['subject'] for c in sy)) == ['Physics', 'Chemistry', 'Botany', 'Zoology'] and len(sy) == 82, OUT['levels'])
    check('JRN-224 no JEE-only "2027 Jan Attempt" shift row for NEET', 'shift' not in OUT['levels'][3], OUT['levels'][3])
    r = await own.get('/api/admin/levels/neet-ug/classes'); items = (J(r) or {}).get('items') or []
    row = {x['id']: x for x in items}
    OUT['classes'] = [(x['subject'], x['number'], x['chapter'], x['class_level']) for x in items]
    check('JRN-224 classes list: Physics before Botany; NEET chapter names; class from the pack (Kinetic Theory 11, Sexual Reproduction 12)',
          r.status_code == 200 and [x['subject'] for x in items] == ['Physics', 'Botany'] and row[phy]['chapter'] == 'Kinetic Theory' and row[phy]['class_level'] == 11
          and row[bot]['chapter'] == 'Sexual Reproduction in Flowering Plants' and row[bot]['class_level'] == 12, OUT['classes'])
    r = await own.put(f'/api/admin/levels/neet-ug/classes/{phy}', json={'class_level': 12})
    r2 = J(await own.get('/api/admin/levels/neet-ug/classes')) or {}
    after = {x['id']: x for x in r2.get('items') or []}.get(phy, {})
    check('JRN-224 change Kinetic Theory 11 → 12 and reload: it persists (changed, default 11)', r.status_code == 200 and (after.get('class_level'), after.get('changed'), after.get('default')) == (12, True, 11), (r.status_code, after))
    cat = J(await own.get('/api/exam-navigation/neet-ug/catalogue?section=chapters&subject=Physics')) or {}
    cl = {x['id']: x.get('class_level') for x in cat.get('items') or []}
    check('H Chapter-wise catalogue carries the class (owner change shown: 12)', cl.get(phy) == 12, (cl, list(cat)[:8]))
    r = await own.get('/api/admin/levels/jee-main')
    check('JEE path refused on NeetLive (404, names NEET UG)', r.status_code == 404 and 'NEET UG' in r.text, (r.status_code, r.text[:120]))
    # ---- JRN-226 chapter lists
    c = await student()
    ch = J(await c.get('/api/choice/home')) or {}
    check('I Student Choice serves the 82 NEET chapters by subject', len(ch.get('syllabus') or []) == 82 and [s['name'] for s in ch.get('subjects') or []] == ['Physics', 'Chemistry', 'Botany', 'Zoology'],
          (len(ch.get('syllabus') or []), [s['name'] for s in ch.get('subjects') or []]))
    hc = await own.get('/api/admin/high-chance/neet-ug/chapters', params={'subject': 'Botany'}); hd = J(hc) or {}
    check('J High chance (owner chapters card) serves the 17 Botany chapters', hc.status_code == 200 and len(hd.get('syllabus') or []) == 17 and hd['syllabus'][0]['name'] == 'The Living World', (hc.status_code, hc.text[:160]))
    mt = await own.get('/api/admin/matched/exams'); md = next((e for e in (J(mt) or {}).get('exams') or [] if e.get('id') == 'neet-ug'), {})
    mc = md.get('chapters') or {}
    check('K Matched cards (NEET pack) list 29 / 21 / 17 / 15 by subject', mt.status_code == 200 and [len(mc.get(s) or []) for s in ('Physics', 'Chemistry', 'Botany', 'Zoology')] == [29, 21, 17, 15], (mt.status_code, {k: len(v) for k, v in mc.items()} if isinstance(mc, dict) else mc))
    # ---- JRN-227 Excel rows tagged with chapters
    import openpyxl
    r = await own.post('/api/admin/master/types/neet-ug:mocks/written', json={'title': 'TEST NEET Written 27'}); wid = (J(r) or {}).get('id')
    r = await own.get('/api/studio/imports/template', params={'variant': 'combined'})
    wb = openpyxl.load_workbook(io.BytesIO(r.content)); ws = wb.worksheets[0]
    heads = [str(x.value or '').strip().lower() for x in ws[1]]
    OUT['heads'] = heads
    tags = [('Kinetic Theory of Gases', 'Physics'), ('Biomolecules', 'Zoology'), ('Quantum Gravity', 'Physics')]
    for i, (topic, subj) in enumerate(tags):
        vals = {'question_no': str(i + 1), 'question_text': f'TEST chapter row {i + 1}', 'option_a': 'a', 'option_b': 'b', 'option_c': 'c', 'option_d': 'd', 'correct_option': 'A',
                'solution_text': 'TEST.', 'subject': subj, 'exam': 'NEET UG', 'duration_minutes': '180', 'topic': topic, 'chapter': topic}
        ws.append([vals.get(h, 'mcq' if 'type' in h else '') for h in heads])
    xb = io.BytesIO(); wb.save(xb)
    r = await own.post(f'/api/admin/master/written/{wid}/excel', files={'file': ('c.xlsx', xb.getvalue(), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')})
    await drain(400)
    d = J(await own.get(f'/api/admin/master/written/{wid}')) or {}
    rows = [(q.get('subject'), q.get('chapter') or (q.get('input') or {}).get('chapter'), q.get('flag')) for q in d.get('questions') or [] if 'TEST chapter row' in str(q.get('text') or (q.get('input') or {}).get('text'))]
    OUT['excel'] = (r.status_code, rows)
    ok = len(rows) == 3 and rows[0][:2] == ('Physics', 'Kinetic Theory') and not rows[0][2] and rows[1][:2] == ('Zoology', 'Biomolecules') and not rows[1][2] \
        and 'Quantum Gravity' in (rows[2][2] or '') and 'Closest:' in (rows[2][2] or '')
    check('JRN-227 Excel: Kinetic Theory of Gases → Kinetic Theory; Biomolecules (Zoology) stays Zoology; Quantum Gravity held with suggestions', r.status_code == 200 and ok, OUT['excel'])
    # ---- JRN-227 / 228 a chapter-wise book upload (Physics) + Super Admin Chapter split
    b = await upload(own, chapter_book(), 'TEST NEET Physics chapters 27', section_id='neet-ug:chapters', subject='Physics')
    await complete(own, b['id']); await drain(3000)
    ms = await DB.tejas_book_mocks.find({'book_id': b['id']}).sort('order', 1).to_list(20)
    OUT['book'] = [((m.get('chapter') or {}).get('title'), (m.get('chapter') or {}).get('number'), m.get('state'), (m.get('issues') or [])[:2]) for m in ms]
    check('JRN-227 book: "Kinetic Theory of Gases" → the pack chapter Kinetic Theory (Physics 12); "Quantum Gravity" held with a reason and the closest names',
          len(ms) == 2 and (ms[0]['chapter']['title'], ms[0]['chapter']['number']) == ('Kinetic Theory', 12) and not any('syllabus' in x for x in ms[0].get('issues') or [])
          and ms[1]['state'] == 'held' and any('Quantum Gravity' in x and 'Closest:' in x for x in ms[1].get('issues') or []), OUT['book'])
    r = await own.get(f"/api/admin/master/chapters/{b['id']}"); cd = J(r) or {}
    sp = cd.get('syllabus') or {}
    check('JRN-228 Chapter split offers the NEET chapters per subject (29 / 21 / 17 / 15)', r.status_code == 200 and [len(sp.get(s) or []) for s in ('Physics', 'Chemistry', 'Botany', 'Zoology')] == [29, 21, 17, 15],
          (r.status_code, {k: len(v) for k, v in sp.items()}))


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('MEASURED', json.dumps(OUT, default=str, ensure_ascii=False)[:4000], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
