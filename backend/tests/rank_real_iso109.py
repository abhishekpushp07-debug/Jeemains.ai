"""TEST-ONLY Phase 109 (JRN-606 / 607, Q-108): the REAL app servers through NeetLive's own relay, in this isolated process only.
WITCIRCLE_APP_API is set in-process (never in .env), no APP_SERVER_KEY, disposable DB, the owner's Rank switch On in that DB.
Testing server (test slot only, never for students): tables, meta, one sample-marks estimate, predict / college / branch / compare with sample inputs.
Live host: one GET of /api/rank/neet and one of /api/rank/x/neet/meta (422 there today → our 423 "Jaldi aa raha hai.").
≤ 1 request a second to the app servers (9 in all). Writes memory/neetlive/RANK_REAL_P109.json (statuses + shapes, no secrets).
Run: cd /app/backend && python tests/rank_real_iso109.py"""
import asyncio, json, os, sys, time
os.environ['TEJAS_SUITE_SITE'] = 'neet'
os.environ.pop('APP_SERVER_KEY', None)
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, check, RESULTS, client, _oj  # noqa: E402
from tejas import rank_neet as R, structure, witcircle_relay as WR  # noqa: E402

TESTING = 'https://witcircle-rank--4cbieztq.preview.emergentagent.com'
LIVE = 'https://jeelive-mobile.emergent.host'
OUT = Path('/app/memory/neetlive/RANK_REAL_P109.json')
LOG, SENT = [], []
_last = [0.0]


async def pace():
    wait = 1.1 - (time.monotonic() - _last[0])
    if wait > 0:
        await asyncio.sleep(wait)
    _last[0] = time.monotonic()


def shape(x, d=0):
    if d > 2:
        return type(x).__name__
    if isinstance(x, dict):
        return {k: shape(v, d + 1) for k, v in list(x.items())[:14]}
    if isinstance(x, list):
        return [f'{len(x)} items', shape(x[0], d + 1)] if x else []
    return type(x).__name__


async def hit(c, server, method, path, body=None):
    await pace()
    r = await (c.get(path) if method == 'GET' else c.post(path, json=body))
    try:
        j = _oj(r)
    except Exception:   # noqa: BLE001
        j = None
    LOG.append({'server': server, 'method': method, 'path': path, 'status': r.status_code, 'bytes': len(r.content), 'shape': shape(j) if r.status_code == 200 else None,
                'words': r.text[:120] if r.status_code != 200 else None})
    return r, j


async def main():
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    await WR.FC.FLAGS.update_one({'_id': WR.SWITCHES['rank']}, {'$set': {'on': True}}, upsert=True); WR._flags.clear()
    import httpx
    async def _req(q):
        SENT.append({'url': str(q.url).split('/api/')[-1], 'relay': 'x-jl-relay' in q.headers, 'build': q.headers.get('x-wc-build'), 'type': q.headers.get('x-wc-type')})
    real = httpx.AsyncClient(timeout=httpx.Timeout(15.0, connect=5.0), headers={'User-Agent': 'neetlive-rank/1.0', 'Accept': 'application/json'}, event_hooks={'request': [_req]})
    R._http = real; R.WAIT = 15.0
    c = client()
    os.environ['WITCIRCLE_APP_API'] = TESTING; R._held.clear()
    r, j = await hit(c, 'testing', 'GET', '/api/rank/neet')
    d = (j or {}).get('data', j) or {}
    check('testing: NTA tables 200, as served (tables with title / rows / source)', r.status_code == 200 and isinstance(d.get('tables'), list) and d['tables'] and d['tables'][0].get('source'), r.status_code)
    r, j = await hit(c, 'testing', 'GET', '/api/rank/x/neet/meta')
    m = (j or {}).get('data', j) or {}
    check('testing: college-tools meta 200 (colleges, categories, groups)', r.status_code == 200 and m.get('colleges') and m.get('categories'), r.status_code)
    r, j = await hit(c, 'testing', 'POST', '/api/rank/neet/estimate', {'mode': 'marks', 'value': 600})
    e = (j or {}).get('data', j) or {}
    check('testing: sample-marks estimate (600) 200 with AIR ranges per year and sources', r.status_code == 200 and any(y.get('rank') for y in e.get('years', [])) and e.get('sources'), r.status_code)
    base = {'category': 'GEN', 'female': False, 'pwd': False, 'home': True, 'tfw': False}
    ids = [x['id'] for x in (m.get('colleges') or [])[:2]]
    group = (m.get('groups') or ['MBBS'])[0]
    for t, body in (('predict', {**base, 'marks': 600, 'branches': [], 'kind': 'all', 'page': 1}), ('college', {**base, 'id': ids[0] if ids else 0}),
                    ('branch', {**base, 'group': group}), ('compare', {**base, 'ids': ids})):
        r, j = await hit(c, 'testing', 'POST', f'/api/rank/x/neet/{t}', body)
        check(f'testing: {t} with sample inputs → 200 as served, or our calm 423 (never raw app-server text)', r.status_code == 200 or (r.status_code == 423 and 'Jaldi aa raha hai' in r.text), (r.status_code, r.text[:80]))
    check('testing: no X-JL-Relay sent (no key); X-WC-Build 1 + X-WC-Type neet.12 on every call', SENT and all(not s['relay'] and s['build'] == '1' and s['type'] == 'neet.12' for s in SENT), SENT[-1:])
    os.environ['WITCIRCLE_APP_API'] = LIVE; R._held.clear()
    r, j = await hit(c, 'live', 'GET', '/api/rank/neet')
    d = (j or {}).get('data', j) or {}
    check('live host: NTA tables 200 (real bytes)', r.status_code == 200 and isinstance(d.get('tables'), list) and d['tables'], r.status_code)
    r, j = await hit(c, 'live', 'GET', '/api/rank/x/neet/meta')
    check('live host: meta (422 there today) → our 423 "Jaldi aa raha hai." with no raw text', r.status_code == 423 and 'Jaldi aa raha hai' in r.text and 'adv' not in r.text and 'Input' not in r.text, (r.status_code, r.text[:100]))
    check('app-server calls ≤ 9 and paced ≥ 1 s apart', len(SENT) <= 9, len(SENT))
    OUT.write_text(json.dumps({'note': 'real testing server + live host, measured 18–19 Dec 2026, through NeetLive\'s relay in an isolated test process (no key, no .env change)',
                               'at': time.strftime('%Y-%m-%d %H:%M:%S %z'), 'calls': LOG, 'headers_sent': SENT}, indent=1, ensure_ascii=False))
    os.environ.pop('WITCIRCLE_APP_API', None)
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e)[:200])
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        bad = [r for r in RESULTS if not r[1]]
        for r in bad:
            print('FAIL', r[0], r[2:] if len(r) > 2 else '', flush=True)
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
