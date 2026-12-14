"""TEST-ONLY Phase 100 B / C (REQ-583): the CDN switch-over with a stand-in CDN, a real local HTTP server (random port) in front of the
app that caches exactly by CDN_RULES.md: only `public` answers without Set-Cookie, for s-maxage / max-age; never private / no-store.
  off       MEDIA_CDN_URL unset: no `cdn` in the pack reference, the Infra card says "not set" (today).
  on        the pack and the probe are fetched by 20 phones through the stand-in: the app serves each once (HITs after); the body is the
            API's own; live status is cached ≤ 5 s; a personal answer is never cached; the card says connected.
  fallback  the stand-in is stopped: the phone's path (lib/pack.js: CDN first, then the API) still gets the same pack; card fallback + alert.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/cdn_iso100.py"""
import asyncio, json, os, random, re, sys, time
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import httpx  # noqa: E402
import uvicorn  # noqa: E402
from book_publishing_iso170 import H, check, RESULTS, mkstaff, client  # noqa: E402
from answer_batch_iso94 import student, body  # noqa: E402
from live_day_iso98 import day_paper, ist_day  # noqa: E402
from tejas import structure, exam_site, media, infra  # noqa: E402

REPORT = {}


class StandInCDN:
    def __init__(self):
        self.store, self.origin_hits, self.hits = {}, 0, 0

    async def __call__(self, scope, receive, send):
        path = scope['path'] + ('?' + scope['query_string'].decode() if scope['query_string'] else '')
        got = self.store.get(path)
        if got and got[0] > time.monotonic():
            self.hits += 1
            status, headers, raw = got[1], got[2] + [(b'x-cache', b'HIT')], got[3]
        else:
            self.origin_hits += 1
            hdrs = {k.decode(): v.decode() for k, v in scope['headers'] if k.decode().lower() in ('cookie', 'x-nl-pack', 'accept')}
            async with client() as c:   # the origin: the app itself
                r = await c.get(path, headers=hdrs)
            cc = r.headers.get('cache-control', '')
            m = re.search(r's-maxage=(\d+)', cc) or re.search(r'max-age=(\d+)', cc)
            keep = 'public' in cc and 'private' not in cc and 'no-store' not in cc and 'set-cookie' not in r.headers and m
            status, raw = r.status_code, r.content
            headers = [(k.encode(), v.encode()) for k, v in r.headers.items() if k.lower() not in ('content-length', 'transfer-encoding', 'content-encoding', 'set-cookie')]
            if keep:
                self.store[path] = (time.monotonic() + int(m.group(1)), status, headers, raw)
            headers = headers + [(b'x-cache', b'MISS')]
        await send({'type': 'http.response.start', 'status': status, 'headers': headers + [(b'content-length', str(len(raw)).encode())]})
        await send({'type': 'http.response.body', 'body': raw})


