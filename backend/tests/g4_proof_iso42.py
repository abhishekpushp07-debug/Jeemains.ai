"""TEST-ONLY Phase 42 (REQ-349, JRN-323): the G4 proof — every content road, one after another, on ONE fresh isolated NEET database.
Reuses the roads' own makers and checks (no new makers): Fix list (cutter), read → Draft → preview → publish with picture proof → Live →
two TEST students scored → Key sudhaaro → re-grade → note (publish), ChapterSplit with the switch On in TEST (chapter), PYQ key import +
mismatch, Write and paste (pyq_write), PYQ Live + the 2027 paper (pyq_live, one_paper_lock), Picture badlo on Live (replace), Library
restore / ZIP / delete (library). Each road's result is counted on its own; the G4 records must be present. Storage mocked in memory; no AI.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/g4_proof_iso42.py   (drops only its own disposable database)
"""
import asyncio, json, os, sys, time
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, check, RESULTS, mkstaff  # noqa: E402
import cutter_neet_iso34, publish_neet_iso35, chapter_neet_iso36, pyq_write_iso37, pyq_live_iso37  # noqa: E402
import one_paper_lock_iso38, replace_neet_iso38, library_neet_iso38  # noqa: E402

MEM = Path('/app/memory')
ROADS = [('Fix list (read + cut + fix)', cutter_neet_iso34), ('Draft → preview → publish → Live → score → Key sudhaaro → re-grade → note', publish_neet_iso35),
         ('ChapterSplit (switch On in TEST)', chapter_neet_iso36), ('PYQ key import + mismatch, Write, paste', pyq_write_iso37),
         ('PYQ Live', pyq_live_iso37), ('the 2027 paper (one-paper lock)', one_paper_lock_iso38), ('Picture badlo on Live', replace_neet_iso38),
         ('Library restore / ZIP / delete', library_neet_iso38)]
OUT = {}


async def free_2027():
    # between the roads, as the owner would: the PYQ Live road's 2027 paper goes to the Library, so the one-paper section is free again
    own, _ = await mkstaff('owner', 'own42')
    sec = one_paper_lock_iso38.SEC
    ids = [x['id'] async for x in H.TDB.tejas_sets.find({'catalog_section_id': sec, 'archived': {'$ne': True}}, {'id': 1})]
    r = await own.post('/api/admin/library/archive', json={'ids': ids})
    await H.TDB.tejas_one_paper.update_many({}, {'$inc': {'at': -300}})   # 5 minutes later: the lock's 2-minute "still being saved" wait is over (Phase 38 rule)
    check('G4 between roads: the 2027 paper goes to the Library and the one-paper section is free again', r.status_code == 200 and ids and await one_paper_lock_iso38.papers() == 0,
          (r.status_code, r.text[:160], ids))


async def main():
    for name, mod in ROADS:
        if mod is one_paper_lock_iso38:
            await free_2027()
        start, t = len(RESULTS), time.perf_counter()
        try:
            await mod.main()
        except Exception as e:  # noqa: BLE001
            import traceback; traceback.print_exc(); check(f'G4 road "{name}" ran to the end', False, repr(e))
        mine = RESULTS[start:]
        OUT[name] = {'checks': len(mine), 'fail': [r[0] for r in mine if not r[1]], 'secs': round(time.perf_counter() - t, 1)}
        print(f'ROAD {name}: {len(mine) - len(OUT[name]["fail"])}/{len(mine)} in {OUT[name]["secs"]} s', flush=True)
    for name, _ in ROADS:
        check(f'JRN-323 road passes end to end on the same database: {name}', OUT[name]['checks'] > 0 and not OUT[name]['fail'], OUT[name]['fail'][:3])
    need = {'G4 gate record': MEM / 'neetlive/G4_GATE.md', 'G4 owner summary': MEM / 'neetlive/G4_OWNER_SUMMARY.md'}
    for label, p in need.items():
        check(f'JRN-325 {label} present', p.exists() and p.stat().st_size > 400, str(p))
    summary = (MEM / 'neetlive/G4_OWNER_SUMMARY.md').read_text() if (MEM / 'neetlive/G4_OWNER_SUMMARY.md').exists() else ''
    check('JRN-325 the owner summary carries the first-real-paper steps', 'first real paper' in summary.lower(), summary[:120])
    reg = (MEM / 'neetlive/REGRESSION_SET.txt').read_text()
    check('REQ-349 this proof is in the regression set', 'tests/g4_proof_iso42.py' in reg)
    check('no AI call on any road', H.AI_CALLS == {'ask': 0, 'solve': 0}, H.AI_CALLS)


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('ROADS', json.dumps(OUT, default=str)[:3000], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
