"""TEST-ONLY Phase 105 Q-78: feed speed in this tree (run from the before tree too, via /root/p2/feed_ab105.sh). A disposable NEET DB, one TEST
paper + sitting, the Witcircle TEST key set in-process only (every WITCARD_* unset), then N signed index + N results-page + N picture requests
in-process. Prints FEEDSPEED {"index": p50_ms, "page": p50_ms, "picture": p50_ms}.
Run: cd <tree>/backend && python -u tests/feed_speed105.py [N]"""
import asyncio, json, os, re, statistics, sys, time
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
for _e in [k for k in os.environ if k.startswith(('WITCARD_', 'WITCIRCLE_'))]:
    os.environ.pop(_e)
import witcircle_feed_iso83 as F83  # noqa: E402
from book_publishing_iso170 import H, mkstaff, client  # noqa: E402
from publish_neet_iso35 import student  # noqa: E402
from witcircle_standin import StandIn  # noqa: E402
from tejas import structure, feed_core as FC, feed_api as FA  # noqa: E402
FA.RATE = 10 ** 6   # timing only: the 300 / minute limit would 429 a 200-round run

N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
KEY = 'TEST-speed105-key-0001'


async def main():
    try:
        H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
        await H.TDB.files.insert_one({'id': 'F1', 'path': 'TEST/original-private.pdf', 'kind': 'pdf'})
        p1 = await F83.paper('SP105_P1', 'NEET Speed Mock 1', pic=[0, 0, 100, 100])
        kid = await student('SP105')
        await F83.sit(kid, 'SP105_P1', p1, lambda q: q['answer'] if q['number'] <= 120 else None)
        await F83.drain(200)
        own, _ = await mkstaff('owner', 'sp105')
        os.environ[FC.KEY_ENV] = KEY
        await own.put('/api/admin/witcircle-feed', json={'on': True}); FC.forget()
        http = client(); si = StandIn(http, KEY)
        await si.pull_all()
        r = await si.get('/api/feed/v1/pictures', {'cursor': 0, 'limit': 500})
        pic = re.findall(r'/api/media/feed/v1/[0-9a-f]{64}\.png', (await si.get('/api/feed/v1/papers', {'cursor': 0, 'limit': 500})).text + r.text)[0]
        T = {'index': [], 'page': [], 'picture': []}
        for _ in range(N):
            for k, fn in (('index', lambda: si.get('/api/feed/v1')), ('page', lambda: si.get('/api/feed/v1/results', {'cursor': 0, 'limit': 500})), ('picture', lambda: http.get(pic))):
                t = time.perf_counter(); x = await fn(); T[k].append((time.perf_counter() - t) * 1000)
                assert x.status_code == 200, (k, x.status_code)
        print('FEEDSPEED', json.dumps({k: round(statistics.median(v), 3) for k, v in T.items()}), flush=True)
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB)


if __name__ == '__main__':
    asyncio.run(main())
