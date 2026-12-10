"""TEST-ONLY (testing agent, Phase 18): dump a TEST attempt's result + analysis JSON from a disposable DB to /tmp/p18t/mock.json for frontend route-mocks.
Run: cd /app/backend && bash /root/p2/solo.sh python tests/p18_dump_mock.py"""
import asyncio, json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_fixture195 as F  # noqa: E402
from book_publishing_iso170 import H  # noqa: E402


async def main():
    os.makedirs('/tmp/p18t', exist_ok=True)
    f = await F.build()
    c, aid = f['hero'], f['hero_attempt']
    await F.analysis(c, aid)
    out = {'attempt_id': aid}
    for p in [f'/api/attempts/{aid}', f'/api/attempts/{aid}/results?score_version=original', f'/api/attempts/{aid}/analysis', f'/api/attempts/{aid}/analysis/questions',
              f'/api/attempts/{aid}/leaderboard', f'/api/auth/me']:
        r = await c.get(p)
        out[p.replace(aid, 'AID')] = {'status': r.status_code, 'body': r.text}
        print(p.replace(aid, 'AID'), r.status_code, len(r.text))
    Path('/tmp/p18t/mock.json').write_text(json.dumps(out))


async def run():
    try:
        await main()
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)

asyncio.run(run())