async def phone_pack(pack, cookies):
    """lib/pack.js: the CDN copy first (no cookies), then the API."""
    if pack.get('cdn'):
        try:
            async with httpx.AsyncClient(timeout=2) as c:
                r = await c.get(pack['cdn'])
            if r.status_code == 200 and isinstance(r.json().get('questions'), list):
                return 'cdn', r.json()
        except Exception:  # noqa: BLE001
            pass
    async with client() as c:
        c.cookies.update(cookies)
        return 'api', body(await c.get('/api' + pack['url'], headers={'X-NL-Pack': '1'}))


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    exam_site.SITE.update({'infra_card': True, 'live_day': True})
    own, _ = await mkstaff('owner', 'own100c')
    t = time.time()
    sid = await day_paper(ist_day(t), {'opens_at': t - 3600, 'last_start_at': t + 3000, 'closes_at': t + 6000, 'archive_at': t + 9000}, 'CDN')

    async def start_pack(c):
        await c.post(f'/api/sets/{sid}/preflight', json={})
        r = await c.post(f'/api/sets/{sid}/start', json={'start_key': 'cdn-' + os.urandom(5).hex(), 'device_checked': True}, headers={'X-NL-Pack': '1'})
        return body(r).get('pack') or {}

    media.CDN = ''
    kid = await student(); p_off = await start_pack(kid)
    card = json.loads((await own.get('/api/admin/infra')).text)['data']
    cdn = next(p for p in card['pieces'] if p['piece'] == 'cdn')
    check('off: MEDIA_CDN_URL unset → the pack reference has no cdn link (as before) and the card says "not set"',
          p_off.get('id') and 'cdn' not in p_off and cdn['status'] == 'not set', (p_off, cdn['status']))

    port = random.randint(41000, 49000)
    standin = StandInCDN()
    server = uvicorn.Server(uvicorn.Config(standin, host='127.0.0.1', port=port, log_level='warning', lifespan='off'))
    task = asyncio.create_task(server.serve())
    await asyncio.sleep(0.5)
    media.CDN = f'http://127.0.0.1:{port}'; infra._cdn['at'] = 0.0
    kids = [await student() for _ in range(20)]
    packs = [await start_pack(c) for c in kids]
    got = [await phone_pack(p, dict(c.cookies)) for p, c in zip(packs, kids)]
    api_copy = body(await kids[0].get('/api' + packs[0]['url'], headers={'X-NL-Pack': '1'}))
    check('on: 20 phones get the same CDN pack link; all 20 read it from the CDN; the app served it once; the body is the API\'s own',
          len({p['cdn'] for p in packs}) == 1 and all(w == 'cdn' for w, _ in got) and standin.origin_hits == 1 and standin.hits == 19
          and got[5][1]['questions'] == api_copy['questions'], {'origin': standin.origin_hits, 'hits': standin.hits, 'where': {w for w, _ in got}})
    REPORT['pack'] = {'origin': standin.origin_hits, 'hits': standin.hits}
    o0 = standin.origin_hits
    async with httpx.AsyncClient(base_url=media.CDN, timeout=5) as c:
        a = await c.get('/api/media/probe.bin'); b = await c.get('/api/media/probe.bin')
        st = [await c.get('/api/live/status') for _ in range(10)]
        cookie = {'Cookie': '; '.join(f'{k}={v}' for k, v in kids[0].cookies.items())}
        mine = [await c.get('/api/my/tests', headers=cookie) for _ in range(3)]
    check('on: the probe is a MISS then a HIT; live status is cached (one origin fetch for 10 phones, ≤ 5 s)',
          a.headers['x-cache'] == 'MISS' and b.headers['x-cache'] == 'HIT' and [r.headers['x-cache'] for r in st].count('HIT') == 9, [r.headers.get('cache-control') for r in st[:1]])
    check('rule 8: a personal answer (my tests, signed in) is never cached: 3 phones, 3 origin fetches',
          all(r.headers['x-cache'] == 'MISS' for r in mine) and 'no-store' in mine[0].headers.get('cache-control', ''), [r.headers.get('cache-control') for r in mine[:1]])
    REPORT['origin_fetches_after_pack'] = standin.origin_hits - o0
    card = json.loads((await own.get('/api/admin/infra')).text)['data']
    cdn = next(p for p in card['pieces'] if p['piece'] == 'cdn')
    check('on: the Infra card looked through the CDN and says connected; the CDN address is not on the card', cdn['status'] == 'connected' and str(port) not in json.dumps(card), cdn)

    server.should_exit = True; await task
    infra._cdn['at'] = 0.0
    kid = await student(); p = await start_pack(kid)
    where, pack = await phone_pack(p, dict(kid.cookies))
    card = json.loads((await own.get('/api/admin/infra')).text)['data']
    cdn = next(p for p in card['pieces'] if p['piece'] == 'cdn')
    ld = json.loads((await own.get('/api/admin/live-day')).text)['data']
    check('fallback: the CDN is down → the phone gets the same pack from the API; the card says fallback and Live day raises the alert',
          where == 'api' and pack['questions'] == api_copy['questions'] and cdn['status'] == 'fallback' and any('cdn' in a['text'] for a in ld['alerts']), (where, cdn['status']))
    media.CDN = ''


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        media.CDN = ''
        await H.tdbmod.client.drop_database(H.TEST_DB); print('dropped', H.TEST_DB)
    print('CDN100', json.dumps(REPORT))
    bad = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
