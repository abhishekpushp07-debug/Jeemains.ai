"""TEST-ONLY Phase 46c (REQ-357..363, JRN-332..337): the combined G5 journey suite on ONE fresh isolated NEET database.
Chains the journey's own roads (no new makers): key_latest_iso46 (T1 latest key everywhere + original by name, T2 subject maximums,
T5 untagged paper answered softly, T8 share picture address) and publish_neet_iso35 (Draft → preview → publish → Live → two TEST
students → Key sudhaaro → re-grade → note), then the two "feature not set up here" reads (Dream, invite link) answered softly with
their plain 503 kept, and the latest-key rule on a paper with no correction (default = original).
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/g5_journey_iso46.py
"""
import asyncio, os, sys, time
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, check, RESULTS, drain  # noqa: E402
import key_latest_iso46, publish_neet_iso35  # noqa: E402
from publish_neet_iso35 import sit, student  # noqa: E402
from tejas import structure  # noqa: E402

OUT = {}


def unwrap(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) else j


async def extras():
    H.use_neet(); await H.tdbmod.indexes()
    sid, qs = await key_latest_iso46.paper()
    c = await student('J46C')
    _, aid, _ = await sit(c, sid, qs, lambda q: q['answer'] if q['number'] <= 10 else None)
    await drain(200)
    res = unwrap(await c.get(f'/api/attempts/{aid}/results'))
    check('T1 a paper with no correction: the default is the original (40 / 720, version original)', (res.get('summary') or {}).get('score') == 40
          and res.get('score_version') == 'original', (res.get('summary'), res.get('score_version')))
    for path in ('/api/dream', '/api/me/referral'):
        plain, soft = await c.get(path), await c.get(path, params={'soft': 1})
        check(f'JRN-332 {path}: not set up here → the plain read keeps its 503, the soft read is a calm 200 "off"', plain.status_code == 503
              and soft.status_code == 200 and unwrap(soft).get('off') is True and unwrap(soft).get('message'), (plain.status_code, soft.status_code, soft.text[:120]))


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    for name, fn in (('latest key + 46b fixes (key_latest_iso46)', key_latest_iso46.main), ('Key sudhaaro road (publish_neet_iso35)', publish_neet_iso35.main),
                     ('soft reads + no-correction default', extras)):
        start, t = len(RESULTS), time.perf_counter()
        try:
            await fn()
        except Exception as e:  # noqa: BLE001
            import traceback; traceback.print_exc(); check(f'{name} ran to the end', False, repr(e))
        bad = [r[0] for r in RESULTS[start:] if not r[1]]
        OUT[name] = (len(RESULTS) - start - len(bad), len(RESULTS) - start)
        print(f'ROAD {name}: {OUT[name][0]}/{OUT[name][1]} in {time.perf_counter() - t:.0f} s', flush=True)
    reg = Path('/app/memory/neetlive/REGRESSION_SET.txt').read_text()
    check('REQ-363 this suite is in the regression set', 'tests/g5_journey_iso46.py' in reg)


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
