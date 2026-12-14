"""TEST-ONLY Phase 100 D / E / N / O (REQ-576/577/580/581): the shared cache on a real local redis-server stand-in (installed in this pod,
disposable, random port, a TEST password) through REDIS_URL; fail-over to the in-process + MongoDB path on any error, shown on the Infra
card and as a Live day alert; back again when Redis returns. No env set → every piece "not set". Students 403; no secret on the card.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/infra_iso100.py"""
import asyncio, json, os, random, subprocess, sys, time
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, check, RESULTS, mkstaff  # noqa: E402
from publish_neet_iso35 import student  # noqa: E402
from tejas import structure, shared_cache as SC, exam_site  # noqa: E402

PASS = 'TESTSECRET' + str(random.randint(10 ** 8, 10 ** 9))
REPORT = {}


def redis_up(port):
    p = subprocess.Popen(['redis-server', '--port', str(port), '--requirepass', PASS, '--save', '', '--appendonly', 'no'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.6)
    return p


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    exam_site.SITE['infra_card'] = True; exam_site.SITE['live_day'] = True
    own, _ = await mkstaff('owner', 'own100'); kid = await student('I100')
    for e in ('REDIS_URL', 'UPSTASH_REDIS_REST_URL', 'MEDIA_CDN_URL', 'QUEUE_URL'):
        os.environ.pop(e, None)
    await SC.close(); await SC.start()
    card = json.loads((await own.get('/api/admin/infra')).text)['data']
    st = {p['piece']: p['status'] for p in card['pieces']}
    check('O: no infra env → shared cache, CDN and queue are "not set" (today\'s path), Mongo connected, no alerts', st['shared_cache'] == 'not set' and st['cdn'] == 'not set'
          and st['queue'] == 'not set' and st['mongo'] == 'connected' and not card['alerts'], st)
    r = await kid.get('/api/admin/infra')
    check('N: a student gets 403 on the Infra card', r.status_code == 403, r.status_code)
    exam_site.SITE['infra_card'] = False
    r = await own.get('/api/admin/infra')
    exam_site.SITE['infra_card'] = True
    check('flag Off (JeeLive): the Infra door is 404 for the owner too', r.status_code == 404, r.status_code)

    port = random.randint(20000, 40000)
    srv = redis_up(port)
    os.environ['REDIS_URL'] = f'redis://:{PASS}@127.0.0.1:{port}/0'
    await SC.start()
    SC._throwaway = lambda: False   # the suite's DB is throw-away; the proof needs the cache on
    loads = {'n': 0}

    async def load():
        loads['n'] += 1
        await asyncio.sleep(0.01)
        return {'catalogue': ['TEST a', 'TEST b'], 'n': loads['n']}
    key = 'p100:catalogue'
    v1 = await SC.read(key, 30, load)
    await asyncio.sleep(0.2)
    SC._mem.clear()   # another server: nothing in its memory
    t0 = time.perf_counter(); v2 = await SC.read(key, 30, load); REPORT['redis_read_ms'] = round((time.perf_counter() - t0) * 1000, 2)
    card = json.loads((await own.get('/api/admin/infra')).text)['data']
    sc = next(p for p in card['pieces'] if p['piece'] == 'shared_cache')
    check('E: REDIS_URL on a local redis-server: a second server reads the value from Redis (no second load); the card says connected (kind redis)',
          v1 == v2 and loads['n'] == 1 and sc['status'] == 'connected' and sc['kind'] == 'redis' and SC.stats['redis'] >= 1, (loads, sc))
    check('N / V: the card shows env names only, never the Redis URL or password', PASS not in json.dumps(card) and '127.0.0.1' not in json.dumps(card), [p['env'] for p in card['pieces']])

    srv.terminate(); srv.wait(5)
    SC._mem.clear()
    t0 = time.perf_counter(); v3 = await SC.read(key + ':b', 30, load); down_ms = (time.perf_counter() - t0) * 1000
    card = json.loads((await own.get('/api/admin/infra')).text)['data']
    sc = next(p for p in card['pieces'] if p['piece'] == 'shared_cache')
    ld = json.loads((await own.get('/api/admin/live-day')).text)['data']
    check('REQ-581: Redis down → the read still answers from the load (MongoDB path), within 200 ms; the card says fallback and Live day raises an alert',
          v3['catalogue'] == ['TEST a', 'TEST b'] and down_ms < 200 and sc['status'] == 'fallback' and card['alerts'] and any('shared_cache' in a['text'] for a in ld['alerts']),
          {'down_ms': round(down_ms, 1), 'card': sc['status'], 'alerts': [a['text'] for a in ld['alerts']][:2]})
    v4 = await SC.read(key + ':c', 30, load)
    check('REQ-577: while paused it does not even try Redis (no extra error), students see no error', v4['catalogue'] and SC.stats['redis_errors'] == sc['errors'], SC.stats)

    srv = redis_up(port)
    SC._redis['paused_until'] = 0.0   # the 30 s pause passed
    SC._mem.clear()
    await SC.read(key + ':d', 30, load); await asyncio.sleep(0.2); SC._mem.clear()
    n = loads['n']; await SC.read(key + ':d', 30, load)
    card = json.loads((await own.get('/api/admin/infra')).text)['data']
    sc = next(p for p in card['pieces'] if p['piece'] == 'shared_cache')
    check('Redis back → connected again and serving (no new load)', sc['status'] == 'connected' and loads['n'] == n, (sc['status'], loads['n'], n))
    srv.terminate(); srv.wait(5)
    await SC.close(); os.environ.pop('REDIS_URL')
    REPORT['down_read_ms'] = round(down_ms, 1)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        os.environ.pop('REDIS_URL', None)
        await H.tdbmod.client.drop_database(H.TEST_DB); print('dropped', H.TEST_DB)
    print('INFRA100', json.dumps(REPORT))
    bad = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
