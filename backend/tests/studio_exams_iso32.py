"""TEST-ONLY Phase 32 follow-up (root G3 check iteration 3): Studio set create/edit take the site's exams, not a fixed JEE Main | BITSAT list.
LOCAL NeetLive: NEET UG accepted (create + edit), JEE Main / BITSAT refused with a validation error; MACHINE default (JeeLive site) still JEE Main, BITSAT.
The studio publish hold stays ON. Fails on the pre-fix code (NEET UG → validation_error).
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/studio_exams_iso32.py   (drops only its own disposable database)
"""
import asyncio, json, os, sys
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, client, check, RESULTS  # noqa: E402
from tejas import structure, exam_site  # noqa: E402
from tejas.safety import HELD_CAPABILITIES, Capability  # noqa: E402

OUT = {}


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet()
    await H.tdbmod.indexes(); await structure.seed()
    OUT['form_exams'] = structure.form_exams()
    check('LOCAL NeetLive form exams = NEET UG only', structure.form_exams() == ('NEET UG',), OUT['form_exams'])
    own, _ = await mkstaff('owner', 'own32s')
    r = await own.post('/api/studio/sets', json={'title': 'TEST studio NEET set'})
    d = r.json(); sid = (d.get('data') or d).get('id') if r.status_code == 200 else None
    OUT['create_default'] = (r.status_code, (d.get('data') or d).get('exam') if r.status_code == 200 else r.text[:160])
    check('create with no exam defaults to NEET UG', r.status_code == 200 and OUT['create_default'][1] == 'NEET UG', OUT['create_default'])
    r = await own.post('/api/studio/sets', json={'title': 'TEST studio NEET set 2', 'exam': 'NEET UG'})
    d = r.json(); sid2 = (d.get('data') or d).get('id') if r.status_code == 200 else None
    check('create with exam "NEET UG" is accepted (was validation_error)', r.status_code == 200 and sid2, (r.status_code, r.text[:200]))
    for bad in ('JEE Main', 'BITSAT', 'COMEDK'):
        r = await own.post('/api/studio/sets', json={'title': 'TEST bad exam', 'exam': bad})
        check(f'create with "{bad}" is refused on NeetLive (422 validation_error)', r.status_code == 422 and 'validation_error' in r.text, (r.status_code, r.text[:160]))
    if sid2:
        r = await own.put(f'/api/studio/sets/{sid2}', json={'title': 'TEST studio NEET set 2 edited', 'exam': 'NEET UG', 'expected_revision': 1})
        check('edit with exam "NEET UG" is accepted', r.status_code == 200, (r.status_code, r.text[:200]))
        r = await own.put(f'/api/studio/sets/{sid2}', json={'title': 'TEST edit to JEE', 'exam': 'JEE Main'})
        check('edit to "JEE Main" is refused on NeetLive (422)', r.status_code == 422, (r.status_code, r.text[:160]))
        s = await H.TDB.tejas_sets.find_one({'id': sid2})
        check('the stored set is NEET UG, edited title kept', s and s['exam'] == 'NEET UG' and s['title'].endswith('edited'), s and (s['exam'], s['title']))
    from tejas.exam_site import SITE as _S
    lifted = list(_S.get('released_holds') or [])
    _S['released_holds'] = []
    r = await own.post(f'/api/studio/sets/{sid or "x"}/publish', json={})
    check('studio publish hold ON (the switch at on) → 503 capability_held', r.status_code == 503 and 'capability_held' in r.text and Capability.PUBLICATION in HELD_CAPABILITIES, (r.status_code, r.text[:120]))
    _S['released_holds'] = ['publication', 'regrade']
    r = await own.post(f'/api/studio/sets/{sid or "x"}/publish', json={})
    check('Phase 35 K4: with the hold lifted, publish reaches its own checks (no 503)', r.status_code != 503, (r.status_code, r.text[:120]))
    _S['released_holds'] = lifted
    r = await own.patch('/api/auth/preferences', json={'exam': 'NEET UG'})
    check('exam preference takes NEET UG (no 422)', r.status_code == 200, (r.status_code, r.text[:120]))
    r = await own.patch('/api/auth/preferences', json={'exam': 'BITSAT'})
    check('exam preference refuses BITSAT on NeetLive (422)', r.status_code == 422, (r.status_code, r.text[:120]))
    ph = '94' + os.urandom(4).hex()[:8].translate(str.maketrans('abcdef', '123456'))
    await client().post('/api/auth/phone/signup', json={'phone': ph, 'pin': '8262', 'confirm_pin': '8262'})
    p = await H.TDB.tejas_phone_profiles.find_one({'phone': {'$regex': ph[-8:] + '$'}})
    check('a new phone student is stored with exam NEET UG (was JEE Main)', p and p.get('exam') == 'NEET UG', p and p.get('exam'))
    saved = dict(exam_site.SITE)
    try:
        exam_site.SITE.clear(); exam_site.SITE.update(exam_site.JEELIVE)
        OUT['machine'] = structure.form_exams()
        check('MACHINE default (JeeLive site) unchanged: JEE Main, BITSAT', structure.form_exams() == ('JEE Main', 'BITSAT'), OUT['machine'])
    finally:
        exam_site.SITE.clear(); exam_site.SITE.update(saved)
    from tejas import sandbox
    src = Path(sandbox.__file__).read_text(); worker = (Path(sandbox.__file__).parent / 'excel_organiser_worker.py').read_text()
    check('the Excel reader gets the site exams from the sandbox (SITE_EXAMS)', "'SITE_EXAMS':'|'.join(form_exams())" in src and "os.environ.get('SITE_EXAMS'" in worker)


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('MEASURED', json.dumps(OUT, default=str)[:1200], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
