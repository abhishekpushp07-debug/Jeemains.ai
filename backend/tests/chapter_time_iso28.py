"""TEST-ONLY Phase 28 (REQ-253..260, JRN-231..238): NEET chapter time — minutes a question P 1.4, C 1.0, B 0.8, Z 0.8 from the profile,
45 a subject = 180 minutes, the same rates for chapter tests, Choice, Misfire, High chance, Score 650 fresh papers, Matched mocks and the
analysis par; series / PYQ / Score 650 originals fixed at 180; an owner rate change saves a revision and is reset afterwards.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/chapter_time_iso28.py   (drops only its own disposable database)
"""
import asyncio, inspect, json, os, sys
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS  # noqa: E402
from neet180_iso23 import J, paper  # noqa: E402
from tejas import structure  # noqa: E402

DB = H.TDB
OUT = {}
RATES = {'Physics': 1.4, 'Chemistry': 1.0, 'Botany': 0.8, 'Zoology': 0.8}


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet()
    await H.tdbmod.indexes(); await structure.seed()
    from tejas import exam_profile as EP, choice, chapter_time as CT, analysis_rules as AR, t200_papers as TP, shift_papers as SP
    check('JRN-231 profile rates (LOCAL NEET): P 1.4, C 1.0, B 0.8, Z 0.8; MACHINE JEE keeps 2.4 / 1.6 / 3.2', EP.MINUTES == RATES and EP.JEE['minutes'] == {'Physics': 2.4, 'Chemistry': 1.6, 'Mathematics': 3.2},
          (EP.MINUTES, EP.JEE['minutes']))
    full = {s: 45 for s in RATES}
    check('JRN-231 45 a subject = 63 + 45 + 36 + 36 = 180 minutes', choice.minutes_for(full, EP.MINUTES) == 180 and choice.paper_minutes(full, EP.MINUTES) == 180,
          choice.minutes_for(full, EP.MINUTES))
    cm = {(s, n): CT.chapter_minutes(s, n) for s, n in (('Physics', 45), ('Chemistry', 45), ('Botany', 45), ('Zoology', 30), ('Physics', 10), ('Physics', 200))}
    check('JRN-232 chapter test: Physics 45 → 63, Chemistry 45 → 45, Botany 45 → 36, Zoology 30 → 24, Physics 10 → 14, 200 Physics capped at 180',
          list(cm.values()) == [63, 45, 36, 24, 14, 180], cm)
    r = await choice.rates()
    check('JRN-233 one source: choice.rates() (Choice, Misfire, High chance, Score 650 fresh, Matched mocks, chapter books) = the profile', r == RATES, r)
    users = {'Misfire': inspect.getsource(__import__('tejas.misfire_mock', fromlist=['x'])), 'High chance': inspect.getsource(__import__('tejas.high_chance', fromlist=['x'])),
             'HC chapter-wise': inspect.getsource(__import__('tejas.hc_cw', fromlist=['x'])), 'Matched mock': inspect.getsource(__import__('tejas.matched_publish', fromlist=['x'])),
             'Score 650 fresh': inspect.getsource(TP), 'chapter books': inspect.getsource(__import__('tejas.chapter_books', fromlist=['x']))}
    hard = {k: [x for x in ('2.4', '1.6', '3.2') if x in v] for k, v in users.items()}
    check('JRN-233 every maker reads the rates (await rates() / settings_of(home)); none carries 2.4 / 1.6 / 3.2', all('rates()' in v or 'settings_of(_home())' in v for v in users.values()) and not any(hard.values()),
          {k: ('rates()' in v or 'settings_of(_home())' in v) for k, v in users.items()} | {'hard': hard})
    qs = paper()
    fresh = await TP._fresh_minutes(qs)
    phys = await TP._fresh_minutes([q for q in qs if q['subject'] == 'Physics'])
    check('JRN-233 Score 650 fresh paper: 180 questions → 180 min; a Physics-only 45 → 63 (rates); originals fixed 180', (fresh, phys, TP.RULES['minutes']) == (180, 63, 180), (fresh, phys, TP.RULES['minutes']))
    pd = TP.paper_doc('TEST-P28', 'TEST fresh', [{**q, 'source_evidence': {'score200': {'qid': 'T' + q['id']}}} for q in qs], {}, minutes=fresh)
    check('Score 650 paper_doc keeps count 180 / maximum 720 with the rates minutes (iteration 383 defect)', (pd.get('count'), pd.get('maximum'), pd['rules']['minutes']) == (180, 720, 180),
          {k: pd.get(k) for k in ('count', 'maximum')})
    mm = SP.minutes_of(qs, r)
    check('JRN-233 Matched mock time from the rates: 180 NEET questions → 180', mm == 180, mm)
    std = AR.standard_par(qs, 180)
    per = {s: sorted({std[q['id']] for q in qs if q['subject'] == s}) for s in RATES}
    check('JRN-233 analysis par shares 90 % of 180 min by the rates: Physics 75.6 s, Chemistry 54, Botany 43.2, Zoology 43.2 (sum 9720 s)',
          per == {'Physics': [75.6], 'Chemistry': [54.0], 'Botany': [43.2], 'Zoology': [43.2]} and round(sum(std.values())) == 9720, per)
    rules = structure.EXAM_RULES.get('NEET UG') if hasattr(structure, 'EXAM_RULES') else None
    sv = inspect.getsource(__import__('tejas.live_series', fromlist=['x']))
    check('JRN-234 series / PYQ fixed at 180: NEET exam rules 180 min; live series paper 180; Score 650 originals 180',
          "'minutes': 180" in sv and TP.RULES['minutes'] == 180 and rules[0] == 180, rules)
    # ---- JRN-235 owner change saves a revision; reset afterwards
    own, _ = await mkstaff('owner', 'own28')
    g = J(await own.get('/api/admin/choice/neet-ug')) or {}; st = g.get('settings') or {}
    rev0 = st.get('revision', 0)
    body = {k: st[k] for k in ('pick', 'random', 'max_questions', 'max_per_subject') if k in st}
    r1 = await own.put('/api/admin/choice/neet-ug', json={**body, 'expected_revision': rev0, 'minutes_per_question': {**RATES, 'Physics': 1.5}})
    choice._settings.clear()
    s1 = (J(r1) or {}).get('settings') or {}
    after = await choice.rates()
    m1 = CT.chapter_minutes('Physics', 45, after)
    par15 = AR.standard_par(qs, 180)
    OUT['par_at_1_5'] = sorted({par15[q['id']] for q in qs if q['subject'] == 'Physics'})
    r2 = await own.put('/api/admin/choice/neet-ug', json={**body, 'expected_revision': s1.get('revision', rev0 + 1), 'minutes_per_question': dict(RATES)})
    choice._settings.clear()
    s2 = (J(r2) or {}).get('settings') or {}
    back = await choice.rates()
    OUT['owner'] = {'rev': (rev0, s1.get('revision'), s2.get('revision')), 'codes': (r1.status_code, r2.status_code), 'physics_after': after.get('Physics'), 'chapter_45': m1, 'back': back}
    check('JRN-235 the analysis par follows the owner change too (Physics share rises above 75.6 s)', OUT['par_at_1_5'] and OUT['par_at_1_5'][0] > 75.6, OUT['par_at_1_5'])
    check('JRN-235 owner sets Physics 1.5: saved as a new revision; a new 45-question Physics chapter test = 68 min (67.5 rounded up)',
          r1.status_code == 200 and s1.get('revision') == rev0 + 1 and after.get('Physics') == 1.5 and m1 == 68, OUT['owner'])
    check('JRN-235 reset to 1.4: another revision; rates back to the profile', r2.status_code == 200 and s2.get('revision') == rev0 + 2 and back == RATES, OUT['owner'])
    # ---- JRN-237 the one-time job
    await DB.tejas_migrations.delete_many({})
    changed = await CT.apply_ratio()
    check('JRN-237 the one-time chapter-time job has nothing to change on an empty database (0)', changed == 0, changed)


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('MEASURED', json.dumps(OUT, default=str)[:3000], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
