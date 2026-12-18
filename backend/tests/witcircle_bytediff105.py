"""TEST-ONLY Phase 105 A / I (REQ-626, Q-75): Witcircle byte-diff, before vs after, on cloned disposable NEET DBs. TEST keys only here.
  seed  → a disposable DB with TEST papers, a student sitting, the pseudonym salt; facts in /root/p2/bd105_seed.json
  clone SRC DST → copies every collection (the probe then runs on its own copy, so both sides see the same rows)
  probe OUT → runs a fixed Witcircle sequence (off, keys, pulls, paging, ETag 304, picture, 401s, replay, 404, sandbox, 429,
              owner card, retire, relays, student Witcircle doors) and writes normalised bodies + key headers to OUT (every WITCARD_* unset)
  diff A B → 0 differences = PASS
Run (via tests/witcard_iso105.py, which drives the before tree /root/p2/wt105A and this tree)."""
import asyncio, hashlib, json, os, sys, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
MODE = sys.argv[1] if len(sys.argv) > 1 else ''
if MODE == 'diff':
    a, b = (json.loads(Path(x).read_text()) for x in sys.argv[2:4])
    declared = [0]   # Phase 108 D: app_chapter / app_chapters are declared additive fields (NeetLive flag app_chapters); counted, then set aside

    def strip(x):
        if isinstance(x, list):
            return [strip(i) for i in x]
        if isinstance(x, dict):
            declared[0] += sum(k in x for k in ('app_chapter', 'app_chapters'))
            return {k: strip(v) for k, v in x.items() if k not in ('app_chapter', 'app_chapters')}
        return x
    b = strip(b)
    if declared[0]:
        print(f'DECLARED Phase 108 fields set aside on side B: {declared[0]}')
    bad = [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
    for k in bad[:20]:
        print('DIFF', k, json.dumps(a.get(k))[:300], '|', json.dumps(b.get(k))[:300])
    print(f'BYTEDIFF steps {len(a)} vs {len(b)} · differences {len(bad)} · {"PASS" if not bad and a else "FAIL"}')
    sys.exit(0 if not bad and a else 1)
for e in [k for k in os.environ if k.startswith(('WITCARD_', 'WITCIRCLE_'))]:
    os.environ.pop(e)
import witcircle_feed_iso83 as F83  # noqa: E402
from book_publishing_iso170 import H, mkstaff, client  # noqa: E402
from publish_neet_iso35 import student  # noqa: E402
from witcircle_standin import StandIn  # noqa: E402
from tejas import structure, feed_core as FC, feed_api as FA  # noqa: E402

FACTS = Path('/root/p2/bd105_seed.json')
KEY_A, KEY_B, SANDBOX = 'TEST-bd105-key-A-fixed-0001', 'TEST-bd105-key-B-fixed-0002', 'TEST-bd105-sandbox-fixed-0003'
VOLATILE = {'at', 'lag_seconds', 'retry_after', 'last_at', 'request_id', 'built_at', 'ms', 'open_until', 'server_time', 'now'}


def norm(o):
    if isinstance(o, dict):
        return {k: ('<v>' if k in VOLATILE else norm(v)) for k, v in o.items()}
    if isinstance(o, list):
        return [norm(v) for v in o]
    return o


def shot(r):
    ct = r.headers.get('content-type', '')
    body = norm(json.loads(r.text)) if 'json' in ct and r.text else (hashlib.sha256(r.content).hexdigest() if r.content else '')
    hd = {k: r.headers.get(k) for k in ('content-type', 'cache-control', 'etag', 'access-control-allow-origin', 'cross-origin-resource-policy') if r.headers.get(k)}
    if r.headers.get('retry-after'):
        hd['retry-after'] = 'set'
    return {'status': r.status_code, 'headers': hd, 'body': body}


async def seed():
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    await FC.ensure()
    await H.TDB.files.insert_one({'id': 'F1', 'path': 'TEST/original-private.pdf', 'kind': 'pdf'})
    p1 = await F83.paper('BD105_P1', 'NEET Bytediff Mock 1', pic=[0, 0, 100, 100])
    await F83.paper('BD105_P2', 'NEET Bytediff PYQ 2025', kind='pyq', section='neet-ug:pyq', pyq_year=2025)
    kid = await student('BD105')
    _, aid, _ = await F83.sit(kid, 'BD105_P1', p1, lambda q: q['answer'] if q['number'] <= 120 else None)
    await F83.drain(200)
    prof = await H.TDB.tejas_phone_profiles.find_one({'name': 'TEST BD105'}, {'phone': 1})
    FACTS.write_text(json.dumps({'db': H.TEST_DB, 'phone': prof['phone'], 'aid': aid}))
    print('SEEDED', H.TEST_DB)


async def clone(src, dst):
    c = H.tdbmod.client
    assert src.startswith('tejas_isolated_') and dst.startswith('tejas_isolated_')
    for name in await c[src].list_collection_names():
        if name.startswith('system.'):
            continue
        docs = await c[src][name].find({}).to_list(None)
        if docs:
            await c[dst][name].insert_many(docs, ordered=True)
    print('CLONED', src, '→', dst)


async def probe(out):
    H.use_neet(); await H.tdbmod.indexes()
    FC.REFRESH_SECONDS = 0
    facts = json.loads(FACTS.read_text())
    S = {}
    http = client()
    own, _ = await mkstaff('owner', 'bd105')
    kid = client()
    await kid.post('/api/auth/phone', json={'phone': facts['phone'], 'pin': '4826'})
    si_a, si_b = StandIn(http, KEY_A), StandIn(http, KEY_B)
    sh = lambda p, q, k=SANDBOX: {**si_a.headers(p, q, key=k), 'X-Feed-Sandbox': '1'}   # noqa: E731
    S['01 off index'] = shot(await si_a.get('/api/feed/v1'))
    S['02 off page'] = shot(await si_a.get('/api/feed/v1/results', {'cursor': 0}))
    S['03 off picture'] = shot(await http.get('/api/media/feed/v1/' + '0' * 64 + '.png'))
    S['04 off sandbox'] = shot(await http.get('/api/feed/v1', headers=sh('/api/feed/v1', {})))
    S['05 card no key'] = shot(await own.get('/api/admin/witcircle-feed'))
    S['06 switch on no key'] = shot(await own.put('/api/admin/witcircle-feed', json={'on': True}))
    os.environ[FC.KEY_ENV], os.environ[FC.NEXT_ENV], os.environ[FC.SANDBOX_ENV] = KEY_A, KEY_B, SANDBOX
    S['07 switch on'] = shot(await own.put('/api/admin/witcircle-feed', json={'on': True})); FC.forget()
    S['08 index A'] = shot(await si_a.get('/api/feed/v1'))
    S['09 index B'] = shot(await si_b.get('/api/feed/v1'))
    feeds = json.loads((await si_a.get('/api/feed/v1')).text)['feeds']
    pic = None
    for f in feeds:
        r = await si_a.get(f'/api/feed/v1/{f}', {'cursor': 0, 'limit': 500})
        S[f'10 page {f}'] = shot(r)
        pic = pic or next(iter(__import__('re').findall(r'/api/media/feed/v1/[0-9a-f]{64}\.png', r.text)), None)
        r2 = await si_a.get(f'/api/feed/v1/{f}', {'cursor': 0, 'limit': 2})
        S[f'11 page2 {f}'] = shot(r2)
        if r.headers.get('etag'):
            p = f'/api/feed/v1/{f}'
            S[f'12 etag {f}'] = shot(await http.get(p, params={'cursor': 0, 'limit': 500}, headers={**si_a.headers(p, {'cursor': 0, 'limit': 500}), 'If-None-Match': r.headers['etag']}))
    S['13 picture'] = shot(await http.get(pic)) if pic else {'none': True}
    S['14 unsigned'] = shot(await http.get('/api/feed/v1'))
    S['15 bad sig'] = shot(await si_a.get('/api/feed/v1', key='TEST-wrong-key'))
    S['16 stale'] = shot(await si_a.get('/api/feed/v1', ts=1))
    hd = si_a.headers('/api/feed/v1', {})
    await http.get('/api/feed/v1', headers=hd)
    S['17 replay'] = shot(await http.get('/api/feed/v1', headers=hd))
    S['18 404'] = shot(await si_a.get('/api/feed/v1/nope'))
    S['19 sandbox index'] = shot(await http.get('/api/feed/v1', headers=sh('/api/feed/v1', {})))
    S['20 sandbox page'] = shot(await http.get('/api/feed/v1/papers', params={'cursor': 0, 'limit': 5}, headers=sh('/api/feed/v1/papers', {'cursor': 0, 'limit': 5})))
    S['21 real key on sandbox'] = shot(await http.get('/api/feed/v1', headers=sh('/api/feed/v1', {}, KEY_A)))
    S['22 sandbox key on feed'] = shot(await si_a.get('/api/feed/v1', key=SANDBOX))
    S['23 card'] = shot(await own.get('/api/admin/witcircle-feed'))
    FA.RATE, keep = 3, FA.RATE
    burst = [await si_b.get('/api/feed/v1') for _ in range(5)]
    FA.RATE = keep
    S['24 burst'] = [shot(r) for r in burst]
    S['25 retire current'] = shot(await own.put('/api/admin/witcircle-feed/keys', json={'retire': 'current'})); FC.forget()
    S['26 A after retire'] = shot(await si_a.get('/api/feed/v1'))
    S['27 retire last'] = shot(await own.put('/api/admin/witcircle-feed/keys', json={'retire': 'next'}))
    S['28 card after'] = shot(await own.get('/api/admin/witcircle-feed'))
    S['29 pings on'] = shot(await own.put('/api/admin/witcircle-feed/pings', json={'on': True}))
    S['30 relays on'] = shot(await own.put('/api/admin/witcircle-relays', json={'rank': True}))
    for p in ('/api/witcircle/status', '/api/witcircle/rank/meta', '/api/witcircle/dream', '/api/witcircle/mission', '/api/witcircle/rapid-fire'):
        S['31 student ' + p] = shot(await kid.get(p))
    S['32 switch off'] = shot(await own.put('/api/admin/witcircle-feed', json={'on': False})); FC.forget()
    S['33 off again'] = shot(await si_b.get('/api/feed/v1'))
    S['34 off picture'] = shot(await http.get(pic)) if pic else {'none': True}
    Path(out).write_text(json.dumps(S, sort_keys=True, default=str))
    print('PROBED', len(S), 'steps →', out)


async def run():
    try:
        if MODE == 'seed':
            await seed()
        elif MODE == 'clone':
            await clone(sys.argv[2], H.TEST_DB)
        elif MODE == 'probe':
            await probe(sys.argv[2])
    finally:
        if MODE != 'seed' and not os.environ.get('BD105_KEEP'):
            await H.tdbmod.client.drop_database(H.TEST_DB)


if __name__ == '__main__':
    asyncio.run(run())
