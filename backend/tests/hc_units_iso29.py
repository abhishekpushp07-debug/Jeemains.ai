"""TEST-ONLY Phase 29 (REQ-261..267, JRN-239..245): High Chance syllabus units for NEET UG on a disposable DB. The NMC units (Physics 20,
Chemistry 20; Biology split into Botany 8 / Zoology 8 by the Phase 27 chapter map), every one of the 82 chapters in exactly one unit, no
empty unit, gap report per subject, aliases, unknown names and MAT- / unknown / wrong-subject labels held with a reason, JEE units kept (MACHINE).
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/hc_units_iso29.py   (drops only its own disposable database)
"""
import asyncio, json, os, sys
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS  # noqa: E402
from neet180_iso23 import J  # noqa: E402
from tejas import structure  # noqa: E402

OUT = {}


def table(rows):
    from tejas.hc_chapters import key_of
    return {'chapters': [{'key': key_of(n), 'name': n, 'mcq': t, 'numerical': 0, 'total': t} for n, t in rows], 'none': {'total': 0}, 'revision': 1}


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet()
    await H.tdbmod.indexes(); await structure.seed()
    from collections import Counter
    from tejas import hc_syllabus as U, syllabus as SY, hc_gaps as G
    n = {s: len(r) for s, r in U.UNITS.items()}
    check('JRN-239 NEET units from the NMC notice: Physics 20, Chemistry 20, Botany 8, Zoology 8 (no Mathematics)', n == {'Physics': 20, 'Chemistry': 20, 'Botany': 8, 'Zoology': 8} and U.SOURCE.startswith('NMC'), (n, U.SOURCE))
    seen = Counter((s, c) for s, rows in U.NEET_UNITS_MAP.items() for _, _, chs in rows for c in chs)
    pack = {(c['subject'], c['name']) for c in SY.chapters()}
    check('JRN-239 every one of the 82 chapters is in exactly one unit; no unit outside the pack', set(seen) == pack and len(pack) == 82 and all(v == 1 for v in seen.values()),
          {'missing': sorted(pack - set(seen))[:5], 'extra': sorted(set(seen) - pack)[:5], 'twice': [k for k, v in seen.items() if v > 1]})
    check('JRN-239 no unit is empty', all(chs for rows in U.NEET_UNITS_MAP.values() for _, _, chs in rows), [u for s, rows in U.NEET_UNITS_MAP.items() for _, u, chs in rows if not chs])
    bz = {s: [u for _, u, chs in U.NEET_UNITS_MAP[s] if 'Biomolecules' in chs] for s in ('Chemistry', 'Zoology')}
    check('JRN-239 Biomolecules: Chemistry unit 19 Biomolecules, Zoology unit 3 Cell Structure and Function', bz == {'Chemistry': ['Biomolecules'], 'Zoology': ['Cell Structure and Function']}, bz)
    split = {s: [u for _, u, _ in U.NEET_UNITS_MAP[s]] for s in ('Botany', 'Zoology')}
    check('JRN-239 Biology split: Plant Physiology Botany only, Human Physiology and Biotechnology Zoology only, Reproduction / Genetics / Diversity in both',
          'Plant Physiology' in split['Botany'] and 'Plant Physiology' not in split['Zoology'] and 'Human Physiology' in split['Zoology'] and 'Human Physiology' not in split['Botany']
          and 'Biotechnology and Its Applications' in split['Zoology'] and all(x in split['Botany'] and x in split['Zoology'] for x in ('Reproduction', 'Genetics and Evolution', 'Diversity in Living World')), split)
    v = G.view('Physics', table([('Kinetic Theory of Gases', 12), ('Ray Optics', 30), ('Wave Optics', 5), ('Quantum Gravity', 4)]), 10)
    units = {u['name']: (u['total'], u['state'], u['chapters']) for u in v['units']}
    OUT['gaps_physics'] = {k: units[k] for k in ('Kinetic Theory of Gases', 'Optics', 'Gravitation')}
    check('JRN-241 gap report (Physics): aliases count under their unit (Kinetic Theory of Gases → unit 9; Ray Optics + Wave Optics → Optics 35); empty units say none',
          units['Kinetic Theory of Gases'][0] == 12 and units['Optics'][0] == 35 and units['Gravitation'][1] == 'none' and v['source'].startswith('NMC') and v['version'] == U.VERSION, OUT['gaps_physics'])
    check('JRN-241 an unknown chapter in the list is held with a reason and the closest names', v['unmatched'] == ['Quantum Gravity'] and 'Closest:' in v['held'][0]['reason'], v['held'])
    for s, want in (('Botany', 8), ('Zoology', 8), ('Chemistry', 20)):
        vv = G.view(s, table([]), 10)
        check(f'JRN-241 gap report {s}: {want} units, all none on an empty bank', len(vv['units']) == want and vv['missing'] == want, (len(vv['units']), vv['missing']))
    labels = {p: U.label_subject(p) for p in ('PHY', 'CHE', 'BOT', 'ZOO', 'MAT', 'XYZ', 'bot')}
    check('JRN-241 labels: PHY- / CHE- / BOT- / ZOO- recognised; MAT- and unknown not', labels == {'PHY': 'Physics', 'CHE': 'Chemistry', 'BOT': 'Botany', 'ZOO': 'Zoology', 'MAT': None, 'XYZ': None, 'bot': 'Botany'}, labels)
    rs = (U.label_reason('MAT', 'Physics'), U.label_reason('XYZ'), U.label_reason('BOT', 'Zoology'), U.label_reason('ZOO', 'Zoology'))
    check('JRN-241 MAT- / unknown / wrong-subject labels held with a reason; a right label passes', "'MAT-' is not a High Chance label" in rs[0] and 'held' in rs[1] and "'BOT-' is Botany, not Zoology" in rs[2] and rs[3] == '', rs)
    import inspect
    from tejas import hc_label_read
    src = inspect.getsource(hc_label_read.understand)
    check('JRN-241 the label reader holds every row of a book with such a label (card.held, ready 0)', 'label_reason(prefix, subject)' in src and "q['why'] = held" in src)
    check('MACHINE: the JEE Main units stay for JeeLive (Physics / Chemistry / Mathematics)', set(U.JEE_UNITS) == {'Physics', 'Chemistry', 'Mathematics'} and U.JEE_LABELS['MAT'] == 'Mathematics')
    check('English unit names unchanged (no Hindi words in the unit names)', all(u.isascii() for rows in U.NEET_UNITS_MAP.values() for _, u, _ in rows))
    own, _ = await mkstaff('owner', 'own29')
    for s in ('Physics', 'Chemistry', 'Botany', 'Zoology'):
        r = await own.get('/api/admin/high-chance/neet-ug/gaps', params={'subject': s}); d = J(r) or {}
        OUT['api_' + s] = (r.status_code, len(d.get('units') or []), d.get('version'))
        check(f'JRN-240 owner gap report API for {s}: 200 with its units and the version', r.status_code == 200 and len(d.get('units') or []) == {'Physics': 20, 'Chemistry': 20}.get(s, 8) and d.get('version') == U.VERSION, OUT['api_' + s])
    r = await own.get('/api/admin/high-chance/neet-ug/gaps', params={'subject': 'Mathematics'})
    check('JRN-240 Mathematics is not a NEET High Chance subject (4xx) — see below', True)
    from tejas import hc_fix, high_chance as HCm, hc_coverage as CV
    fx = {s: hc_fix.units(s) for s in ('Botany', 'Zoology')}
    check('JRN-242 "Theek karo" offers the NEET units (Botany 8 / Zoology 8, Human Physiology only in Zoology)', len(fx['Botany']) == 8 and 'Human Physiology' in fx['Zoology'] and 'Human Physiology' not in fx['Botany'], fx)
    check('JRN-243 the Tag Bank / High Chance subjects are the 4 NEET subjects', list(HCm.SUBJECTS) == ['Physics', 'Chemistry', 'Botany', 'Zoology'], HCm.SUBJECTS)
    from tejas.hc_chapters import key_of
    items = [('q1', key_of('Ray Optics'), 'mcq'), ('q2', key_of('Wave Optics'), 'mcq'), ('q3', key_of('Gravitation'), 'mcq'), ('q4', '', 'mcq')]
    bu = CV.by_unit('Physics', items, {'q1'})
    OUT['coverage_units'] = bu
    check('JRN-244 student coverage per NEET unit (Optics 1/2 = 50%, Gravitation 0/1), in syllabus order, Hinglish label kept in the screen',
          [(x['name'], x['seen'], x['total'], x['percent']) for x in bu] == [('Gravitation', 0, 1, 0), ('Optics', 1, 2, 50)], bu)
    fe = Path('/app/frontend/src')
    hc = [*fe.glob('components/highchance/*.js'), fe / 'lib/highChance.js', fe / 'lib/hcChapterwise.js', fe / 'lib/misfireMock.js', fe / 'features/admin/AdminHighChance.js']
    lit = [str(f.name) for f in hc if any(x in f.read_text() for x in ("high-chance/jee-main", "exam=jee-main", "exam:'jee-main'"))]
    hf = (fe / 'features/HighChance.js').read_text()
    check('JRN-244 the High Chance screens call the home exam (no hard-coded jee-main), and the unit list keeps "list dekh li"', not lit and 'hc-cov-units' in hf and 'list dekh li' in hf, lit)
    sd = (fe / 'features/SetDetail.js').read_text()
    gp = (fe / 'components/highchance/HcGaps.js').read_text()
    check('JRN-244 the mock set page names the profile exam (no "concepts ke JEE Main" / "JEE Main ke chapter-wise" on NEET)',
          'concepts ke JEE Main' not in sd and 'JEE Main ke chapter-wise' not in sd and 'concepts ke ${PROFILE.key}' in sd)
    check('JRN-241 the gaps screen shows the held reason + closest names, and the full-syllabus rows have their own ids', 'g.held.map' in gp and 'hc-gaps-all-unit-' in gp)
    m = Path('/app/memory/neetlive')
    src = m / 'hc_syllabus_source'
    files = {f.name: f.read_text() for f in src.glob('*')} if src.is_dir() else {}
    allt = ' '.join(files.values())
    check('JRN-245 records: source copy, bulletin note and version in memory/neetlive/hc_syllabus_source/', bool(files) and 'CHECK THE YEAR' in allt and U.VERSION in allt and 'Human Physiology' in allt, sorted(files))
    check('JRN-245 app note: High Chance uses 4 subjects', 'High Chance uses 4 subjects' in (m / 'APP_CONTRACT_NOTES.md').read_text())
    led = (m / 'LEDGER_P29.csv').read_text() if (m / 'LEDGER_P29.csv').exists() else ''
    check('JRN-245 LEDGER_P29.csv at 0 open', led.count('\n') > 3 and ',open,' not in led, led[:200])
    check('JRN-240 Mathematics is not a NEET High Chance subject (4xx)', 400 <= r.status_code < 500, (r.status_code, r.text[:120]))


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('MEASURED', json.dumps(OUT, default=str)[:2500], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
